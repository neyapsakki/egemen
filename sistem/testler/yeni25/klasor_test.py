"""«İndirilenler klasöründe ne var»: söz → komut → kesin sayı."""
import os, sys, tempfile, time
T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T; os.environ.setdefault("DEPO_KOK", tempfile.mkdtemp()); B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); sys.path.insert(0, os.path.join(B, "../.."))
from pathlib import Path
from bilgin_ekip import masa as M
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:500])
K = Path(T) / "ind"; (K / "alt").mkdir(parents=True)
for ad, n in (("film.mp4", 3_000_000), ("fatura.pdf", 40_000), ("alt/kurulum.exe", 1_500_000), ("foto1.JPG", 900), ("foto2.jpg", 800), ("yarim.crdownload", 10), ("uzantisiz", 5), ("desktop.ini", 100)): (K / ad).write_bytes(b"x" * n)
e = time.time() - 200 * 86400; os.utime(K / "film.mp4", (e, e)); s = M.klasor_ozeti(str(K))
d("sayı ve toplam", "toplam 7 dosya, 4,3 MB (6 tanesi doğrudan içinde, kalanı 1 klasörde)" in s, s); d("en büyük üç sıralı", "En büyük 3: film.mp4 (2,9 MB); kurulum.exe (1,4 MB); fatura.pdf (39,1 KB)" in s, s); d("türler", "2 resim" in s and "1 yarım inmiş" in s, s); d("eski dosya", "dokunulmamış 1 dosya 2,9 MB" in s, s); d("dokunmaz", len(list(K.rglob("*"))) == 9 and "dokunmadım" in s)
(Path(T) / "bos").mkdir(); d("boş klasör", "boş" in M.klasor_ozeti(T + "/bos")); d("olmayan klasör", "bulunamadı" in M.klasor_ozeti(T + "/yok")); p, ad = M.klasor_yolu("indirilenler"); d("bilinen klasör", ad == "İndirilenler" and p.name.lower() in ("downloads", "indirilenler", "karşıdan yüklemeler") or os.name == "nt", p)
d("yap()", M.yap("klasor:indirilenler", Path(T))[0] == "cevap" and M.yap("klasor:C:/Windows", Path(T))[0] == "basarisiz"); print(M.yap("klasor:indirilenler", Path(T))[1][:200])
try:
    from depo import jarvis as J
except ImportError: J = None
if J:
    for m, bek in (("İndirilenler klasörümde kaç dosya var, en büyük üçü hangisi?", "klasor:indirilenler"), ("indirilenlerde ne var", "klasor:indirilenler"), ("bilgisayarımdaki indirilenler ne kadar yer kaplıyor", "klasor:indirilenler"), ("masaüstünde neler var", "klasor:masaüstü"), ("belgelerimde kaç dosya var", "klasor:belgeler"), ("bilgisayar neden yavaş", "saglik")):
        n = J.niyet(m); d(m, n.get("ne") == bek, n)
    for m in ("telefonumda indirilenlerde ne var", "indirilenleri sil", "indirilenleri düzenle, kaç dosya var yaz", "masaüstünün resmini gönder", "depoda belgelerde ne var", "ekranda ne var", "notlarımda ne var"): n = J.niyet(m); d("karışmaz: " + m, not str(n.get("ne")).startswith("klasor"), n)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
