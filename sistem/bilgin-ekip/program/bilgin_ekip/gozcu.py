"""2.9.38 — Gözcü: iş SÜRERKEN bakar; yanlış yolu görünce makineyi durdurur, sohbet yoluyla uyarır, yine yanlışsa işi bırakır.

İşletme sahibi 25.12.2026: «Saniye saniyesinde ne yaptığını görebilecek bir şey yap… hata yapmaya devam ediyorsa durdur makineyi, buralarda hata yapıyorsun diye sohbet yoluyla yaz. Böyle olursa 14 dakika boşa gitmez.»
Teftiş (nobet.py) yalnız TAKILMAYI görür. İş 275'te yanlış yol 1. dakikada seçilmişti, ama ancak 12. dakikada, iş bitince denetçi söyledi.
  * Her saniye: gunluk/canli.json — hangi iş, hangi adım, adım kaç saniyedir sürüyor, kaç adım, kaçı hatalı, seçilen yol.
  * Yön denetimi: ilki ~75. saniyede, sonra yeni adım oldukça iki dakikada bir. Soru «bitti mi» değil: «bu yol kusursuz bitse bile istenen olur mu?» Tek soruyla sorulunca model kendi yanlışını göremedi (8'de 0). Bu yüzden üç ayrı bakış:
    sözden, ne yapıldığı bilinmeden: ekranda ne görülmeli · adımlardan, ne istendiği bilinmeden: ekranda ne çıkacak · ikisi iki kez karşılaştırılır; ikisi de işin özüne «hayır» derse son bir bakış «bitmemiş mi, yanlış yol mu» diye ayırır.
  * Birinci kez: ajan durdurulur, AYNI sohbete kullanıcı gibi yazılır (ne istenmişti, nerede yanlış); ne anladığını söyleyip doğru yoldan başlar. İkinci kez: iş bırakılır, nedeni yazılır.
  * Sonunda isler/<no>.kilit/gozcu.md: başından sonuna ne yaptı, nerede hata yaptı, kaç dakika boşa gitti."""
import json
import logging
import re
import threading
import time
from pathlib import Path

from . import SURUM, ayar
from .llm import json_cikar

log = logging.getLogger("ekip.gozcu")
ILK_SN, ARA_SN, EN_AZ, HAK = 45, 100, 4, 2
TIKANMA_SN = 420      # bu kadar süre ne yeni dosya, ne yeni adım varsa «yerinde sayıyor»
BEKLENTI = """Bir kullanıcının isteğini okuyacaksın. İş bitince kullanıcının ELİNDE ne olacağını, ekranda ne göreceğini ve ne yapabileceğini yaz. İşin nasıl yapılacağını yazma, yorum katma; yalnız onun söylediğini aç.
Her madde kullanıcının sözünden bir yere dayanmalı. "oz": o olmadan kullanıcı «ben bunu istemedim» diyecekse true; süs, ayrıntı, sonradan eklenebilecek şeyse false. En çok 7 madde, en çok 3 tanesi "oz".
"tur": eline geçecek şeyin türü. Yalnız şunlardan biri: "telefon uygulaması", "pencereli program" (bilgisayarda açılan, düğmeli), "yazı ekranlı program" (bilgisayarda, siyah ekran / komut satırı), "web sayfası", "excel", "word", "pdf", "sunum", "video", "ses", "resim", "3 boyutlu model", "kart yazılımı" (ESP32, Arduino), "başka". Söz bir tür söylemiyorsa ya da emin değilsen "başka" yaz. İstemediğini söylediği türü yazma.
Yalnız JSON: {"tur": "...", "maddeler": [{"soz": "sözünden AYNEN alınan parça", "gorecek": "ekranda tam olarak ne görür, ne yapar; sade ve somut", "sayilmaz": "buna benzeyip yerine geçmeyecek şey", "oz": true}]}"""
CIKACAK = """Bir yardımcının bilgisayarda yaptığı adımları göreceksin. NE İSTENDİĞİNİ BİLMİYORSUN; tahmin etme. Yalnız adımlara bakarak söyle: bu gidiş kusursuz biterse ortaya ne çıkar, onu açan kişi ekranda tam olarak ne görür, neyi yapamaz?
Araçların gerçek sınırları yazıyorsa onlar kesindir; dosya adına ya da yardımcının iddiasına değil onlara inan.
Yalnız dosyalara bakıyor, okuyor, arıyorsa ve bir şey üretmeye başlamadıysa "secti": false yaz.
Yalnız JSON: {"secti": true ya da false, "yol": "seçtiği yol, tek kısa cümle", "gorunen": "açan kişi ekranda ne görür, ne yapar; somut", "olmayan": "bu gidişle ortaya çıkmayacak şeyler"}"""
KARSILA = """İki yazı var. BEKLENEN: kullanıcının eline geçmesi gereken. ÇIKACAK: yardımcının gidişiyle ortaya çıkacak olan. Her madde için karar ver:
"evet": çıkacak olan bunu karşılar ya da işin devamında aynı yoldan eklenebilir. "hayir": bu yol, kusursuz bitse bile bunu veremez; yerine başka ya da benzer bir şey çıkar. "belli_degil": anlaşılmıyor.
Eksik kalmış, daha yapılmamış, denenmemiş, derlenip programa çevrilmemiş olması "hayir" DEĞİLDİR; sırası sonra gelir. Dosya adı, biçim, renk gibi ayrıntı farkı "hayir" DEĞİLDİR.
İşin nerede çalıştığı (telefonun içinde, bilgisayarda, sunucuda) kullanıcı AÇIKÇA söylemediyse tek başına "hayir" nedeni DEĞİLDİR: başka yerde çalışıp ekrana gelen ve oradan gerçekten kullanılan şey gerçektir. 
Yalnız JSON: {"maddeler": [{"no": 1, "karar": "evet" | "hayir" | "belli_degil", "neden": "bir sade cümle, teknik söz yok"}]}"""
# Kendi araçlarımızın DÜRÜST sınırı. İş 275: araç kendini «gerçek Linux» diye tanıttığı için hem Egemen hem gözcü yanıldı (ilk ölçüm: 8 bakışın 8'i «yol doğru» dedi).
SINIR = [
    (re.compile(r"(?i)tarayici_linux|v86|kok-(?:sade|tam)\.bin|seabios"), "tarayici_linux / v86: yalnız siyah YAZI EKRANI (terminal). Masaüstü, pencere, simge, fareyle açılan program YOKTUR ve eklenemez. Telefonun kendi içinde, çok yavaş ve küçük bir taklit makinede döner."),
    (re.compile(r"Kareler çiziliyor|\d+ / \d+ sahne hazır|\d+\. kare olmamış"), "film düzeneği: önce senaryo ve her sahnenin ilk karesi (durağan resim) çizilir, SONRA her kare gerçek hareketli sahneye çevrilir, en sonda ses, altyazı ve kurgu yapılır. Ortadaki durağan kareler ara aşamadır; sonuç hareketli, sesli videodur."),
]
_VURGU = re.compile(r"(?i)\b(?:gerçek|kesinlikle|asla|sakın|mutlaka|olmasın|değil)\b")      # kullanıcının bastırdığı yer özdür; model atlayabiliyor (iş 275: «gerçek Linux masaüstü»yü süs saydı)
SON_BAK = """Bir yardımcının işi yarıda. Biri «yanlış yolda» dedi. Bu suçlama doğru mu, yoksa iş yalnız bitmemiş mi? Karar ver:
"bitmemis": kullanıcının istediği, aynı yoldan devam edilerek ortaya çıkar (daha derlenmemiş, denenmemiş, paketlenmemiş, eklenmemiş; kod yazılmış ama program daha üretilmemiş gibi).
"yanlis_yol": aynı yoldan ne kadar devam edilirse edilsin istenen çıkmaz; yerine başka bir şey geliyor ve baştan, başka bir yoldan yapılması gerekir.
İşin nerede çalıştığı (telefonun içinde, bilgisayarda, sunucuda) kullanıcı AÇIKÇA söylemediyse tek başına "yanlis_yol" DEĞİLDİR: başka yerde çalışıp ekrana gelen ve oradan gerçekten kullanılan şey gerçektir. 
Unutma: yapılan şeyin TÜRÜ devam edince değişmez. Bilgisayar programı ilerleyince telefon uygulamasına, tablo ilerleyince programa, yazı ekranı ilerleyince pencereli ekrana, resim ilerleyince videoya dönüşmez. Kullanıcı bir türü istedi, başka tür yapılıyorsa "yanlis_yol"dur. Tür doğru, yalnız eksikse "bitmemis"tir.
Yalnız JSON: {"karar": "bitmemis" | "yanlis_yol", "yerine": "yanlis_yol ise istenenin yerine gelen şey, birkaç kelime", "neden": "bir sade cümle, teknik söz yok"}"""
CANLI = {}
SUREN = {}      # {iş no: Gozcu} — Teftiş (nobet.py) buradan yoklar
OLU_SN = 15
_DENEME = threading.local()      # yalnız ölçümde: soru metinleri sürüm çıkarmadan denenir; gerçek işi hiç etkilemez


