"""Ekip 2.9.38 — gözcü: yanlış yol iş sürerken görülür, durdurulur, sohbetten uyarılır, ikinci kez iş bırakılır (sahte model)."""
import os, sys, tempfile, json, types
K = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = os.path.join(K, "BilginEkip"); os.makedirs(os.path.join(os.environ["BILGIN_EKIP_KOK"], "gunluk"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import gozcu as G, motor
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:600])
class M:
    def __init__(s, *l): s.l, s.g = list(l), []
    def sohbet(s, m, **k): s.g.append(m[-1]["content"]); return types.SimpleNamespace(icerik=json.dumps(s.l.pop(0) if s.l else {}, ensure_ascii=False))
SOZ = "Telefondan tek dokunuşla gerçek Linux masaüstüne girebileyim, içinde Python olsun"
Y = {"yol": "Sayfanın içinde çalışan küçük bir Linux taklidi koyuyor", "durum": "yanlis", "istenen": "gerçek Linux masaüstüne girebileyim", "neden": "Masaüstü açılmaz, yalnız siyah yazı ekranı gelir"}
L = [(i, "bash a%d" % i, False) for i in range(8)]
r = G.yon(M(Y, {"olur": False}), SOZ, L); d("iki bakış da olmaz derse yanlış", r["durum"] == "yanlis", r); d("savunulabiliyorsa durdurmaz", G.yon(M(Y, {"olur": True}), SOZ, L)["durum"] == "suphe"); d("sözde olmayan yeri gösterirse durdurmaz", G.yon(M(dict(Y, istenen="mavi renkli düğme koymalıydı")), SOZ, L)["durum"] == "suphe"); d("nedensiz durdurmaz", G.yon(M(dict(Y, neden="yanlış")), SOZ, L)["durum"] == "suphe"); d("bozuk cevap durdurmaz", G.yon(M({}), SOZ, L)["durum"] == "secmedi")
kl = os.path.join(K, "BilginEkip", "isler", "9.kilit"); os.makedirs(kl); A = os.path.join(kl, "adimlar.txt")
class B: iptal = False; is_id = 9; l = []
def olay(m): B.l.append(m)
b = B(); b.olay = olay; T = [1000.0]
def yaz(n, bas):
    with open(A, "a", encoding="utf-8") as f:
        for i in range(n): s = bas + i * 5; f.write("10:%02d:%02d bash adım %d%s\n" % (s // 60, s % 60, i, " ✗ hata" if i == 2 else ""))
m = M({"durum": "secmedi", "yol": "bakıyor"}, Y, {"olur": False}, Y, {"olur": False}); g = G.Gozcu(b, {"id": 9, "metin": SOZ}, [{"metin": "Python açılır"}], m, A, an=lambda: T[0])
yaz(4, 0); T[0] += 80; g.bak(); d("az adımda sormaz", not m.g); yaz(4, 20); g.bak(); d("ilk bakış ~75. saniyede", len(m.g) == 1 and b.yon_dur is None); c = json.load(open(os.path.join(os.environ["BILGIN_EKIP_KOK"], "gunluk", "canli.json"), encoding="utf-8")); d("canlı kayıt: adım, süre, hata", c["is"] == 9 and c["adim_say"] == 8 and c["hatali"] == 2 and "adim_sn" in c, c)
T[0] += 60; yaz(6, 60); g.bak(); d("iki dakikadan sık sormaz", len(m.g) == 1); T[0] += 70; g.bak(); d("yanlış yol durdurulur, telefona yazılır", b.yon_dur and b.yon_dur["durum"] == "yanlis" and any("Yanlış yoldayım" in x for x in B.l), B.l)
mt = motor.Motor.__new__(motor.Motor); mt.sunucu, mt._an, mt._adimlar = None, lambda: T[0], []; mt._degisiklik_kaydet = lambda *a: None; msj = []
def oc(b_, mesaj, *a, **k):
    msj.append((mesaj, a[1]))
    if len(msj) == 2: yaz(8, 200); T[0] += 130; g.bak()
    return types.SimpleNamespace(durma="yanlis_yol" if b_.yon_dur else "", oturum="o1", sure=1, araclar=[], cikis=0, vekil={}, tikanma=[], gezilen=set(), metin=[], hatalar=[], son_hatalar=[], stderr="")
motor.opencode = oc; b.calisma = K; ky = {"kademe": 1, "denemeler": [], "vekil": {}, "tikanma": [], "dis_etki": []}
try: mt._calistir_guvenli(b, "yap", None, "ajan", T[0] + 5000, ky, {"metin": SOZ}); bitti = False
except motor.YanlisYol: bitti = True
d("aynı sohbete kullanıcı gibi yazılır", len(msj) == 2 and msj[1][1] == "o1" and "Buralarda hata yapıyorsun" in msj[1][0] and "sen ne anladın, ne yaptın, nerede yanıldın" in msj[1][0] and SOZ in msj[1][0], msj); d("ikinci kez yanlışsa iş bırakılır", bitti and len(ky["yanlis_yol"]) == 2, ky)
g.bitir(); o = open(os.path.join(kl, "gozcu.md"), encoding="utf-8").read(); d("baştan sona döküm", "yanlış yol: 2 kez" in o and "Hatalı adımlar" in o and "iş bırakıldı" in o, o); print(o[:900])
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
