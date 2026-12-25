"""2.9.14: model değiştirme — aynı sınav, daha kötüyse eskisi kalır, ayarlar kaybolmaz, tek cümleyle geri dönüş."""
import json, os, sys, tempfile, threading, http.server
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, model as M, model_gec as G, oncelik
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
for x, y in (("yeni modeli dene", ("gec", "")), ("Yeni modele geç: Qwen5 30B", ("gec", "Qwen5 30B")), ("eski modele dön", ("don", "")), ("Hangi modeli kullanıyorsun?", ("hangi", "")), ("yeni model bir araba çiz", None), ("eski modeli bul ve Excel yap", None), ("yeni modeli dene; rm -rf /", None)): d("söz: " + x, G.istek(x) == y, G.istek(x))
d("ikinci kola alınmaz", not oncelik.uygun({"metin": "yeni modeli dene"}))
MD = K / "modeller"; E1 = MD / "Eski" / "Eski-Q4.gguf"; Y1 = MD / "Yeni" / "Yeni-30B-Q4-00001-of-00002.gguf"
for p in (E1, MD / "Eski" / "mmproj-x.gguf", MD / "denetci" / "g.gguf", Y1): p.parent.mkdir(parents=True, exist_ok=True); p.write_text("x")
BAY = ["-fa", "off", "--spec-type", "draft-mtp", "--spec-draft-n-max", "1", "-np", "1"]
ayar.yaz({"model": {"dosya": str(E1), "ad": "Eski", "mmproj": str(MD / "Eski" / "mmproj-x.gguf"), "bayraklar": BAY, "baglam": 57344, "pencere_surum": "2.9.7", "onceki": {"baglam": 49152}}, "zamanli": {"x": 1}})
d("yarım inen aday sayılmaz", [p.name for p in G.adaylar()] == ["Eski-Q4.gguf"], G.adaylar()); (Y1.parent / "Yeni-30B-Q4-00002-of-00002.gguf").write_text("x"); d("tamamlanınca aday", len(G.adaylar()) == 2)
IYI = {"hesap": "62,50", "Ayşe Hanım": '{"ad":"Ayşe Hanım","adet":48,"gun":"cuma"}', "topla_cift": "```python\ndef topla_cift(l):\n    return sum(x for x in l if x % 2 == 0)\n```", "ortalama": "def ortalama(l):\n    return sum(l) / len(l) if l else 0",
       "para(n)": "```python\ndef para(n):\n    a, k = divmod(n, 100)\n    return f'{a:,}'.replace(',', '.') + f',{k:02d} TL'\n```", "üç cümle": "Ekmek fırından şimdi çıktı. Kabuğu çıtır, içi yumuşacık. Sıcakken gelin, tadına bakın!", "alfabe": "maya, tuz, un", "kapı numarası": "7316", "Gelecek salı": "29 Aralık", "37 ekmeği": "62,50"}
KOT, SORULAN = set(), []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b"{}")
    def do_POST(s):
        j = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); m = str(j["messages"][-1]["content"]); SORULAN.append(m[:40]); y = {"content": next((v for k, v in IYI.items() if k in m and k not in KOT), "bilmem")}
        if j.get("tools"): y = {"content": "", "tool_calls": [{"function": {"name": "stok_yaz", "arguments": '{"urun":"un","adet":25}'}}]}
        b = json.dumps({"choices": [{"message": y}], "usage": {"completion_tokens": 5, "prompt_tokens": 5}, "timings": {"predicted_per_second": HIZ[0], "prompt_per_second": 900}}).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
HIZ = [150]; W = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=W.serve_forever, daemon=True).start(); ayar.yaz({"model": {"adres": "http://127.0.0.1:%d" % W.server_port}})
AC = []; OLMAZ = lambda dosya, bay, c: False
class S(M.Sunucu):
    def baslat(s, h="ana", ek=None, bekle=None, bayraklar=None):
        a = ayar.oku()["model"]; AC.append((Path(a["dosya"]).name, tuple(bayraklar or a["bayraklar"]), a["baglam"])); s.son_hata = "unknown argument"; return not OLMAZ(Path(a["dosya"]).name, bayraklar or a["bayraklar"], a["baglam"])
    def hazirla(s, h="ana"): return s.baslat(h)
    def durdur(s): pass