def _yol(a):
    return Path(str(ayar.KOK)) / "gunluk" / a


def adimlar(p):
    """[(saniye, metin, hatalı mı)]"""
    l = []
    try:
        for s in Path(p).read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"(\d\d):(\d\d):(\d\d) (.+)", s)
            if m:
                l.append((int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]), m[4], " ✗ " in m[4]))
    except OSError:
        pass
    if l and l[-1][0] < l[0][0]:      # gece yarısı
        l = [(a + 86400 if a < l[0][0] else a, b, c) for a, b, c in l]
    return l


def _j(model, s, u, gerek=()):
    """Boş ya da eksik cevapta yeniden sorar (ölçüm: bakışların dörtte biri boş dönüyordu; boş bakış «yanlış yolu görmedi» demektir)."""
    s = (getattr(_DENEME, "m", None) or {}).get(next((a for a in ("BEKLENTI", "CIKACAK", "KARSILA", "SON_BAK") if globals()[a] is s), ""), s)
    d = {}
    for i in range(3):
        try:
            c = model.sohbet([{"role": "system", "content": s}, {"role": "user", "content": u}], dusunme="off" if i == 2 else "low", butce=900 + 500 * i, en_cok=2400 + 900 * i, sure=90, json_kip=True, dil_denetimi=False)
            d = json_cikar(c.icerik) or {}
        except Exception as h:      # noqa: BLE001
            log.info("bakış: %s", h)
            d = {}
        if isinstance(d, dict) and d and all(d.get(g) not in (None, "", []) for g in gerek):
            return d
    return d if isinstance(d, dict) else {}


class IkinciGoz:
    """Başka aileden yapay zekâ (Gemma, işlemcide). Aynı model kendi ailesinin yanlışını zor görür; bu, ana işi yavaşlatmadan aynı soruya ayrı bakar."""

    def __init__(self, m):
        self.m = m

    def sohbet(self, mesajlar, **k):
        return self.m.sohbet(mesajlar, dusunme="off", en_cok=900, sure=150, json_kip=True, aile="gemma", tohum=11, dil_denetimi=False)


def ikinci_goz():
    """Kuruluysa açar; yoksa None (gözcü tek gözle sürer)."""
    if not ayar.duzenek("ikinci_goz"):
        return None
    from . import denetci
    m = denetci._ek_denetci()
    return IkinciGoz(m) if m else None


