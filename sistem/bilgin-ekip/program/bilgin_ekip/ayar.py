"""Yollar ve ayarlar. Kök klasör: E:\\BilginEkip (E yoksa C:\\BilginEkip). Ortam değişkeni BILGIN_EKIP_KOK onu geçer (deneme için).

  program\\     bu kod (güncellemede değişir)
  ayar.json     ayarlar (elle de düzenlenebilir; bilinmeyen anahtarlar korunur)
  gizli\\       işçi anahtarı (Windows'ta DPAPI ile şifreli; yalnız bu Windows kullanıcısı açabilir)
  isler\\<no>\\ her işin çalışma klasörü ve tam kaydı (kayit.jsonl)
  beceriler\\   öğrenilen talimatlar (Markdown)
  cop\\         asistanın «sildiği» dosyalar (gerçekte buraya taşınır; geri alınabilir)
  gunluk\\      günlükler
  llama\\       llama.cpp sunucusu      modeller\\  model dosyaları"""
import copy
import json
import os
import sys
import threading
from pathlib import Path

WINDOWS = os.name == "nt"


def _kok_bul():
    k = os.environ.get("BILGIN_EKIP_KOK")
    if k:
        return Path(k)
    burasi = Path(__file__).resolve().parent.parent.parent      # ...\BilginEkip\program\bilgin_ekip
    if (burasi / "ayar.json").exists() or burasi.name.lower() == "bilginekip":
        return burasi
    for h in ("E:\\", "C:\\") if WINDOWS else ():
        if os.path.isdir(h):
            return Path(h) / "BilginEkip"
    return Path.home() / "BilginEkip"


KOK = _kok_bul()
AYAR_DOSYA = KOK / "ayar.json"
GIZLI = KOK / "gizli"
ISLER = KOK / "isler"
BECERILER = KOK / "beceriler"
COP = KOK / "cop"
GUNLUK = KOK / "gunluk"
SINAV = KOK / "sinav"


def _ev(*p):
    return str(Path(os.environ.get("USERPROFILE") or Path.home()).joinpath(*p))


VARSAYILAN = {
    "isci_ad": "Asıl bilgisayar",
    "depo": {"internet": "https://blog.bilgin.biz.tr", "yerel": "https://ev-blog.bilgin.biz.tr:5801"},
    "model": {
        "sunucu": str(KOK / "llama" / "llama-server.exe") if WINDOWS else "llama-server",
        "adres": "http://127.0.0.1:8090",
        "dosya": "",                   # ana model (.gguf; parçalıysa ilk parça)
        "ad": "Qwen4-35B-A3B",
        "baglam": 131072,
        "bayraklar": ["-fa", "on", "--jinja", "--load-mode", "mmap", "--lazy-mode", "on", "-ot", "per_layer_token_embd=CPU",
                      "--spec-type", "draft-mtp", "--spec-draft-n-max", "2", "--cache-reuse", "256", "-np", "1"],
        "ek_bayraklar": [],            # «ayar-bul» ölçüp yazar (ör. --moe-cache-mib)
        "ikinci_dosya": "",            # isteğe bağlı ikinci görüş modeli (danışman için)
        "ikinci_ad": "",
        "bosta_bosalt_dk": 0,          # 0: model hep hazır (soğuk başlatma yok)
        "baslatma_sn": 600,
    },
    "danisman": {
        "kip": "yerel",                # yerel | el | api | kapali
        "anlar": ["plan", "tekrar_hata", "bitirmeden"],
        "api": {"etkin": False, "bicim": "openai", "adres": "", "model": "", "aylik_butce_usd": 5.0,
                "fiyat_girdi_m_usd": 0.0, "fiyat_cikti_m_usd": 0.0},
    },
    "izinli_klasorler": [_ev("Desktop"), _ev("Documents"), _ev("Downloads"), str(KOK / "isler")],
    "komut_onayi": "riskli",           # riskli | hepsi | hicbiri
    "onay_bekleme_dk": 60,
    "adim_siniri": 60,
    "motor": "yeni",                   # 2.0: yeni = tek ajan (OpenCode) + test kapısı + kademe merdiveni; eski = dört rollü zincir
    "denetim_turu": 2,
    "arama": {"searxng": ""},
    "tarayici": {"gorunur": False},
}
_kilit = threading.Lock()
_on = {"t": 0.0, "a": None}


