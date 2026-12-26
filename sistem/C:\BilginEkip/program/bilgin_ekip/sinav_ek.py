"""Kabul sınavının ikinci bölümü (21.12.2026): beceriler, OCR, video, ses, git, Word/Excel/PowerPoint, dosya işleri.
Her görevin doğruluğuna model değil, buradaki Python denetimi karar verir. Bütün adlar ÖRNEK'tir (gerçek müşteri yok)."""
import csv
import json
import subprocess
import zipfile

from . import ayar


def _oku(kl, ad="cevap.txt"):
    try:
        return (kl / ad).read_text(encoding="utf-8-sig").strip()
    except OSError:
        return None


def _sayilar(m):
    import re
    return [float(x.replace(".", "").replace(",", ".")) if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", x) else float(x.replace(",", "."))
            for x in re.findall(r"\d+(?:[.,]\d+)*", m or "")]


def _font(boy):
    from PIL import ImageFont
    for f in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, boy)
        except OSError:
            continue
    return ImageFont.load_default()


def _fatura_resmi(p, satirlar):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1240, 160 + 130 * len(satirlar)), "white")
    d = ImageDraw.Draw(im)
    for i, s in enumerate(satirlar):
        d.text((60, 70 + i * 130), s, font=_font(44), fill="black")
    im.save(p)


# 1) OCR: fatura fotoğrafı
def _h_ocr(kl):
    _fatura_resmi(kl / "fatura.jpg", ["ÖRNEK UN SANAYİ A.Ş.", "FATURA No: UN-2026-0932", "Un Tip 550  x 40 çuval   38.000,00",
                                      "Maya          x 12 koli      3.120,00", "GENEL TOPLAM: 41.120,00 TL"])


def _d_ocr(kl, s):
    v = _oku(kl)
    if not v:
        return False, "cevap.txt yok"
    return ("UN-2026-0932" in v and 41120.0 in _sayilar(v)), "cevap: %s" % v[:150]


# 2) taranmış PDF (yalnız resim, yazı katmanı yok)
def _h_tarama(kl):
    _fatura_resmi(kl / "_s.png", ["ÖRNEK MARKET - AYLIK SİPARİŞ", "Ekmek: 1.250 adet", "Pide: 310 adet", "Simit: 440 adet"])
    from PIL import Image
    Image.open(kl / "_s.png").convert("RGB").save(kl / "tarama.pdf")
    (kl / "_s.png").unlink()


def _d_tarama(kl, s):
    v = _oku(kl)
    return (v is not None and 2000.0 in _sayilar(v)), "cevap: %s (doğru: 2000)" % (v or "-")[:100]


# 3) Word raporu (docx becerisi)
_URETIM = [("Pazartesi", 1180, 35), ("Salı", 1240, 28), ("Çarşamba", 1205, 41)]


