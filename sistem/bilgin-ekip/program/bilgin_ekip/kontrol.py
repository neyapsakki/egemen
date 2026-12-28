"""2.1 — Tür bazlı UCUZ ve KESİN kontroller (model kullanmaz). Her biri (ad, gecti, kanit) döndürür; kapı bunları «kesin» sayar.

Kod dışı işlerde «bitti» kararı da çalıştırılabilir bir kontrole dayansın diye (araştırma: çalıştırılabilir tamamlanma kontrolleri
ölçülmüş en büyük kazancı veriyor). Bir kontrol çalışamazsa (kütüphane yok) «geçti/kaldı» demez, atlanır."""
import logging
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

from . import ayar
from .govde import yabanci_harf, yabanci_serbest

log = logging.getLogger("ekip.kontrol")

METIN_UZANTI = {".md", ".txt", ".html", ".htm", ".csv", ".json", ".srt", ".xml", ".yml", ".yaml", ".tsv", ".rtf"}
VIDEO = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v"}
SES = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".opus", ".aac"}
YER_TUTUCU = re.compile(r"\{\{[^}]{0,60}\}\}|\bTODO\b|\bTBD\b|\[(?:buraya|BURAYA)[^\]]{0,60}\]|\b(?:buraya eklenecek|eklenecek\.\.\.|lorem ipsum)\b",
                        re.I)
TEMBEL = re.compile(r"(?i)(devamı benzer şekilde|geri kalanı (?:da )?(?:aynı|benzer)|kalanını siz|burada kısaltıldı|\[\.\.\.\]|\(\.\.\.\)|"
                    r"benzer şekilde devam eder|(?:and so on|etc\.)\s*$)")
URL = re.compile(r"https?://[^\s)\]>\"'`]+")
CREATE_NO_WINDOW = 0x08000000


def _k(ad, ok, kanit):
    return (ad, bool(ok), str(kanit)[:600])


def _metin_oku(p, sinir=400_000):
    try:
        return Path(p).read_text(encoding="utf-8", errors="replace")[:sinir]
    except OSError:
        return ""


# ------------------------------------------------------------------ yazı
def yabanci_yazi(dosyalar, cevap, istek, girdiler=""):
    """Türkçe çıktıya karışmış Çince / Japonca / Korece / Kiril harf. İstekte ya da girdi dosyalarında bu yazılar zaten varsa kapalı."""
    if not ayar.duzenek("yabanci_yazi") or yabanci_serbest(istek, girdiler):
        return []
    l = []
    for p in dosyalar:
        u = Path(p).suffix.lower()
        t = _metin_oku(p) if u in METIN_UZANTI else (_docx_metni(p) if u == ".docx" else "")
        h = yabanci_harf(t)
        if h:
            n = [str(i) for i, x in enumerate(t.splitlines(), 1) if yabanci_harf(x)][:8]      # harfin kendisi yazılmaz: modele gösterilince onu yineliyor (iş 78)
            l.append(_k("yabancı harf «%s»" % Path(p).name, False, "%s satırda Türkçe olmayan (Çince / Kiril) harf var; o satırları yeniden, yalnız Türkçe yaz" % (", ".join(n) + ".")))
    h = yabanci_harf(cevap)
    if h:
        l.append(_k("yabancı harf (cevap)", False, "cevaba %d Türkçe olmayan harf karışmış; cevabı yalnız Türkçe yaz" % len(h)))
    return l


def bos_kesik(cevap, dosyalar, son_bitis):
    l = []
    if not (cevap or "").strip() and not dosyalar:
        l.append(_k("boş sonuç", False, "ne cevap ne dosya üretildi"))
    if son_bitis == "length":
        l.append(_k("kesik cevap", False, "son model cevabı uzunluk sınırında kesildi"))
    return l


def tembellik(dosyalar, cevap):
    l = []
    for p in dosyalar:
        if Path(p).suffix.lower() in METIN_UZANTI | {".py", ".js", ".ts"}:
            m = TEMBEL.search(_metin_oku(p))
            if m:
                l.append(_k("yarım bırakma «%s»" % Path(p).name, False, "«%s» kalıbı var" % m.group(0)[:60]))
    m = TEMBEL.search(cevap or "")
    if m:
        l.append(_k("yarım bırakma (cevap)", False, "«%s» kalıbı var" % m.group(0)[:60]))
    return l


# ------------------------------------------------------------------ belgeler
def _docx_metni(p):
    try:
        import docx
        d = docx.Document(str(p))
        parca = [x.text for x in d.paragraphs]
        for t in d.tables:
            for r in t.rows:
                parca += [c.text for c in r.cells]
        return "\n".join(parca)
    except Exception:      # noqa: BLE001
        return ""


