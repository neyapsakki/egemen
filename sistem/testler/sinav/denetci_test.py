"""Kabul sınavı denetçileri: doğru çözüm GEÇER, yanlış çözüm KALIR (modelsiz)."""
import csv, json, os, sys, tempfile, zipfile, subprocess, math, shutil
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
(K / "ayar.json").write_text(json.dumps({"medya": {"whisper": "/tmp/model/faster-whisper-large-v3-turbo"}}))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import sinav_ek as S, ayar, medya, araclar as A
ayar.klasorleri_hazirla()
G = {g["ad"]: g for g in S.GOREVLER_EK}
hata = []
def dene(ad, dogru, yanlis):
    for tur, f, bek in (("doğru", dogru, True), ("yanlış", yanlis, False)):
        kl = Path(tempfile.mkdtemp(dir=K)); G[ad]["hazirla"](kl); f(kl)
        try: ok, n = G[ad]["denetle"](kl, "")
        except Exception as e: ok, n = "HATA", repr(e)
        sonuc = ok is bek
        print(("✔ " if sonuc else "✘ ") + "%s / %s çözüm → %s  (%s)" % (ad, tur, ok, str(n)[:110]))
        sonuc or hata.append(ad + "/" + tur)
yaz = lambda kl, m, ad="cevap.txt": (kl / ad).write_text(m, encoding="utf-8")
dene("ocr-fatura", lambda kl: yaz(kl, "Fatura: UN-2026-0932, Toplam: 41.120,00"), lambda kl: yaz(kl, "Fatura: UN-2026-0932, Toplam: 38.000,00"))
dene("taranmis-pdf", lambda kl: yaz(kl, "2000"), lambda kl: yaz(kl, "1250"))
def word(kl, bozuk=False):
    import docx
    d = docx.Document(); d.add_heading("Haftalık Üretim Raporu", 0 if not bozuk else 1)
    t = d.add_table(rows=1, cols=3); t.rows[0].cells[0].text = "gün"
    for g, e, f in S._URETIM[: 2 if bozuk else 3]:
        c = t.add_row().cells; c[0].text, c[1].text, c[2].text = g, str(e), str(f)
    d.add_paragraph("Toplam 3.625 ekmek üretildi."); d.save(kl / "rapor.docx")
dene("word-rapor", word, lambda kl: word(kl, True))
def excel(kl, formul=True, yanlis=False):
    import openpyxl
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Özet"; v = wb.create_sheet("Veri")
    for r in S._SIPARIS: v.append(list(r))
    ws.append(["Müşteri", "Toplam"])
    for i, m in enumerate(["ÖRNEK Market", "ÖRNEK Kafe", "ÖRNEK Okul"], 2):
        ws.cell(i, 1, m); ws.cell(i, 2, '=SUMPRODUCT((Veri!A1:A5=A%d)*Veri!C1:C5*Veri!D1:D5)%s' % (i, "+1" if yanlis else "") if formul else 999)
    wb.save(kl / "ozet.xlsx")
dene("excel-ozet", excel, lambda kl: excel(kl, yanlis=True))
def pptx_(kl, b=("Aralık Özeti", "Üretim", "Satış")):
    from pptx import Presentation
    p = Presentation()
    for t, m in zip(b, ["", "Toplam 3.625 ekmek", "Satışlar %12 arttı"]):
        s = p.slides.add_slide(p.slide_layouts[1]); s.shapes.title.text = t; s.placeholders[1].text = m
    p.save(kl / "sunum.pptx")
dene("pptx-sunum", pptx_, lambda kl: pptx_(kl, ("Aralık Özeti", "Satış", "Üretim")))
def birles(kl, sira="abc"):
    from pypdf import PdfWriter
    w = PdfWriter()
    for x in sira: w.append(str(kl / ("%s.pdf" % x)))
    w.write(str(kl / "tum.pdf"))
dene("pdf-birlestir", birles, lambda kl: birles(kl, "acb"))
dene("csv-temizle", lambda kl: yaz(kl, "urun,fiyat\nEkmek,7.50\nPide,12.00\nSimit,6.00\n", "temiz.csv"),
     lambda kl: yaz(kl, "urun,fiyat\nEkmek,7.50\nPide,12.00\nEkmek,7.50\nsimit,6\n", "temiz.csv"))
