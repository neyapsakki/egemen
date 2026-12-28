"""Ekip 2.9.44 — anlama sınavı, boş cevapta yeniden sorma, eski denemeye bakma yasağı."""
import os, sys, tempfile, json, base64, types
K = tempfile.mkdtemp(); R = os.path.join(K, "BilginEkip"); os.environ["BILGIN_EKIP_KOK"] = R; O = os.path.join(K, "EgemenAI-kaynak", "ham-soz"); os.makedirs(O); os.makedirs(R)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import anla_sinav as A, niyet as N, guvenlik as G, iyilestir as I, kenara as S, parca
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:500])
class M:
    def __init__(s, *l): s.l, s.g = list(l), []
    def sohbet(s, m, **k): s.g.append(m[-1]["content"]); x = s.l.pop(0) if s.l else {}; return types.SimpleNamespace(icerik=x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))
B = lambda s: "b64:" + base64.b64encode(s.encode()).decode()
json.dump({"tur": "1", "l": [{"ad": "a", "sozler": ["un takibi yap bana"], "beklenen": B("Excel ister"), "yanlis": B("resim")}, {"ad": "b", "sozler": ["ekmek niye bayatlar", "uzatma dedim"], "beklenen": "kısa cevap"}]}, open(os.path.join(O, "anlama.json"), "w"))
class Dp:
    def __init__(s): s.g, s.n = [], {}
    def istek(s, y, u, g=None, sure=0):
        if "yanilgi" in u: return {"l": []}
        if y == "POST": s.g.append(g); s.n[g["oturum"]] = s.n.get(g["oturum"], []) + [g["metin"]]; return {}
        return {"mesajlar": [{"rol": "jarvis", "beyin": "pc", "metin": "[deneme] Şu işi başlatırdım: x" if "un takibi" in m else "kısa: nişasta sertleşir"} for m in s.n[u.split("=")[1]]]}
    def notlarda_ara(s, w): return []
i = types.SimpleNamespace(depo=Dp(), model_ac=lambda: True, model=M({"istenen": "Un takibi için Excel istiyor"}, {"uyuyor": True}, {"yanlis": False}, {"uyuyor": False}, {"yanlis": False}))
for _ in range(20): A.adim(i)
y = I._json(I.kl("ANLAMA-SINAVI.json"), {"l": []})["l"]; d("iki söz, birer kez", [x["ad"] for x in y] == ["a", "b"], y); d("iş yapılmaz, ne anladığı yazılır ve ona bakılır", "Excel" in y[0]["anladi"] and y[0]["dogru"] is True, y[0]); d("yanlışsa yanlış yazılır", y[1]["dogru"] is False)
d("sözler aynen, temiz sohbette", [g["metin"] for g in i.depo.g] == ["un takibi yap bana", "ekmek niye bayatlar", "uzatma dedim"] and len({g["oturum"] for g in i.depo.g}) == 2 and all(g["oturum"].startswith("deneme-77") for g in i.depo.g), i.depo.g)
q = json.load(open(os.path.join(O, "anlama.json"))); q["tur"] = "2"; json.dump(q, open(os.path.join(O, "anlama.json"), "w")); i.model = M(); [A.adim(i) for _ in range(20)]; d("tur değişince AYNI sözler baştan", len(I._json(I.kl("ANLAMA-SINAVI.json"), {})["l"]) == 4)
m = M("", {}, {"istenen": "un takibi istiyor"}); d("boş cevapta yeniden sorar", (N.anla("bana un takibi yap", m) or {}).get("istenen") == "un takibi istiyor" and len(m.g) == 3, m.g)
Y = lambda a, **k: bool(G.arac_yasagi(a, k)); d("eski deneme ve sınav yeri kapalı", Y("bash", command="Get-Content E:\\EgemenAI-kaynak\\ham-soz\\k1\\a.tsx") and Y("read", filePath="E:\\BilginEkip\\cop\\kenar-linux-1\\275\\a.html")); d("olağan yer açık", not Y("read", filePath="E:\\EgemenAI-kaynak\\src\\App.tsx") and not Y("bash", command="dir E:\\is\\kenarlik"))
os.makedirs(os.path.join(K, "EgemenAI-kaynak", "src", "X")); os.makedirs(os.path.join(K, "EgemenAI-kaynak", "sistem")); os.makedirs(os.path.join(K, "disari"))
r = S.al("t", [], (), ["src/X", "sistem", "../disari", ".."]); d("kaynağa koyduğu dosya kenara alınır, dışarısı ve sistem kalır", r.get("dosyalar") == ["src/X"] and os.path.isdir(os.path.join(K, "disari")) and os.path.isdir(os.path.join(K, "EgemenAI-kaynak", "sistem")) and not os.path.exists(os.path.join(K, "EgemenAI-kaynak", "src", "X")), r)
d("bölme kuralı: öz önce", "ÖZÜNÜN" in parca.SISTEM)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