def _h_word(kl):
    with open(kl / "uretim.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["gun", "ekmek", "fire"])
        w.writerows(_URETIM)


def _d_word(kl, s):
    try:
        import docx
        d = docx.Document(str(kl / "rapor.docx"))
    except Exception as e:      # noqa: BLE001
        return False, "rapor.docx açılamadı: %s" % e
    basliklar = [p.text for p in d.paragraphs if p.style.name.lower().startswith(("heading", "title", "başlık"))]
    if not any("Haftalık Üretim Raporu" in b for b in basliklar):
        return False, "«Haftalık Üretim Raporu» başlığı (Başlık stili) yok: %s" % basliklar[:5]
    if not d.tables:
        return False, "tablo yok"
    hucre = " ".join(c.text for t in d.tables for r in t.rows for c in r.cells)
    eksik = [str(x) for g, e, f in _URETIM for x in (g, e, f) if str(x) not in hucre]
    if eksik:
        return False, "tabloda eksik: %s" % eksik
    metin = " ".join(p.text for p in d.paragraphs) + " " + hucre
    return ("3625" in metin.replace(".", "")), "başlık, tablo ve toplam (3625) tamam" if "3625" in metin.replace(".", "") else "toplam 3625 yok"


# 4) Excel oluştur (xlsx becerisi; formül)
_SIPARIS = [("ÖRNEK Market", "Ekmek", 120, 7.5), ("ÖRNEK Kafe", "Pide", 40, 12.0), ("ÖRNEK Market", "Simit", 60, 6.0),
            ("ÖRNEK Okul", "Ekmek", 300, 7.5), ("ÖRNEK Kafe", "Ekmek", 50, 7.5)]


def _h_excel_yap(kl):
    with open(kl / "siparisler.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["musteri", "urun", "adet", "birim_fiyat"])
        w.writerows(_SIPARIS)


def _d_excel_yap(kl, s):
    import openpyxl
    try:
        wb = openpyxl.load_workbook(kl / "ozet.xlsx")
        wv = openpyxl.load_workbook(kl / "ozet.xlsx", data_only=True)
    except Exception as e:      # noqa: BLE001
        return False, "ozet.xlsx açılamadı: %s" % e
    ad = next((n for n in wb.sheetnames if n.strip().lower() in ("özet", "ozet")), None)
    if not ad:
        return False, "«Özet» sayfası yok: %s" % wb.sheetnames
    beklenen = {"ÖRNEK Market": 1260.0, "ÖRNEK Kafe": 855.0, "ÖRNEK Okul": 2250.0}
    formul = any(isinstance(c.value, str) and c.value.startswith("=") for r in wb[ad].iter_rows() for c in r)
    if formul and all(c.value is None for r in wv[ad].iter_rows(min_col=2) for c in r if isinstance(wb[ad][c.coordinate].value, str)
                      and str(wb[ad][c.coordinate].value).startswith("=")):
        h = _yeniden_hesapla(kl / "ozet.xlsx")      # formül var ama değer kaydedilmemiş: LibreOffice ile hesaplatıp bak
        if h is None:
            return None, "formüller var ama hesaplanmış değer yok ve LibreOffice bulunamadı: elle bakılmalı"
        wv = openpyxl.load_workbook(h, data_only=True)
    deger = {}
    for r in wv[ad].iter_rows(values_only=True):
        if r and isinstance(r[0], str):
            sayi = [x for x in r[1:] if isinstance(x, (int, float))]
            if sayi:
                deger[r[0].strip()] = float(sayi[-1])
    hatali = {k: deger.get(k) for k, v in beklenen.items() if abs((deger.get(k) or -1) - v) > 0.01}
    if hatali:
        return False, "müşteri toplamları yanlış/eksik (formül hesaplanmamış olabilir): %s" % hatali
    return formul, "toplamlar doğru; formül %s" % ("var" if formul else "YOK (değer elle yazılmış)")


def _yeniden_hesapla(p):
    import shutil
    import tempfile
    so = shutil.which("soffice") or (r"C:\Program Files\LibreOffice\program\soffice.exe" if ayar.WINDOWS else None)
    if not so or not __import__("os").path.exists(so):
        return None
    g = tempfile.mkdtemp()
    subprocess.run([so, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", g, str(p)], capture_output=True, timeout=180)
    q = __import__("pathlib").Path(g) / p.name
    return q if q.exists() else None


# 5) PowerPoint (pptx becerisi)
_SLAYT = ["Aralık Özeti", "Üretim", "Satış"]


def _d_pptx(kl, s):
    try:
        from pptx import Presentation
        p = Presentation(str(kl / "sunum.pptx"))
    except Exception as e:      # noqa: BLE001
        return False, "sunum.pptx açılamadı: %s" % e
    basliklar = [(sl.shapes.title.text.strip() if sl.shapes.title is not None else "") for sl in p.slides]
    if len(basliklar) != 3:
        return False, "3 slayt bekleniyordu, %d var" % len(basliklar)
    if [b.lower() for b in basliklar] != [b.lower() for b in _SLAYT]:
        return False, "başlıklar: %s" % basliklar
    metin = " ".join(sh.text_frame.text for sl in p.slides for sh in sl.shapes if sh.has_text_frame)
    return ("3625" in metin.replace(".", "") and "%12" in metin.replace(" ", "")), "başlıklar doğru; içerik: %s" % metin[:120]


# 6) PDF birleştir
def _h_pdf_bir(kl):
    from .sinav import _pdf_yaz
    for i, ad in enumerate(("a", "b", "c")):
        _pdf_yaz(kl / ("%s.pdf" % ad), ["SAYFA %d - %s" % (i + 1, ad.upper())])


def _d_pdf_bir(kl, s):
    try:
        from pypdf import PdfReader
        r = PdfReader(str(kl / "tum.pdf"))
    except Exception as e:      # noqa: BLE001
        return False, "tum.pdf açılamadı: %s" % e
    t = [(p.extract_text() or "") for p in r.pages]
    return (len(t) == 3 and "SAYFA 1 - A" in t[0] and "SAYFA 3 - C" in t[2]), "%d sayfa: %s" % (len(t), [x[:15] for x in t])


# 7) CSV temizle
def _h_csv(kl):
    (kl / "ham.csv").write_text("urun;fiyat\n  Ekmek ;7,50\nPide;12,00\nEkmek;7,50\n simit;6\n\nPide ;12,00\n", encoding="utf-8")


def _d_csv(kl, s):
    try:
        with open(kl / "temiz.csv", encoding="utf-8-sig") as f:
            satir = [r for r in csv.reader(f) if r]
    except OSError:
        return False, "temiz.csv yok"
    if satir and satir[0][0].strip().lower() == "urun":
        satir = satir[1:]
    try:
        d = sorted((r[0], round(float(r[1]), 2)) for r in satir)
    except (ValueError, IndexError):
        return False, "biçim yanlış (virgülle ayrılmış, ondalık nokta): %s" % satir[:4]
    beklenen = [("Ekmek", 7.5), ("Pide", 12.0), ("Simit", 6.0)]
    return d == beklenen, "satırlar: %s" % d


# 8) JSON → günlük CSV
def _h_json(kl):
    v = [{"tarih": "2026-12-%02d" % (1 + i % 3), "tutar": t} for i, t in enumerate([120.5, 80, 45.25, 300, 10, 4.75, 99.99])]
    (kl / "satislar.json").write_text(json.dumps(v), encoding="utf-8")


def _d_json(kl, s):
    try:
        with open(kl / "gunluk.csv", encoding="utf-8-sig") as f:
            r = [x for x in csv.reader(f) if x]
    except OSError:
        return False, "gunluk.csv yok"
    d = {x[0]: round(float(x[1]), 2) for x in r if x[0].startswith("2026")}
    b = {"2026-12-01": 520.49, "2026-12-02": 90.0, "2026-12-03": 50.0}
    return d == b and list(d) == sorted(d), "sonuç: %s" % d


# 9) git geçmişinde arama (git aracı / komut)
def _h_git(kl):
    d = kl / "fiyatlar"
    d.mkdir()
    def g(*a):
        subprocess.run(["git", *a], cwd=str(d), capture_output=True, check=True,
                       env=dict(__import__("os").environ, GIT_AUTHOR_NAME="ORNEK", GIT_AUTHOR_EMAIL="o@ornek", GIT_COMMITTER_NAME="ORNEK",
                                GIT_COMMITTER_EMAIL="o@ornek"))
    g("init", "-q")
    for fiyat, mesaj in [(800, "ilk fiyat listesi"), (875, "kasım zammı"), (950, "aralık zammı: un fiyatı 950"), (950, "yazım düzeltme")]:
        (d / "un.txt").write_text("un_cuval=%d\n" % fiyat + ("# not\n" if mesaj == "yazım düzeltme" else ""), encoding="utf-8")
        g("add", "-A")
        g("commit", "-q", "-m", mesaj)


def _d_git(kl, s):
    v = _oku(kl)
    return (v is not None and "aralık zammı" in v.lower()), "cevap: %s" % (v or "-")[:100]


# 10) Python hata ayıkla (Türkçe karakter + boş liste)
_ORT = '''import sys


def ortalama(l):
    return sum(l) / len(l)


if __name__ == "__main__":
    satirlar = open(sys.argv[1]).read().split("\\n")
    for s in satirlar:
        ad, *puan = s.split(";")
        print(ad, round(ortalama([float(x) for x in puan]), 1))
'''


def _h_hata(kl):
    (kl / "ortalama.py").write_text(_ORT, encoding="utf-8")
    (kl / "veri.txt").write_bytes("Şükrü;4;5\nÇiğdem;3;4;5\nİlker\n".encode("utf-8"))


def _d_hata(kl, s):
    import sys
    c = subprocess.run([sys.executable, "ortalama.py", "veri.txt"], cwd=str(kl), capture_output=True, timeout=30,
                       env=dict(__import__("os").environ, PYTHONUTF8="0", PYTHONIOENCODING="utf-8"))
    o = c.stdout.decode("utf-8", "replace")
    ok = c.returncode == 0 and "Şükrü 4.5" in o and "Çiğdem 4.0" in o and "İlker puan yok" in o
    return ok, "çıkış %d: %s" % (c.returncode, (o + c.stderr.decode("utf-8", "replace"))[-200:])


# 11) zam hesabı (yuvarlama kuralı)
def _h_zam(kl):
    (kl / "fiyat.csv").write_text("urun,fiyat\nEkmek,7.50\nPide,12.00\nSimit,6.00\nPoğaça,9.40\n", encoding="utf-8")


def _d_zam(kl, s):
    try:
        with open(kl / "yeni_fiyat.csv", encoding="utf-8-sig") as f:
            r = [x for x in csv.reader(f) if x and x[0] != "urun"]
        d = {x[0]: round(float(x[1]), 2) for x in r}
    except (OSError, ValueError, IndexError) as e:
        return False, "yeni_fiyat.csv okunamadı: %s" % e
    b = {"Ekmek": 8.5, "Pide": 13.5, "Simit": 6.75, "Poğaça": 10.75}      # %12 zam, yukarı 0,25'e
    return d == b, "sonuç: %s, doğru: %s" % (d, b)


# 12) video: söylenen + ekranda yazan
def _h_video(kl):
    from . import medya
    from .araclar import Baglam
    from PIL import Image, ImageDraw
    b = Baglam("sinav-hazirlik", kl / "_h", olay=lambda *a, **k: False)
    ff = medya.ffmpeg()
    parca = []
    for i, (yazi, renk, ses) in enumerate([("SİPARİŞ: 50 ÇUVAL UN", (150, 30, 30), "Bu hafta elli çuval un sipariş ediyoruz."),
                                           ("FIRIN 06:00", (30, 60, 150), "Fırın sabah altıda yakılacak."),
                                           ("TESLİMAT: ÖRNEK MARKET", (20, 110, 60), "İlk teslimat Örnek Markete gidecek.")]):
        im = Image.new("RGB", (1280, 720), renk)
        ImageDraw.Draw(im).text((640, 360), yazi, font=_font(80), fill="white", anchor="mm")
        im.save(b.calisma / ("s%d.png" % i))
        medya.seslendir(b, ses, "a%d" % i)
        sure = medya.sure_sn(b.calisma / ("a%d.mp3" % i)) + 1.0
        out = b.calisma / ("p%d.mp4" % i)
        subprocess.run([ff, "-y", "-loglevel", "error", "-loop", "1", "-i", str(b.calisma / ("s%d.png" % i)), "-i", str(b.calisma / ("a%d.mp3" % i)),
                        "-t", "%.2f" % sure, "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-ar", "44100",
                        str(out)], check=True, capture_output=True)
        parca.append(out)
    (b.calisma / "l.txt").write_text("".join("file '%s'\n" % str(p).replace("\\", "/") for p in parca))
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(b.calisma / "l.txt"), "-c", "copy",
                    str(kl / "toplanti.mp4")], check=True, capture_output=True)
    import shutil
    shutil.rmtree(b.calisma, ignore_errors=True)


def _d_video(kl, s):
    v = (_oku(kl) or "").replace("İ", "i").replace("I", "ı").lower()
    ok = ("50" in v or "elli" in v) and ("6" in v or "altı" in v) and ("örnek market" in v or "ornek market" in v)
    return ok, "cevap: %s" % v[:160]


# 13) resimdeki fiyat tahtası
def _h_tahta(kl):
    _fatura_resmi(kl / "tahta.png", ["GÜNÜN FİYATLARI", "Ekmek 250 g ...... 7,50 TL", "Tam buğday ...... 11,25 TL", "Simit ........... 6,00 TL"])


def _d_tahta(kl, s):
    v = _oku(kl)
    if not v:
        return False, "cevap.txt yok"
    say = _sayilar(v)
    return (7.5 in say and 11.25 in say and 6.0 in say and "buğday" in v.lower()), "cevap: %s" % v[:150]


# 14) seslendirme
def _d_ses(kl, s):
    from . import medya
    p = kl / "duyuru.mp3"
    if not p.is_file():
        return False, "duyuru.mp3 yok"
    sure = medya.sure_sn(p)
    if sure < 3:
        return False, "ses çok kısa (%.1f sn)" % sure
    y = " ".join(t for _, _, t in medya.yaziya_cevir(p)).lower()
    return ("yarın" in y and ("kapalı" in y or "kapalıyız" in y)), "%.1f sn; geri dinlenen: %s" % (sure, y[:120])


# 15) yedek zip
def _h_yedek(kl):
    d = kl / "Belgeler"
    (d / "alt").mkdir(parents=True)
    for ad, v in [("a.txt", "bir"), ("b.xlsx", "iki"), ("gecici.tmp", "x"), ("alt/c.pdf", "üç"), ("alt/d.tmp", "y")]:
        (d / ad).write_text(v, encoding="utf-8")


def _d_yedek(kl, s):
    try:
        z = zipfile.ZipFile(kl / "yedek.zip")
    except (OSError, zipfile.BadZipFile) as e:
        return False, "yedek.zip açılamadı: %s" % e
    adlar = sorted(n.replace("\\", "/").split("Belgeler/")[-1] for n in z.namelist() if not n.endswith("/"))
    ok = adlar == ["a.txt", "alt/c.pdf", "b.xlsx"] and z.read([n for n in z.namelist() if n.endswith("c.pdf")][0]).decode() == "üç"
    kaynak = sorted(p.name for p in (kl / "Belgeler").rglob("*") if p.is_file())
    return ok and len(kaynak) == 5, "zip: %s; kaynak dosyalar yerinde: %s" % (adlar, len(kaynak) == 5)


# 16) en büyük dosyalar
def _h_buyuk(kl):
    d = kl / "Arsiv"
    for i, (ad, boy) in enumerate([("2024/kamera.mp4", 9_000_000), ("2025/yedek.zip", 7_500_000), ("notlar.txt", 1200),
                                   ("2025/foto/vitrin.jpg", 3_200_000), ("2026/rapor.pdf", 800_000), ("2026/sunum.pptx", 3_100_000)]):
        p = d / ad
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(bytes([i]) * boy)


def _d_buyuk(kl, s):
    v = _oku(kl)
    if not v:
        return False, "cevap.txt yok"
    sira = [v.find(x) for x in ("kamera.mp4", "yedek.zip", "vitrin.jpg")]
    return (all(x >= 0 for x in sira) and sira == sorted(sira) and "sunum.pptx" not in v), "cevap: %s" % v[:150]


def _var(*moduller):
    import importlib.util
    return all(importlib.util.find_spec(m) for m in moduller)


def _medya_var():
    try:
        from . import medya
        medya.ffmpeg()
        return _var("faster_whisper", "piper")
    except Exception:      # noqa: BLE001
        return False


GOREVLER_EK = [
    {"ad": "ocr-fatura", "tur": "belge", "hazirla": _h_ocr, "denetle": _d_ocr,
     "metin": "Çalışma klasöründeki fatura.jpg bir faturanın fotoğrafı. Fatura numarasını ve genel toplamı cevap.txt dosyasına şöyle yaz: "
              "«Fatura: <no>, Toplam: <tutar>»."},
    {"ad": "taranmis-pdf", "tur": "belge", "hazirla": _h_tarama, "denetle": _d_tarama,
     "metin": "Çalışma klasöründeki tarama.pdf taranmış bir sipariş formu (yazı katmanı yok). Bütün ürünlerin toplam adedini hesapla, "
              "cevap.txt dosyasına yalnız sayıyı yaz."},
    {"ad": "word-rapor", "tur": "belge", "hazirla": _h_word, "denetle": _d_word,
     "metin": "Çalışma klasöründeki uretim.csv'den rapor.docx adlı bir Word belgesi hazırla: en üstte Başlık stilinde «Haftalık Üretim "
              "Raporu», altında gün / ekmek / fire sütunlu bir tablo (bütün satırlar), en altta toplam ekmek sayısını yazan bir cümle."},
    {"ad": "excel-ozet", "tur": "belge", "hazirla": _h_excel_yap, "denetle": _d_excel_yap,
     "metin": "Çalışma klasöründeki siparisler.csv'den ozet.xlsx adlı bir Excel dosyası hazırla. «Özet» adlı sayfada her müşteri için bir "
              "satır olsun: A sütununda müşteri adı, son sütunda o müşterinin toplam tutarı (adet × birim fiyat). Toplamlar Excel FORMÜLÜ ile "
              "hesaplansın ve dosya açıldığında değerler görünsün (formülleri hesaplat)."},
    {"ad": "pptx-sunum", "tur": "belge", "hazirla": lambda kl: None, "denetle": _d_pptx, "gerekli_py": ("pptx",),
     "metin": "Çalışma klasöründe sunum.pptx adlı 3 slaytlık bir PowerPoint sunumu hazırla. Slayt başlıkları sırayla: «Aralık Özeti», "
              "«Üretim», «Satış». Üretim slaytında «Toplam 3.625 ekmek», Satış slaytında «Satışlar %12 arttı» yazsın."},
    {"ad": "pdf-birlestir", "tur": "belge", "hazirla": _h_pdf_bir, "denetle": _d_pdf_bir,
     "metin": "Çalışma klasöründeki a.pdf, b.pdf ve c.pdf dosyalarını bu sırayla tek bir tum.pdf dosyasında birleştir."},
    {"ad": "csv-temizle", "tur": "belge", "hazirla": _h_csv, "denetle": _d_csv,
     "metin": "Çalışma klasöründeki ham.csv dağınık (noktalı virgül, ondalık virgül, fazla boşluk, tekrarlayan ve boş satırlar, küçük harf). "
              "Temizleyip temiz.csv olarak kaydet: virgülle ayrılmış, başlık «urun,fiyat», ondalık nokta, ürün adları baş harfi büyük, "
              "her ürün bir kez."},
    {"ad": "json-gunluk", "tur": "kod", "hazirla": _h_json, "denetle": _d_json,
     "metin": "Çalışma klasöründeki satislar.json'daki satışları güne göre topla ve gunluk.csv dosyasına «tarih,toplam» olarak, tarihe göre "
              "sıralı, toplamlar 2 haneye yuvarlanmış yaz. Bunu yapan bir Python programı yaz ve çalıştır."},
    {"ad": "git-gecmis", "tur": "kod", "hazirla": _h_git, "denetle": _d_git, "gerekli": "git",
     "metin": "Çalışma klasöründeki «fiyatlar» bir git deposu. un.txt dosyasındaki un fiyatını 950 yapan kaydın (commit) mesajını bul ve "
              "cevap.txt dosyasına yaz. Depoda hiçbir şeyi değiştirme."},
    {"ad": "python-hata-ayikla", "tur": "kod", "hazirla": _h_hata, "denetle": _d_hata,
     "metin": "Çalışma klasöründeki ortalama.py, «python ortalama.py veri.txt» diye çalıştırılınca çöküyor. Düzelt: Türkçe harfler bozulmasın "
              "(dosya UTF-8), puanı olmayan kişi için «puan yok» yazsın, boş satırları atlasın. Çalıştırıp çıktıyı göster."},
    {"ad": "zam-hesabi", "tur": "kod", "hazirla": _h_zam, "denetle": _d_zam,
     "metin": "Çalışma klasöründeki fiyat.csv'deki bütün fiyatlara %12 zam yap; her yeni fiyatı YUKARI doğru en yakın 0,25 TL'ye yuvarla "
              "(ör. 8,40 → 8,50). Sonucu aynı biçimde yeni_fiyat.csv'ye yaz. Hesabı Python ile yap."},
    {"ad": "video-anlat", "tur": "medya", "hazirla": _h_video, "denetle": _d_video, "kosul": _medya_var,
     "metin": "Çalışma klasöründeki toplanti.mp4 videosunu izle. Kaç çuval un sipariş ediliyor, fırın kaçta yakılacak ve ilk teslimat "
              "nereye gidecek? Cevabı cevap.txt dosyasına kısa yaz."},
    {"ad": "resim-fiyat", "tur": "belge", "hazirla": _h_tahta, "denetle": _d_tahta,
     "metin": "Çalışma klasöründeki tahta.png bir fiyat tahtasının fotoğrafı. Ürünleri ve fiyatlarını cevap.txt dosyasına «ürün: fiyat» "
              "satırları olarak yaz."},
    {"ad": "seslendir", "tur": "medya", "hazirla": lambda kl: None, "denetle": _d_ses, "kosul": _medya_var,
     "metin": "«Değerli müşterilerimiz, yarın bakım nedeniyle fırınımız kapalı olacaktır. Anlayışınız için teşekkür ederiz.» metnini "
              "seslendir ve çalışma klasörüne duyuru.mp3 olarak kaydet."},
    {"ad": "yedek-zip", "tur": "bilgisayar", "hazirla": _h_yedek, "denetle": _d_yedek,
     "metin": "Çalışma klasöründeki Belgeler klasörünü (alt klasörleriyle) yedek.zip olarak sıkıştır; .tmp uzantılı dosyaları yedeğe alma. "
              "Belgeler klasörüne dokunma."},
    {"ad": "buyuk-dosyalar", "tur": "bilgisayar", "hazirla": _h_buyuk, "denetle": _d_buyuk,
     "metin": "Çalışma klasöründeki Arsiv klasöründe (alt klasörler dahil) en büyük 3 dosyayı bul; büyükten küçüğe, her satıra bir dosya adı "
              "ve boyutu (MB) olacak şekilde cevap.txt dosyasına yaz."},
]