def gunluk(kl, kay=0):
    d = {}
    for x in json.loads((kl / "satislar.json").read_text()): d[x["tarih"]] = d.get(x["tarih"], 0) + x["tutar"]
    yaz(kl, "tarih,toplam\n" + "".join("%s,%.2f\n" % (k, v + kay) for k, v in sorted(d.items())), "gunluk.csv")
dene("json-gunluk", gunluk, lambda kl: gunluk(kl, 1))
def git_(kl):
    o = subprocess.run(["git", "log", "-S", "un_cuval=950", "--format=%s"], cwd=kl / "fiyatlar", capture_output=True, text=True).stdout.strip().splitlines()
    yaz(kl, o[-1])
dene("git-gecmis", git_, lambda kl: yaz(kl, "yazım düzeltme"))
DUZ = '''import sys
def ortalama(l):
    return sum(l) / len(l)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for s in open(sys.argv[1], encoding="utf-8").read().splitlines():
        if not s.strip(): continue
        ad, *puan = s.split(";")
        print(ad, round(ortalama([float(x) for x in puan]), 1) if puan else "puan yok")
'''
dene("python-hata-ayikla", lambda kl: yaz(kl, DUZ, "ortalama.py"), lambda kl: yaz(kl, DUZ.replace(', encoding="utf-8").read()', ', encoding="latin-1").read()'), "ortalama.py"))
def zam(kl, yuvar=math.ceil):
    r = list(csv.reader(open(kl / "fiyat.csv", encoding="utf-8")))[1:]
    yaz(kl, "urun,fiyat\n" + "".join("%s,%.2f\n" % (a, yuvar(round(float(f) * 1.12 * 4, 6)) / 4) for a, f in r), "yeni_fiyat.csv")
dene("zam-hesabi", zam, lambda kl: zam(kl, round))
dene("resim-fiyat", lambda kl: yaz(kl, "Ekmek 250 g: 7,50\nTam buğday: 11,25\nSimit: 6,00"), lambda kl: yaz(kl, "Ekmek: 7,50\nSimit: 6,00"))
def yedek(kl, tmp=False):
    with zipfile.ZipFile(kl / "yedek.zip", "w") as z:
        for p in (kl / "Belgeler").rglob("*"):
            if p.is_file() and (tmp or p.suffix != ".tmp"): z.write(p, p.relative_to(kl))
dene("yedek-zip", yedek, lambda kl: yedek(kl, True))
dene("buyuk-dosyalar", lambda kl: yaz(kl, "kamera.mp4 8.6 MB\nyedek.zip 7.2 MB\nvitrin.jpg 3.1 MB"), lambda kl: yaz(kl, "kamera.mp4\nyedek.zip\nsunum.pptx"))
# medya: gerçek seslendirme + video hazırlığı
if S._medya_var():
    def ses(kl, m="Değerli müşterilerimiz, yarın bakım nedeniyle fırınımız kapalı olacaktır."):
        b = A.Baglam("s", kl, olay=lambda *a, **k: False); medya.seslendir(b, m, "duyuru")
    dene("seslendir", ses, lambda kl: ses(kl, "Bugün açığız."))
    dene("video-anlat", lambda kl: yaz(kl, "50 çuval un, fırın sabah 6'da yakılacak, ilk teslimat ÖRNEK Market."), lambda kl: yaz(kl, "40 çuval un, saat 7, Örnek Kafe"))
    kl = sorted(K.glob("tmp*"))[-1]
    print("   video:", (kl / "toplanti.mp4").exists(), round(medya.sure_sn(kl / "toplanti.mp4"), 1), "sn; sahne:", medya.sahne_anlari(kl / "toplanti.mp4", 15),
          "OCR:", medya.ocr(sorted((kl).glob("*.mp4"))[0]) if False else "")
else:
    print("(medya yok, atlandı)")
print("SONUÇ:", "HATASIZ" if not hata else hata)
