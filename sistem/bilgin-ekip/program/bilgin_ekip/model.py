"""Model sunucusunu (llama.cpp «llama-server») başlatır, izler, gerekirse yeniden başlatır; ekran kartını ölçer;
«ayar-bul» ile bu bilgisayarda EN HIZLI çalışan ayarı deneyerek seçer (işletme sahibi 20.12.2026: «donanımın bütün verimini al»).

Neden kendi yöneticimiz: tek ekran kartı (RTX 4090, 24 GB) ve tek model; araya ayrı bir program koymak bozulacak bir parça daha
demek. Sunucu yalnız 127.0.0.1'i dinler (ağa kapalı)."""
import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.request

from . import ayar

log = logging.getLogger("ekip.model")


def nvidia():
    """Ekran kartı: ad, toplam / boş bellek (MB), sürücü. nvidia-smi yoksa None."""
    exe = shutil.which("nvidia-smi") or (r"C:\Windows\System32\nvidia-smi.exe" if ayar.WINDOWS else None)
    if not exe or not os.path.exists(exe):
        return None
    try:
        c = subprocess.run([exe, "--query-gpu=name,memory.total,memory.free,driver_version,temperature.gpu,utilization.gpu",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=15,
                           creationflags=0x08000000 if ayar.WINDOWS else 0)
        a = [x.strip() for x in c.stdout.strip().splitlines()[0].split(",")]
        return {"ad": a[0], "toplam_mb": int(a[1]), "bos_mb": int(a[2]), "surucu": a[3], "sicaklik": int(a[4]), "kullanim": int(a[5])}
    except Exception:      # noqa: BLE001
        return None


def kart_dolu_mb():
    """Ekran kartında şu an dolu bellek (MB); ölçülemiyorsa None."""
    g = nvidia()
    return g["toplam_mb"] - g["bos_mb"] if g else None


def bellek_mb():
    try:
        if ayar.WINDOWS:
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("t", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong),
                            ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong), ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            m = MS()
            m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return {"toplam_mb": m.t // 1048576, "bos_mb": m.a // 1048576}
        s = open("/proc/meminfo").read()
        t = int(re.search(r"MemTotal:\s+(\d+)", s).group(1)) // 1024
        b = int(re.search(r"MemAvailable:\s+(\d+)", s).group(1)) // 1024
        return {"toplam_mb": t, "bos_mb": b}
    except Exception:      # noqa: BLE001
        return {}


def fiziksel_cekirdek():
    """13900K: 8 performans + 16 verim çekirdeği. Üretim için performans çekirdeği sayısı iyidir; bilinmiyorsa yarısı."""
    n = os.cpu_count() or 4
    try:
        if ayar.WINDOWS:
            c = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "(Get-CimInstance Win32_Processor | Measure-Object -Property NumberOfCores -Sum).Sum"],
                               capture_output=True, text=True, timeout=20, creationflags=0x08000000)
            fiz = int(c.stdout.strip())
            if fiz >= 24 and n >= 32:      # i9-13900K / 14900K: 8P + 16E → 8 iş parçacığı en hızlısı
                return 8
            return max(1, fiz // 2) if fiz > 8 else fiz
    except Exception:      # noqa: BLE001
        pass
    return max(1, n // 2)


def _temizle(bay):
    """2.1'de kaldırılan bayraklar (eski ayar.json'da kalmış olabilir): --cache-reuse hibrit modelde etkisiz; MTP derinliği 1'e sabit."""
    l, i = [], 0
    while i < len(bay):
        x = str(bay[i])
        if x == "--cache-reuse":
            i += 2
            continue
        if x == "--spec-draft-n-max" and i + 1 < len(bay):
            l += [x, "1"]
            i += 2
            continue
        l.append(x)
        i += 1
    return l


def _mtpsiz(bay):
    l, i = [], 0
    while i < len(bay):
        if str(bay[i]) in ("--spec-type", "--spec-draft-n-max"):
            i += 2
            continue
        l.append(bay[i])
        i += 1
    return l


GUVENLI_SURUM = "2.5.4"
GUVENLI_ADAY = [(65536, 512), (65536, 256), (49152, 512), (49152, 256), (40960, 256), (32768, 256)]      # (okuma penceresi, bir seferde okunan)
GUVENLI_BOS_MB = 600
PENCERE_SURUM, PENCERE_ADAY = "2.9.7", [(65536, True), (81920, False), (65536, False), (57344, True)]      # (pencere, hızlandırıcı MTP açık mı): MTP kendi belleğini de ister
KATMAN_ADIM, KATMAN_EN_COK, KATMAN_MB = 3, 9, 400      # 2.5.6: kart dolunca kaç uzman katmanı işlemciye alınır; bir katman ~400 MB


def _bayrak_deger(bay, ad):
    return str(bay[bay.index(ad) + 1]) if ad in bay and bay.index(ad) + 1 < len(bay) else ""


def _bayrak_yaz(bay, ad, deger):
    l = list(bay)
    if ad in l:
        l[l.index(ad) + 1] = deger
        return l
    return l + [ad, deger]


def paylasilan_mb(pid):
    """Sürecin ekran kartından TAŞIP bilgisayar belleğine düşen payı (MB). Windows sayacı (WDDM); İngilizce adla sorulur, Türkçe Windows'ta da çalışır. Ölçülemezse None."""
    if not ayar.WINDOWS or not pid:
        return None
    try:
        import ctypes
        from ctypes import wintypes as W
        P = ctypes.windll.pdh

        class D(ctypes.Structure):
            _fields_ = [("s", W.DWORD), ("v", ctypes.c_longlong)]

        class O(ctypes.Structure):
            _fields_ = [("ad", ctypes.c_wchar_p), ("d", D)]
        q, c = ctypes.c_void_p(), ctypes.c_void_p()
        if P.PdhOpenQueryW(None, 0, ctypes.byref(q)):
            return None
        try:
            if P.PdhAddEnglishCounterW(q, "\\GPU Process Memory(*)\\Shared Usage", 0, ctypes.byref(c)) or P.PdhCollectQueryData(q):
                return None
            b, n = W.DWORD(0), W.DWORD(0)
            P.PdhGetFormattedCounterArrayW(c, 0x400, ctypes.byref(b), ctypes.byref(n), None)
            if not b.value:
                return None
            t = ctypes.create_string_buffer(b.value)
            if P.PdhGetFormattedCounterArrayW(c, 0x400, ctypes.byref(b), ctypes.byref(n), t):
                return None
            l = ctypes.cast(t, ctypes.POINTER(O))
            v = [l[i].d.v for i in range(n.value) if ("pid_%d_" % pid) in (l[i].ad or "")]
            return round(sum(v) / 1048576) if v else None
        finally:
            P.PdhCloseQuery(q)
    except (OSError, AttributeError, ValueError):
        return None


SON = None      # çalışan Sunucu (resme_bak gören modeli buradan ister)


class Sunucu:
    """Tek llama-server süreci. ana / ikinci model arasında geçiş = yeniden başlatma (tek ekran kartı)."""

    def __init__(self):
        self.surec = None
        self.hangisi = None
        self.son_kullanim = time.time()
        self._kilit = threading.RLock()
        self.son_hata = ""
        self.cikti_dosya = ayar.GUNLUK / "model-sunucu.log"
        self.goz_t = 0.0      # 2.4: gören model ne zaman istendi
        self.goz_acik = False
        self.goz_islemcide = False      # 2.5: göz dosyası karta sığmıyorsa işlemcide çalışır
        self.paylasilan0 = None         # model açıldığında karttan taşmış olan pay (karşılaştırma tabanı)
        self.tasma_n = 0
        self.birakildi = False      # resim üretilirken kart bilerek boşaltıldı: kimse modeli geri yüklemesin
        self.katman = 0             # 2.5.6: kart doluyken işlemciye alınan uzman katmanı sayısı (0 = hepsi kartta)
        self.katman_t = 0.0
        self._hiz_yer, self._hizlar = None, []
        self.cokmeler = []          # 2.5.4: beklenmedik kapanmalar (zaman, CUDA mı)
        global SON
        SON = self

    def goz_iste(self):
        """Gören model ile hızlandırıcı (MTP) aynı anda çalışmıyor (llama.cpp #30307): resim gerekince hızlandırıcısız, gözle açılır;
        10 dakika resim gelmezse sonraki işte hızlı hâline döner."""
        self.goz_t = time.time()

    def _goz_gerek(self, hangisi):
        a = ayar.oku()["model"]
        return hangisi == "ana" and bool(a.get("mmproj")) and "draft-mtp" in (a.get("bayraklar") or []) and time.time() - self.goz_t < 600

    def adres(self):
        return ayar.oku()["model"]["adres"].rstrip("/")

    def calisiyor_mu(self):
        try:
            with urllib.request.urlopen(self.adres() + "/health", timeout=3) as r:
                return r.status == 200
        except Exception:      # noqa: BLE001
            return False

    def komut(self, hangisi="ana", ek=None, bayraklar=None):
        """2.1: her modelin KENDİ bayrak listesi var (2.0'da ikinci model için ana listeden süzülüyordu; «-fa on»daki «on» da
        siliniyor, komut bozuluyordu)."""
        a = ayar.oku()["model"]
        ana = hangisi == "ana"
        dosya = a["dosya"] if ana else a.get("ikinci_dosya")
        if not dosya:
            raise RuntimeError("Model dosyası ayarlanmamış (ayar.json → model.dosya).")
        port = int(re.search(r":(\d+)", a["adres"]).group(1))
        baglam = a["baglam"] if ana else (a.get("ikinci_baglam") or a["baglam"])
        k = [a["sunucu"], "-m", dosya, "--host", "127.0.0.1", "--port", str(port), "-c", str(baglam),
             "-t", str(fiziksel_cekirdek()), "--alias", a.get("ad") if ana else (a.get("ikinci_ad") or "ikinci")]
        bay = list(bayraklar if bayraklar is not None else ((a.get("bayraklar") if ana else a.get("ikinci_bayraklar")) or []))
        if ana and bayraklar is None and self._goz_gerek("ana"):
            bay = _mtpsiz(bay)
        k += _temizle(bay)
        if ana and a.get("mmproj") and "draft-mtp" not in bay:      # #30307: göz dosyası + MTP resimli istekte sunucuyu düşürür
            k += ["--mmproj", a["mmproj"]] + (["--no-mmproj-offload"] if self.goz_islemcide else [])
        if ana and self.katman and bayraklar is None:
            k += ["--n-cpu-moe", str(self.katman)]
        k += _temizle(list(ek if ek is not None else (a.get("ek_bayraklar") or [])))
        return k

    def baslat(self, hangisi="ana", ek=None, bekle=None, bayraklar=None):
        """bayraklar: yalnız ölçüm için geçici bayrak listesi (ayar.json'a dokunmaz)."""
        hangisi = (hangisi or "ana").rstrip("*")
        with self._kilit:
            if self.surec and self.surec.poll() is None and self.hangisi == hangisi and ek is None and bayraklar is None and self.goz_acik == self._goz_gerek(hangisi) and self.calisiyor_mu():
                return True
            self.durdur()
            goz = self._goz_gerek(hangisi)
            k = self.komut(hangisi, ek, bayraklar)
            self.goz_acik = goz
            log.info("model başlatılıyor: %s", " ".join(k))
            ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
            f = open(self.cikti_dosya, "ab")
            f.write(("\n\n==== %s başlat: %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(k))).encode("utf-8"))
            f.flush()
            bayrak = 0
            if ayar.WINDOWS:
                bayrak = 0x08000000 | 0x00008000      # pencere yok + normalin üstü öncelik (oyun / masaüstü kasmasın)
            self.surec = subprocess.Popen(k, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=bayrak)
            self.hangisi = hangisi if bayraklar is None and ek is None else hangisi + "*"      # geçici ayarla açıldı: sonraki hazirla yeniden açar
            son = time.time() + (bekle or ayar.oku()["model"].get("baslatma_sn", 600))
            taban = kart_dolu_mb()      # model yerleşmeden önceki doluluk (önceki model geç boşalırsa en düşüğü alınır)
            while time.time() < son:
                if self.surec.poll() is not None:
                    self.son_hata = self._son_satirlar()
                    log.error("model sunucusu kapandı: %s", self.son_hata[-400:])
                    self.surec = None
                    if self.katman and bayraklar is None and ek is None:      # bu ayarla açılmıyorsa bildiğimiz ayara dönülür
                        self.katman, self.katman_t = 0, time.time() + 86400
                        return self.baslat(hangisi, ek, bekle, bayraklar)
                    return False
                if self.calisiyor_mu():
                    self.son_kullanim = time.time()
                    h = self.cuda_denetle(taban)
                    if h:
                        self.son_hata = h
                        log.error(h)
                        self.durdur()
                        return False
                    if goz and not self.goz_islemcide and bayraklar is None and ek is None:      # resim bakarken bellek taşarsa üretim onlarca kat yavaşlar: yer yoksa göz işlemciye alınır
                        g = nvidia()
                        if g and g["bos_mb"] < 350:
                            log.info("göz dosyası karta sığmadı (%d MB boş kaldı); işlemcide açılıyor", g["bos_mb"])
                            self.goz_islemcide = True
                            self.durdur()      # 2.5.6: kapatılmadan çağrılınca «zaten açık» deyip dönüyor, göz kartta kalıp taşırıyordu (24.12.2026 02:17)
                            return self.baslat(hangisi, ek, bekle, bayraklar)
                    if hangisi == "ana" and not goz and not self.katman and time.time() > self.katman_t and bayraklar is None and ek is None and (nvidia() or {}).get("bos_mb", 9999) < 300:
                        self._katman_ayarla(KATMAN_ADIM, "açılışta kartta yer kalmadı")      # tarayıcı / oyun açıkken başlatıldıysa baştan taşmasın
                        self.durdur()
                        return self.baslat(hangisi, ek, bekle, bayraklar)
                    self.paylasilan0 = paylasilan_mb(self.surec.pid)
                    self._hizlar = []
                    return True
                if taban is not None:
                    d = kart_dolu_mb()
                    taban = min(taban, d) if d is not None else taban
                time.sleep(1.0)
            self.son_hata = "Model %d sn içinde hazır olmadı." % (bekle or 600)
            self.durdur()
            return False

    def _katman_ayarla(self, n, neden):
        self.katman, self.katman_t = n, time.time()
        log.warning("%s: %d katmanın uzmanları işlemciye alınıyor", neden, n)

    def _hiz_oku(self):
        """Günlükteki son «tg_3s = … t/s» sayıları: üretim SÜRERKEN 3 saniyelik hız."""
        try:
            b = os.path.getsize(self.cikti_dosya)
            if self._hiz_yer is None or self._hiz_yer > b:
                self._hiz_yer = b
                return
            with open(self.cikti_dosya, "rb") as f:
                f.seek(max(self._hiz_yer, b - 200_000))
                y = f.read(200_000)
            self._hiz_yer = b
        except OSError:
            return
        t = time.time()
        self._hizlar = [x for x in self._hizlar if t - x[0] < 40] + [(t, float(x)) for x in re.findall(rb"tg_3s =\s*([\d.]+) t/s", y)]

    def hiz_bak(self):
        """2.5.6 (24.12.2026 02:26): açılan haber sayfaları kartın belleğini doldurdu, üretim 150'den 4-20'ye düştü; eski denetim yalnız çalıştırma BİTİNCE baktığı için
        tek yazı 5 dakika sürdü. Artık üretim sürerken bakılır: yarım dakika boyunca hız ölçülenin %30'unun altındaysa ve kart doluysa birkaç katman işlemciye alınıp
        model yeniden açılır (yarıda kalan istek kendiliğinden yinelenir). Kart boşalınca eski hâline döner. Döner: söz ya da ''."""
        self._hiz_oku()
        if not self.surec or self.surec.poll() is not None or self.hangisi != "ana" or self.goz_acik or self.katman >= KATMAN_EN_COK or time.time() < self.katman_t + 60:
            return ""
        h = [x for _, x in self._hizlar]
        if len(h) < 7 or self._hizlar[-1][0] - self._hizlar[0][0] < 18:
            return ""
        orta = sorted(h)[len(h) // 2]
        o = ayar.oku().get("olcum") or {}
        try:
            en = max([x.get("uretim_tps") or 0 for x in (o.get("sonuclar") or []) + (o.get("guvenli") or [])] or [0])
        except (AttributeError, TypeError):
            en = 0
        if not en or orta > en * .3:
            return ""
        bos = (nvidia() or {}).get("bos_mb", 9999)
        p = paylasilan_mb(self.surec.pid)
        artis = p - self.paylasilan0 if p is not None and self.paylasilan0 is not None else 0
        if bos > 450 and artis < 400:
            self._hizlar = []
            return ""
        with self._kilit:
            self._katman_ayarla(min(KATMAN_EN_COK, self.katman + KATMAN_ADIM), "kart taştı (hız %.0f, olması gereken %.0f, boş %s MB, taşan %s MB)" % (orta, en, bos, artis))
            self.durdur()
            self.baslat("ana")
        return "Açık pencereler ekran kartının belleğini doldurmuş, model yavaşlamıştı (hız %.0f, olması gereken %.0f). Yer açılıp sürdürülüyor." % (orta, en)

    def katman_geri(self):
        """Kart boşaldıysa tam hıza dönülür (iş başlarken bakılır)."""
        if self.katman and time.time() - self.katman_t > 300 and (nvidia() or {}).get("bos_mb", 0) > 900 + self.katman * KATMAN_MB:
            log.info("kart boşaldı; bütün katmanlar yeniden karta alınıyor")
            self.katman, self.katman_t = 0, time.time()
            self.durdur()

    def bekci_bak(self):
        """2.5.4: model sunucusu kendiliğinden kapandıysa HEMEN yeniden açar (önceden işin süresi dolana kadar 6-8 dakika beklenirdi, 23.12.2026).
        Ekran kartı hatası tekrarlarsa önce güvenli ayara geçilir, o da yetmezse hızlandırıcı (MTP) kapatılır. Döner: yapıldıysa söz, yoksa ''."""
        s = self.surec
        if s is None or s.poll() is None or not self.hangisi or self.hangisi.endswith("*"):
            return ""
        with self._kilit:
            if self.surec is not s or s.poll() is None or not self.hangisi or self.hangisi.endswith("*"):
                return ""      # bu arada başkası kapattı ya da yeniden açtı
            hangisi, son, simdi = self.hangisi, self._son_satirlar(25), time.time()
            cuda = "CUDA error" in son
            self.cokmeler = [x for x in self.cokmeler if simdi - x[0] < 1800] + [(simdi, cuda)]
            n = len(self.cokmeler)
            log.error("model sunucusu kendiliğinden kapandı (kod %s, son 30 dk'da %d. kez%s)", s.returncode, n, ", ekran kartı hatası" if cuda else "")
            if n > 6:
                self.son_hata = "Model yarım saatte %d kez kapandı; yeniden açılmıyor." % n
                self.surec = None
                log.error(self.son_hata)
                return self.son_hata
            self.surec = None
            m = ayar.oku()["model"]
            if cuda and hangisi == "ana":
                if m.get("guvenli_surum") != GUVENLI_SURUM:
                    if self.guvenli_kur():
                        self.cokmeler = []
                elif m.get("onceki"):      # 2.9.6: geniş pencereyle kart hatası olduysa eski, denenmiş ayara dönülür
                    log.warning("geniş pencerede kart hatası oldu: eski pencereye (%s) dönülüyor", m["onceki"].get("baglam"))
                    ayar.yaz({"model": {"bayraklar": m["onceki"]["bayraklar"], "baglam": m["onceki"]["baglam"], "onceki": None}})
                elif sum(1 for x in self.cokmeler if x[1]) >= 2 and "draft-mtp" in (m.get("bayraklar") or []):
                    log.warning("güvenli ayarda da kart hatası oldu: hızlandırıcı (MTP) kapatılıyor")
                    ayar.yaz({"model": {"bayraklar": _mtpsiz(m["bayraklar"])}})
            ok = self.baslat(hangisi)
            return "Model kendiliğinden kapanmıştı, yeniden açıldı." if ok else "Model kapandı, yeniden açılamadı: %s" % self.son_hata[-150:]

    def guvenli_kur(self, bildir=None):
        """2.5.4: llama.cpp'nin «flash attention» yolu bu modelde uzun metin okurken ekran kartını düşürüyor (github llama.cpp #33871, #33673; Asıl'da 23.12'de
        22 dakikada 3 kez). Kapalıyken çökme bildirilmemiş ama kartta daha çok yer ister: karta sığan en geniş okuma penceresi DENENEREK bulunur ve yazılır.
        Bulunamazsa eski ayar kalır (sonraki açılışta yeniden denenir). Döner: seçilen ya da None."""
        bildir = bildir or log.info
        a = ayar.oku()["model"]
        bay = list(a.get("bayraklar") or [])
        if a.get("guvenli_surum") == GUVENLI_SURUM or not a.get("dosya") or not nvidia() or _bayrak_deger(bay, "-fa") not in ("on", "auto"):
            return None
        with self._kilit:
            denenen = []
            for c, u in GUVENLI_ADAY:
                if c > int(a.get("baglam") or 65536):
                    continue
                b = _bayrak_yaz(_bayrak_yaz(bay, "-fa", "off"), "-ub", str(u))
                bildir("güvenli ayar deneniyor: pencere %d, okuma %d" % (c, u))
                x = {"baglam": c, "ub": u}
                denenen.append(x)
                if not self.baslat("ana", bayraklar=b + ["-c", str(c)], bekle=240):
                    x["hata"] = self.son_hata[-200:]
                    continue
                try:
                    x["bos_mb"] = (nvidia() or {}).get("bos_mb", 0)
                    if x["bos_mb"] < GUVENLI_BOS_MB:
                        x["hata"] = "kartta yer kalmıyor"
                        continue
                    for i in range(3):      # çökme uzun okumada çıkıyordu: üç ayrı uzun metin
                        x.update(_olc(self.adres(), 96, tekrar=1500, ek="%d. deneme %s. " % (i + 1, time.time())))
                    if x["uretim_tps"] < 40:
                        x["hata"] = "çok yavaş"
                        continue
                except Exception as h:      # noqa: BLE001
                    x["hata"] = str(h)[:200]
                    continue
                bildir("güvenli ayar seçildi: pencere %d, okuma %d · üretim %.0f, okuma %.0f/sn · kartta %d MB boş" % (c, u, x["uretim_tps"], x.get("okuma_tps") or 0, x["bos_mb"]))
                ayar.yaz({"model": {"bayraklar": b, "baglam": c, "guvenli_surum": GUVENLI_SURUM}, "olcum": {"guvenli": denenen}})
                self.durdur()
                return x
            self.durdur()
            log.warning("güvenli ayar bulunamadı, eski ayar sürüyor: %s", json.dumps(denenen, ensure_ascii=False)[:900])
            ayar.yaz({"olcum": {"guvenli": denenen}})
            return None

    def pencere_kur(self, bildir=None):
        """2.9.6 (iş 206): 49.152'lik pencere 15 dosyalık bir projede üç dakikada doluyor, ajan yarıda kalıp baştan okuyordu. Okuma belleğinin yarısı 8 bite alınınca (hız ve doğruluk aynı kalmalı)
        aynı yere daha geniş pencere sığar: sığan en geniş DENENİR, üç uzun metinle sınanır; hız %85'in altına düşerse ya da kart dolarsa eskisi kalır. Bir kez yapılır."""
        bildir = bildir or log.info
        a = ayar.oku()["model"]
        if a.get("pencere_surum") == PENCERE_SURUM or not a.get("dosya") or not nvidia() or int(a.get("baglam") or 0) >= 65536 or a.get("guvenli_surum") != GUVENLI_SURUM:
            return None
        with self._kilit:
            denenen, bay = [], list(a.get("bayraklar") or [])
            eski = next((x for x in (ayar.oku().get("olcum") or {}).get("guvenli") or [] if x.get("uretim_tps")), {})
            for c, mtp in PENCERE_ADAY:
                b = _bayrak_yaz(bay if mtp else _mtpsiz(bay), "-ctk", "q8_0")
                x = {"baglam": c, "mtp": mtp}
                denenen.append(x)
                bildir("geniş pencere deneniyor: %d" % c)
                if not self.baslat("ana", bayraklar=b + ["-c", str(c)], bekle=240):
                    x["hata"] = self.son_hata[-200:]
                    continue
                try:
                    x["bos_mb"] = (nvidia() or {}).get("bos_mb", 0)
                    if x["bos_mb"] < GUVENLI_BOS_MB:
                        x["hata"] = "kartta yer kalmıyor"
                        continue
                    for i in range(3):
                        x.update(_olc(self.adres(), 200, tekrar=1900, ek="%d. deneme %s. " % (i + 1, time.time())))
                    if x["uretim_tps"] < .85 * (eski.get("uretim_tps") or 150):
                        x["hata"] = "yavaş"
                        continue
                except Exception as h:      # noqa: BLE001
                    x["hata"] = str(h)[:200]
                    continue
                bildir("geniş pencere seçildi: %d · üretim %.0f, okuma %.0f/sn · kartta %d MB boş" % (c, x["uretim_tps"], x.get("okuma_tps") or 0, x["bos_mb"]))
                ayar.yaz({"model": {"bayraklar": b, "baglam": c, "pencere_surum": PENCERE_SURUM, "onceki": {"bayraklar": bay, "baglam": a.get("baglam")}}, "olcum": {"pencere": denenen}})
                self.durdur()
                return x
            self.durdur()
            log.warning("geniş pencere olmadı, eski ayar sürüyor: %s", json.dumps(denenen, ensure_ascii=False)[:900])
            ayar.yaz({"model": {"pencere_surum": PENCERE_SURUM}, "olcum": {"pencere": denenen}})
            return None

    def tasma(self, hizlar):
        """2.5 ekran kartı bekçisi: üretim, bu kartta ölçülen hızın %30'unun altına düştüyse VE model karttan taşmışsa (ya da kartta yer kalmadıysa) model tazelenir;
        ikinci kez olursa okuma penceresi küçültülür. Yalnız yavaşlık yetmez: uzun metin de yavaşlatır. Döner: kullanıcıya söylenecek söz ya da ''."""
        try:
            en = max((x.get("uretim_tps") or 0) for x in (ayar.oku().get("olcum") or {}).get("sonuclar") or [{}])
        except (ValueError, AttributeError, TypeError):
            en = 0
        if len(hizlar) < 3 or not en or not self.surec or self.hangisi != "ana":
            return ""
        h = sorted(hizlar[-7:])[len(hizlar[-7:]) // 2]
        if h > en * .3:
            return ""
        p, g = paylasilan_mb(self.surec.pid), nvidia() or {}
        artis = p - self.paylasilan0 if p is not None and self.paylasilan0 is not None else 0
        if artis < 400 and g.get("bos_mb", 9999) > 200:
            log.info("üretim yavaş (%.0f / ölçülen %.0f) ama kart taşmamış", h, en)
            return ""
        self.tasma_n += 1
        a = ayar.oku()["model"]
        ek = ""
        if self.tasma_n >= 2 and int(a.get("baglam") or 65536) > 40960:
            ayar.yaz({"model": {"baglam": 65536 if int(a.get("baglam") or 65536) > 65536 else 49152 if int(a.get("baglam") or 65536) > 49152 else 40960}})
            ek = " İkinci kez olduğu için okuma penceresi bir kademe küçültüldü."
        log.warning("kart taştı: hız %.0f / %.0f, paylaşılan +%s MB, boş %s MB", h, en, artis, g.get("bos_mb"))
        self.durdur()
        self.baslat("ana")
        return "Ekran kartının belleği taşmış, model yavaşlamıştı (hız %.0f, olması gereken %.0f). Model yeniden açıldı.%s Aynı anda oyun ya da video programı açıksa kapatmak iyi olur." % (h, en, ek)

    def cuda_denetle(self, taban=None):
        """2.1: CUDA 13 çalışma dosyaları eksikse llama-server SESSİZCE işlemciye düşer (aynı kartta ölçüldü). Döner: hata yazısı ya da ''.
        2.2.1 (22.12.2026, asıl bilgisayar): b13029 günlüğe ekran kartını hiç yazmıyor; yalnız günlüğe bakan denetim ÇALIŞAN modeli kapattı.
        Asıl ölçü artık kartın kendisi: model açılınca kartta en az 2 GB doluyorsa model oradadır."""
        if not ayar.duzenek("cuda_denetimi") or not nvidia():
            return ""
        try:
            g = self.cikti_dosya.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""
        g = g[g.rfind("==== "):]
        if re.search(r"CUDA0|ggml_cuda_init: found [1-9]|using device CUDA|offloaded \d+/\d+ layers to GPU", g):
            return ""
        dolu = None
        for i in range(5):
            dolu = kart_dolu_mb()
            if dolu is None or taban is None:
                return ""      # ölçülemiyorsa çalışan model kapatılmaz
            if dolu - taban >= 2000:
                log.info("model ekran kartında: %d MB yerleşti", dolu - taban)
                return ""
            time.sleep(1.0)
        return ("Model ekran kartını KULLANMIYOR (kartta yalnız %d MB arttı; işlemciye düşmüş, çok yavaş olur). Neden genelde: CUDA 13 çalışma "
                "dosyaları (cudart, cublas) llama-server.exe ile aynı klasörde değil. KUR.cmd'yi yeniden çalıştırın." % (dolu - taban))

    def _son_satirlar(self, n=40):
        try:
            return "\n".join(self.cikti_dosya.read_text(encoding="utf-8", errors="replace").splitlines()[-n:])
        except OSError:
            return ""

    def durdur(self):
        with self._kilit:
            if self.surec and self.surec.poll() is None:
                self.surec.terminate()
                try:
                    self.surec.wait(20)
                except subprocess.TimeoutExpired:
                    self.surec.kill()
            self.surec = None
            self.hangisi = None

    def hazirla(self, hangisi="ana"):
        """İş başlamadan: model açık değilse aç (açıksa hemen döner)."""
        self.son_kullanim = time.time()
        self.katman_geri()
        if self.hangisi == hangisi and self.goz_acik == self._goz_gerek(hangisi) and self.calisiyor_mu():
            return True
        return self.baslat(hangisi)

    def bosta_denetle(self):
        dk = ayar.oku()["model"].get("bosta_bosalt_dk") or 0
        if dk and self.surec and time.time() - self.son_kullanim > dk * 60:
            log.info("model %d dk boşta kaldı; ekran kartı boşaltılıyor", dk)
            self.durdur()


# ------------------------------------------------------------------ ayar bulucu: bu bilgisayarda en hızlı ayar
OLCUM_ISTEMI = ("Python ile, verilen bir metin dosyasındaki kelimelerin kaç kez geçtiğini sayan, en sık 10 kelimeyi yazdıran "
                "ve Türkçe karakterleri doğru işleyen bir program yaz. Kısa açıklama ekle.")


OKUMA_TEKRAR = 900      # uzun belge okuma ölçüsü (~10 bin kelime-parçası)


def _olc(adres, n=384, okuma=True, tekrar=None, ek=""):
    from .govde import hazirla
    govde = hazirla({"messages": [{"role": "user", "content": OLCUM_ISTEMI}], "temperature": 0.0}, "off", en_cok=n, ornekleme=False)
    uzun = ek + "Aşağıdaki metni özetle.\n\n" + ("Bilgin Depo notları ve fırın kayıtları birlikte tutulur. " * (tekrar or OKUMA_TEKRAR))
    sonuc = {}
    for ad, g in (("uretim", govde), ("okuma", hazirla({"messages": [{"role": "user", "content": uzun}]}, "off", en_cok=8))):
        if ad == "okuma" and not okuma:
            break
        t0 = time.time()
        with urllib.request.urlopen(urllib.request.Request(adres + "/v1/chat/completions", data=json.dumps(g).encode(),
                                                           headers={"Content-Type": "application/json"}), timeout=900) as r:
            j = json.loads(r.read())
        z = j.get("timings") or {}
        if ad == "uretim":
            sonuc["uretim_tps"] = round(z.get("predicted_per_second") or (j["usage"]["completion_tokens"] / (time.time() - t0)), 1)
        else:
            sonuc["okuma_tps"] = round(z.get("prompt_per_second") or (j["usage"]["prompt_tokens"] / (time.time() - t0)), 1)
    return sonuc


def ayar_bul(yaz_=True, bildir=print):
    """İki aşamada dener, ölçer, en hızlısını ayar.json'a yazar. Çalışmayan ayar (bu sürümde olmayan bayrak) atlanır.
    1. aşama: modelin bellekte yerleşimi (otomatik sığdırma, uzman önbelleği…)  2. aşama: en iyisinin üstüne toplu okuma boyu."""
    g = nvidia() or {}
    s = Sunucu()
    sonuclar = []

    def dene(ad, ek):
        bildir("Deneniyor: %s …" % ad)
        if not s.baslat("ana", ek=ek, bekle=900):
            bildir("  çalışmadı: %s" % (s.son_hata.strip().splitlines()[-1:] or ["?"])[0][:200])
            sonuclar.append({"ad": ad, "ek": ek, "hata": s.son_hata[-300:]})
            return None
        try:
            _olc(s.adres(), 32, okuma=False)      # ısınma
            o = _olc(s.adres())
            o.update(ad=ad, ek=ek, vram_bos_mb=(nvidia() or {}).get("bos_mb"))
            bildir("  üretim %.1f kelime-parçası/sn, okuma %.0f/sn" % (o["uretim_tps"], o["okuma_tps"]))
            sonuclar.append(o)
            return o
        except Exception as e:      # noqa: BLE001
            bildir("  ölçülemedi: %s" % e)
            sonuclar.append({"ad": ad, "ek": ek, "hata": str(e)})
            return None

    def puan(x):      # üretim hızı asıl ölçü; okuma (uzun belge / kod) daha az ağırlıklı
        return x["uretim_tps"] + 0.25 * x["okuma_tps"] / 50

    adaylar = [("temel (otomatik sığdırma)", [])]
    if g.get("toplam_mb", 0) >= 20000:
        adaylar += [("uzman önbelleği 6 GB", ["--moe-cache-mib", "6144"]), ("uzman önbelleği 10 GB", ["--moe-cache-mib", "10240"]),
                    ("uzmanlar bellekte + 11 GB önbellek", ["--cpu-moe", "--moe-cache-mib", "11264"])]
    iyi = [o for o in (dene(a, e) for a, e in adaylar) if o]
    if iyi:
        en = max(iyi, key=puan)
        for ad, ek in (("toplu okuma 2048/1024", ["-b", "2048", "-ub", "1024"]), ("toplu okuma 4096/2048", ["-b", "4096", "-ub", "2048"])):
            o = dene("%s + %s" % (en["ad"], ad), en["ek"] + ek)
            if o:
                iyi.append(o)
    s.durdur()
    if not iyi:
        return {"ok": False, "sonuclar": sonuclar}
    enp = max(puan(x) for x in iyi)
    # %3'ten küçük fark ölçüm gürültüsüdür: o durumda daha az bayraklı (daha sade) ayar seçilir
    en = min((x for x in iyi if puan(x) >= enp * 0.97), key=lambda x: (len(x["ek"]), -puan(x)))
    if yaz_:
        ayar.yaz({"model": {"ek_bayraklar": en["ek"]}, "olcum": {"tarih": time.strftime("%Y-%m-%d %H:%M"), "secilen": en["ad"],
                                                                   "sonuclar": sonuclar}})
    return {"ok": True, "secilen": en, "sonuclar": sonuclar}


def mtp_dene(bildir=print):
    """2.5: hızlandırıcının (MTP) bir ileri tahmini mi iki ileri tahmini mi bu kartta daha hızlı? İki kat değil, ÖLÇÜLEN fark %5'i geçerse 2 yazılır; yazılan metin değişirse yine 1'de kalınır."""
    from .govde import hazirla
    a = ayar.oku()["model"]
    bay = list(a.get("bayraklar") or [])
    if "--spec-draft-n-max" not in bay:
        return {"ok": False, "neden": "hızlandırıcı kapalı"}
    i = bay.index("--spec-draft-n-max") + 1
    s, sonuc = Sunucu(), {}
    ist = [OLCUM_ISTEMI, "Bir fırında gün sonunda kasa sayımının neden yapıldığını altı cümleyle anlat.", "1'den 30'a kadar sayıların karelerini, her satırda bir tane olacak şekilde yaz."]
    for n in ("1", "2"):
        b2 = list(bay)
        b2[i] = n
        bildir("Deneniyor: %s ileri tahmin…" % n)
        if not s.baslat("ana", ek=a.get("ek_bayraklar") or [], bayraklar=b2, bekle=900):
            sonuc[n] = {"hata": s.son_hata[-200:]}
            continue
        try:
            _olc(s.adres(), 32, okuma=False)
            hz, yz = [], []
            for tur in range(3):
                for m in ist:
                    g = hazirla({"messages": [{"role": "user", "content": m}], "temperature": 0.0, "seed": 1}, "off", en_cok=320, ornekleme=False)
                    with urllib.request.urlopen(urllib.request.Request(s.adres() + "/v1/chat/completions", data=json.dumps(g).encode(), headers={"Content-Type": "application/json"}), timeout=600) as r:
                        j = json.loads(r.read())
                    hz.append((j.get("timings") or {}).get("predicted_per_second") or 0)
                    if not tur:
                        yz.append(j["choices"][0]["message"].get("content") or "")
            sonuc[n] = {"tps": round(sorted(hz)[len(hz) // 2], 1), "yazi": yz, "bos_mb": (nvidia() or {}).get("bos_mb")}
            bildir("  %.1f kelime-parçası/sn" % sonuc[n]["tps"])
        except Exception as e:      # noqa: BLE001
            sonuc[n] = {"hata": str(e)[:200]}
    s.durdur()
    x, y = sonuc.get("1") or {}, sonuc.get("2") or {}
    sec, neden = "1", "iki ileri tahmin çalışmadı"
    if x.get("tps") and y.get("tps"):
        import difflib
        ben = min((difflib.SequenceMatcher(None, p[:600], q[:600]).ratio() for p, q in zip(x["yazi"], y["yazi"])), default=0)
        iyi = y["tps"] > x["tps"] * 1.05 and ben > .6 and all(len(q) > 40 for q in y["yazi"]) and (y.get("bos_mb") or 9999) > 400
        sec, neden = ("2", "%.0f → %.0f, yazı aynı kaldı" % (x["tps"], y["tps"])) if iyi else ("1", "%.0f ↔ %.0f; fark değmez ya da yazı bozuldu" % (x["tps"], y["tps"]))
    bay[i] = sec
    for v in sonuc.values():
        v.pop("yazi", None)
    ayar.yaz({"model": {"bayraklar": bay}, "olcum": {"mtp": {"tarih": time.strftime("%Y-%m-%d %H:%M"), "secilen": sec, "neden": neden, "sonuclar": sonuc}}})
    return {"ok": True, "secilen": sec, "neden": neden}


# ------------------------------------------------------------------ 2.1 ek denetçi (işlemcide, farklı aile)
class DenetciSunucu:
    """Ana modelden farklı aileden küçük model (Gemma 4). Ekran kartı ona KAPALIDIR (CUDA_VISIBLE_DEVICES=-1, -ngl 0): ana modelin
    belleğine dokunmaz. Yalnız gerektiğinde açılır, boşta kalınca kapanır. Yalnız 127.0.0.1'i dinler (ağa kapalı)."""

    def __init__(self):
        self.surec = None
        self.son_kullanim = 0.0
        self.son_hata = ""
        self._kilit = threading.RLock()
        self.cikti_dosya = ayar.GUNLUK / "denetci-sunucu.log"

    def ayar(self):
        return ayar.oku().get("denetci") or {}

    def var_mi(self):
        a = self.ayar()
        return bool(a.get("etkin") and a.get("dosya") and os.path.isfile(a["dosya"]))

    def adres(self):
        return (self.ayar().get("adres") or "http://127.0.0.1:8091").rstrip("/")

    def calisiyor_mu(self):
        try:
            with urllib.request.urlopen(self.adres() + "/health", timeout=3) as r:
                return r.status == 200
        except Exception:      # noqa: BLE001
            return False

    def komut(self):
        a = self.ayar()
        port = int(re.search(r":(\d+)", self.adres()).group(1))
        sunucu = a.get("sunucu") or ayar.oku()["model"]["sunucu"]
        return [sunucu, "-m", a["dosya"], "--host", "127.0.0.1", "--port", str(port), "-c", str(a.get("baglam") or 16384),
                "-t", str(fiziksel_cekirdek()), "--alias", a.get("ad") or "denetci"] + _temizle(list(a.get("bayraklar") or []))

    def hazirla(self):
        with self._kilit:
            self.son_kullanim = time.time()
            if self.surec and self.surec.poll() is None and self.calisiyor_mu():
                return True
            if not self.var_mi():
                self.son_hata = "Ek denetçi modeli kurulu değil."
                return False
            self.durdur()
            k = self.komut()
            ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
            f = open(self.cikti_dosya, "ab")
            f.write(("\n\n==== %s başlat: %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(k))).encode("utf-8"))
            f.flush()
            e = dict(os.environ, CUDA_VISIBLE_DEVICES="-1")
            bayrak = 0x08000000 | 0x00004000 if ayar.WINDOWS else 0      # pencere yok + normalin altı öncelik (ana iş kasmasın)
            self.surec = subprocess.Popen(k, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=e, creationflags=bayrak)
            son = time.time() + int(self.ayar().get("baslatma_sn") or 300)
            while time.time() < son:
                if self.surec.poll() is not None:
                    self.son_hata = "Ek denetçi açılamadı (günlük: gunluk/denetci-sunucu.log)."
                    self.surec = None
                    return False
                if self.calisiyor_mu():
                    self.son_kullanim = time.time()
                    return True
                time.sleep(1.0)
            self.son_hata = "Ek denetçi zamanında hazır olmadı."
            self.durdur()
            return False

    def durdur(self):
        with self._kilit:
            if self.surec and self.surec.poll() is None:
                self.surec.terminate()
                try:
                    self.surec.wait(20)
                except subprocess.TimeoutExpired:
                    self.surec.kill()
            self.surec = None

    def bosta_denetle(self):
        dk = self.ayar().get("bosta_kapat_dk") or 15
        if self.surec and time.time() - self.son_kullanim > dk * 60:
            log.info("ek denetçi %d dk boşta; kapatılıyor", dk)
            self.durdur()


DENETCI = DenetciSunucu()
