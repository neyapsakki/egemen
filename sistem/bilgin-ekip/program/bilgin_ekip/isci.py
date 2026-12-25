"""İşçi döngüsü: Depo'ya «buradayım» der (nabız), iş varsa alır, ekibe yaptırır, sonucu kanıtıyla geri yazar.

* Bilgisayar açılınca (kimse oturum açmadan) zamanlanmış görevle başlar; model hemen yüklenir (iş gelince bekletmez).
* İş sürerken bilgisayar uykuya geçmez; iş bitince Windows'un kendi uyku ayarı geçerlidir.
* Depo'dan komut gelebilir: uyu, model_bosalt (ekran kartını oyun için boşalt), model_yukle.
* Sonuç gönderilemezse (internet kesik) diske yazılır ve bağlantı gelince gönderilir; iş kaybolmaz."""
import json
import logging
import logging.handlers
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid

from . import surec
from . import SURUM, ayar, model as M, oncelik, uyku
from .ajan import Ekip
from .araclar import Baglam
from .danisman import Danisman
from .depo import Depo, DepoHata
from .llm import Model

log = logging.getLogger("ekip.isci")


def gunluk_kur(konsol=True):
    ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
    k = logging.getLogger()
    if any(isinstance(h, logging.handlers.RotatingFileHandler) for h in k.handlers):
        return
    k.setLevel(logging.INFO)
    f = logging.handlers.RotatingFileHandler(ayar.GUNLUK / "isci.log", maxBytes=5_000_000, backupCount=5, encoding="utf-8")
    f.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    k.addHandler(f)
    if konsol:
        s = logging.StreamHandler(sys.stdout)
        s.setFormatter(logging.Formatter("%(asctime)s %(message)s", "%H:%M:%S"))
        k.addHandler(s)


_OZ = {"t": 0.0, "v": {}}


def oturumda_mi():
    """İşçi kullanıcının masaüstü oturumunda mı (ekranı görebilir mi)? Oturum 0 = arka plan hizmeti."""
    if not ayar.WINDOWS:
        return False
    try:
        import ctypes
        s = ctypes.c_ulong()
        ctypes.windll.kernel32.ProcessIdToSessionId(os.getpid(), ctypes.byref(s))
        return s.value != 0
    except Exception:      # noqa: BLE001
        return False


def _hafiza_sayi():
    try:
        from . import hafiza
        return hafiza.sayi()
    except Exception:      # noqa: BLE001
        return 0


def _kopru():
    """2.5.7: telefonla konuşma kartı takılı mı (yalnız USB listesine bakar, kartı açmaz)."""
    try:
        from .gorusme import kart_bul
        return bool(kart_bul())
    except ImportError:
        return False


def _guncelleme():
    from . import guncelle
    try:
        return guncelle.durum()
    except Exception:      # noqa: BLE001
        return {}


def ozellikler():
    """Telefondaki «Özellikler / Tanıtım» ekranı için: hangi yetenek bu bilgisayarda hazır? (10 dk'da bir hesaplanır)"""
    if time.time() - _OZ["t"] < 600 and _OZ["v"]:
        return _OZ["v"]
    import importlib.util as iu
    from . import beceri, dis_akil, kodcu
    from .uzman import canli, resim, studyo
    a = ayar.oku()
    v = {"resim": resim.kurulu(), "film": canli.kurulu(), "studyo": ", ".join(x["paket"] for x in studyo.liste() if x["hazir"]), "goz": bool(a["model"].get("mmproj")), "ocr": bool(iu.find_spec("rapidocr")), "ses": bool(iu.find_spec("faster_whisper")),
         "seslendirme": bool(iu.find_spec("piper")), "kod_ajani": bool(kodcu.yol()), "beceri": len(beceri.katalog()),
         "claude": bool(dis_akil._yol("claude")), "gemini": bool(dis_akil._yol("gemini")),
         "youtube": bool((a.get("gemini") or {}).get("etkin")),
         "mcp": sorted(k for k, t in (a.get("mcp", {}).get("sunucular") or {}).items() if t.get("etkin")),
         "oturumda": oturumda_mi(), "bulut": bool((a.get("bulut") or {}).get("etkin")),
         "telegram": bool((a.get("telegram") or {}).get("etkin") and (a.get("telegram") or {}).get("izinli")),
         "zamanli": [g.get("ad") for g in a.get("zamanli") or [] if isinstance(g, dict) and g.get("etkin")], "hafiza": _hafiza_sayi(), "kopru": _kopru()}
    _OZ.update(t=time.time(), v=v)
    return v


def ag_bilgisi():
    ip, mac = None, None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))      # paket gönderilmez; yalnız yerel adres öğrenilir
        ip = s.getsockname()[0]
        s.close()
    except OSError:
        pass
    if ayar.WINDOWS:
        try:
            c = subprocess.run(["powershell", "-NoProfile", "-Command",
                                "$c = Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway -ne $null -and $_.NetAdapter.Status -eq 'Up' } | "
                                "Select-Object -First 1; if ($c) { $c.NetAdapter.MacAddress }"], capture_output=True, text=True, timeout=30,
                               creationflags=0x08000000)
            mac = c.stdout.strip() or None
        except Exception:      # noqa: BLE001
            pass
    if not mac:
        n = uuid.getnode()
        mac = ":".join("%02X" % ((n >> s) & 0xFF) for s in range(40, -1, -8))
    return {"ip": ip, "mac": mac}


def uyku_engelle(ac):
    if ayar.WINDOWS:
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if ac else 0x80000000)


def uyut():
    log.info("Depo'dan «uyu» komutu geldi")
    if ayar.WINDOWS:
        subprocess.Popen(["powershell", "-NoProfile", "-Command",
                          "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Application]::SetSuspendState('Suspend', $false, $false)"],
                         creationflags=0x08000000)


AC_SITE = re.compile(r"^https://www\.(youtube\.com|google\.com)/[A-Za-z0-9%+&=?_./-]*$")      # yalnız bu iki site; başka adres açılmaz


def _site_ac(a):
    import webbrowser
    adres = str(a.get("adres") or "")
    if not AC_SITE.match(adres):
        return "basarisiz", "Bu adresi kendiliğimden açmıyorum."
    try:
        if ayar.WINDOWS:
            os.startfile(adres)      # kullanıcının kendi varsayılan tarayıcısı
        elif not webbrowser.open(adres):
            return "basarisiz", "Tarayıcı açılamadı."
    except OSError as h:
        return "basarisiz", "Tarayıcı açılamadı: %s" % str(h)[:150]
    q = str(a.get("aranan") or "")[:100]
    return "cevap", "Asıl bilgisayarda %s açıldı%s." % (str(a.get("ad") or "sayfa")[:30], ", «%s» arandı" % q if q else "")


_ING = re.compile(r"\b(the|and|with|which|that|this|such|because|however|therefore|necessary|together|also|just|really|actually|should|would|could|there|their|from|have|has|been|very|only|then|than|when|where|while|about|between|usually|sometimes|always|already|instead|without|within)\b")


def ingilizce_sizdi(cevap, soru):
    """2.5.6: Türkçe cevabın içine tek tük İngilizce söz karışıyor («size such bir bağlantı göndermez», «necessary olursa»). Döner: karışan sözler."""
    y = re.sub(r"```.*?```|https?://\S+|«[^»]*»|\"[^\"]*\"|“[^”]*”", " ", cevap or "", flags=re.S)
    l = sorted(set(_ING.findall(y)))      # yalnız küçük harfli yazılışlar: «The Economist» gibi adlar sayılmaz
    if not l or len(re.findall(r"[çğıöşü]", y.lower())) < 1 or re.search(r"(?i)ingilizce|çevir|translate|english", soru or ""):
        return []
    s = set(_ING.findall((soru or "").lower()))
    return [x for x in l if x not in s] if len(l) <= 6 else []      # baştan sona İngilizce metin istenmiş olabilir


