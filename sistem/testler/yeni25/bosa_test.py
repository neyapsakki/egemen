"""Ekip 2.9.37 — kalan işin üstüne yeni söz gitmez; boşa giden deneme durdurulur."""
import os, sys, tempfile, json, time
K = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = os.path.join(K, "BilginEkip"); S = os.path.join(K, "EgemenAI-kaynak", "ham-soz"); os.makedirs(os.environ["BILGIN_EKIP_KOK"]); os.makedirs(S)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import ham as H
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:500])
class Dp:
    def __init__(s, durum): s.g, s.durum, s.bitti = [], durum, False
    def istek(s, y, u, g=None, sure=0):
        if y == "POST": s.g.append(g); return {}
        return {"mesajlar": [{"rol": "jarvis", "metin": "x", "beyin": "pc" if s.bitti else "bekliyor", "is_id": 5, "zaman": "2026-12-25 10:00:00"}]}
    def is_durumu(s, i): return {"durum": s.durum}
def kos(durum, dur=False, bitsin=True, **ek):
    L = [dict({"ad": "a", "surum": "1", "sozler": ["ilk iş", "şunu da ekle"]}, **ek)]; json.dump(L, open(os.path.join(S, "sozler.json"), "w"))
    if os.path.exists(H._yer()): os.remove(H._yer())
    H._S.update(bak=0, dur=0); i = type("I", (), {})(); i.depo = Dp(durum); i.model_ac = lambda: False; H.yanilgi_teyit.adim = lambda i: False
    H.adim(i); i.depo.bitti = bitsin
    if dur: L[0]["dur"] = True; json.dump(L, open(os.path.join(S, "sozler.json"), "w"))
    for _ in range(4): H._S["bak"] = 0; H.adim(i)
    return i.depo.g, json.load(open(H._yer(), encoding="utf-8"))["sonuclar"][0]
g, x = kos("danisma"); d("ilk iş kaldıysa ikinci söz GİTMEZ", [y.get("metin") for y in g] == ["ilk iş"] and x["durum"] == "bitti" and x["kesildi"], (g, x))
g, x = kos("dogrulandi"); d("ilk iş geçtiyse ikinci söz gider", [y.get("metin") for y in g] == ["ilk iş", "şunu da ekle"], g)
g, x = kos("calisiyor", dur=True, bitsin=False); d("boşa giden iş durdurulur, bir kez", [y.get("iptal") for y in g] == [None, True], g)
g, x = kos("dogrulandi", oturum="deneme-1798194879"); d("eski konuşma sürdürülür", g[0]["oturum"] == "deneme-1798194879", g)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