def pdf(p, sayfa_araligi=None):
    try:
        import pypdf
    except ImportError:
        return []
    ad = "PDF «%s»" % Path(p).name
    try:
        r = pypdf.PdfReader(str(p))
        if r.is_encrypted:
            return [_k(ad, False, "şifreli (açılamıyor)")]
        n = len(r.pages)
        if n == 0:
            return [_k(ad, False, "sayfa yok")]
        bos = []
        for i, s in enumerate(r.pages[:200]):
            yazi = (s.extract_text() or "").strip()
            kaynak = s.get("/Resources") or {}
            resim = bool(kaynak.get("/XObject")) if hasattr(kaynak, "get") else False
            if not yazi and not resim:
                bos.append(i + 1)
        if bos:
            return [_k(ad, False, "boş sayfa: %s" % ", ".join(map(str, bos[:10])))]
        if sayfa_araligi and not (sayfa_araligi[0] <= n <= sayfa_araligi[1]):
            return [_k(ad, False, "%d sayfa; istenen %d–%d" % (n, sayfa_araligi[0], sayfa_araligi[1]))]
        return [_k(ad, True, "%d sayfa, açılıyor" % n)]
    except Exception as e:      # noqa: BLE001
        return [_k(ad, False, "açılamadı: %s" % str(e)[:200])]


def word(p):
    ad = "Word «%s»" % Path(p).name
    try:
        import docx      # noqa: F401
    except ImportError:
        return []
    t = _docx_metni(p)
    if not t and Path(p).stat().st_size > 0:
        try:
            import docx
            docx.Document(str(p))
        except Exception as e:      # noqa: BLE001
            return [_k(ad, False, "açılamadı: %s" % str(e)[:200])]
    m = YER_TUTUCU.search(t)
    if m:
        return [_k(ad, False, "doldurulmamış yer tutucu: «%s»" % m.group(0)[:60])]
    if not t.strip():
        return [_k(ad, False, "belge boş")]
    return [_k(ad, True, "açılıyor, %d karakter, yer tutucu yok" % len(t))]


HATA_HUCRE = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!")


def excel(p):
    ad = "Excel «%s»" % Path(p).name
    try:
        import openpyxl
    except ImportError:
        return []
    try:
        wb = openpyxl.load_workbook(str(p), data_only=True, read_only=True)
    except Exception as e:      # noqa: BLE001
        return [_k(ad, False, "açılamadı: %s" % str(e)[:200])]
    hatalar, dolu = [], 0
    try:
        for ws in wb.worksheets:
            for satir in ws.iter_rows(values_only=True):
                for v in satir:
                    if v is None:
                        continue
                    dolu += 1
                    if isinstance(v, str) and v.strip() in HATA_HUCRE:
                        hatalar.append("%s: %s" % (ws.title, v.strip()))
                if len(hatalar) > 5:
                    break
    finally:
        wb.close()
    if hatalar:
        return [_k(ad, False, "hata hücresi: %s" % "; ".join(hatalar[:5]))]
    if not dolu:
        return [_k(ad, False, "tablo boş")]
    return [_k(ad, True, "açılıyor, %d dolu hücre, hata hücresi yok" % dolu)]


# ------------------------------------------------------------------ video / ses
def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:      # noqa: BLE001
        import shutil
        return shutil.which("ffmpeg") or ""


def _sure_sn(metin):
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", metin)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None


def medya(p):
    ff = _ffmpeg()
    if not ff:
        return []
    u = Path(p).suffix.lower()
    ad = ("Video «%s»" if u in VIDEO else "Ses «%s»") % Path(p).name
    filtre = []
    if u in VIDEO:
        filtre += ["-vf", "blackdetect=d=0.5:pix_th=0.10"]
    filtre += ["-af", "silencedetect=n=-50dB:d=2"]
    try:
        r = subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(p)] + filtre + ["-f", "null", "-"], capture_output=True, timeout=600,
                           creationflags=CREATE_NO_WINDOW if ayar.WINDOWS else 0)
    except subprocess.TimeoutExpired:
        return [_k(ad, True, "çok uzun; tam çözme 10 dk'da bitmedi (atlandı)")]
    except OSError:
        return []
    e = r.stderr.decode("utf-8", "replace")
    sure = _sure_sn(e)
    if r.returncode != 0 or sure is None:
        return [_k(ad, False, "çözülemedi: %s" % e.strip().splitlines()[-1][:200] if e.strip() else "çözülemedi")]
    if sure <= 0.05:
        return [_k(ad, False, "süre 0")]
    if u in VIDEO and not re.search(r"Stream #\S+.*Video:", e):
        return [_k(ad, False, "görüntü akışı yok")]
    hatali = [x for x in e.splitlines() if re.search(r"(?i)error while decoding|corrupt|invalid data", x)]
    if hatali:
        return [_k(ad, False, "çözme hatası: %s" % hatali[0][:200])]
    siyah = sum(float(m.group(1)) for m in re.finditer(r"black_duration:(\d+(?:\.\d+)?)", e))
    sessiz = sum(float(m.group(1)) for m in re.finditer(r"silence_duration:\s*(\d+(?:\.\d+)?)", e))
    ses_var = bool(re.search(r"Stream #\S+.*Audio:", e))
    if u in VIDEO and siyah >= sure * 0.95:
        return [_k(ad, False, "baştan sona siyah")]
    if u in SES and sessiz >= sure * 0.95:
        return [_k(ad, False, "baştan sona sessiz")]
    not_ = "%.1f sn%s%s%s" % (sure, ", ses var" if ses_var else ", ses yok", ", siyah %.1f sn" % siyah if siyah else "",
                               ", sessiz %.1f sn" % sessiz if sessiz else "")
    return [_k(ad, True, not_)]