# 2.9.60: sıcaklık 1,0 iken Türkçe sözler bozuluyordu («sigre», «hırültır», «bişkisiz»; 25.12.2026 B8). Kullanıcıya giden cevap daha soğuk örneklenir.
SOHBET_ORNEK = {"temperature": 0.4, "top_p": 0.9, "top_k": 20, "min_p": 0.05}


class Kilit:
    """Aynı anda tek işçi (başlangıç görevi + elle başlatma çakışmasın)."""

    def __init__(self):
        self.f = None

    def al(self):
        ayar.KOK.mkdir(parents=True, exist_ok=True)
        self.f = open(ayar.KOK / "isci.kilit", "a+b")
        try:
            if ayar.WINDOWS:
                import msvcrt
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False


KISA_SOZ = 45
_KISA = re.compile(r"(?i)\b(?:uzatma(?!dan)|uzun uzun (?:yazma|anlatma)|kısa ?(?:ca|öz|kes|tut|yaz|söyle|anlat)\w*|kısaca|kısa ve öz|tek cümle\w*|bir cümleyle|özet geç)\b")


def kisa_istendi(soru):
    return bool(_KISA.search(str(soru or "").replace("İ", "i").replace("I", "ı").lower())) and len(str(soru).split()) <= 60


def _linux_kuruluyor():
    """2.9.49: Windows'a parça kurulurken güncelleme programı kapatmaz."""
    try:
        from .uzman import linux_kur
        return linux_kur.SURUYOR[0]
    except Exception:      # noqa: BLE001
        return False


def _esp_iniyor():
    from .uzman import studyo
    return studyo._ESP_KILIT.locked()      # yarım gigabaytlık indirme güncelleme yüzünden baştan başlamasın


GUNCELLEME_BEKLER = 600