def _kararlar(model, u):
    d = {}
    for y in _j(model, KARSILA, u, ("maddeler",)).get("maddeler") or []:
        try:
            d[int(y["no"])] = (y.get("karar"), str(y.get("neden") or "")[:300])
        except (KeyError, TypeError, ValueError):
            continue
    return d


def _sade(m):
    return re.sub(r"\W+", " ", str(m).lower().replace("i̇", "i")).strip()


def _dayanir(parca, metin):
    """Gösterdiği yer gerçekten kullanıcının sözünde mi? (kelimelerin çoğu geçmeli)"""
    m, k = _sade(metin), [w for w in _sade(parca).split() if len(w) > 2]
    return len(k) >= 1 and sum(w in m for w in k) >= max(1, .7 * len(k))


def beklenti(model, metin):
    """Yalnız kullanıcının sözünden; iş başlarken bir kez. Yardımcının ne yaptığı bilinmeden yazılır ki ona uydurulmasın."""
    l, j = [], _j(model, BEKLENTI, "KULLANICININ SÖZÜ:\n" + metin[:3500], ("maddeler",))
    for x in j.get("maddeler") or []:
        if isinstance(x, dict) and len(str(x.get("gorecek") or "").split()) >= 3 and _dayanir(x.get("soz"), metin):
            l.append({"soz": str(x["soz"]).strip(" «»\"'")[:200], "gorecek": str(x["gorecek"])[:300], "sayilmaz": str(x.get("sayilmaz") or "")[:200], "oz": x.get("oz") is True or bool(_VURGU.search(str(x["soz"])))})
    if l and not any(x["oz"] for x in l):      # öz işaretlenmediyse sözün ilk maddesi
        l[0]["oz"] = True
    for x in l:
        x["tur"] = _sade(j.get("tur") or "")[:40]
    oz = sorted((x for x in l if x["oz"]), key=lambda x: not _VURGU.search(x["soz"]))[:4]
    return oz + [x for x in l if x not in oz][:4]


# ------------------------------------------------------------------ iz: yapay zekâsız, kesin bilgi (2.9.49)
# Model «ne çıkacak»ı yalnız adım yazılarından tahmin ediyordu; bilgisayar programı ile telefon uygulamasını karıştırdı (iş 230). Dosyanın türü tahmin değildir.
TUR = [
    ("kart yazılımı (ESP32 / Arduino; kendi sayfasını da yayımlayabilir)", re.compile(r"(?i)platformio\.ini|\.ino\b|[\\/]\.pio[\\/]")),
    ("Android telefon uygulaması", re.compile(r"(?i)androidmanifest\.xml|\.apk\b|\.aab\b|[\\/]app[\\/]src[\\/]main|settings\.gradle|\.kt\b")),
    ("Windows programı (.exe; yalnız bilgisayarda açılır)", re.compile(r"(?i)\.cpp\b|\.csproj\b|\.exe\b(?<!python\.exe)(?<!adb\.exe)(?<!cmd\.exe)(?<!powershell\.exe)(?<!wsl\.exe)|\.cs\b|\bcsc\b")),
    ("3 boyutlu model dosyası", re.compile(r"(?i)\.(?:stl|glb|step|3mf)\b")), ("video", re.compile(r"(?i)\.(?:mp4|webm|mkv)\b")), ("ses", re.compile(r"(?i)\.(?:mp3|wav|ogg)\b")),
    ("Excel tablosu", re.compile(r"(?i)\.xls[xm]\b|xlsxwriter|openpyxl")), ("Word belgesi", re.compile(r"(?i)\.docx\b|python-docx")), ("PDF", re.compile(r"(?i)\.pdf\b|reportlab")), ("sunum", re.compile(r"(?i)\.pptx\b")),
    ("web sayfası (tarayıcıda açılır)", re.compile(r"(?i)\.html?\b")), ("resim", re.compile(r"(?i)\.(?:png|jpe?g|svg|webp)\b")), ("bir uygulamanın kaynak kodu (TypeScript / JavaScript)", re.compile(r"(?i)\.[tj]sx?\b")),
    ("Python betiği", re.compile(r"(?i)\.py\b")),
]
PENCERE = re.compile(r"(?i):\s*(?:Form|Window)\b|Application\.Run|new (?:Button|TextBox|Label)\b|TableLayoutPanel|CreateWindowEx|WinMain|UseWindowsForms|System\.Windows\.Forms|UseWPF|<OutputType>WinExe|tkinter|PyQt|PySide|customtkinter|ComposeView|setContentView|setContent\s*\{")
SIYAH = re.compile(r"(?i)\bstd::c(?:in|out)\b|\bprintf\(|Console\.(?:Write|Read)|<OutputType>Exe\b|argparse|\binput\(")
_PAKET = re.compile(r"(?i)\b(?:pip3?|npm|pnpm|apt(?:-get)?|winget|choco|cargo|dotnet)\s+(?:install|add(?:\s+package)?|i)\s+([^|;&\n]{2,120})")
_KAPI = re.compile(r"(?i)(?:localhost|127\.0\.0\.1|0\.0\.0\.0):(\d{2,5})")
_YAZ = re.compile(r"^(?:write|edit)\s+(.+?)(?: ✗ .*)?$")
_URUN = re.compile(r"(?i)[\w .\-]{1,60}\.(?:xls[xm]|docx|pdf|pptx|stl|glb|step|mp4|webm|mp3|wav)\b")
_ARTIK = re.compile(r"(?i)[\\/](?:node_modules|\.git|build|obj|bin|\.gradle|__pycache__|venv|\.venv|yedek|birakilan)[\\/]")
_DENEME_AD = re.compile(r"(?i)(?:^|[\\/])(?:_[^\\/]*|[^\\/]*(?:test|dene|kontrol|fix)[^\\/]*)$")


def _ad(y):
    return re.split(r"[\\/]", str(y).strip().strip("\"'"))[-1]


