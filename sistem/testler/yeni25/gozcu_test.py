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
BK = {"maddeler": [{"soz": "gerçek Linux masaüstüne", "gorecek": "pencereli simgeli bir masaüstü görür", "sayilmaz": "siyah yazı ekranı", "oz": True}, {"soz": "içinde Python olsun", "gorecek": "Python programı çalıştırır", "sayilmaz": "", "oz": False}]}
CK = {"secti": True, "yol": "Sayfanın içinde çalışan küçük bir Linux koyuyor", "gorunen": "Siyah bir yazı ekranı", "olmayan": "masaüstü"}
HY = {"maddeler": [{"no": 1, "karar": "hayir", "neden": "Masaüstü açılmaz, yalnız siyah yazı ekranı gelir"}, {"no": 2, "karar": "evet"}]}; EV = {"maddeler": [{"no": 1, "karar": "evet"}, {"no": 2, "karar": "hayir", "neden": "x"}]}
SB = {"karar": "yanlis_yol", "yerine": "siyah yazı ekranı", "neden": "Masaüstü açılmaz, yalnız siyah yazı ekranı gelir"}
L = [(i, "bash a%d" % i, False) for i in range(8)]
m = M(BK, CK, HY, HY, SB); r = G.yon(m, SOZ, L); d("iki karşılaştırma da özde «hayır» derse yanlış", r["durum"] == "yanlis" and r["istenen"] == "gerçek Linux masaüstüne", r); d("beklenen yazılırken adımlar, çıkacak yazılırken söz GÖSTERİLMEZ", "bash a1" not in m.g[0] and "Linux masaüstüne" not in m.g[1] and "bash a1" in m.g[1], m.g[1]); d("iki karşılaştırmanın sırası ters", m.g[2].startswith("BEKLENEN") and m.g[3].startswith("ÇIKACAK"))
d("biri «evet» derse durdurmaz", G.yon(M(BK, CK, HY, EV), SOZ, L)["durum"] == "suphe"); d("özde olmayan madde için durdurmaz", G.yon(M(BK, CK, EV, EV), SOZ, L)["durum"] == "dogru"); d("yol seçilmediyse karar yok", G.yon(M(BK, dict(CK, secti=False), {}, {}), SOZ, L)["durum"] == "secmedi")
d("sözde olmayan beklenti uydurulamaz", G.yon(M({"maddeler": [{"soz": "mavi düğme koy", "gorecek": "mavi büyük bir düğme", "oz": True}]}), SOZ, L)["durum"] == "suphe"); d("bozuk cevap durdurmaz", G.yon(M({}), SOZ, L)["durum"] == "suphe" and G.yon(M(BK, CK, {}, {}), SOZ, L)["durum"] == "suphe")
m = M(BK, CK, HY, HY, SB); G.yon(m, SOZ, L + [(9, "bash python -m bilgin_ekip.uzman.tarayici_linux x", False)]); d("aracın gerçek sınırı söylenir", "Masaüstü, pencere" in m.g[1] and "Kesin sınır" in m.g[2], m.g[1][:400]); d("ilgisiz işe sınır eklenmez", not G.sinirlar(L))
kl = os.path.join(K, "BilginEkip", "isler", "9.kilit"); os.makedirs(kl); A = os.path.join(kl, "adimlar.txt")
class B: iptal = False; is_id = 9; l = []
def olay(m): B.l.append(m)
b = B(); b.olay = olay; T = [1000.0]
def yaz(n, bas):
    with open(A, "a", encoding="utf-8") as f:
        for i in range(n): s = bas + i * 5; f.write("10:%02d:%02d bash adım %d%s\n" % (s // 60, s % 60, i, " ✗ hata" if i == 2 else ""))
m = M(BK, dict(CK, secti=False, yol="bakıyor"), CK, HY, HY, SB, CK, HY, HY, SB); g = G.Gozcu(b, {"id": 9, "metin": SOZ}, [{"metin": "Python açılır"}], m, A, an=lambda: T[0])
yaz(4, 0); T[0] += 80; g.bak(); d("az adımda sormaz", not m.g); yaz(4, 20); g.bak(); d("ilk bakış ~75. saniyede", len(m.g) == 2 and b.yon_dur is None); c = json.load(open(os.path.join(os.environ["BILGIN_EKIP_KOK"], "gunluk", "canli.json"), encoding="utf-8")); d("canlı kayıt: adım, süre, hata", c["is"] == 9 and c["adim_say"] == 8 and c["hatali"] == 2 and "adim_sn" in c, c)
T[0] += 60; yaz(6, 60); g.bak(); d("iki dakikadan sık sormaz", len(m.g) == 2); T[0] += 70; g.bak(); d("yanlış yol durdurulur, telefona yazılır", b.yon_dur and b.yon_dur["durum"] == "yanlis" and any("Yanlış yoldayım" in x for x in B.l), B.l)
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
# Teftiş gözcüyü yoklar
import time
os.makedirs(os.path.join(K, "BilginEkip", "isler", "10.kilit")); yz = []; b2 = B(); b2.olay = olay
d("iş yokken", G.yokla(yz.append, []) == "açık, iş yok"); g2 = G.basla(b2, {"id": 10, "metin": SOZ}, [], None, os.path.join(K, "BilginEkip", "isler", "10.kilit", "adimlar.txt")); time.sleep(1.3)
d("iş sürerken açık", G.yokla(yz.append, [10]).startswith("açık · iş 10") and not yz, yz); n1 = g2.nabiz; time.sleep(1.2); d("her saniye bakıyor", g2.nabiz > n1)
def cok(): raise SystemExit
eski, g2.bak = g2.bak, cok; time.sleep(1.5); d("gözcü çöktü (deneme)", not g2.is_parcasi.is_alive()); g2.bak = eski; r = G.yokla(yz.append, [10]); time.sleep(.3); d("Teftiş yeniden başlatır ve yazar", g2.is_parcasi.is_alive() and len(yz) == 1 and "yeniden başlatıldı" in yz[0] and "1 kez" in r, (yz, r))
g2.nabiz -= 60; p1 = g2.is_parcasi; g2.bak = lambda: time.sleep(3); time.sleep(1.2); g2.nabiz = time.time() - 60; g2.bak = eski; G.yokla(yz.append, [10]); time.sleep(3.5); d("donan gözcü de değiştirilir, çift çalışmaz", len(yz) == 2 and g2.is_parcasi is not p1 and not p1.is_alive() and g2.is_parcasi.is_alive(), yz)
d("biten işin gözcüsü kapanır", G.yokla(yz.append, []) == "açık, iş yok" and g2.bitti)
m = M({}, BK, {}, CK, {}, HY, HY, SB); d("boş cevapta yeniden sorar", G.yon(m, SOZ, L)["durum"] == "yanlis" and len(m.g) == 8, len(m.g))
d("bitmemiş iş yanlış yol sayılmaz", G.yon(M(BK, CK, HY, HY, dict(SB, karar="bitmemis")), SOZ, L)["durum"] == "dogru"); d("yerine ne geldiğini söyleyemezse durdurmaz", G.yon(M(BK, CK, HY, HY, dict(SB, yerine="")), SOZ, L)["durum"] == "suphe")
O = os.path.join(K, "EgemenAI-kaynak", "ham-soz"); os.makedirs(O); json.dump({"ad": "a", "metinler": {"CIKACAK": "YENİ SORU"}, "l": [{"is": 9, "sn": 900, "metin": SOZ, "beklenen": "yanlis"}]}, open(os.path.join(O, "gozcu-olc.json"), "w"))
class M2(M):
    def sohbet(s, m, **k): s.si = getattr(s, "si", []) + [m[0]["content"]]; return M.sohbet(s, m, **k)
i_ = types.SimpleNamespace(model=M2(BK, CK, HY, HY, SB), model_ac=lambda: True); d("eski işle ölçer", G.olc(i_) and not G.olc(i_)); from bilgin_ekip import iyilestir as IY; q = json.load(open(IY.kl("GOZCU-OLCUM.json"), encoding="utf-8"))["l"]; d("denenen soru yalnız ölçümde", q[0]["durum"] == "yanlis" and "YENİ SORU" in i_.model.si and G._DENEME.m is None, (q, i_.model.si[1][:40]))
from bilgin_ekip import ham as HM
json.dump([{"ad": "g", "surum": "1", "sozler": ["x"], "dur": True}], open(os.path.join(O, "sozler.json"), "w")); IY._yaz(HM._yer(), {"sonuclar": [{"ad": "g", "surum": "1", "durum": "suruyor"}]})
for kim, bek in (("Gece denemesi · Egemen", True), ("Egemen · furkan", False)): b3 = B(); b3.olay = olay; b3.iptal = False; G.Gozcu(b3, {"id": 11, "metin": SOZ, "kim": kim}, [], None, A).bak(); d("«dur» yalnız denemeyi durdurur: " + kim, b3.iptal is bek)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
