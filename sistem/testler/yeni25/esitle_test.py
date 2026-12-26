"""Depo 2.7: telefondaki notlarla eşitleme — yeni, düzeltme, silme, iki yerde değişme, yinelenen istek, resim, büyük veri, aynı anda iki telefon."""
import io, json, os, random, sys, tempfile, threading, time; os.environ["DEPO_KOK"] = tempfile.mkdtemp(); K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); sys.path[:0] = [K]
from depo import esitle as E, notlar as N, vt, dosya as D
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:600])
def say(nid): return [(s["bicim"], s["tamam"], s["metin"]) for s in N.not_al(nid)["satirlar"]]
def es(notlar=(), bilinen=None): return E.esitle({"notlar": list(notlar), "bilinen": bilinen or {}}, "Telefon")
def S(k, m, id=0, taban=None, dd=True, **x): return dict({"k": k, "id": id, "metin": m, "d": dd}, **({"taban": taban} if taban is not None else {}), **x)
r = es([{"k": "n1", "baslik": "Alışveriş", "satirlar": [S("a", "Un"), S("b", "Maya", bicim="todo", tamam=True), S("c", "Tuz", bicim="todo")]}]); nid = r["eslesme"]["n1"]
d("yeni not ve satırları sırayla", say(nid) == [("p", 0, "Un"), ("todo", 1, "Maya"), ("todo", 0, "Tuz")] and set(r["eslesme"]) == {"n1", "a", "b", "c"}, (say(nid), r["eslesme"]))
n0 = len(N.not_listesi()); r2 = es([{"k": "n1", "baslik": "Alışveriş", "satirlar": [S("a", "Un"), S("b", "Maya", bicim="todo", tamam=True), S("c", "Tuz", bicim="todo")]}]); d("aynı istek yeniden gelince iki kez eklenmez", len(N.not_listesi()) == n0 and len(say(nid)) == 3 and r2["eslesme"]["n1"] == nid, say(nid))
not1 = [n for n in r2["notlar"] if n["id"] == nid][0]; r3 = es([], {str(nid): not1["iz"]}); d("değişmeyen not yeniden gönderilmez", not [n for n in r3["notlar"] if n["id"] == nid] and nid in r3["idler"], r3["notlar"])
I = {s["metin"]: s["id"] for s in not1["satirlar"]}
es([{"k": "n1", "id": nid, "baslik": "Alışveriş", "satirlar": [S("y0", "En üste"), S("a", "Un 50 kg", I["Un"], "Un"), S("b", "Maya", I["Maya"], dd=False), S("y1", "Araya", bicim="li"), S("c", "Tuz", I["Tuz"], dd=False)]}])
d("düzeltme, en üste ve araya ekleme yerinde", say(nid) == [("p", 0, "En üste"), ("p", 0, "Un 50 kg"), ("todo", 1, "Maya"), ("li", 0, "Araya"), ("todo", 0, "Tuz")], say(nid))
N.satir_guncelle(I["Un"], "Web", metin="Un 80 kg"); es([{"k": "n1", "id": nid, "baslik": "Alışveriş", "satirlar": [S("a", "Un 60 kg", I["Un"], "Un 50 kg")]}]); m = [x[2] for x in say(nid)]
d("iki yerde de değişen satırın ikisi de durur", m[1:3] == ["Un 80 kg", "Un 60 kg"] and len(m) == 6, m)
N.satir_guncelle(I["Tuz"], "Web", metin="Tuz 2 paket"); es([{"k": "n1", "id": nid, "baslik": "Alışveriş", "satirlar": [], "silinen": [{"id": I["Tuz"], "taban": "Tuz"}, {"id": I["Maya"], "taban": "Maya"}]}]); m = [x[2] for x in say(nid)]; d("silinen gider, sonradan değişen silinmez", "Maya" not in m and "Tuz 2 paket" in m, m)
es([{"k": "n1", "id": nid, "baslik": "Alışveriş", "satirlar": [S("c", "Tuz 2 paket", I["Tuz"], "Tuz 2 paket", tamam=True, bicim="todo")]}]); d("yapıldı işareti", ("todo", 1, "Tuz 2 paket") in say(nid), say(nid))
N.satir_sil(I["Tuz"], "Web"); es([{"k": "n1", "id": nid, "baslik": "Alışveriş", "satirlar": [S("c", "Tuz 2 paket", I["Tuz"], dd=False)]}]); d("Depo'da silinen, telefonda dokunulmadıysa geri gelmez", "Tuz 2 paket" not in [x[2] for x in say(nid)])
es([{"k": "n1", "id": nid, "baslik": "Alışveriş", "satirlar": [S("c", "Tuz 3 paket", I["Tuz"], "Tuz 2 paket")]}]); d("Depo'da silinen ama telefonda değişen kaybolmaz", "Tuz 3 paket" in [x[2] for x in say(nid)], say(nid))
es([{"k": "n1", "id": nid, "baslik": "Haftalık", "taban_baslik": "Alışveriş", "sabit": True, "satirlar": []}]); n = N.not_al(nid); d("ad ve sabitleme", n["baslik"] == "Haftalık" and n["sabit"] == 1, n["baslik"])
N.not_guncelle(nid, "Web", baslik="Web adı"); es([{"k": "n1", "id": nid, "baslik": "Haftalık", "taban_baslik": "Haftalık", "satirlar": []}]); d("telefonda değişmeyen ad Depo'dakini ezmez", N.not_al(nid)["baslik"] == "Web adı", N.not_al(nid)["baslik"])
N.not_sil(nid, "Web"); r = es([]); d("silinen not listede yok", nid not in r["idler"]); es([{"k": "n1", "id": nid, "baslik": "Web adı", "satirlar": [S("z", "Telefonda yazıldı")]}]); d("Depo'da silinip telefonda yazılan not geri gelir, çöpte kalmaz", nid in es([])["idler"] and not [c for c in vt.oku("SELECT * FROM cop WHERE tur = 'not'") if json.loads(c["kayit"])["not_id"] == nid])
es([{"k": "n1", "id": nid, "silindi": True}]); es([{"k": "n1", "id": nid, "silindi": True}]); d("telefonda silinen not çöpe gider (geri alınabilir), bir kez", nid not in es([])["idler"] and len([c for c in vt.oku("SELECT * FROM cop WHERE tur = 'not'") if json.loads(c["kayit"])["not_id"] == nid]) == 1)
r = es([{"k": "yok", "silindi": True}, {"k": "kötü", "satirlar": 5}, "saçma", {"k": "iyi", "baslik": "İyi not", "satirlar": [S("i", "a\x00b\nikinci")]}]); d("bozuk parça ötekileri durdurmaz", "iyi" in r["eslesme"] and say(r["eslesme"]["iyi"]) == [("p", 0, "ab\nikinci")], r["hatalar"])
# dosya / resim satırı
from PIL import Image
i2 = r["eslesme"]["iyi"]; kl = D.tam(vt.tek("SELECT klasor FROM not_ WHERE id = ?", i2)["klasor"]); os.makedirs(kl, exist_ok=True); Image.new("RGBA", (3000, 1500), (200, 30, 30, 120)).save(kl + "/r.png"); fs = N.satir_ekle(i2, "Web", "dosya", "", "", None, D.rel(kl + "/r.png"), "r.png", 10, "image/png")
b = E.resim(fs, 800); im = Image.open(io.BytesIO(b)); d("resim küçülür", im.size == (800, 400) and im.format == "JPEG", im.size)
es([{"k": "iyi", "id": i2, "baslik": "İyi not", "satirlar": [S("f", "deneme", fs, "", tamam=True)], "silinen": [{"id": fs, "taban": ""}]}]); s = vt.tek("SELECT * FROM satir WHERE id = ?", fs); d("resim satırına telefondan dokunulmaz", s["silindi"] is None and s["metin"] == "" and s["tur"] == "dosya")
try: E.resim(999999); d("olmayan resim", False)
except E.Hata: d("olmayan resim", True)
ss = N.satir_ekle(i2, "Web", "ses", "sesle yazıldı", ses="Ses/a.wav"); es([{"k": "iyi", "id": i2, "baslik": "İyi not", "satirlar": [S("q", "sesle yazıldı, düzeltildi", ss, "sesle yazıldı")]}]); s = vt.tek("SELECT * FROM satir WHERE id = ?", ss); d("sesle yazılmış satır düzelir, kaydı durur", s["metin"] == "sesle yazıldı, düzeltildi" and s["ses"] == "Ses/a.wav" and s["tur"] == "ses", dict(s))
# büyük veri ve aynı anda
t = time.time(); r = es([{"k": "b%d" % j, "baslik": "Not %d" % j, "satirlar": [S("b%d-%d" % (j, q), "satır %d " % q + "ğüşıöç " * 5) for q in range(20)]} for j in range(100)]); t1 = time.time() - t; t = time.time(); r = es([]); t2 = time.time() - t; t = time.time(); z = es([], {str(n["id"]): n["iz"] for n in r["notlar"]}); d("100 not × 20 satır: gönderme %.1f sn, hepsini alma %.2f sn, değişen yok %.2f sn" % (t1, t2, time.time() - t), len(r["notlar"]) >= 100 and not z["notlar"] and t2 < 3)
hn = r["eslesme"].get("x") or [n for n in r["notlar"] if n["baslik"] == "Not 5"][0]["id"]; hata = []
def isle(w):
    try:
        for q in range(8): es([{"k": "b5", "id": hn, "baslik": "Not 5", "satirlar": [S("w%d-%d" % (w, q), "tel %d-%d" % (w, q))]}])
    except Exception as x: hata.append(repr(x))
