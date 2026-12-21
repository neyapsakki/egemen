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


class Sunucu:
    """Tek llama-server süreci. ana / ikinci model arasında geçiş = yeniden başlatma (tek ekran kartı)."""

    def __init__(self):
        self.surec = None
        self.hangisi = None
        self.son_kullanim = time.time()
        self._kilit = threading.RLock()
        self.son_hata = ""
        self.cikti_dosya = ayar.GUNLUK / "model-sunucu.log"

    def adres(self):
        return ayar.oku()["model"]["adres"].rstrip("/")

    def calisiyor_mu(self):
        try:
            with urllib.request.urlopen(self.adres() + "/health", timeout=3) as r:
                return r.status == 200
        except Exception:      # noqa: BLE001
            return False

    def komut(self, hangisi="ana", ek=None):
        a = ayar.oku()["model"]
        dosya = a["dosya"] if hangisi == "ana" else a.get("ikinci_dosya")
        if not dosya:
            raise RuntimeError("Model dosyası ayarlanmamış (ayar.json → model.dosya).")
        port = int(re.search(r":(\d+)", a["adres"]).group(1))
        k = [a["sunucu"], "-m", dosya, "--host", "127.0.0.1", "--port", str(port), "-c", str(a["baglam"]),
             "-t", str(fiziksel_cekirdek()), "--alias", a.get("ad") if hangisi == "ana" else (a.get("ikinci_ad") or "ikinci")]
        k += list(a.get("bayraklar") or [])
        if hangisi == "ana" and a.get("mmproj"):      # «göz»: resim / video karesi okuyabilsin
            k += ["--mmproj", a["mmproj"]]
        if hangisi != "ana":      # ikinci modelde Qwen4'e özgü bayraklar olmayabilir
            k = [x for x in k if x not in ("--load-mode", "mmap", "--lazy-mode", "on", "-ot", "per_layer_token_embd=CPU",
                                           "--spec-type", "draft-mtp", "--spec-draft-n-max", "2")]
            k += ["-fa", "on", "--jinja"] if "--jinja" not in k else []
        k += list(ek if ek is not None else (a.get("ek_bayraklar") or []))
        return k

    def baslat(self, hangisi="ana", ek=None, bekle=None):
        with self._kilit:
            if self.surec and self.surec.poll() is None and self.hangisi == hangisi and ek is None and self.calisiyor_mu():
                return True
            self.durdur()
            k = self.komut(hangisi, ek)
            log.info("model başlatılıyor: %s", " ".join(k))
            ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
            f = open(self.cikti_dosya, "ab")
            f.write(("\n\n==== %s başlat: %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(k))).encode("utf-8"))
            f.flush()
            bayrak = 0
            if ayar.WINDOWS:
                bayrak = 0x08000000 | 0x00008000      # pencere yok + normalin üstü öncelik (oyun / masaüstü kasmasın)
            self.surec = subprocess.Popen(k, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=bayrak)
            self.hangisi = hangisi
            son = time.time() + (bekle or ayar.oku()["model"].get("baslatma_sn", 600))
            while time.time() < son:
                if self.surec.poll() is not None:
                    self.son_hata = self._son_satirlar()
                    log.error("model sunucusu kapandı: %s", self.son_hata[-400:])
                    self.surec = None
                    return False
                if self.calisiyor_mu():
                    self.son_kullanim = time.time()
                    return True
                time.sleep(1.0)
            self.son_hata = "Model %d sn içinde hazır olmadı." % (bekle or 600)
            self.durdur()
            return False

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
        if self.hangisi == hangisi and self.calisiyor_mu():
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


def _olc(adres, n=384, okuma=True):
    govde = {"messages": [{"role": "user", "content": OLCUM_ISTEMI}], "max_tokens": n, "temperature": 0.0,
             "reasoning_effort": "off", "chat_template_kwargs": {"reasoning_effort": "off", "enable_thinking": False}}
    uzun = "Aşağıdaki metni özetle.\n\n" + ("Bilgin Depo notları ve fırın kayıtları birlikte tutulur. " * OKUMA_TEKRAR)
    sonuc = {}
    for ad, g in (("uretim", govde), ("okuma", {"messages": [{"role": "user", "content": uzun}], "max_tokens": 8,
                                                "reasoning_effort": "off", "chat_template_kwargs": {"enable_thinking": False}})):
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