# ------------------------------------------------------------------ araştırma: kaynak gerçekten açılmış mı
def _url_normal(u):
    u = u.rstrip(".,;:!?)»”'\"")
    try:
        s = urlsplit(u)
        return (s.netloc.lower().removeprefix("www."), s.path.rstrip("/"))
    except ValueError:
        return (u, "")


AD_ALANI = re.compile(r"(?i)https?://(www\.w3\.org/(\d{4}/|XML/|TR/|ns/)|schemas\.(openxmlformats|microsoft)\.|purl\.org/|(www\.)?schema\.org|ns\.adobe\.com|(www\.)?sitemaps\.org|localhost\b|127\.0\.0\.1)")


def kaynaklar(dosyalar, cevap, gezilen):
    """Çıktıda geçen her bağlantı bu işte gerçekten açılmış (ya da arama sonucu olarak görülmüş) olmalı. Uydurma kaynak → FAIL."""
    metin = cevap or ""
    for p in dosyalar:
        if Path(p).suffix.lower() in METIN_UZANTI:
            metin += "\n" + _metin_oku(p, 200_000)
        elif Path(p).suffix.lower() == ".docx":
            metin += "\n" + _docx_metni(p)
    # 2.5.7 (iş 61): SVG'nin ad alanı (http://www.w3.org/2000/svg) «açılmamış kaynak» sayılıp hazır uygulama 9 dakika boşuna düzeltiliyordu
    adresler = [u for u in dict.fromkeys(URL.findall(metin)) if not AD_ALANI.match(u)]
    if not adresler:
        return []
    gor = {_url_normal(u) for u in gezilen}
    alan = {a for a, _ in gor}
    uydurma = [u for u in adresler if _url_normal(u) not in gor and not (_url_normal(u)[1] in ("", "/") and _url_normal(u)[0] in alan)]
    if uydurma:
        return [_k("kaynak bağlantıları", False, "bu işte açılmamış bağlantı: %s" % ", ".join(uydurma[:5]))]
    return [_k("kaynak bağlantıları", True, "%d bağlantının hepsi bu işte açıldı" % len(adresler))]


def hepsi(dosyalar, cevap, istek, girdiler, son_bitis, gezilen):
    if not ayar.duzenek("tur_kontrolleri"):
        return yabanci_yazi(dosyalar, cevap, istek, girdiler)
    l = []
    l += bos_kesik(cevap, dosyalar, son_bitis)
    l += yabanci_yazi(dosyalar, cevap, istek, girdiler)
    l += tembellik(dosyalar, cevap)
    for p in dosyalar[:30]:
        u = Path(p).suffix.lower()
        try:
            if u == ".pdf":
                l += pdf(p)
            elif u == ".docx":
                l += word(p)
            elif u in (".xlsx", ".xlsm"):
                l += excel(p)
            elif u in VIDEO | SES:
                l += medya(p)
                if u in VIDEO and re.search(r"(?i)\b(?:reklam|tanıtım|animasyon|hareketli|kısa film|çizgi film|canlandır)\w*", istek or ""):
                    from .uzman import canli      # 2.8: yakınlaştırılmış tek resim «video» diye teslim edilmişti (iş 156)
                    o = canli.hareket(p)
                    if o:
                        l.append(_k("Hareket «%s»" % Path(p).name, not o["donuk"], "görüntüde gerçek hareket var (%.1f)" % o["alan"] if not o["donuk"] else
                                    "görüntü donuk: tek resim yakınlaştırılmış / kaydırılmış gibi (hareket %.2f; en az %.1f). Sahnede bir şeyler gerçekten hareket etmeli" % (o["alan"], canli.DURGUN)))
        except Exception as e:      # noqa: BLE001 — kontrolün kendisi bozulursa iş «kaldı» sayılmaz
            log.warning("kontrol çalışmadı %s: %s", p, e)
    try:      # 2.2: uzman denetçileri — yeniden hesaplama, tarayıcıda deneme, su geçirmezlik, betik sözdizimi
        from . import uzman
        l += [_k(*x) for x in uzman.kontroller(dosyalar)]
    except Exception as e:      # noqa: BLE001
        log.warning("uzman denetimi çalışmadı: %s", e)
    if gezilen is not None:
        l += kaynaklar(dosyalar, cevap, gezilen)
    return l