th = [threading.Thread(target=isle, args=(w,)) for w in range(6)]; [x.start() for x in th]; [x.join() for x in th]; m = [x[2] for x in say(hn)]; d("aynı anda 6 telefon × 8 satır: hepsi bir kez", not hata and all(m.count("tel %d-%d" % (w, q)) == 1 for w in range(6) for q in range(8)) and len(m) == 68, (hata[:2], len(m)))
# 2.8: tabloların Excel kopyası
TK = D.tam("Dosyalar") + "/Tablolar"; T = lambda k, ad, v: E.tablo(k, ad, b"PK" + v, "Telefon"); ic = lambda a: open(TK + "/" + a, "rb").read()
y1 = T("t1", "Gelir gider", b"1"); d("tablo dosyası oluştu", y1 == "Dosyalar/Tablolar/Gelir gider.xlsx" and ic("Gelir gider.xlsx") == b"PK1", y1); T("t1", "Gelir gider", b"2"); d("aynı dosya yenilenir", os.listdir(TK) == ["Gelir gider.xlsx"] and ic("Gelir gider.xlsx") == b"PK2", os.listdir(TK))
T("t2", "Gelir gider", b"b"); T("t2", "Gelir gider", b"b2"); T("t2", "Gelir gider", b"b3"); d("aynı adlı iki tablo karışmaz", sorted(os.listdir(TK)) == ["Gelir gider (2).xlsx", "Gelir gider.xlsx"] and ic("Gelir gider (2).xlsx") == b"PKb3" and ic("Gelir gider.xlsx") == b"PK2", os.listdir(TK))
T("t2", "Kasım", b"b4"); d("ad değişince dosyanın adı değişir", sorted(os.listdir(TK)) == ["Gelir gider.xlsx", "Kasım.xlsx"], os.listdir(TK)); open(TK + "/Kasım.xlsx", "wb").write(b"PKbilgisayarda"); T("t2", "Kasım", b"b5"); d("bilgisayarda değişen ezilmez, yanına konur", ic("Kasım.xlsx") == b"PKbilgisayarda" and ic("Kasım (2).xlsx") == b"PKb5", os.listdir(TK)); T("t2", "Kasım", b"b6"); d("sonraki yeniler yenisine yazar", ic("Kasım (2).xlsx") == b"PKb6" and len(os.listdir(TK)) == 3, os.listdir(TK))
y = T("t3", "../../kötü/ad", b"x"); d("ad klasörden çıkamaz", y.startswith("Dosyalar/Tablolar/") and y.count("/") == 2, y)
for kt in (("", "a", b"PK"), ("t9", "a", b"MZ")):
    try: E.tablo(*kt, "Telefon"); d("bozuk istek geçti", False)
    except E.Hata: d("bozuk istek reddedildi", True)