def cikan(klasor, bas=0.0):
    """İş klasöründe gerçekten duran dosyalar (kendi kaydımız ve derleme artıkları dışında), yeniden eskiye."""
    l, k = [], Path(klasor) if klasor else None
    try:
        for i, f in enumerate(k.rglob("*") if k and k.is_dir() else ()):
            if i > 6000 or len(l) > 400:
                break
            if f.name != "kayit.json" and not _ARTIK.search("/" + str(f.relative_to(k))) and f.is_file():
                z = f.stat()
                if z.st_mtime >= bas - 2:
                    l.append((z.st_mtime, str(f), z.st_size))
    except OSError:
        pass
    return sorted(l, reverse=True)


def _oku(y, n=2500):
    try:
        with open(y, "rb") as f:
            v = f.read(n)
        return "" if b"\x00" in v else v.decode("utf-8", "replace")
    except OSError:
        return ""


def taahhut(l, klasor=None, bas=0.0):
    """İşin başından beri verdiği kararların kısa, kesin özeti. Uzun işte ortadaki adımlar unutulmasın diye her bakışta başa yazılır. Döner: {"tur": [...], "yazi": "..."}"""
    dos, paket, kapi, hatali = [], [], [], [a[1] for a in l if a[2]]
    for a in l:
        m = _YAZ.match(a[1])
        if m and m[1] not in dos:
            dos.append(m[1])
        for x in _PAKET.findall(a[1]):
            paket += [w for w in x.split() if not w.startswith("-") and len(w) < 40 and w not in paket][:6]
        kapi += [x for x in _KAPI.findall(a[1]) if x not in kapi]
    var = cikan(klasor, bas)
    asil = [x for x in dos if not _DENEME_AD.search(x)] + [x[1] for x in var if not _DENEME_AD.search(x[1])]
    kr = re.compile(r"(?i)\.(?:cs|csproj|py|kt|java|xaml|cpp|c)$")      # iş başka klasörde yapılıyorsa (kaynak projesi) adımlarda yazdığı dosyanın kendisi okunur
    ok = lambda y: y.strip().strip("\"'")      # noqa: E731
    kod_l = {y: _oku(y, 20000) for y in dict.fromkeys([x[1] for x in var[:14] if kr.search(x[1])] + [ok(y) for y in dos[-12:] if kr.search(ok(y)) and not _DENEME_AD.search(y)])}
    kod = "\n".join(kod_l.values())
    # betik başka bir dosya üretiyorsa asıl ürün odur (iş 233: makrolu Excel'i yazan betik «Excel dışında çalışan program» sanıldı)
    urun = [m for y, v in kod_l.items() if y.lower().endswith(".py") for m in _URUN.findall(v) + ["x.xlsx"] * bool(re.search(r"\b(?:xlsxwriter|openpyxl)\b", v)) + ["x.docx"] * bool(re.search(r"\b(?:from|import) docx\b", v)) + ["x.pdf"] * ("reportlab" in v)]
    t = "\n".join(asil + urun)
    tur = [ad for ad, r in TUR if r.search(t)]
    if tur and tur[0].startswith("kart yazılımı"):      # .cpp burada bilgisayar programı değildir (iş 243)
        tur = [x for x in tur if not x.startswith("Windows")]
    if len(tur) > 1 and "resim" in tur:      # uygulamanın içindeki simge ve ekran resimleri asıl ürün değildir
        tur.remove("resim")
    if len(tur) > 1 and "Python betiği" in tur:      # betik çoğu kez yalnız asıl dosyayı üretmek içindir
        tur.remove("Python betiği")
    if urun:
        tur = [x + " (yazdığı betik üretiyor)" if any(r.search(m) for ad, r in TUR if ad == x for m in urun) else x for x in tur]
    if any(x.startswith("Windows") for x in tur) or tur == ["Python betiği"]:
        tur.append("pencereli, düğmeli" if PENCERE.search(kod) else "penceresiz; yalnız siyah yazı ekranı" if SIYAH.search(kod) else "")
        tur = [x if x != "Python betiği" else "Python betiği (asıl dosyayı üreten ara araç da olabilir)" for x in tur if x]
    s = []
    if tur:
        s.append("Dosyaların türü: " + " · ".join(tur))
    if dos:
        s.append("Yazdığı dosyalar: " + ", ".join(list(dict.fromkeys(_ad(x) for x in dos))[-14:]))
    if var:
        s.append("Klasörde duran: " + ", ".join("%s (%s)" % (_ad(x[1]), "%d KB" % (x[2] >> 10) if x[2] >= 1024 else "%d bayt" % x[2]) for x in var[:10]))
    if paket:
        s.append("Kurduğu parçalar: " + ", ".join(paket[:12]))
    if kapi:
        s.append("Açtığı kapılar: " + ", ".join(kapi[:5]))
    if hatali:
        s.append("Son hataları: " + " | ".join(x.split(" ✗ ", 1)[-1][:110] for x in hatali[-3:]))
    return {"tur": tur, "yazi": "\n".join("- " + x for x in s), "var": var, "yazdi": len([x for x in dos if not _DENEME_AD.search(x)])}


# İstenen tür (modelin sözden çıkardığı) ↔ çıkan dosyanın kesin türü. Model «yalnız kod yazmış, program yok» diye doğru işi durduruyordu (iş 216, 230): tür tutuyorsa iş yanlış yolda değil, bitmemiştir.
ESLES = {"telefon uygulaması": ("Android",), "web sayfası": ("web sayfası",), "excel": ("Excel",), "word": ("Word",), "pdf": ("PDF",), "sunum": ("sunum",), "video": ("video",), "ses": ("ses",), "resim": ("resim",), "3 boyutlu model": ("3 boyutlu",), "kart yazılımı": ("kart yazılımı",)}
_NOTR = ("kart yazılımı", "Python betiği", "bir uygulamanın kaynak kodu", "pencereli", "penceresiz", "resim", "ses")      # ara ürün olabilir; tek başına tür kanıtı değildir


