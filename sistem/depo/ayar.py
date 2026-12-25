"""Bilgin Depo — ayarlar ve yollar.

Program ile veri ayrıdır:
  * Program:  C:\\BilginDepo\\  (laptopun kendi diski; küçük)
  * Veri:     <10 TB disk>\\BilginDepo\\  (notlar, blog, dosyalar, ses kayıtları, veritabanı, yedekler)

Veri kökü «depo-kok.txt» dosyasından okunur (kurulum yazar). Ortam değişkeni DEPO_KOK onu geçer (deneme için).
Disk takılı değilse program «disk bağlı değil» sayfası gösterir ve bekler; Korgun'a hiçbir şekilde dokunmaz."""
import json
import os
import sys

WINDOWS = sys.platform.startswith("win")
PROGRAM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SURUM = "2.6.22"
AD = "Bilgin Depo"

# Kapılar: Korgun'un kullandıklarıyla çakışmaz (ön kontrolde denetlendi). Tünel 5800'e, yerel hızlı yol 5801'e gelir.
PORT_TUNEL = int(os.environ.get("DEPO_PORT", "5800"))
PORT_YEREL = int(os.environ.get("DEPO_YEREL_PORT", "5801"))
YEREL_AD = os.environ.get("DEPO_YEREL_AD", "ev-blog.bilgin.biz.tr")
ALAN = os.environ.get("DEPO_ALAN", "bilgin.biz.tr")
TUNEL_AD = os.environ.get("DEPO_TUNEL_AD", "blog.bilgin.biz.tr")
# 1.2 (Korgun'daki gibi): sayfa hep internet adresinde kalır; ev ağındayken VERİ istekleri doğrudan laptoptaki yerel adrese gider.
TUNEL_KOKEN = os.environ.get("DEPO_TUNEL_KOKEN") or "https://" + TUNEL_AD
YEREL_KOKEN = os.environ.get("DEPO_YEREL_KOKEN") or "https://%s:%d" % (YEREL_AD, PORT_YEREL)

KORGUN_KLASOR = os.environ.get("DEPO_KORGUN", r"C:\guncel-firin-app")


def _kok_dosyasi():
    return os.path.join(PROGRAM, "depo-kok.txt")


def _isaret_kimligi(k):
    try:
        with open(os.path.join(k, ".bilgin-depo"), encoding="utf-8") as f:
            return json.load(f).get("kimlik")
    except (OSError, ValueError):
        return None


_KOK_ON = {"t": 0.0, "k": None}


def kok():
    """5 sn önbellekli (her istekte disk taranmasın)."""
    import time as _t
    if _t.time() - _KOK_ON["t"] < 5:
        return _KOK_ON["k"]
    _KOK_ON.update(t=_t.time(), k=_kok_bul())
    return _KOK_ON["k"]


def _kok_bul():
    """Veri kökü (ör. E:\\BilginDepo). Disk başka harfle takılırsa (E: yerine F:) işaret dosyasından bulunur."""
    k = os.environ.get("DEPO_KOK")
    if k:
        return k
    try:
        with open(_kok_dosyasi(), encoding="utf-8") as f:
            satir = f.read().strip().splitlines()
    except OSError:
        return None
    if not satir:
        return None
    k = satir[0].strip()
    kimlik = satir[1].strip() if len(satir) > 1 else None
    if os.path.isdir(k) and (not kimlik or _isaret_kimligi(k) == kimlik):
        return k
    if WINDOWS and kimlik:
        for h in "DEFGHIJKLMNOPQRSTUVWXYZ":
            aday = h + ":\\BilginDepo"
            if os.path.isdir(aday) and _isaret_kimligi(aday) == kimlik:
                return aday
    return k


# 1.6: üyelerin yerleri. Veritabanı (notlar, ayarlar, geçmiş) C'de, hız için. Not ekleri / ses kayıtları HDD'de, uygulamada görünmeyen
# «.kullanicilar» klasöründe (C diski dolmasın). Dosyalar: yöneticinin atadığı HDD klasörü.
KLASOR_UYELER = ".kullanicilar"


def uye_vt_klasoru(kid):
    return os.environ.get("DEPO_UYE_VT") and os.path.join(os.environ["DEPO_UYE_VT"], "u%d" % int(kid)) or os.path.join(PROGRAM, "kullanicilar", "u%d" % int(kid))


def uye_ozel_kok(kid):
    return os.path.join(kok(), KLASOR_UYELER, "u%d" % int(kid))


def kok_hazir():
    k = kok()
    return bool(k) and os.path.isdir(k) and os.path.exists(os.path.join(k, ".bilgin-depo"))


def yol(*parca):
    return os.path.join(kok(), *parca)


# Veri kökünün içindeki düzen (diski başka bilgisayara taksanız da okunur adlarla):
#   Notlar\2026\12-Aralik\<Not adı>\2026-12-12_1140_dosya.jpg
#   Blog\<yazı>\…
#   Dosyalar\…                (serbest dosya alanı: Google Drive gibi)
#   Ses\2026\12\<kimlik>.wav  (ses kayıtlarının kendisi)
#   KORGUN-YEDEK\             (Korgun'un birebir yedeği + KORGUN-BASLAT.cmd)
#   .sistem\depo.sqlite       (notların / blogun veritabanı; ayrıca her gece .sistem\yedek\ altına kopyası)
#   .sistem\onizleme\         (küçük resimler; silinse yeniden üretilir)
#   .cop\                     (silinenler 30 gün)
KLASOR_NOT = "Notlar"
KLASOR_BLOG = "Blog"
KLASOR_DOSYA = "Dosyalar"
KLASOR_SES = "Ses"
KLASOR_KORGUN = "KORGUN-YEDEK"
KLASOR_SISTEM = ".sistem"
KLASOR_COP = ".cop"
COP_GUN = 30

AYLAR = ["Ocak", "Subat", "Mart", "Nisan", "Mayis", "Haziran", "Temmuz", "Agustos", "Eylul", "Ekim", "Kasim", "Aralik"]


def gizli_dosya():
    """Programın kendi gizli dosyası (oturum imzası, Cloudflare DNS anahtarı). Laptopun kendi diskinde durur, ekrana yazılmaz."""
    return os.environ.get("DEPO_GIZLI_DOSYA") or os.path.join(PROGRAM, "gizli", "depo-gizli.json")


def gizli_oku():
    try:
        with open(gizli_dosya(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def gizli_yaz(**alanlar):
    d = gizli_oku()
    d.update(alanlar)
    os.makedirs(os.path.dirname(gizli_dosya()), exist_ok=True)
    gec = gizli_dosya() + ".yeni"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(gec, gizli_dosya())




# 1.3: ölçüm günlüğü (laptopun kendi diskinde, program klasöründe; gizli bilgi yazılmaz). Yavaş açılma ve geç başlayan dikte burada ölçülür.
def olcum(*parca):
    import time as _t
    try:
        kl = os.environ.get("DEPO_GUNLUK") or os.path.join(PROGRAM, "gunluk")
        os.makedirs(kl, exist_ok=True)
        p = os.path.join(kl, "depo-olcum.log")
        if os.path.exists(p) and os.path.getsize(p) > 2 * 1024 * 1024:
            os.replace(p, p + ".eski")
        with open(p, "a", encoding="utf-8") as f:
            f.write(_t.strftime("%Y-%m-%d %H:%M:%S ") + " · ".join(str(x) for x in parca) + "\n")
    except OSError:
        pass