# 2.8: telefonda eklenen resim
r = es([{"k": "rn", "baslik": "Fişler", "satirlar": [S("rs", "Kasım")]}]); rn = r["eslesme"]["rn"]; b = io.BytesIO(); Image.new("RGB", (40, 60), "white").save(b, "JPEG"); s1 = E.ek(rn, "ek1", "Belge.jpg", b.getvalue(), "Telefon"); s2 = E.ek(rn, "ek1", "Belge.jpg", b.getvalue(), "Telefon"); l = N.not_al(rn)["satirlar"]
d("resim notun sonuna bir kez eklendi", s1 == s2 and [x["tur"] for x in l] == ["yazi", "dosya"] and l[1]["dosya_ad"] == "Belge.jpg" and E.resim(s1)[:2] == b"\xff\xd8", l)
n1 = [n for n in es([])["notlar"] if n["id"] == rn][0]; d("telefona geri gelen notta resim satırı", [x.get("mime") for x in n1["satirlar"]][1] == "image/jpeg", n1)
es([{"k": "rn", "id": rn, "baslik": "Fişler", "satirlar": [], "silinen": [{"id": s1, "taban": "x"}]}]); d("yazı gibi istenince resim silinmez", len(N.not_al(rn)["satirlar"]) == 2); es([{"k": "rn", "id": rn, "baslik": "Fişler", "satirlar": [], "silinen": [{"id": s1, "taban": "", "dosya": True}]}]); d("telefondan çıkarılan resim silinir", [x["tur"] for x in N.not_al(rn)["satirlar"]] == ["yazi"])
try: E.ek(rn, "ek2", "a.jpg", b"MZ", "Telefon"); d("resim olmayan geçti", False)
except E.Hata: d("resim olmayan reddedildi", True)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