def _birlestir(v, a):
    s = copy.deepcopy(v)
    for k, d in (a or {}).items():
        s[k] = _birlestir(s[k], d) if isinstance(d, dict) and isinstance(s.get(k), dict) else d
    return s


def oku():
    with _kilit:
        try:
            m = AYAR_DOSYA.stat().st_mtime
        except OSError:
            m = 0
        if _on["a"] is not None and _on["t"] == m:
            return copy.deepcopy(_on["a"])
        a = {}
        if m:
            try:
                a = json.loads(AYAR_DOSYA.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                a = {}
        _on.update(t=m, a=_birlestir(VARSAYILAN, a))
        return copy.deepcopy(_on["a"])


def yaz(degisiklik):
    """Yalnız verilen anahtarlar değişir; dosyadaki öteki ayarlar (kullanıcınınkiler) olduğu gibi kalır."""
    with _kilit:
        try:
            a = json.loads(AYAR_DOSYA.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            a = {}
        a = _birlestir(a, degisiklik)
        KOK.mkdir(parents=True, exist_ok=True)
        gecici = AYAR_DOSYA.with_suffix(".json.yeni")
        gecici.write_text(json.dumps(a, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(gecici, AYAR_DOSYA)
        _on["a"] = None


def klasorleri_hazirla():
    for k in (KOK, GIZLI, ISLER, BECERILER, COP, GUNLUK, SINAV):
        k.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------ gizli dosyalar (Windows: DPAPI)
def _dpapi(veri, coz):
    import ctypes
    from ctypes import wintypes

    class BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]
    tampon = ctypes.create_string_buffer(veri, len(veri))
    giris = BLOB(len(veri), ctypes.cast(tampon, ctypes.POINTER(ctypes.c_char)))
    cikis = BLOB()
    f = ctypes.windll.crypt32.CryptUnprotectData if coz else ctypes.windll.crypt32.CryptProtectData
    # 0x1: arayüz yok; 0x4: bilgisayar kapsamı — açılış görevi parolasız (S4U) çalıştığı için kullanıcı kapsamlı DPAPI açılamaz.
    # Dosyanın kendisi ayrıca yalnız bu kullanıcı + yöneticiler okuyabilecek şekilde kısıtlanır (kurulum).
    if not f(ctypes.byref(giris), None, None, None, None, 0x1 | 0x4, ctypes.byref(cikis)):
        raise OSError("DPAPI başarısız")
    try:
        return ctypes.string_at(cikis.pbData, cikis.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(cikis.pbData)


def gizli_yaz(ad, metin):
    GIZLI.mkdir(parents=True, exist_ok=True)
    v = metin.encode("utf-8")
    if WINDOWS:
        v = b"DPAPI1" + _dpapi(v, False)
    p = GIZLI / ad
    p.write_bytes(v)
    if not WINDOWS:
        os.chmod(p, 0o600)
    else:
        import subprocess
        kim = os.environ.get("USERNAME") or ""
        subprocess.run(["icacls", str(GIZLI), "/inheritance:r", "/grant:r", "%s:(OI)(CI)F" % kim, "*S-1-5-18:(OI)(CI)F",
                        "*S-1-5-32-544:(OI)(CI)F"], capture_output=True, creationflags=0x08000000)


def gizli_oku(ad):
    try:
        v = (GIZLI / ad).read_bytes()
    except OSError:
        return None
    if v.startswith(b"DPAPI1"):
        v = _dpapi(v[6:], True)
    return v.decode("utf-8").strip() or None


def gizli_sil(ad):
    try:
        (GIZLI / ad).unlink()
    except OSError:
        pass


def windows_surum():
    if not WINDOWS:
        return sys.platform
    import platform
    return "Windows %s (%s)" % (platform.release(), platform.version())
