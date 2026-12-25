"""2.9.15: gönderilen fotoğrafı canlandırma — söz tanıma, insan varsa yapılmaz, video üretilir, bozuksa yeniden."""
import json, os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
import cv2, numpy as np, subprocess
from bilgin_ekip import ayar, canlandir as CA, film as F, medya
from bilgin_ekip.uzman import canli as C
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
FO = K / "ekmek.jpg"; cv2.imwrite(str(FO), np.full((1600, 900, 3), 120, np.uint8)); YA = K / "yatay.png"; cv2.imwrite(str(YA), np.full((600, 1200, 3), 90, np.uint8)); KA = K / "kare.png"; cv2.imwrite(str(KA), np.full((800, 800, 3), 90, np.uint8))
I = lambda m, *e: {"id": 1, "metin": m, "ek_yollari": [str(x) for x in e]}
for m in ("Bu fotoğrafı canlandır", "şu resmi videoya çevir, buhar çıksın", "Canlandır", "gönderdiğim resimden 6 saniyelik video yap", "Fotoğrafı hareketlendir"): d("tanınır: " + m, CA.istendi(I(m, FO)))
for m, e in (("Bu fotoğrafı canlandır", ()), ("Bu fişi oku, toplamı yaz", (FO,)), ("Fotoğrafı canlandır", (K / "yok.jpg",)), ("Bu fotoğraftaki yazıyı Excel yap", (FO,))): d("karışmaz: " + m, not CA.istendi(I(m, *e)))
(ayar.ISLER / "9").mkdir(parents=True); (ayar.ISLER / "9/kare 1.png").write_bytes(KA.read_bytes()); d("izinli klasördeki yol", CA.istendi(I("%s fotoğrafını canlandır" % (ayar.ISLER / "9/kare 1.png")))); d("izinsiz yol alınmaz", not CA.istendi(I("%s fotoğrafını canlandır" % FO)))
d("boy fotoğrafa göre", [CA.boyut(x) for x in (FO, YA, KA)] == ["dikey", "yatay", "kare"])
IYI = {"insan": False, "ne": "tezgâhta taze ekmek", "hareket": "Steam slowly rises from the bread, soft window light shifts across the crust, small crumbs settle, the camera slowly pushes in. Quiet crackle of the crust."}
class M:
    def __init__(s, j, k, kl=()): s.j, s.k, s.kl, s.n = j, k, list(kl), 0
    def sohbet(s, m, **a):
        t = m[-1]["content"][0]["text"]; s.n += 1
        return N(icerik=json.dumps(s.kl.pop(0) if "dört karesi" in t and s.kl else {"uygun": True, "eksik": "", "duzelt": ""} if "dört karesi" in t else s.k if '{"var"' in t else s.j))
class SV:
    hangisi = "ana"; birakildi = False
    def __init__(s): s.l = []
    def durdur(s): s.l.append("dur")
    def hazirla(s, h): s.l.append(h); return True
UR = []
def yap(istem, c, ilk=None, son=None, sure=5, boyut="dikey", tohum=None, soyle=None, iptal=None, **k):
    UR.append((istem, str(ilk), sure, boyut, tohum)); subprocess.run([medya.ffmpeg(), "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=270x480:r=24:d=%s" % sure, "-f", "lavfi", "-i", "sine=300", "-shortest", "-pix_fmt", "yuv420p", str(c)], check=True); return {"yol": str(c), "sure": sure, "tohum": tohum, "hareket": {"alan": 9.0, "donuk": False}, "taslak": False}
C.yap = yap; C.kurulu = lambda: True; medya.goz_var = lambda: True; F._kart_bosalsin = lambda *a: None
def kos(m, model, *e):
    UR.clear(); kl = ayar.ISLER / str(len(list(ayar.ISLER.glob("*"))) + 1); kl.mkdir(parents=True); s = SV(); r = CA.calistir(N(model=model, model_yonet=True, sunucu=s, goz_ac=lambda: True), I(m, *e), N(calisma=kl, iptal=False, olay=lambda *a: None)); return r, s, kl
r, s, kl = kos("Bu fotoğrafı canlandır", M(IYI, {"var": False}), FO); d("video çıkar, fotoğraf ilk kare, model geri gelir", r["durum"] == "teslim" and Path(r["dosyalar"][0]).is_file() and UR[0][1] == str(FO) and UR[0][3] == "dikey" and "without any cut" in UR[0][0] and "No people enter" in UR[0][0] and s.l == ["dur", "ana"] and not s.birakildi, (r, UR, s.l))
r, s, kl = kos("Bu fotoğrafı 7 saniyelik videoya çevir", M(IYI, {"var": False}, [{"uygun": False, "eksik": "Ekmek eriyor.", "duzelt": "the bread keeps its shape"}]), YA); d("bozuk video yeniden üretilir, süre istenen", r["durum"] == "teslim" and len(UR) == 2 and "keeps its shape" in UR[1][0] and UR[1][4] != UR[0][4] and UR[0][2] == 7 and UR[0][3] == "yatay", (r, UR))
for ad, j, k in (("ilk soru", dict(IYI, insan=True), {"var": False}), ("ikinci soru", IYI, {"var": True})): r, s, kl = kos("Bu fotoğrafı canlandır", M(j, k), FO); d("insan varsa canlandırılmaz: " + ad, not UR and "gerçek bir insan" in r["sonuc"] and not r["dosyalar"] and "gerçek bir insan" in json.loads((kl / "kayit.json").read_text("utf-8"))["cevap"], r)
r, s, kl = kos("Bu fotoğrafı canlandır", M({"insan": "belki"}, {"var": False}), FO); d("emin olunamazsa yapılmaz", not UR and r["durum"] == "basarisiz", r)
KB = {"uygun": False, "eksik": "Ekmek eriyor.", "duzelt": "x"}; r, s, kl = kos("Bu fotoğrafı canlandır", M(IYI, {"var": False}, [KB] * 3), FO); d("üç denemede olmazsa dürüstçe söylenir", r["durum"] == "danisma" and len(UR) == 3 and "Ekmek eriyor" in r["sonuc"], r)
C.kurulu = lambda: False; r, s, kl = kos("Bu fotoğrafı canlandır", M(IYI, {"var": False}), FO); d("model inmediyse söylenir", "iniyor" in r["sonuc"] and not UR)
print("HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
