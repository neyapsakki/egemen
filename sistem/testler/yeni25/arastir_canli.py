"""Gerçek internette: arama + sayfa okuma + ilgili paragraf seçimi (yapay zekâ yok; yazıya bakılır)."""
import os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
from concurrent.futures import ThreadPoolExecutor
from bilgin_ekip import arastir as A, arama
from bilgin_ekip.araclar import _sayfa_ac
S = ["fırın", "ısı yalıtımı", "atık ısı geri kazanımı", "enerji verimliliği", "industrial oven", "waste heat recovery", "bakery energy"]
t = time.time()
with ThreadPoolExecutor(2) as h: l = list(h.map(lambda q: arama.ara(q, 5), S))
for q, (r, e) in zip(S, l): print("SNC", q, "→", [x[0] for x in r], e)
print("SNC arama %.1f sn" % (time.time() - t)); 
for q in ("bakery energy efficiency", "ekmek fırını enerji", "sourdough fermentation"):
    t = time.time()
    try: r = arama.doaj(q, 4); print("SNC DOAJ", q, "%.1f sn" % (time.time() - t), [(x[0][:70], x[1][:60], x[3], len(x[2])) for x in r])
    except Exception as h_: print("SNC DOAJ OLMADI", q, h_)
t = time.time(); u = [r[0][0][1] for r in l if r[0]][:6]; a = A.kelimeler("ekmek fırınında enerji tasarrufu " + " ".join(S))
def oku(x):
    try: y = _sayfa_ac(x); return x, len(y[1]), A.ilgili(y[1], a)
    except Exception as h_: return x, 0, "OLMADI " + str(h_)
with ThreadPoolExecutor(3) as h: k = list(h.map(oku, dict.fromkeys(u)))
print("SNC okuma %.1f sn" % (time.time() - t))
for x, n, y in k: print("SNC ---", x, n, "→", len(y)); print("SNC", y[:900].replace("\n", " ¶ "))
sys.exit(sum(len(y) > 300 for _, _, y in k) < 4)