M.nvidia = lambda: {"bos_mb": 1500, "toplam_mb": 24564}; s = S(); TEM = json.loads(ayar.AYAR_DOSYA.read_text("utf-8")); OL = []
def temel():
    a = json.loads(ayar.AYAR_DOSYA.read_text("utf-8")); return {k: a["model"].get(k) for k in G.OZEL if TEM["model"].get(k) is not None} == {k: v for k, v in TEM["model"].items() if k in G.OZEL and v is not None} and a["zamanli"] == {"x": 1}
r = G.sinav(s); d("sınavın doğru cevapları tanınır", r["dogru"] == r["toplam"] == 10, r)
KOT.update({"37 ekmeği", "hesap"}); r = G.sinav(s); d("yanlış cevap yakalanır", r["yanlis"] == ["hesap"], r); KOT.clear()
IYI["ortalama"] = "import os\ndef ortalama(l):\n    return 0"; d("içe aktaran kod çalıştırılmaz", not G._islev(IYI["ortalama"], "ortalama", [(([],), 0)])); d("dosya açan kod çalıştırılmaz", not G._islev("def f(x):\n    open('a','w')\n    return x", "f", [((1,), 1)])); IYI["ortalama"] = "def ortalama(l):\n    return sum(l) / len(l) if l else 0"
OLMAZ = lambda f, b, c: "Yeni" in f; g, soz = G.gec(s, "", OL.append); d("açılmayan modelde eski aynen kalır", not g and temel() and "aynen çalışıyor" in soz and AC[-1][0] == "Eski-Q4.gguf" and AC[-1][1] == tuple(BAY), (soz, ayar.oku()["model"]))
OLMAZ = lambda f, b, c: False; n = [0]; asil = G.sinav
def kotu(sv, *a, **k):
    if "Yeni" in ayar.oku()["model"]["dosya"]: KOT.add("Gelecek salı")
    try: return asil(sv, *a, **k)
    finally: KOT.clear()
G.sinav = kotu; g, soz = G.gec(s, "yeni 30b"); d("daha kötüyse eskisi kalır, sayı söylenir", not g and temel() and "eski 10, yeni 9" in soz, soz); G.sinav = asil
OLMAZ = lambda f, b, c: "Yeni" in f and "draft-mtp" in b; k = json.loads(ayar.AYAR_DOSYA.read_text("utf-8"))["modeller"]; g, soz = G.gec(s, ""); a = ayar.oku(); d("iyi modele geçilir; hızlandırıcısız açılır, öteki ayarlar durur", g and a["model"]["ad"] == "Yeni-30B-Q4" and "draft-mtp" not in a["model"]["bayraklar"] and not a["model"]["mmproj"] and not a["model"]["pencere_surum"] and a["zamanli"] == {"x": 1} and "eski modele dön" in soz, (soz, a["model"]))
g, soz = G.hangi(); d("hangi model söylenir", "Yeni-30B-Q4" in soz and "Eski-Q4" in soz, soz)
OLMAZ = lambda f, b, c: False; g, soz = G.don(s); d("tek sözle eskiye dönülür, ayarların tamamı gelir", g and temel(), (soz, ayar.oku()["model"])); g, soz = G.don(s); d("yeniden ileri dönülebilir", g and ayar.oku()["model"]["ad"] == "Yeni-30B-Q4", soz); G.don(s)
HIZ[0] = 6; ayar.yaz({"modeller": {"Eski-Q4.gguf": {"sinav": {"dogru": 10, "toplam": 10, "tps": 150, "yanlis": [], "sn": 1}}}}); g, soz = G.gec(s, ""); d("çok yavaşsa eskisi kalır", not g and temel() and "çok yavaş" in soz, soz)
def patla(*a, **k): raise RuntimeError("beklenmedik")
G.sinav = patla; g, soz = G.gec(s, ""); d("beklenmedik hatada eskiye döner", not g and temel() and "ayarlar değişmedi" in soz, soz); G.sinav = asil
d("olmayan ad", G.gec(s, "yokmodel")[0] is False and temel())
print("HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