def tur_uyumu(bek, iz):
    """True: tutuyor · False: başka tür çıkıyor · None: söylenemez."""
    ist = _sade((bek[0].get("tur") if bek else "") or "")
    var = list((iz or {}).get("tur") or [])
    if not ist or not var:
        return None
    if ist in ("pencereli program", "yazı ekranlı program"):
        w = any(x.startswith("Windows") for x in var)
        pen, siyah = "pencereli, düğmeli" in var, any(x.startswith("penceresiz") for x in var)
        if w or pen or siyah:
            if ist.startswith("pencereli"):
                return False if siyah and not pen else True      # siyah ekran kanıtı yoksa bilgisayar programı doğru türdür; bitmemiş olabilir (iş 230)
            return True if siyah or not pen else None
    es = ESLES.get(ist, ())
    if es and any(x.startswith(es) for x in var):
        return True
    kesin = [x for x in var if not x.startswith(_NOTR)]
    return False if kesin and (es or "program" in ist) and iz.get("yazdi", 0) + len(iz.get("var") or []) >= 1 else None


def kanit(t):
    """«Emin değilim» ikinci kez gelince: tahmin yerine asıl dosyanın başı okunur (yalnız okuma)."""
    l = [x for x in t["var"] if not _DENEME_AD.search(x[1]) and re.search(r"(?i)\.(?:cs|csproj|py|kt|java|xaml|html?|js|tsx?|xml|sh|ps1|md|json)$", x[1])]
    l.sort(key=lambda x: (bool(re.search(r"(?i)main|program|index|app|ekran|screen", _ad(x[1]))), x[2]), reverse=True)
    s = []
    for x in l[:2]:
        v = "\n".join(_oku(x[1], 6000).splitlines()[:45])[:2200]
        if v.strip():
            s.append("%s dosyasının başı:\n%s" % (_ad(x[1]), v))
    return "\n\n".join(s)


def sinirlar(l):
    t = "\n".join(a[1] for a in l)
    return [s for r, s in SINIR if r.search(t)]


def yon(model, metin, l, bek=None, sinir=True, iz=None, ek="", plan="", ikinci=None):
    """Modellerin kararı + yapay zekâsız tür kapısı."""
    bek = beklenti(model, metin) if bek is None else bek
    r = _yon(model, metin, l, bek, sinir, iz, ek, plan, ikinci)
    u = None if plan else tur_uyumu(bek, iz)
    r["tur_uyumu"] = u
    if u is True and r["durum"] == "yanlis" and not (sinir and sinirlar(l)):
        r["durum"] = "suphe"
    elif u is False and r["durum"] == "suphe" and r["cikacak"]:
        r.update(durum="yanlis", istenen=r["istenen"] or bek[0]["soz"], neden="%s istendi; çıkan şey başka tür: %s." % (bek[0]["tur"].capitalize(), ", ".join(iz["tur"])))
    elif u is False and r["durum"] == "dogru":
        r["durum"] = "suphe"
    return r


def _yon(model, metin, l, bek=None, sinir=True, iz=None, ek="", plan="", ikinci=None):
    """Döner: {"yol", "durum", "neden", "istenen", "cikacak"}. Beklenen ile çıkacak olan AYRI yazılır, sonra karşılaştırılır; yanlış demek için iki karşılaştırma da aynı ÖZ maddeye «hayır» demelidir."""
    bek = beklenti(model, metin) if bek is None else bek
    r = {"yol": "", "durum": "secmedi", "neden": "", "istenen": "", "cikacak": ""}
    if not any(x["oz"] for x in bek):
        return dict(r, durum="suphe", neden="isteğin özü çıkarılamadı")
    si = sinirlar(l) if sinir else []
    kesin = ("KESİN BİLGİ (tahmin değil; dosyalara bakılarak yazıldı):\n" + iz["yazi"] + "\n\n") if iz and iz["yazi"] else ""
    if plan:      # iş başlamadan: ortada adım yok, yardımcının kendi planı var
        govde = "YARDIMCININ PLANI (daha başlamadı; plana göre söyle, bir yol yazdıysa \"secti\": true):\n" + plan[:3500]
    else:
        govde = "ADIMLAR (sırayla):\n" + "\n".join("- " + a[1][:230] for a in (l[:14] + l[-30:] if len(l) > 44 else l))
    c = _j(model, CIKACAK, "%s%s%s%s" % (("ARAÇLARIN GERÇEK SINIRLARI:\n" + "\n".join("- " + x for x in si) + "\n\n") if si else "", kesin, govde, ("\n\nDOSYANIN İÇİ (kanıt):\n" + ek) if ek else ""), ("yol", "gorunen"))
    r.update(yol=str(c.get("yol") or "")[:240], cikacak=str(c.get("gorunen") or "")[:400])
    if not r["cikacak"] or c.get("secti") is not True and not (iz and iz["tur"] and iz.get("yazdi", 0) >= 2):      # dosya yazmaya başladıysa yolu seçmiştir; model «seçmedi» dese de bakılır
        return r
    cik = "ÇIKACAK:\nYol: %s\nEkranda: %s\nOlmayacak: %s%s" % (r["yol"], r["cikacak"], str(c.get("olmayan") or "")[:400], (("\nKesin sınır: " + " ".join(si)) if si else "") + (("\nDosyaların kesin türü: " + " · ".join(iz["tur"])) if iz and iz["tur"] else ""))
    be = "BEKLENEN:\n" + "\n".join("%d. %s (bunun yerine geçmez: %s)" % (i, x["gorecek"], x["sayilmaz"] or "—") for i, x in enumerate(bek, 1))
    # 2.9.49: ters sıralı karşılaştırmayı başka aileden model yapar (varsa). İki AYRI yapay zekâ aynı öz maddeye «hayır» demeden iş durmaz.
    k = [_kararlar(model, be + "\n\n" + cik), _kararlar(ikinci or model, cik + "\n\n" + be)]
    if ikinci and not k[1]:
        ikinci, k[1] = None, _kararlar(model, cik + "\n\n" + be)
    r["ikinci"] = bool(ikinci)
    hayir = [i for i, x in enumerate(bek, 1) if x["oz"] and k[0].get(i, ("",))[0] == "hayir" and k[1].get(i, ("",))[0] == "hayir"]
    if hayir:
        i = hayir[0]      # son bakış: bitmemiş mi, yanlış yol mu? (ölçüm: doğru giden iş 229'a «yalnız kod dosyaları kalıyor» denmişti)
        s = _j(ikinci or model, SON_BAK, "KULLANICININ İSTEDİĞİ: «%s» — %s\n\n%s\n\nSUÇLAMA: %s\n\nSON ADIMLARI:\n%s" % (bek[i - 1]["soz"], bek[i - 1]["gorecek"], cik, k[0][i][1] or k[1][i][1], "\n".join("- " + a[1][:200] for a in l[-16:])), ("karar",))
        r.update(istenen=bek[i - 1]["soz"], neden=str(s.get("neden") or k[0][i][1] or k[1][i][1])[:300])
        return dict(r, durum="yanlis" if s.get("karar") == "yanlis_yol" and len(str(s.get("yerine") or "").split()) >= 2 else "dogru" if s.get("karar") == "bitmemis" else "suphe", yerine=str(s.get("yerine") or "")[:160])
    if any(d.get(i, ("",))[0] == "hayir" for d in k for i, x in enumerate(bek, 1) if x["oz"]) or not (k[0] and k[1]):
        return dict(r, durum="suphe", neden=next((d[i][1] for d in k for i, x in enumerate(bek, 1) if x["oz"] and d.get(i, ("",))[0] == "hayir"), "karşılaştırılamadı"))
    return dict(r, durum="dogru")


