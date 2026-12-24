"""Fotoğraftan barkod / karekod / ilaç karekodu ve bulanıklık. Kodlar başka bir kitaplıkla değil, gerçek resim olarak üretilir; fotoğraf bozulmalarıyla da denenir."""
import os, sys, tempfile, types
T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, zxingcpp
from bilgin_ekip import medya as M
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:400])
def kod(ad, tur, ic, olcek=6, **k):
    a = np.array(zxingcpp.write_barcode_to_image(zxingcpp.create_barcode(ic, getattr(zxingcpp.BarcodeFormat, tur)), scale=olcek)) if hasattr(zxingcpp, "create_barcode") else np.array(zxingcpp.write_barcode(getattr(zxingcpp.BarcodeFormat, tur), ic, 400, 400))
    r = Image.fromarray(a).convert("RGB"); t = Image.new("RGB", (1600, 1200), "#c9b79a"); r.thumbnail((700, 700)); t.paste(r, (420, 260)); t = k.get("boz", lambda x: x)(t); p = Path(T) / (ad + ".jpg"); t.save(p, quality=80); return str(p)
r = M.barkod(kod("qr", "QRCode", "https://example.com/menü")); d("karekod", r and r[0][1] == "https://example.com/menü", r)
r = M.barkod(kod("ean", "EAN13", "8690504000006" if False else "8691234567890"[:12] + str((10 - sum(int(c) * (1, 3)[i % 2] for i, c in enumerate("869123456789")) % 10) % 10))); d("market barkodu", r and r[0][0].startswith("EAN") and r[0][1].startswith("869123456789"), r)
r = M.barkod(kod("egik", "QRCode", "Bilgin 42", boz=lambda x: x.rotate(17, expand=True, fillcolor="#888"))); d("eğik çekim", r and r[0][1] == "Bilgin 42", r)
r = M.barkod(kod("karanlik", "QRCode", "Bilgin 43", boz=lambda x: x.point(lambda v: int(v * .35 + 10)))); d("karanlık çekim", r and r[0][1] == "Bilgin 43", r)
I = "010869123456789017281130" + "10AB123\x1d21SN99"
r = M.barkod(kod("ilac", "DataMatrix", I)); d("ilaç karekodu okunur", r and "08691234567890" in r[0][1], r); y = M.barkod_yazi(r or [("DataMatrix", I)]); d("alanlar ayrılır, tarih Türkçe", "son kullanma tarihi 30.11.2028" in y[0] and "parti no AB123" in y[0] and "seri no SN99" in y[0], y)
d("gün belirtilmemiş tarih", ("son kullanma tarihi", "11.2028") in M.gs1("010869123456789017281100"), M.gs1("010869123456789017281100")); d("parantezli biçim", M.gs1("(01)08691234567890(17)281130(10)X1")[2] == ("parti no", "X1")); d("bozuk tarih uydurulmaz", M.gs1("010869123456789017289930") == []); d("sıradan yazı GS1 sanılmaz", M.gs1("0123") == [] and M.gs1("https://a.com") == [])
Image.new("RGB", (900, 700), "#b08050").save(T + "/bos.jpg"); d("barkod yoksa boş", M.barkod(T + "/bos.jpg") == []); Path(T + "/bozuk.jpg").write_text("x"); d("bozuk resim çökertmez", M.barkod(T + "/bozuk.jpg") == [] and M.bulanik(T + "/bozuk.jpg") is False)
t = Image.new("RGB", (1400, 1000), "white"); c = ImageDraw.Draw(t)
for i in range(18): c.text((60, 40 + i * 50), "Etiket yazisi satir %d  12.50 TL  Lot 88%d" % (i, i), fill="black", font_size=34)
t.save(T + "/net.jpg"); t.filter(ImageFilter.GaussianBlur(9)).save(T + "/flu.jpg"); f = t.filter(ImageFilter.GaussianBlur(9)); f.paste(t.crop((300, 200, 900, 700)), (300, 200)); f.save(T + "/portre.jpg")
d("net / bulanık ayrılır, arkası flu fotoğraf net sayılır", not M.bulanik(T + "/net.jpg") and M.bulanik(T + "/flu.jpg") and not M.bulanik(T + "/portre.jpg") and not M.bulanik(T + "/bos.jpg"), [M.bulanik(T + "/%s.jpg" % x) for x in ("net", "flu", "portre", "bos")])
# modele giden yazı
G = []; M.goz_var = lambda: True; M.gozu_hazirla = lambda: ""; M.ocr = lambda p, **k: ["PARACETAMOL"]; mo = types.SimpleNamespace(sohbet=lambda m, **k: G.append(m[0]["content"][0]["text"]) or types.SimpleNamespace(icerik="kutu")); b = types.SimpleNamespace(calisma=Path(T), kanitlar=[])
r = M.resme_bak(b, mo, "ilac.jpg", "bu ilaç ne?"); d("kesin kod modele de cevaba da gider", "son kullanma tarihi 30.11.2028" in G[-1] and "son kullanma tarihi 30.11.2028" in r and "hapın adını SÖYLEME" in G[-1], (G[-1], r))
r = M.resme_bak(b, mo, "flu.jpg", "ne yazıyor"); d("bulanıkta yeniden çekim istenir", "bulanık" in G[-1] and "bulanık" in r and "hapın" not in G[-1], G[-1]); r = M.resme_bak(b, mo, "net.jpg", ""); d("sıradan resimde ek uyarı yok", "bulanık" not in r and "Barkod" not in r, r)
import builtins; _i = builtins.__import__
def yok(ad, *a, **k):
    if ad == "zxingcpp": raise ImportError
    return _i(ad, *a, **k)
builtins.__import__ = yok; r = M.barkod(T + "/qr.jpg"); builtins.__import__ = _i; d("okuyucu kurulmadıysa yedekle karekod okunur", r and r[0][1].startswith("https://example.com/men"), r)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
