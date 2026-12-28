"""2.6.11: yanlış anlaşılan gerçek söz olduğu gibi saklanır; görünür / gizli ayrılır; şifre girmez."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from depo import soz_havuzu as S
from depo.jarvis import duz
D = {}; S.vt = type("V", (), {"ayar_oku": staticmethod(lambda a, v=None: D.get(a)), "ayar_yaz": staticmethod(lambda c, a, d: D.__setitem__(a, d)), "Islem": staticmethod(lambda: __import__("contextlib").nullcontext()), "ana": staticmethod(lambda: __import__("contextlib").nullcontext())})
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:400])
G = [{"rol": "kullanici", "metin": "Az önce söylediğimi not et"}, {"rol": "jarvis", "metin": "Not ettim: az önce söylediğimi"}]
f = lambda m, g=G: S.gordu(duz(m), m, g)
d("yanlış anlama saklanır", f("Yok ya öyle demedim, ne dediysem onu yaz") and D[S.AD][0]["soz"] == G[0]["metin"] and D[S.AD][0]["duzeltme"].startswith("Yok ya"), D)
d("iki kez saklanmaz", f("Yok ya öyle demedim, ne dediysem onu yaz") and len(D[S.AD]) == 1)
for m in ("Yok sağ ol", "Tamam güzel olmuş", "Hayır istemiyorum", "yarın sekizde hatırlat"): d("olağan söz girmez: " + m, not f(m))
d("önceki söz yoksa girmez", not f("yanlış anladın", [])); f("yanlış anladın", [{"rol": "kullanici", "metin": "şifrem 4821 95 bunu yaz"}, G[1]]); d("uzun sayı saklanmaz", "4821" not in D[S.AD][-1]["soz"] and "•••" in D[S.AD][-1]["soz"], D[S.AD][-1])
d("saat kalır", S._ort("sabah 6.30'da, 7'de") == "sabah 6.30'da, 7'de"); n = sum(S.gizli_mi("söz %d" % i) for i in range(400)); d("yarı yarıya ayrılır, hep aynı", 150 < n < 250 and S.gizli_mi("a") == S.gizli_mi("A"), n)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