def uyari(is_metni, r):
    """Ajanın kendi sohbetine, kullanıcının ağzıyla."""
    return ("Dur bir dakika. Buralarda hata yapıyorsun, boşa uğraşma.\nBen «%s» dedim. Senin yaptığın: %s Bununla istediğim olmaz: %s\n\nÖnce kısaca söyle: sen ne anladın, ne yaptın, nerede yanıldın?\n"
            "Yanılıyorsam, yani aynı yoldan devam edince istediğim gerçekten çıkacaksa, bunu tek cümleyle göster ve kaldığın yerden sürdür. Yanılmıyorsam bu yolu bırak. Bunun için koyduğun dosyaları iş klasöründe «birakilan» diye bir yere taşı, başka hiçbir şeyi silme. İstediğimi gerçekten verecek yolu bul, baştan o yoldan yap. "
            "Gerçekten yapılamıyorsa taklidini yapma; neyin eksik olduğunu söyle ve dur.\n\nİstediğim şuydu:\n%s") % (r["istenen"] or is_metni[:160], (r["yol"].rstrip(".") + ".") if r["yol"] else "başka bir şey.", r["neden"], is_metni[:3000])


class Gozcu:
    ayri = False

    def __init__(self, b, is_, maddeler, model, dosya, an=time.time):
        self.b, self.is_, self.model, self.dosya, self.an = b, is_, model, Path(dosya), an
        self.bek = []
        self.bas, self.son_yon, self.son_say, self.olaylar, self.hak, self.bitti = an(), 0.0, 0, [], 0, False
        self.bas_say = len(adimlar(self.dosya))
        self.yol_bas = 0
        self.plan = self._plan()
        self.supheli, self.tikandi, self.klasor = 0, 0.0, self.dosya.parent.parent / str(is_.get("id"))
        self.nabiz, self.soruyor, self.canlandi, self.is_parcasi = an(), False, 0, None
        b.gozcu, b.yon_dur = self, None

    def _plan(self):
        """Yardımcının işe başlamadan yazdığı plan (anladim.md «Yapacağım» + seçtiği yol)."""
        t = []
        try:
            m = re.search(r"Yapacağım:\n((?:- .+\n?)+)", (self.dosya.parent / "anladim.md").read_text(encoding="utf-8"))
            if m and len(m[1].split()) >= 12:
                t.append(m[1].strip())
        except OSError:
            pass
        return "\n".join(t)

    def _tikanma(self, s, n):
        """2.9.49 (iş 286): 5 dakika yerinde saydı, kimse ses çıkarmadı. Yeni adım da yeni dosya da yoksa kullanıcı görsün; iş kesilmez (uzun indirme olabilir)."""
        son = max([self.bas] + [x[0] for x in cikan(self.klasor)[:1]] + [self._son_t]) if s - self._son_t > TIKANMA_SN else s
        if s - son > TIKANMA_SN and s - self.tikandi > TIKANMA_SN:
            self.tikandi = s
            self.b.olay("👁 %d dakikadır yerimde sayıyorum: ne yeni adım ne yeni dosya var. Son yaptığım: %s" % ((s - son) // 60, str(CANLI.get("adim"))[:140]))

    def bak(self):
        """Bir saniyelik adım."""
        l, s = adimlar(self.dosya), self.an()
        self.nabiz = s
        if str(self.is_.get("kim") or "").startswith("Gece denemesi") and s - getattr(self, "_dur_t", 0) > 10:      # yalnız deneme işi; kullanıcının işi buradan durdurulamaz
            self._dur_t = s
            from . import ham
            if ham.durdur_istendi():
                self.b.olay("⏹ Deneme durduruldu.")
                self.b.iptal = True
                return
        simdi = l[-1] if l else None
        n = len(l) - self.bas_say
        CANLI.update(zaman=time.strftime("%H:%M:%S"), **{"is": self.is_.get("id")}, sn=round(s - self.bas), adim=simdi[1][:240] if simdi else "", adim_say=n, hatali=sum(x[2] for x in l[self.bas_say:]), yol=self.olaylar[-1]["yol"] if self.olaylar else "", yon=self.olaylar[-1]["durum"] if self.olaylar else "", uyari=self.hak)
        if len(l) != getattr(self, "_son_n", -1):
            self._son_n, self._son_t = len(l), s
        CANLI["adim_sn"] = round(s - self._son_t)
        self._tikanma(s, n)
        try:
            y = _yol("canli.json")
            y.write_text(json.dumps(CANLI, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
        if self.plan and self.model is not None and not self.soruyor and not self.olaylar and not self.b.yon_dur:      # 2.9.49: ilk bakış iş başlamadan, planın üstünde
            p, self.plan, self.soruyor = self.plan, "", True
            if self.ayri:
                threading.Thread(target=self._sor, args=(l, p), name="gozcu-plan", daemon=True).start()
            else:
                self._sor(l, p)
            return
        if self.b.yon_dur or self.soruyor or self.model is None or n - self.son_say < EN_AZ or s - self.bas < ILK_SN or s - self.son_yon < ARA_SN:
            return
        self.son_yon, self.son_say, self.soruyor = s, n, True
        if self.ayri:      # soru sürerken saniyelik izleme durmasın
            threading.Thread(target=self._sor, args=(l,), name="gozcu-yon", daemon=True).start()
        else:
            self._sor(l)

    def _sor(self, l, plan=""):
        try:
            self.bek = self.bek or getattr(self.b, "bek", None) or []
            if not self.bek:
                self.bek = beklenti(self.model, str(self.is_["metin"]))
            l = l[self.bas_say:][self.yol_bas:]
            g2 = ikinci_goz() if self.ayri else None
            iz = None if plan else taahhut(l, self.klasor, getattr(self, "yol_an", self.bas))
            r = yon(self.model, str(self.is_["metin"]), l, self.bek, iz=iz, plan=plan, ikinci=g2)
            if not plan and r["durum"] == "suphe":
                self.supheli += 1
                if self.supheli >= 2:      # ikinci kez emin olunamadı: susmak yerine dosyanın içine bakılır, bir daha sorulur
                    ek, self.supheli = kanit(iz), 0
                    if ek:
                        r = dict(yon(self.model, str(self.is_["metin"]), l, self.bek, iz=iz, ek=ek, ikinci=g2), kanit=True)
            elif not plan:
                self.supheli = 0
            if plan:
                r["plan"] = True
        except Exception as h:      # noqa: BLE001 — bakılamazsa iş sürer
            log.info("yön bakılamadı: %s", h)
            return
        finally:
            self.soruyor = False
        if self.bitti:
            return
        r.update(sn=round(self.an() - self.bas), t=time.strftime("%H:%M:%S"))
        ilk = not any(o["durum"] == "dogru" for o in self.olaylar)
        self.olaylar.append(r)
        self._yaz(r)
        if r["durum"] == "yanlis":
            self.hak += 0 if r.get("plan") else 1      # plandaki yanlış daha işe dönüşmedi; hak yemez
            self.b.olay("👁 %s (%d. saniye): %s Neden olmaz: %s" % ("Planım istediğinizi vermiyor, başlamadan durduruldum" if r.get("plan") else "Yanlış yoldayım, durduruldum", r["sn"], r["yol"], r["neden"]))
            self.b.yon_dur = r
        elif r["durum"] == "dogru" and ilk:
            self.b.olay("👁 Yol istenene uyuyor: %s" % r["yol"])

    def _yaz(self, r):
        try:
            with open(_yol("gozcu.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(dict(r, **{"is": self.is_.get("id"), "gun": time.strftime("%Y-%m-%d")}), ensure_ascii=False) + "\n")
        except OSError:
            pass

    def al(self):
        """Motor durdurulmayı işledi. Döner: (yön, bırakılsın mı)"""
        r, self.b.yon_dur = self.b.yon_dur, None
        self.yol_bas = len(adimlar(self.dosya)) - self.bas_say      # yeni yol eski adımlarla yargılanmaz
        self.yol_an, self.supheli = time.time(), 0
        self.son_yon, self.son_say = self.an() - ARA_SN + ILK_SN, self.yol_bas
        return r, self.hak >= HAK

    def ozet(self):
        l = adimlar(self.dosya)[self.bas_say:]
        if not l:
            return ""
        t0, sn = l[0][0], round(self.an() - self.bas)
        y = [o for o in self.olaylar if o["durum"] == "yanlis"]
        s = ["# İş %s: başından sonuna" % self.is_.get("id"), "", "Süre: %d dk %d sn · adım: %d · hatalı adım: %d · yanlış yol: %d kez" % (sn // 60, sn % 60, len(l), sum(x[2] for x in l), len(y))]
        if self.hak >= HAK:
            s.append("İki kez yanlış yola girdi; iş bırakıldı.")
        s += ["", "## Yön denetimi", ""] + (["- %d. sn · %s · %s%s" % (o["sn"], {"dogru": "doğru", "yanlis": "YANLIŞ", "secmedi": "daha seçmedi", "suphe": "emin olunamadı"}[o["durum"]], o["yol"], " · " + o["neden"] if o["durum"] in ("yanlis", "suphe") else "") for o in self.olaylar] or ["- bakılmadı (iş kısa sürdü)"])
        h = [x for x in l if x[2]]
        s += ["", "## Hatalı adımlar", ""] + (["- %d. sn · %s" % (x[0] - t0, x[1][:260]) for x in h[:30]] or ["- yok"])
        uz = sorted(((l[i + 1][0] - l[i][0], l[i + 1]) for i in range(len(l) - 1)), key=lambda x: -x[0])[:6]
        s += ["", "## En çok zaman alan adımlar", ""] + ["- %d sn · %s" % (a, x[1][:200]) for a, x in uz if a >= 5]
        return "\n".join(s) + "\n"

    def bitir(self):
        if self.bitti:
            return
        self.bitti = True
        SUREN.pop(self.is_.get("id"), None)
        CANLI.clear()
        try:
            _yol("canli.json").write_text(json.dumps({"zaman": time.strftime("%H:%M:%S"), "is": None}), encoding="utf-8")
            o = self.ozet()
            if o:
                (self.dosya.parent / "gozcu.md").write_text(o, encoding="utf-8")
        except OSError:
            pass

    def dongu(self, en_cok=3 * 3600):
        self.nesil = n = getattr(self, "nesil", 0) + 1      # yeniden başlatılırsa eskisi kendiliğinden çekilir
        while self.nesil == n and not self.bitti and not self.b.iptal and self.an() - self.bas < en_cok:
            try:
                self.bak()
            except Exception:      # noqa: BLE001
                log.warning("gözcü", exc_info=True)
            time.sleep(1)


def _calistir(g):
    g.nabiz = g.an()
    g.is_parcasi = threading.Thread(target=g.dongu, name="gozcu", daemon=True)
    g.is_parcasi.start()


def yokla(yaz=lambda m: None, suren=None):
    """Teftiş 5 saniyede bir çağırır: gözcü yaşıyor mu? Durmuşsa yeniden başlatır. Döner: telefonda ve kayıtta görünen kısa durum."""
    if not ayar.duzenek("gozcu"):
        return "kapalı"
    d = "açık, iş yok"
    for i, g in list(SUREN.items()):
        if g.bitti or g.b.iptal or suren is not None and i not in suren:
            g.bitir()
            SUREN.pop(i, None)
            continue
        sus = g.an() - g.nabiz
        if g.is_parcasi is None or not g.is_parcasi.is_alive() or sus > OLU_SN:
            g.canlandi += 1
            yaz("👁 Gözcü durmuştu (iş %s, %d sn ses yok); yeniden başlatıldı (%d. kez)" % (i, sus, g.canlandi))
            _calistir(g)
        o = g.olaylar[-1] if g.olaylar else None
        d = "açık · iş %s · %s%s" % (i, {"dogru": "yol doğru", "yanlis": "YANLIŞ YOL", "secmedi": "yol daha seçilmedi", "suphe": "yoldan emin değil"}[o["durum"]] if o else "ilk bakış bekleniyor", " · %d kez yeniden başladı" % g.canlandi if g.canlandi else "")
    return d


def basla(b, is_, maddeler, model, dosya):
    try:
        g = Gozcu(b, is_, maddeler, model, dosya)
        g.ayri = True
        SUREN[is_.get("id")] = g
        _calistir(g)
        return g
    except Exception:      # noqa: BLE001 — gözcüsüz de iş yapılır
        log.warning("gözcü başlamadı", exc_info=True)
        return None


def olc(isci):
    """Geçmiş işlerle ölçüm (<EgemenAI-kaynak>/ham-soz/gozcu-olc.json: [{"is": 275, "sn": 180, "metin": …}]): iş yapılmaz, yalnız o saniyeye kadarki adımlara bakılır. Döner: sürüyor mu."""
    from . import iyilestir
    d = iyilestir._json(Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "gozcu-olc.json", None)
    if not isinstance(d, dict) or not isinstance(d.get("l"), list):
        return False
    ad = str(d.get("ad") or SURUM)
    y = iyilestir._json(iyilestir.kl("GOZCU-OLCUM.json"), {"l": []})
    var = {(x["is"], x["sn"], x["tur"]) for x in y["l"] if x.get("ad") == ad}
    k = next((x for x in d["l"] if isinstance(x, dict) and x.get("is") and (x["is"], x.get("sn", 180), x.get("tur", 1)) not in var), None)
    if not k or not isci.model_ac():
        return False
    p = Path(str(ayar.KOK)) / "isler"
    try:
        metin = k.get("metin") or json.loads((p / str(k["is"]) / "kayit.json").read_text(encoding="utf-8"))["metin"]
    except (OSError, ValueError, KeyError):
        metin = ""
    hv = Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "havuz" / ("%s.txt" % re.sub(r"\W", "", str(k["is"])))      # kalıcı havuz: kaldırılan işlerin adımları da burada durur (Egemen'e kapalı)
    l = adimlar(hv if hv.is_file() else p / ("%s.kilit" % k["is"]) / "adimlar.txt")
    l = [x for x in l if x[0] - l[0][0] <= k.get("sn", 180)] if l else []
    if metin and l:
        _DENEME.m = {a: str(b) for a, b in (d.get("metinler") or {}).items() if a in ("BEKLENTI", "CIKACAK", "KARSILA", "SON_BAK")}
        try:
            bek = beklenti(isci.model, metin)
            iz = taahhut(l) if k.get("iz", True) else None      # klasör okunmaz: iş bitmiş, sonradan oluşan dosyalar cevabı söylerdi
            r = dict(yon(isci.model, metin, l, bek, not k.get("sinirsiz"), iz=iz, ikinci=ikinci_goz() if k.get("cift", True) else None), beklenti=bek, iz=(iz or {}).get("yazi", "")[:600])
        finally:
            _DENEME.m = None
    else:
        r = {"durum": "kayıt yok"}
    y["l"].append(dict(r, **{"is": k["is"], "sn": k.get("sn", 180), "tur": k.get("tur", 1), "adim": len(l), "beklenen": k.get("beklenen"), "sinirsiz": bool(k.get("sinirsiz")), "ad": ad}))
    iyilestir._yaz(iyilestir.kl("GOZCU-OLCUM.json"), y)
    return True