class Isci:
    ikinci, cift_is, _mesgul, _al_kilit = None, False, False, threading.Lock()

    def __init__(self, depo=None, sunucu=None, model_=None, model_yonet=True):
        self.depo = depo or Depo()
        self.sunucu = sunucu or M.Sunucu()
        self.model = model_ or Model(kurtar=lambda: self.sunucu.baslat(self.sunucu.hangisi or "ana") if self.model_yonet else None)
        self.model_yonet = model_yonet
        self.ekip = Ekip(self.model, Danisman(self.model, self.sunucu))
        self.ag = ag_bilgisi()
        self.model_durum = "kapalı"
        self.calisan = None
        self.calisan_tur = None
        self.ikinci = None            # 2.9.3: aynı anda süren ikinci iş (kullanıcınınki)
        self.cift_is = False          # Depo 2.5.8+ nabızda söyler
        self._mesgul = False          # ana kol bir işte / kendi çalışmasında
        self.sohbette = None          # 2.5.4: sohbet ayrı kolda; uzun işin bitmesini beklemez
        self.sohbet_bekle = 0         # Depo 2.4.6+: soru gelene kadar istek açık tutulur (saniye)
        self.sohbet_ayri = False      # Depo 2.4.3+ nabızda söyler
        self._guvenli = False
        self._dur = threading.Event()

    def bilgi(self):
        from . import nobet
        g = M.nvidia() or {}
        a = ayar.oku()["model"]
        return dict(self.ag, model=a.get("ad"), model_durum=self.model_durum, ekran_karti=g.get("ad"), vram_bos_mb=g.get("bos_mb"),
                    gpu_sicaklik=g.get("sicaklik"), ram=M.bellek_mb(), surum=SURUM, calisan_is=self.calisan, uyku=uyku.durum(), teftis=nobet.durum(), guncelleme=_guncelleme(), ikinci_is=self.ikinci, ozellik=dict(ozellikler(), cift_is=True, anayasa_eksik=_OZ.get("anayasa") or []))

    def model_ac(self):
        if not self.model_yonet:
            self.model_durum = "hazır" if self.model.hazir_mi() else "kapalı"
            return self.model_durum == "hazır"
        if not self._guvenli and hasattr(self.sunucu, "guvenli_kur"):      # 2.5.4: bir kez, model ilk açılırken
            self._guvenli = True
            self.model_durum = "güvenli ayar aranıyor (1-3 dk)"
            try:
                self.sunucu.guvenli_kur()
                if hasattr(self.sunucu, "pencere_kur"):
                    self.sunucu.pencere_kur()
            except Exception:      # noqa: BLE001
                log.warning("güvenli ayar", exc_info=True)
        self.model_durum = "yükleniyor"
        ok = self.sunucu.hazirla("ana")
        self.model_durum = "hazır" if ok else "hata: " + (self.sunucu.son_hata.strip().splitlines() or ["?"])[-1][:150]
        return ok

    def komut_isle(self, k):
        if k == "uyu":
            if not self.calisan and not self.ikinci and not self.sohbette and not uyku.moonlight():
                uyut()
        elif k == "model_bosalt":
            self.sunucu.durdur()
            self.model_durum = "boşaltıldı (ekran kartı serbest)"
        elif k == "model_yukle":
            threading.Thread(target=self.model_ac, daemon=True).start()

    def nabiz(self):
        try:
            j = self.depo.nabiz(self.bilgi())
            self.sohbet_ayri = bool(j.get("sohbet_ayri"))
            self.cift_is = bool(j.get("cift_is"))
            self.sohbet_bekle = min(25, int(j.get("sohbet_bekle") or 0))
            self.bekleyen_say = int(j.get("bekleyen") or 0)
            if self.bekleyen_say:
                from . import gelisim as g_
                if g_.kanit_birak():
                    log.info("sıraya iş girdi: kanıt denemesi bırakılıyor")
            if (j.get("bekleyen_kisi", j.get("bekleyen")) and not self.cift_is) or isinstance(j.get("guncelle"), dict):      # 2.7: kendini geliştirme, kullanıcının işinin önüne geçmez (2.7.7: deneme işleri onu kesmez)
                from . import gelisim
                gelisim.birak("bekleyen_kisi" in j or isinstance(j.get("guncelle"), dict))
            if j.get("bekleyen_kisi") and not self.cift_is and self.calisan and getattr(self, "_deneme", None) is not None:      # 2.7.7: kullanıcının işi deneme işinin bitmesini beklemez
                self._deneme.iptal = True
                log.info("kullanıcının işi için deneme işi bırakılıyor: %s", self.calisan)
            if isinstance(j.get("ayarlar"), dict):
                self.telefon_ayari(j["ayarlar"])
            if j.get("komut"):
                self.komut_isle(j["komut"])
            if isinstance(j.get("guncelle"), dict):      # 2.5.9: telefondaki «Güncelle» (yalnız yönetici, iki dokunuş)
                from . import guncelle
                if guncelle.iste(j["guncelle"], lambda: bool(self.calisan or self.ikinci or self.sohbette or self._gelisimde() or _esp_iniyor() or _linux_kuruluyor())):
                    log.info("telefondan güncelleme istendi: %s", j["guncelle"].get("surum"))
                    d_ = getattr(self, "_deneme", None)
                    if d_ is not None and self.calisan:      # 2.7.6 (iş 151): güncelleme, kendi deneme işimizin bitmesini 35 dakika bekledi; deneme bırakılır, kullanıcının işi ise beklenir
                        def birak_(d_=d_, no=self.calisan):      # 2.8.10: yarıda kesilen denemeler «kaldı» yazılıyordu; bitmesi için 10 dakika tanınır
                            from . import ham
                            if self._deneme is d_ and not d_.iptal and ham.suruyor():      # 2.9.48 (iş 286): kullanıcının gerçek sözüyle yapılan iş 18. dakikada güncelleme için kesildi; o söz bitene kadar güncelleme bekler
                                z = threading.Timer(GUNCELLEME_BEKLER, birak_)
                                z.daemon = True
                                z.start()
                                return
                            if self._deneme is d_ and not d_.iptal and guncelle.suruyor():
                                d_.iptal = True
                                log.info("güncelleme için deneme işi bırakılıyor: %s", no)
                        z_ = threading.Timer(GUNCELLEME_BEKLER * (3 if getattr(getattr(self, "sunucu", None), "birakildi", False) else 1), birak_)      # film üretilirken 30 dk: tam bitecekken kesiliyordu
                        z_.daemon = True
                        z_.start()
            return j
        except DepoHata as h:
            if h.durum == 401:
                log.error("Depo bu işçiyi tanımıyor (anahtar kaldırılmış). Yeniden eşleştirin: BAGLA.cmd")
            return None

    def telefon_ayari(self, a):
        """2.4: telefondaki «Egemen özellikleri» düğmeleri. Değiştiyse yazılır; uyku süresi Windows'a uygulanır."""
        a = {str(k)[:40]: v for k, v in a.items() if isinstance(v, (bool, int))}
        if a != (ayar.oku().get("telefon") or {}):
            ayar.yaz({"telefon": a})
            log.info("telefondaki özellik ayarları alındı: %s", ", ".join(k for k, v in a.items() if not v) or "hepsi açık")
        uyku.uygula(a.get("uyku_dk", 0) if a.get("uyku", True) else 0)

    def _kart_bak(self):
        """2.9.17: açılıştan 2 dakika sonra ve günde bir kez ekran kartının sağlığına bakılır (yalnız okur)."""
        from . import kart
        while not self._dur.wait(120):
            try:
                kart.bak()
            except Exception:      # noqa: BLE001
                log.warning("kart sağlığı", exc_info=True)
            if self._dur.wait(86400):
                return

    def _nabiz_dongusu(self):
        while not self._dur.is_set():
            self.nabiz()
            try:
                uyku.bak(self.calisan or self.ikinci or self.sohbette or self._gelisimde(), uyku_engelle)
            except Exception:      # noqa: BLE001
                log.warning("uyku denetimi", exc_info=True)
            bos = not self.calisan and not self.ikinci and not self.sohbette and not self._gelisimde()
            self.sunucu.bosta_denetle() if bos else None
            if bos:
                M.DENETCI.bosta_denetle()
            self._dur.wait(20)

    def _sonuc_gonder(self, iid, s):
        """Bitmiş işin sonucu kaybolmaz: Depo ayrıntıyı kabul etmezse yalnız durum ve cevap gider (yoksa Depo işi baştan yaptırır)."""
        try:
            self.depo.bitir(iid, s["durum"], s["sonuc"], s["dogrulama"], s["dogrulama_gecti"], s.get("danisma"), s.get("motor"))
        except DepoHata as h:
            if h.ag or h.durum in (401, 403, 404, 409):
                raise
            log.error("iş %s: sonuç ayrıntısıyla gönderilemedi (%s); kısa hâli gönderiliyor", iid, h)
            self.depo.bitir(iid, s["durum"], s["sonuc"], "Ayrıntı gönderilemedi; Asıl bilgisayarda isler\\%s\\kayit.json dosyasında." % iid, s["dogrulama_gecti"], None, None)

    def bekleyen_sonuclari_gonder(self):
        for p in sorted(ayar.ISLER.glob("*/bekleyen-sonuc.json")):
            try:
                s = json.loads(p.read_text(encoding="utf-8"))
                self._sonuc_gonder(s["id"], s)
                p.unlink()
                log.info("bekleyen sonuç gönderildi: iş %s", s["id"])
            except DepoHata as h:
                if not h.ag:
                    log.error("bekleyen sonuç reddedildi (%s): %s", p, h)
                    p.rename(p.with_suffix(".reddedildi.json"))
            except (OSError, ValueError):
                pass

    def sohbet_yap(self, is_):
        """2.0 — JARVIS sorusu: yönetici / uzman / denetçi zinciri YOK; tek model çağrısı (hızlı). Cevap «cevap» durumuyla döner."""
        iid = is_["id"]
        t0 = time.time()
        try:
            y = json.loads(is_["metin"])
        except ValueError:
            y = {"soru": is_["metin"], "gecmis": [{"role": "user", "content": is_["metin"]}]}
        if isinstance(y.get("ac"), dict):      # 2.5.5: «bilgisayarımdan YouTube'u aç, Furkan yaz» — yapay zekâ gerekmez, adres tarayıcıda hemen açılır
            durum, cevap = _site_ac(y["ac"])
            self.depo.bitir(iid, durum, cevap, "Doğrudan açıldı (%.1f sn)" % (time.time() - t0), False, None)
            log.info("sohbet %s: tarayıcıda açıldı (%s)", iid, durum)
            return
        if y.get("hizli"):      # 2.5.6: ekran resmi, açık pencereler, ses: süren işi beklemez, yapay zekâ gerekmez
            from pathlib import Path
            from . import masa
            with tempfile.TemporaryDirectory() as t:
                try:
                    if not oturumda_mi() and ayar.WINDOWS:
                        raise OSError("bilgisayarda oturum açık değil")
                    if y["hizli"] == "program":      # 2.5.9: «Claude'u aç» süren işi beklemeden
                        r = masa.hemen(str(y.get("istek") or "")[:160])
                        durum, cevap, dosya = ("cevap" if r[0] else "basarisiz", r[1], None) if r else ("basarisiz", "Bunu tanımıyorum.", None)
                    else:
                        durum, cevap, dosya = masa.yap(str(y["hizli"])[:40], Path(t))
                    if dosya:
                        self.depo.dosya_gonder(iid, str(dosya))
                except DepoHata as h:
                    durum, cevap = "basarisiz", "Resim Depo'ya gönderilemedi: %s" % str(h)[:150]
                except Exception as h:      # noqa: BLE001 — kilitli ekran vb.
                    durum, cevap = "basarisiz", "Ekran alınamadı: %s." % str(h)[:150].rstrip(".")
            self.depo.bitir(iid, durum, cevap, "Hemen yapıldı (%.1f sn)" % (time.time() - t0), False, None)
            log.info("sohbet %s: %s (%s, %.1f sn)", iid, str(y["hizli"])[:40], durum, time.time() - t0)
            return
        gecmis = [m for m in (y.get("gecmis") or []) if m.get("role") in ("user", "assistant") and m.get("content")][-8:]
        if not gecmis or gecmis[-1]["role"] != "user":
            gecmis.append({"role": "user", "content": y.get("soru") or ""})
        sistem = y.get("sistem") or "Türkçe, kısa ve net cevap ver."
        try:
            from . import hafiza
            h = [] if y.get("ekran") else hafiza.bul(y.get("soru") or "", n=3, deneme=False)
            if h:
                sistem += "\n\nGeçmiş işlerden notlar (yalnız bağlam):\n" + "\n".join("- [%s] %s" % (t, m.replace("\n", " | ")[:300]) for t, m in h)
        except Exception:      # noqa: BLE001
            pass
        try:
            resimler = self._ekran_resimleri(is_)
        except (DepoHata, OSError, ValueError) as h:
            resimler = []
            sistem += " (Ekranın resmi açılamadı: %s)" % str(h)[:100]
        if resimler:      # 2.4: ekranın resmi gören modele; olduğu gibi son soruya eklenir
            gecmis[-1] = {"role": "user", "content": [{"type": "text", "text": gecmis[-1]["content"]}] + resimler}
        if not (self.goz_ac() if resimler else self._sohbet_modeli()):
            durum, cevap = "basarisiz", "Yerel model açılamadı: %s" % self.model_durum
        else:
            try:
                from . import once_bak
                site = []
                if y.get("ara") and not resimler and once_bak.gerek(y.get("soru")):      # 2.9.59: teknik arızada önce bakar
                    try:
                        ek_, site = once_bak.bak(self.model, y.get("soru"))
                        sistem += ek_
                    except Exception as h:      # noqa: BLE001 — bakılamazsa cevap yine verilir
                        log.info("önce bak: %s", str(h)[:150])
                c = self.model.sohbet([{"role": "system", "content": sistem}] + gecmis, dusunme="low", butce=1024, en_cok=4096, sure=300, ornek=SOHBET_ORNEK)      # 2.1: 1.500 Türkçede ~670 kelimede kesiyordu
                cevap = re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S).strip() or "Cevap üretilemedi."
                durum = "cevap"
                iz = ingilizce_sizdi(cevap, y.get("soru"))
                if iz:
                    c = self.model.sohbet([{"role": "system", "content": "Verilen Türkçe metni aynen koru; yalnız içine karışmış İngilizce sözleri (%s) Türkçesiyle değiştirip cümleyi düzelt. Başka hiçbir şey ekleme, çıkarma; yalnız metni yaz." % ", ".join(iz)},
                                           {"role": "user", "content": cevap}], dusunme="off", en_cok=2048, sure=40)
                    d = re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S).strip()
                    if .5 * len(cevap) < len(d) < 1.6 * len(cevap) and not ingilizce_sizdi(d, y.get("soru")):
                        cevap = d
                if kisa_istendi(y.get("soru")) and len(cevap.split()) > KISA_SOZ and "[[IS]]" not in cevap:      # 2.9.54 (ham söz A10): «uzatma, kısa öz» denince altı teknik cümle yazıyordu
                    for _ in range(2):
                        c = self.model.sohbet([{"role": "system", "content": "Sana bir soru ve uzun bir cevap verilecek. Aynı cevabı, konuyu hiç bilmeyen birine telefonda söyler gibi EN ÇOK İKİ KISA CÜMLEYLE, günlük sözlerle yeniden yaz. Teknik ya da yabancı söz kullanma, özür dileme, giriş yapma. Yalnız cevabı yaz."},
                                               {"role": "user", "content": "SORU: %s\n\nUZUN CEVAP:\n%s" % (str(y.get("soru"))[:1200], cevap[:4000])}], dusunme="off", en_cok=400, sure=40)
                        d = re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S).strip()
                        if 4 <= len(d.split()) < len(cevap.split()):
                            cevap = d
                        if len(cevap.split()) <= KISA_SOZ:
                            break
                if durum == "cevap" and not resimler and not kisa_istendi(y.get("soru")):
                    try:
                        from . import oz_denet
                        cevap, dn = oz_denet.denetle(self.model, y.get("soru"), cevap, sistem)
                        if dn:
                            log.info("öz denetim: %d yanlış düzeltildi: %s", len(dn), json.dumps(dn, ensure_ascii=False)[:700])
                    except Exception as h:      # noqa: BLE001 — denetlenemezse cevap olduğu gibi gider
                        log.info("öz denetim: %s", str(h)[:150])
                if "[[IS]]" not in cevap:
                    try:
                        from . import bozuk_soz
                        cevap, dz = bozuk_soz.duzelt(self.model, cevap, y.get("soru"))
                        if dz:
                            log.info("bozuk söz düzeltildi: %s", dz)
                    except Exception as h:      # noqa: BLE001 — düzeltilemezse cevap olduğu gibi gider
                        log.info("bozuk söz: %s", str(h)[:120])
                if site and durum == "cevap" and "[[IS]]" not in cevap:
                    cevap += "\n\n(Baktığım yerler: %s)" % ", ".join(site)
            except Exception as h:      # noqa: BLE001
                durum, cevap = "basarisiz", "Model hatası: %s" % str(h)[:300]
        try:
            self.depo.bitir(iid, durum, cevap, "Sohbet cevabı (%.1f sn, yerel model)" % (time.time() - t0), False, None)
        except DepoHata as h:
            log.error("sohbet cevabı gönderilemedi: %s", h)
        log.info("sohbet %s: %s (%.1f sn)", iid, durum, time.time() - t0)

    def _sohbet_modeli(self):
        """Başka iş sürerken sohbet, açık modeli olduğu gibi kullanır: onu yeniden başlatmaz (iş yarıda kalmasın). Kapalıysa açılmasını bekler."""
        if not self.sohbette or not self.model_yonet:
            return self.model_ac()
        son = time.time() + 600
        while time.time() < son and not self._dur.is_set():
            if self.sunucu.calisiyor_mu():
                self.sunucu.son_kullanim = time.time()
                return True
            if not self.calisan and not self.ikinci and not getattr(self.sunucu, "birakildi", False):
                return self.model_ac()
            time.sleep(1)
        return False

    def sohbet_dongusu(self):
        """2.5.4: sohbet soruları uzun işleri beklemez. Ekranın resmi olan sorular (modeli değiştirir) ana kolda kalır."""
        bekle = 1.5
        while not self._dur.is_set():
            try:
                if self.sohbet_ayri and self.calisan_tur != "sohbet":
                    is_ = self.depo.al("sohbet", self.sohbet_bekle)
                    if is_:
                        self.sohbette = is_["id"]
                        oncelik.basladi(is_["id"])      # 2.9.3: arka plan çalışması soruya yol verir
                        try:
                            self.sohbet_yap(is_)
                        finally:
                            oncelik.bitti(is_["id"])
                            self.sohbette = None
                        bekle = .05 if self.sohbet_bekle else .3
                        continue
                    if self.sohbet_bekle:
                        bekle = .05
                        continue
                bekle = min(2.0, bekle + .3)
            except DepoHata as h:
                log.debug("sohbet kolu: %s", h)
                bekle = min(60.0, bekle * 2)
            except Exception:      # noqa: BLE001
                log.exception("sohbet kolu hatası")
                bekle = 15
            self._dur.wait(bekle)

    def model_bekcisi(self):
        while not self._dur.wait(2):
            try:
                s = self.sunucu.bekci_bak() or (self.sunucu.hiz_bak() if hasattr(self.sunucu, "hiz_bak") else "")
                if s:
                    self.model_durum = "hazır" if self.sunucu.calisiyor_mu() else "hata: " + s[-150:]
                    log.warning(s)
                    if self.calisan and self.calisan_tur != "sohbet":
                        self.depo.olay(self.calisan, "🧯 " + s)
            except Exception:      # noqa: BLE001
                log.warning("model bekçisi", exc_info=True)

    def _iptal_izle(self, iid, b, bitti):
        """2.5.4: «Durdur» yalnız adım yazılırken öğreniliyordu; model susunca dakikalarca işlemedi. Artık 4 saniyede bir sorulur."""
        while not bitti.wait(4) and not b.iptal:
            try:
                if self.depo.is_durumu(iid).get("iptal"):
                    log.info("iş %s: durdurma istendi", iid)
                    b.iptal = True
            except Exception:      # noqa: BLE001 — bağlantı yoksa sonraki turda yeniden sorulur
                pass

    def _birakma_bekcisi(self, iid, b, bitti, bekle=240, adim=2):
        """2.9.22 (iş 234): bırakılan iş, çıkmayan bir programı bekleyip bir saat asılı kaldı; sıra ve güncelleme de durdu, bilgisayarı yeniden başlatmak gerekti.
        Son çare: bırakıldıktan 4 dakika sonra hâlâ bitmediyse program kendini kapatıp açar (calis.cmd 30 sn sonra açar; açılışta artık süreçler kapatılır)."""
        t = None
        while not bitti.wait(adim):
            if not b.iptal:
                t = None
                continue
            t = t or time.time()
            if time.time() - t < bekle or ((self.sohbette or self.ikinci) and time.time() - t < bekle + 600):      # konuşma ve ikinci iş yarıda kesilmesin (en çok 10 dk)
                continue
            log.error("iş %s bırakıldı ama %d saniyedir bitmiyor; program kendini kapatıp açıyor", iid, time.time() - t)
            try:
                p = ayar.ISLER / str(iid) / "bekleyen-sonuc.json"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps({"id": iid, "durum": "basarisiz", "sonuc": "Durduruldu.", "dogrulama": "", "dogrulama_gecti": False, "danisma": None}, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
            if self.model_yonet:
                k = threading.Thread(target=self.sunucu.durdur, daemon=True)
                k.start()
                k.join(40)
            logging.shutdown()
            self._cik(5)
            return

    _cik = staticmethod(os._exit)

    def goz_ac(self):
        """Resim gerektiren iş: gören model açık değilse o ayarla yeniden açılır (~yarım dakika)."""
        if self.model_yonet:
            self.sunucu.goz_iste()
        return self.model_ac()

    def _ekran_resimleri(self, is_):
        from . import medya
        if not is_.get("ekler") or not medya.goz_var():
            return []
        l = []
        with tempfile.TemporaryDirectory() as t:      # ekranın resmi bilgisayarda kalmaz
            for i, e in enumerate(is_["ekler"][:3]):
                p = os.path.join(t, "%d.jpg" % i)
                self.depo.ek_indir(is_["id"], e["ad"], p)
                l.append(medya.resim_parcasi(p))
        return l

    def _asil_is(self, is_, b):
        from . import kodcu
        if (ayar.oku().get("motor") or "yeni") == "eski" or not kodcu.yol():      # 2.0: eski zincir yalnız kıyas / OpenCode yoksa
            return self.ekip.calistir(is_, b)
        from .motor import Motor
        return Motor(self.sunucu if self.model_yonet else None, self.model).calistir(is_, b)

    def _hemen(self, is_):
        """2.5.9: yapay zekâ gerektirmeyen iki istek: «X programını aç» (birkaç saniye) ve «kilidi aç» (yapılamaz; dürüstçe söylenir). Uymuyorsa None: iş her zamanki yoldan yürür."""
        from . import guvenlik, kart, masa
        t0 = time.time()
        if is_.get("tur") == "toplanti" or is_.get("ekler") or is_.get("talimat") or len(is_["metin"]) > 160:
            return None
        try:
            if guvenlik.kilit_istegi(is_["metin"]):
                g, soz = False, guvenlik.KILIT_SOZ
            else:
                r = masa.hemen(is_["metin"]) if oturumda_mi() else None
                if not r and kart.soru_mu(is_["metin"]):
                    r = True, " ".join(kart.bak()["soz"]) or "Ekran kartı ölçülemedi."
                if not r:
                    return None
                g, soz = r
        except Exception:      # noqa: BLE001 — hızlı yol olmazsa her zamanki yol
            log.warning("hızlı yol", exc_info=True)
            return None
        s = {"durum": "cevap" if g else "basarisiz", "sonuc": soz, "dogrulama": "Program açık pencerelere baktı (%.1f sn)" % (time.time() - t0) if g else "", "dogrulama_gecti": g, "danisma": None, "dosyalar": []}
        try:
            k = ayar.ISLER / str(is_["id"])
            k.mkdir(parents=True, exist_ok=True)
            (k / "kayit.json").write_text(json.dumps({"id": is_["id"], "metin": guvenlik.sir_ort(is_["metin"]), "durum": s["durum"], "cevap": soz, "sure_sn": round(time.time() - t0, 1), "motor": {"profil": "hemen", "denemeler": []}, "kapi": {"gecti": g, "eksikler": [], "maddeler": []}}, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        return s

    def ikinci_kol(self):
        """2.9.3: ana kol doluyken kullanıcının işi beklemez. Egemen'in kendi çalışması bırakılmaz, modele sorarken yol verir (oncelik.py).
        Ekranı ya da ekran kartını tek başına isteyen iş ikinci kola alınmaz: süren iş kendi denemesiyse o bırakılır, kullanıcının işiyse sırasını bekler."""
        from . import gelisim, guncelle
        while not self._dur.wait(.5):
            try:
                if not (self.cift_is and self._mesgul) or guncelle.suruyor():
                    continue
                with self._al_kilit:
                    x = self.depo.al("is", kisi=True, bak=True, haric=[self.calisan] if self.calisan else [])
                    if not x:
                        self._dur.wait(1)
                        continue
                    if not oncelik.uygun(x) or getattr(self.sunucu, "birakildi", False):
                        d = getattr(self, "_deneme", None)
                        if d is not None and not d.iptal:
                            d.iptal = True
                            log.info("kullanıcının işi tek başına çalışmalı; deneme işi bırakılıyor: %s", self.calisan)
                        elif not self.calisan:
                            gelisim.birak()
                        self._dur.wait(3)
                        continue
                    is_ = self.depo.al("is", kisi=True, haric=[self.calisan] if self.calisan else [])
                    if is_:
                        self.ikinci = is_["id"]
                if is_:
                    log.info("iş %s aynı anda yapılıyor (öteki iş: %s)", is_["id"], self.calisan or "kendi çalışması")
                    oncelik.basladi(is_["id"])
                    try:
                        self.is_yap(is_, ikinci=True)
                    finally:
                        oncelik.bitti(is_["id"])
                        self.ikinci = None
            except DepoHata as h:
                log.debug("ikinci kol: %s", h)
                self._dur.wait(10)
            except Exception:      # noqa: BLE001
                log.exception("ikinci kol hatası")
                self._dur.wait(15)

    def is_yap(self, is_, ikinci=False):
        iid = is_["id"]
        if is_.get("tur") == "sohbet":
            self.calisan, self.calisan_tur = iid, "sohbet"
            try:
                return self.sohbet_yap(is_)
            finally:
                self.calisan = self.calisan_tur = None
        if not ikinci:
            self.calisan, self.calisan_tur = iid, is_.get("tur") or "is"
        b = None
        bitti = threading.Event()
        uyku_engelle(True)
        log.info("iş %s alındı: %s", iid, is_["metin"][:100])
        try:
            sonuc = self._hemen(is_)
            if sonuc:
                pass
            elif not self.model_ac():
                sonuc = {"durum": "basarisiz", "sonuc": "Yerel model başlatılamadı: %s\n\nAyrıntı: Asıl bilgisayarda BilginEkip\\gunluk\\model-sunucu.log"
                         % self.model_durum, "dogrulama": "", "dogrulama_gecti": False, "danisma": None}
            else:
                b = Baglam(iid, ayar.ISLER / str(iid), olay=lambda m, t="adim": self.depo.olay(iid, m, t), depo=self.depo)
                b.gece_denemesi = str(is_.get("kim") or "").startswith("Gece denemesi")
                surec.ISLER.append(b)
                surec.BU.b = b
                if not ikinci:
                    self._deneme = b if b.gece_denemesi else None
                    os.environ["BILGIN_GECE"] = "1" if b.gece_denemesi else "0"
                threading.Thread(target=self._iptal_izle, args=(iid, b, bitti), daemon=True).start()
                threading.Thread(target=self._birakma_bekcisi, args=(iid, b, bitti), daemon=True).start()
                threading.Thread(target=self._ekrani_izle, args=(is_, b, bitti), daemon=True).start()
                yollar = []
                for e in is_.get("ekler") or []:      # kullanıcının telefondan eklediği dosyalar → işin «ekler» klasörü
                    hedef = os.path.join(str(b.calisma), "ekler", e["ad"])
                    try:
                        if not (os.path.isfile(hedef) and os.path.getsize(hedef) == e.get("boyut")):
                            self.depo.ek_indir(iid, e["ad"], hedef)
                        yollar.append(hedef)
                    except DepoHata as h:
                        b.olay("⚠ %s" % h)
                if yollar:
                    b.olay("📎 %d ek bu bilgisayara alındı." % len(yollar))
                is_ = dict(is_, ek_yollari=yollar)
                sec = is_.get("secenek") if isinstance(is_.get("secenek"), dict) else {}
                b.model = self.model
                from . import gorusme, model_gec
                try:
                    if is_.get("tur") == "toplanti":
                        from . import toplanti
                        sonuc = toplanti.calistir(is_, b, self.model)
                    elif model_gec.istek(is_["metin"]) and self.model_yonet and not is_.get("ekler"):      # 2.9.14: «yeni modeli dene», «eski modele dön»
                        g_, soz_ = model_gec.yap(model_gec.istek(is_["metin"]), self.sunucu, b.olay, lambda: b.iptal)
                        sonuc = {"durum": "cevap" if g_ else "basarisiz", "sonuc": soz_, "dogrulama": "", "dogrulama_gecti": g_, "danisma": None, "dosyalar": []}
                    elif gorusme.is_mi(is_["metin"]):      # 2.5.7: «0532… ara, şunu sor» — görüşmeyi kendisi yapar
                        sonuc = gorusme.is_calistir(is_, b, self.model)
                    elif sec.get("karsi"):
                        from . import karsi
                        sonuc = karsi.calistir(is_, b, self.model)
                    else:
                        from . import arastir, canlandir, film, gelisim
                        from .uzman import resim as resim_
                        sonuc = gelisim.istendi(self, is_, b)      # 2.7.7: «152 numaralı işte yanlış yaptın, kendini düzelt»
                        if not sonuc and canlandir.istendi(is_):      # 2.9.15: gönderilen ürün / yemek / mekân fotoğrafı videoya çevrilir
                            try:
                                sonuc = canlandir.calistir(self, is_, b)
                            except resim_.Hata as h:
                                log.warning("canlandırma", exc_info=True)
                                sonuc = {"durum": "basarisiz", "sonuc": "Fotoğraf canlandırılamadı: %s" % str(h)[:300], "dogrulama": "", "dogrulama_gecti": False, "danisma": None, "dosyalar": []}
                        if not sonuc and film.film_mi(is_) and not film.canli.kurulu():
                            b.olay("🎬 Gerçek hareketli video modeli arkada iniyor (%% %d). Bitince bu işi yeniden isteyin; şimdilik çizilmiş sahneyle yapıyorum." % film.canli.yuzde())
                        fd_ = film.duzeltme_mi(is_) if not sonuc and film.canli.kurulu() else None
                        if fd_:      # 2.9.17: «2. sahnede ekmek daha çok tütsün»
                            try:
                                sonuc = film.duzelt(self, is_, b, *fd_)
                            except Exception as h:      # noqa: BLE001
                                log.warning("film düzeltme", exc_info=True)
                                sonuc = {"durum": "basarisiz", "sonuc": "Sahne değiştirilemedi: %s\n\nÖnceki film olduğu gibi duruyor." % str(h)[:300], "dogrulama": "", "dogrulama_gecti": False, "danisma": None, "dosyalar": []}
                        from . import sinema_filmi
                        if not sonuc and film.canli.kurulu() and sinema_filmi.istenen(is_):      # 2.9.70: «her biri en az 5 dakika, başrolde hep aynı adam, 5 film»
                            try:
                                sonuc = sinema_filmi.calistir(self, is_, b)
                            except Exception as h:      # noqa: BLE001
                                log.warning("sinema filmi", exc_info=True)
                                sonuc = {"durum": "basarisiz", "sonuc": "Film çekilemedi: %s\n\nYazılan senaryo ve hazır çekimler duruyor; yeniden isteyince kaldığı yerden sürer." % str(h)[:300], "dogrulama": "", "dogrulama_gecti": False, "danisma": None, "dosyalar": []}
                        if not sonuc and film.film_mi(is_) and film.canli.kurulu():      # 2.8: gerçek hareketli film, sabit düzenekle; olmazsa ajan
                            try:
                                sonuc = film.calistir(self, is_, b)
                            except Exception as h:      # noqa: BLE001
                                log.warning("film", exc_info=True)
                                b.olay("🔁 Film düzeneği olmadı: %s" % str(h)[:200])
                                sonuc = {"durum": "basarisiz", "sonuc": "Film yapılamadı: %s\n\nÇizilen kareler işin «film» klasöründe duruyor; yeniden istenince kaldığı yerden sürer. Resimleri yan yana dizip «video» diye vermiyorum." % str(h)[:300], "dogrulama": "", "dogrulama_gecti": False, "danisma": None, "dosyalar": []}
                        if not sonuc and arastir.uygun(is_):      # 2.5.9: kısa araştırma sabit sırayla; olmazsa ajan
                            try:
                                sonuc = arastir.calistir(is_, b, self.model)
                            except Exception:      # noqa: BLE001
                                log.warning("hızlı araştırma", exc_info=True)
                            if not sonuc and not b.iptal:
                                b.olay("🔁 Kısa yoldan yeterli kaynak çıkmadı; ayrıntılı araştırmaya geçiliyor.")
                        sonuc = sonuc or self._asil_is(is_, b)
                except DepoHata:
                    raise
                except Exception as h:      # noqa: BLE001 — iş «çalışıyor»da asılı kalıp sonsuza dek yeniden denenmesin
                    log.exception("iş %s beklenmedik hatayla durdu", iid)
                    sonuc = {"durum": "basarisiz", "sonuc": "Beklenmedik bir hata oldu: %s\n\nAyrıntı Asıl bilgisayarda BilginEkip\\gunluk\\isci.log" % str(h)[:300], "dogrulama": "", "dogrulama_gecti": False}
                sonuc.setdefault("danisma", None)
                if ayar.telefon("sesli_ozet"):
                    from . import ozet
                    sonuc["motor"] = dict(sonuc.get("motor") or {}, ozet=ozet.sesli(sonuc.get("sonuc"), self.model if sonuc.get("durum") != "basarisiz" else None))
            gonderilen = set()
            try:
                from . import site_paketi
                site_ = site_paketi.paketler(sonuc.get("dosyalar"), ayar.ISLER / ("%s.kilit" % iid) / "site") if sonuc.get("durum") != "basarisiz" else []
            except Exception:      # noqa: BLE001
                log.warning("sayfa paketi", exc_info=True)
                site_ = []
            for yol_ in reversed((sonuc.get("dosyalar") or []) + site_):      # aynı adlı iki dosyadan sonuncusu gider
                ad = os.path.basename(yol_)
                if ad in gonderilen:
                    continue
                try:
                    self.depo.dosya_gonder(iid, yol_)
                    gonderilen.add(ad)
                except (DepoHata, OSError) as h:
                    log.warning("dosya gönderilemedi (%s): %s", yol_, h)
            try:
                self._sonuc_gonder(iid, sonuc)
            except DepoHata as h:
                log.error("sonuç gönderilemedi, diske yazıldı: %s", h)
                p = ayar.ISLER / str(iid) / "bekleyen-sonuc.json"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps(dict(sonuc, id=iid), ensure_ascii=False), encoding="utf-8")
            log.info("iş %s bitti: %s", iid, sonuc["durum"])
            if sonuc.get("sozler"):
                try:
                    self.depo.soz_ekle(iid, sonuc["sozler"])
                except DepoHata as h:
                    log.warning("sözler telefona gönderilemedi: %s", h)
            from . import telegram
            telegram.is_bitti(iid, sonuc["durum"], sonuc["sonuc"], ayar.oku()["depo"].get("internet", ""))
            self._yapilanlar()
        finally:
            bitti.set()
            surec.BU.b = None
            if b in surec.ISLER:
                surec.ISLER.remove(b)
            if ikinci:
                self.ikinci = None
            else:
                self.calisan = self.calisan_tur = self._deneme = None
            if not self.calisan and not self.ikinci:
                uyku_engelle(False)

    @staticmethod
    def _yapilanlar():
        try:
            from . import yapilanlar
            yapilanlar.uret(ayar.KOK)
            yapilanlar.kisayol(ayar.KOK)
        except Exception:      # noqa: BLE001 — sayfa yazılamazsa iş yine teslimdir
            log.warning("Yapılanlar sayfası", exc_info=True)

    def calis(self):
        ayar.klasorleri_hazirla()
        k = Kilit()
        if not k.al():
            log.error("Başka bir Bilgin Ekip zaten çalışıyor; bu kopya kapanıyor.")
            return 2
        log.info("Bilgin Ekip %s başladı (%s). Kök: %s", SURUM, ayar.windows_surum(), ayar.KOK)
        art = surec.artik_temizle(ayar.KOK)
        if art:
            log.info("önceki işten kalan süreçler kapatıldı: %s", ", ".join(art[:10]))
        try:
            from .uzman import studyo
            bz = studyo.ortam_onar()
            if bz:
                log.info("bozuk stüdyo parçası onarıldı: %s", ", ".join(bz))
        except OSError:
            log.warning("stüdyo onarımı", exc_info=True)
        for n in ayar.goc():      # 2.1: kurulumun eski sürümde yazdığı model bayrakları yenilenir (gunluk/goc-2.1.txt)
            log.info("2.1 geçişi: %s", n)
        if not ayar.gizli_oku("isci.anahtar"):
            log.error("Bu bilgisayar Depo'ya bağlı değil. BAGLA.cmd ile eşleştirin.")
            return 3
        self.nabiz()      # Depo'nun neyi bildiği (sohbet ayrı kolda mı) ilk iş alınmadan öğrenilir
        threading.Thread(target=self.model_ac, daemon=True).start()
        if self.model_yonet:
            threading.Thread(target=self.model_bekcisi, daemon=True).start()
        threading.Thread(target=self.sohbet_dongusu, daemon=True).start()
        threading.Thread(target=self._nabiz_dongusu, daemon=True).start()
        threading.Thread(target=self._kart_bak, daemon=True).start()
        threading.Thread(target=self.ikinci_kol, daemon=True).start()
        threading.Thread(target=self._anayasa, daemon=True).start()
        threading.Thread(target=self._saglam, daemon=True).start()
        from . import nobet
        nobet.basla(self, self._dur)      # Teftiş: hep açık
        if ayar.WINDOWS:
            from . import defter
            threading.Thread(target=defter.surdur, args=(self._dur,), daemon=True).start()      # 2.9.68: HAFIZA, laboratuvar defteri
        threading.Thread(target=self._canli_indir, daemon=True).start()
        threading.Thread(target=self._esp_indir, daemon=True).start()
        threading.Thread(target=self._linux, daemon=True).start()
        threading.Thread(target=self._eski_sayfalar, daemon=True).start()
        from . import telegram, zamanli
        kanal = telegram.Kanal(self.depo, lambda: "Asıl bilgisayar çalışıyor. Model: %s. Çalışan iş: %s" % (self.model_durum, self.calisan or "yok"))
        kanal_acik = False
        son_zaman, son_is = 0.0, time.time()
        bekle = 3.0
        while not self._dur.is_set():
            try:
                self.bekleyen_sonuclari_gonder()
                if time.time() - son_zaman > 30:
                    son_zaman = time.time()
                    if not kanal_acik and kanal.baslat():      # TELEGRAM-AC sonradan yapılsa da yeniden başlatmak gerekmez
                        kanal_acik = True
                        log.info("Telegram kanalı açık")
                    try:
                        zamanli.denetle(self.depo)
                    except Exception:      # noqa: BLE001
                        log.warning("zamanlanmış görev denetimi", exc_info=True)
                from . import guncelle
                if guncelle.suruyor():      # güncelleme isteniyor: yeni iş alınmaz, süren iş biter
                    self._dur.wait(3)
                    continue
                if self._iyilestirmeler():      # kendi iyileştirmesi yerine kondu: program kendini yeniden açar (calis.cmd)
                    return 0
                from . import gelisim
                kendi = not getattr(self, "_once_is", True)      # 2.9.1 (işletme sahibi 24.12: «hangi aşamada?»): bekleyen iş varken kendi çalışması art arda gelmez; her birinin ardından önce sıradaki iş alınır
                self._mesgul = True
                from . import ham
                deneme_ = ham.adim(self)      # 2.9.25: gerçek sözlerle deneme sürerken kendi başka çalışması başlamaz; denemenin açtığı iş aşağıda sıradan alınır
                if kendi and not deneme_ and gelisim.hemen(self):      # 2.7.7: yanlış yaptığı işten HEMEN sonra kendi kodunu düzeltir, aynı işi yeniden yapıp kanıtlar; sonra sıradaki iş
                    self._programi_koru()
                    son_is, self._once_is = time.time(), True
                    continue
                from . import hedef
                if kendi and not deneme_ and getattr(self, "_hedef_sirasi", True):      # 2.9: her işten sonra bir el «geçene kadar» listesi
                    self._hedef_sirasi = False
                    hedef.tohum()
                    hedef.ayikla()
                    if hedef.sira(self):
                        self._programi_koru()
                        son_is, self._once_is = time.time(), True
                        continue
                self._mesgul = False
                with self._al_kilit:
                    is_ = self.depo.al("is" if self.sohbet_ayri else None, **({"haric": [self.ikinci]} if self.ikinci else {}))
                self._once_is = False
                if is_:
                    self._mesgul = True
                    self.is_yap(is_)
                    self._mesgul = False
                    self._programi_koru()
                    gelisim.not_al(is_)
                    son_is, self._hedef_sirasi = time.time(), True
                    bekle = 1.0
                    continue
                self._hedef_sirasi = True      # kuyruk boş: listeye devam
                if not kendi:
                    continue
                if self.sohbette:
                    son_is = time.time()
                if not deneme_ and gelisim.uygun(son_is):      # 2.7: 15 dakikadır boş, başında kimse yok
                    son_is = time.time()
                    self._mesgul = True
                    gelisim.calistir(self)
                    self._mesgul = False
                    self._programi_koru()
                    continue
                bekle = min(3.0, bekle + 0.5)      # 2.0: JARVIS soruları en geç ~3 sn'de alınır
            except DepoHata as h:
                if h.durum == 401:
                    log.error("Depo anahtarı geçersiz; 5 dk sonra yeniden denenecek. (BAGLA.cmd ile yeniden eşleştirin)")
                    bekle = 300
                else:
                    log.warning("Depo: %s", h)
                    bekle = min(60.0, bekle * 2)
            except Exception:      # noqa: BLE001
                log.exception("döngü hatası")
                bekle = 15
            self._dur.wait(bekle)
        return 0

    @staticmethod
    def _ekrani_izle(is_, b, bitti):
        """2.6.0 (işletme sahibi 24.12 11.22: «5 saniyede bir ekran resmi al»): masaüstünde yapılan işte ekran 5 saniyede bir, işin «.kilit» klasörüne kaydedilir (dışarı gitmez).
        Değişmeyen ekran yazılmaz; iş başına en çok 150 resim, üç günden eskiler silinir."""
        from . import kabul, masa
        from .motor import HAZIR_GEREK
        try:
            if not ayar.WINDOWS or not oturumda_mi() or not (is_.get("tur") == "bilgisayar" or re.search(HAZIR_GEREK["masaustu"], is_["metin"].lower())):
                return
            k = kabul.kilit_klasoru(b) / "ekran"
            k.mkdir(parents=True, exist_ok=True)
            for eski in ayar.ISLER.glob("*.kilit/ekran/*.jpg"):
                if time.time() - eski.stat().st_mtime > 3 * 86400:
                    eski.unlink()
            son = None
            while True:
                p = masa.ekran_resmi(k / (time.strftime("%H%M%S") + ".jpg"), en=1100)
                boy = os.path.getsize(p)
                if son and abs(boy - son) < 40:
                    os.remove(p)
                else:
                    son = boy
                l = sorted(k.glob("*.jpg"), key=lambda x: x.stat().st_mtime)
                for x in l[:-150]:
                    x.unlink()
                if bitti.wait(5):
                    return
        except Exception:      # noqa: BLE001 — kilitli ekran vb.: iş etkilenmez
            return

    @staticmethod
    def _gelisimde():
        from . import gelisim
        return gelisim.suruyor()

    def _iyilestirmeler(self):
        """2.6.0: iş aralarında, ajanın atölyede hazırladığı iyileştirmeleri dener ve yerine koyar (iyilestir.py). Döner: yeniden açılmalı mı."""
        from . import iyilestir
        try:
            if self.sohbette or self.ikinci or not iyilestir.bekleyen_var():
                return False
            l, yeniden = iyilestir.uygula()
            for r, n in l:
                log.info("kendimi iyileştirdim: %s — %s", r, n)
            if l:
                self._program = iyilestir.anlik()
            if yeniden:
                log.info("iyileştirme için yeniden açılıyor")
                self.dur()
            return yeniden
        except Exception:      # noqa: BLE001
            log.warning("iyileştirme", exc_info=True)
            return False

    def _programi_koru(self):
        """Atölyeden geçmeden değişen program dosyası öneriye konur, dosya eski hâline döner."""
        from . import iyilestir
        try:
            l = iyilestir.topla(self._program) if getattr(self, "_program", None) else []
            if l:
                log.warning("iş sırasında değişen program dosyaları eski hâline döndü: %s", ", ".join(l))
        except Exception:      # noqa: BLE001
            log.warning("program koruması", exc_info=True)

    def _saglam(self):
        """İki dakika sorunsuz çalıştıysa ve dokuz kabiliyet yerindeyse son iyileştirme «sağlam» sayılır; değilse bekçi geri alır."""
        from . import iyilestir
        self._program = iyilestir.anlik()
        if self._dur.wait(120) or _OZ.get("anayasa"):
            return
        try:
            d = iyilestir.saglam()
            if d:
                log.info("iyileştirme sağlam: %s", d["rel"])
        except Exception:      # noqa: BLE001
            log.warning("iyileştirme", exc_info=True)

    def _eski_sayfalar(self):
        """2.9.9: «Linux'a giremiyorum» — önceden yapılmış çok dosyalı sayfalar da Yapılanlar'da çalışsın (bir kez, arkada)."""
        for n in range(48):
            if self._dur.wait(75 if not n else 900):
                return
            try:
                from . import site_paketi
                if site_paketi.eskileri_gonder(self.depo, self._dur.is_set) >= 0:
                    return
            except Exception:      # noqa: BLE001
                log.warning("eski sayfalar", exc_info=True)
                return

    def _esp_indir(self):
        """2.9.20: ESP32 derleyicisi işten bağımsız iner (iş bitince kesilip baştan başlıyordu)."""
        from .uzman import studyo
        while ayar.WINDOWS and not self._dur.wait(60):
            try:
                if studyo.esp_hazir() or not studyo.py("gomulu").is_file():
                    return
                log.info("ESP32 derleyicisi iniyor (%s)", studyo.esp_durum())
                if studyo.esp_kur():
                    log.info("ESP32 derleyicisi hazır, deneme programı derlendi")
                    return
            except Exception:      # noqa: BLE001
                log.warning("ESP32 derleyicisi", exc_info=True)
            if self._dur.wait(3600):
                return

    def _canli_indir(self):
        """2.8: gerçek hareketli video modeli (28,5 GB) arkada, kendiliğinden iner; kesilirse kaldığı yerden sürer. Kimse bir yere basmaz."""
        from .uzman import canli, resim, sablon, studyo
        son, motor_oldu = [-1], [False]

        def yaz(m):
            y = canli.yuzde()
            if y >= son[0] + 5:
                son[0] = y
                log.info("hareketli video modeli iniyor: %%%d · %s", y, m)
        while ayar.WINDOWS and not self._dur.wait(40):
            try:
                if canli.kurulu() and canli.etiket() != canli.VIDEO_ETIKET and not motor_oldu[0]:      # 2.9.8: video motorunun çökmeyen sürümü (0,9 GB)
                    motor_oldu[0] = True
                    canli.motor_kur(lambda m: None)
                    log.info("video motorunun yeni sürümü hazır: %s", canli.etiket())
                oyun = bool(studyo.godot()) and not sablon.hazir()
                if canli.kurulu() and canli.karakter_hazir() and not oyun:
                    from .uzman import oyuncu      # 2.9.69: sinema oyuncusu (aynı yüz, aynı ses, dudak), 47 GB
                    if oyuncu.ses_hazir() and oyuncu.goruntu_hazir():
                        return
                    b_ = [-1]

                    def yaz2(m):
                        y = oyuncu.yuzde()
                        if y >= b_[0] + 2:
                            b_[0] = y
                            log.info("sinema oyuncusu iniyor: %%%d · %s", y, m)
                    oyuncu.kur(yaz2, self._dur.is_set)
                    log.info("sinema oyuncusu hazır")
                    continue
                if oyun and canli.kurulu():      # video modelinden sonra, karakter modelinden önce (küçük)
                    sablon.kur(lambda m: None, self._dur.is_set)
                    log.info("oyunu .exe yapma parçası hazır")
                    continue
                if resim.kurulu():
                    if not canli.kurulu():
                        canli.kur(yaz, self._dur.is_set)
                        log.info("hareketli video modeli hazır")
                        continue
                    canli.kur(lambda m: None, self._dur.is_set, canli.KARAKTER)
                    log.info("karakter modeli hazır")
                    continue
            except Exception as h:      # noqa: BLE001 — internet kesildi, disk doldu: sonra yine denenir
                log.warning("hareketli video modeli: %s", str(h)[:200])
                if self._dur.wait(1800):
                    return

    def _linux(self):
        """2.9.48: Egemen'in içinden açılan gerçek Linux masaüstü. Bir kez kendiliğinden kurulur; köprü sürekli açıktır, telefon istemeden Linux'a dokunmaz."""
        if not ayar.WINDOWS:
            return
        from . import linux_kopru
        from .uzman import linux_kur
        threading.Thread(target=linux_kopru.Kopru(self.depo, linux_kur.durum, linux_kur.ac).dongu, args=(self._dur,), daemon=True).start()
        bekle = 20
        while not self._dur.wait(bekle):
            if linux_kur.kur():
                try:
                    linux_kur.ac()      # açık programlar dursun, ilk dokunuşta bekletmesin
                    from . import iyilestir
                    k_ = iyilestir._json(ayar.KOK / "gunluk" / "linux-kabul.json", {})
                    if not k_ or k_.get("olan") != k_.get("toplam"):
                        linux_kur.kabul()
                except Exception:      # noqa: BLE001
                    log.warning("linux açılamadı", exc_info=True)
                return
            bekle = min(3600, max(120, bekle * 2))

    def _anayasa(self):
        """2.3: açılışta dokuz temel kabiliyet denenir; eksik varsa günlüğe ve telefondaki bilgisayar durumuna yazılır. Eski çıktı kayıtları temizlenir."""
        try:
            from . import anayasa, cikti
            e = ["%s (%s)" % (b, h) for _, b, h in anayasa.denetle() if h]
            _OZ["anayasa"] = e
            log.error("ANAYASA: eksik ya da bozuk kabiliyet: %s", "; ".join(e)) if e else log.info("ANAYASA: 9/9 kabiliyet yerinde")
            cikti.temizle(ayar.ISLER)
        except Exception:      # noqa: BLE001
            log.warning("anayasa denetimi", exc_info=True)

    def dur(self):
        self._dur.set()
        if self.model_yonet:
            self.sunucu.durdur()
        M.DENETCI.durdur()
