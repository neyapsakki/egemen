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


# 2.1 bayrakları (araştırma 21.12.2026): MTP derinlik 1 (#33673 çökmesi derinlik ≥2 + iki slotta), --cache-reuse yok (hibrit modelde
# etkisiz), düşünce bütçesi istek başına verilebilsin diye -1, geri sarma için bağlam kontrol noktaları. KV nicemlenmez (f16).
BAYRAK_21 = ["-fa", "on", "--jinja", "-np", "1", "-ub", "1024", "-ctk", "f16", "-ctv", "f16", "--load-mode", "mmap", "--lazy-mode", "on",
             "-ot", "per_layer_token_embd=CPU", "--spec-type", "draft-mtp", "--spec-draft-n-max", "1", "--reasoning-budget", "-1",
             "--ctx-checkpoints", "32", "--cache-ram", "8192", "--metrics"]
BAYRAK_IKINCI = ["-fa", "on", "--jinja", "-np", "1", "-ub", "1024", "--reasoning-budget", "-1", "--ctx-checkpoints", "32",
                 "--cache-ram", "8192", "--metrics"]
ESKI_BAYRAK_ISARET = ("--cache-reuse",)      # 2.0 ve öncesinin kurulumunun yazdığı listede vardı

VARSAYILAN = {
    "isci_ad": "Asıl bilgisayar",
    "depo": {"internet": "https://blog.bilgin.biz.tr", "yerel": "https://ev-blog.bilgin.biz.tr:5801"},
    "model": {
        "sunucu": str(KOK / "llama" / "llama-server.exe") if WINDOWS else "llama-server",
        "adres": "http://127.0.0.1:8090",
        "dosya": "",                   # ana model (.gguf; parçalıysa ilk parça)
        "ad": "Qwen4-35B-A3B",
        "baglam": 65536,               # 2.1: 64K + f16 (aynı kartta ölçülen tepe 21,9 GB; ~2,6 GB pay)
        "bayraklar": list(BAYRAK_21),
        "bayrak_surum": "2.1",
        "ek_bayraklar": [],            # «ayar-bul» ölçüp yazar (ör. --moe-cache-mib)
        "ikinci_dosya": "",            # isteğe bağlı ikinci model (Qwen3.6-35B-A3B Türkçe metin / Qwen3.8-27B)
        "ikinci_ad": "",
        "ikinci_baglam": 65536,
        "ikinci_bayraklar": list(BAYRAK_IKINCI),
        "metin_modeli": "ana",         # ana | ikinci — Türkçe metin ağırlıklı işler (belge, rapor) hangi modelle (ölçümle seçilir)
        "bosta_bosalt_dk": 0,          # 0: model hep hazır (soğuk başlatma yok)
        "baslatma_sn": 600,
    },
    # 2.1 — ek denetçi: ana modelden FARKLI aileden (Google Gemma 4), işlemcide çalışır; ekran kartına dokunmaz.
    # Kanıtı çalıştırılabilir olmayan maddelerde aynı modelin iki temiz örneğine üçüncü oy olarak katılır (anlaşmazlık → «belirsiz»).
    "denetci": {
        "etkin": True,
        "sunucu": "",                  # boşsa model.sunucu (aynı llama-server; ekran kartı kapalı başlatılır)
        "dosya": "",
        "ad": "",
        "adres": "http://127.0.0.1:8091",
        "baglam": 16384,
        "bayraklar": ["--jinja", "-np", "1", "-ngl", "0"],
        "bosta_kapat_dk": 15,          # iş yokken belleği boşaltır (yeniden açılması birkaç saniye)
        "baslatma_sn": 300,
    },
    # 2.1 — her yeni düzenek tek tek kapatılabilir (sorun çıkarsa yalnız o kapatılır, gerisi çalışır)
    "duzenek": {
        "kabul_listesi": True, "hedefli_kontrol": True, "denetci_cift": True, "yabanci_yazi": True, "baglam_devri": True,
        "en_iyi_hal": True, "tikanma_kaydi": True, "profil": True, "enerji": True, "dis_yedek": True, "cuda_denetimi": True, "uzun_cikti": True, "tekrar_durdur": True, "dusunce_koru": True, "basla_uyarisi": True, "android_acilis": True, "kisa_tarif": True, "satir_duzenleme": True, "kod_haritasi": True, "basari_becerisi": True,
        "tur_kontrolleri": True, "test_ozeti": True,
        "beceriler": True, "ders_defteri": True, "yontem_defteri": True, "gozcu": True, "yol_arama": True, "niyet": True, "makbuz": True, "derin_excel": True, "html_denemesi": True,      # 2.2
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


def goc():
    """2.1'e geçiş (bir kez): kurulumun 2.0'da ayar.json'a YAZDIĞI eski model bayraklarını (--cache-reuse, MTP derinlik 2) yenisiyle
    değiştirir. Kullanıcının elle eklediği başka bir ayar varsa dokunulmaz; değişen her şey gunluk/goc-2.1.txt'ye yazılır."""
    try:
        ham = json.loads(AYAR_DOSYA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    m = ham.get("model") or {}
    notlar = []
    b = m.get("bayraklar")
    if m.get("bayrak_surum") != "2.1":
        yeni = {"bayrak_surum": "2.1"}
        if isinstance(b, list) and any(x in b for x in ESKI_BAYRAK_ISARET):
            ln = list(BAYRAK_21)
            if "--load-mode" not in b:      # bu llama.cpp sürümünde yoksa eklenmez
                i = ln.index("--load-mode")
                del ln[i:i + 4]
            if "draft-mtp" not in b:
                i = ln.index("--spec-type")
                del ln[i:i + 4]
            yeni["bayraklar"] = ln
            notlar.append("model.bayraklar: %s → %s" % (" ".join(b), " ".join(ln)))
        if m.get("baglam") in (131072,):
            yeni["baglam"] = 65536
            notlar.append("model.baglam: 131072 → 65536")
        yaz({"model": yeni})
        if notlar:
            try:
                GUNLUK.mkdir(parents=True, exist_ok=True)
                (GUNLUK / "goc-2.1.txt").write_text("\n".join(notlar) + "\n", encoding="utf-8")
            except OSError:
                pass
    return notlar


def duzenek(ad):
    return bool((oku().get("duzenek") or {}).get(ad, True))


def kendi_kodu():
    """2.9.23 (işletme sahibi 25.12.2026 onayladı): Egemen kendi programını değiştirmez, hatasını bildirir (iyilestirme/BILDIRIM.md); düzeltme incelenip yeni sürümle gelir.
    Ölçüm: kendi kodunu düzeltme denemelerinin 16'da 1'i ilk seferde geçti. Eski davranış: ayar «duzenek.kendi_kodu» = true."""
    return bool((oku().get("duzenek") or {}).get("kendi_kodu", False))


def telefon(ad):
    """2.4: telefondaki «Egemen özellikleri» düğmesi (Depo'dan nabızla gelir). Gelmediyse açık sayılır."""
    return bool((oku().get("telefon") or {}).get(ad, True))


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


def pencere_donmasin():
    """Windows penceresine yanlışlıkla tıklayınca program duruyordu (hızlı düzenleme kipi); saatler süren işlerde kapatılır."""
    if not WINDOWS:
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        k.GetStdHandle.restype = ctypes.c_void_p
        h, m = ctypes.c_void_p(k.GetStdHandle(-10)), ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(m)):
            k.SetConsoleMode(h, (m.value & ~0x0040) | 0x0080)
    except (OSError, AttributeError):
        pass
