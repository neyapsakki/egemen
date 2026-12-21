import os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import medya, araclar as A, ayar
from PIL import Image, ImageDraw, ImageFont
ayar.klasorleri_hazirla()
b = A.Baglam("o1", K / "isler" / "o1", olay=lambda m, t="adim": False)
hata = []
def ok(k, ad, ek=""):
    print(("✔ " if k else "✘ ") + ad + ("" if k else " " + str(ek)[:300])); (not k) and hata.append(ad)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 44)
im = Image.new("RGB", (1240, 900), "white"); d = ImageDraw.Draw(im)
for i, s in enumerate(["ÖRNEK FIRIN LTD. ŞTİ.", "FATURA No: A-2026-0147", "Ekmek 250 g   x 120   1.800,00", "Çörek          x 40     500,00",
                       "GENEL TOPLAM: 2.300,00 TL"]):
    d.text((60, 80 + i * 140), s, font=f, fill="black")
im.save(b.calisma / "fatura.png"); im.save(b.calisma / "tarama.pdf")
r = A.dosya_oku(b, "fatura.png")
ok("FATURA No: A-2026-0147" in r and "2.300,00" in r and "ŞT" in r, "resim (fatura) yazıları harfi harfine", r)
lines = r.splitlines()
ok(lines.index([x for x in lines if "FATURA" in x][0]) < lines.index([x for x in lines if "GENEL" in x][0]), "satır sırası korunur")
r = A.dosya_oku(b, "tarama.pdf")
ok("taranmış sayfa" in r and "GENEL TOPLAM: 2.300,00" in r, "taranmış PDF OCR ile okundu", r)
medya.goz_var = lambda: False
r = medya.resme_bak(b, None, str(b.calisma / "fatura.png"))
ok("görme modeli yok" in r and "A-2026-0147" in r, "göz yokken resme_bak yalnız yazıyı verir", r)
print("SONUÇ:", "HATASIZ" if not hata else hata)
