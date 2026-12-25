"""Depo 2.6.5 + Ekip 2.9.25: ham söz aynı sohbet yolundan geçer; Asıl bilgisayarın sorusuna verilen cevap işe bağlanır. Önce: arac/sunucu.sh basla. İşçi elle oynatılır."""
import os, sys, time, json, httpx, tempfile, sqlite3
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:600], flush=True)
c = httpx.Client(base_url=U, timeout=200); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j: c.post(y, json=j, headers=X).json()
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); from bilgin_ekip import ayar as EA, depo as DP, ham as H, iyilestir as IY
EA.yaz({"depo": {"internet": U, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(P("/api/ekip/kod", {})["kod"], {"mac": "aa:bb:cc:dd:ee:19", "ip": "192.168.1.9"}); dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır"})
S = {"niyet": {"istenen": "Un takibi", "sorular": ["Kaç çeşit un var?"]}}
def yap(sonuc, motor=None, tur=None):
    x = dp.al(tur); dp.bitir(x["id"], "cevap", sonuc, "", False, None, motor); return x
durum = lambda o: c.get("/api/jarvis/durum?oturum=" + o).json()["yeni"]
# ---- deneme kipi: hatırlatma / not gerçekten yazılmaz
say = lambda: (len(c.get("/api/notlar").json()["notlar"]), json.dumps(c.get("/v1/egemen/hatirlatmalar").json())[:50])
o0 = say(); K = lambda m, o="deneme-1": dp.istek("POST", "/api/ekip/isci/konus", {"metin": m, "oturum": o})
r = K("yarın sabah 8de ilacı hatırlat"); d("deneme: hatırlatma kurulmaz, ne yapacağı görülür", "[deneme]" in r["cevap"] and "08:00" in r["cevap"], r)
r = K("not al un geldi"); d("deneme: not yazılmaz", "[deneme]" in r["cevap"] and "un geldi" in r["cevap"].lower() and say() == o0, (r, say(), o0))
# ---- gerçek sohbet: söz → iş → soru → cevap → iş
j = P("/api/jarvis/sor", {"metin": "Ya bana un takibi için bir şey yapsana, yetişemiyorum ben buna", "oturum": "t1"}); x = yap("[[IS]] Un takibi tablosu hazırla", tur="sohbet"); d("söz sohbet yolundan gitti", x["id"] == j["is_id"], j); durum("t1")
x = yap("Şunu anladım: Un takibi\n\nBaşlamadan bir şey soracağım:\n1. Kaç çeşit un var?", S, "is"); d("iş kullanıcının kendi sözüyle", x["metin"].startswith("Ya bana un takibi"), x["metin"]); y = durum("t1"); d("soru telefonda görüldü", y and "Kaç çeşit" in y[0]["cevap"], y)
j = P("/api/jarvis/sor", {"metin": "iki çeşit, ekmeklik bir de böreklik", "oturum": "t1"}); d("cevap işe bağlandı", j.get("is_verildi") and "Başladım" in j["cevap"], j); x = yap("Hazır.", None, "is"); d("işte ilk söz, soru ve cevap birlikte", x["metin"].startswith("Ya bana") and "Başlamadan önce bana sorduğun: Kaç çeşit un var?" in x["metin"] and x["metin"].endswith("böreklik"), x["metin"]); y = durum("t1"); d("sonuç geldi", y and "Hazır." in y[0]["cevap"], y)
j = P("/api/jarvis/sor", {"metin": "teşekkürler", "oturum": "t1"}); d("sonraki söz yeni konuşma", not j.get("is_verildi"), j); yap("Rica ederim.", tur="sohbet"); durum("t1")
# vazgeçme, araya başka şey girme
def sorulu(o):
    P("/api/jarvis/sor", {"metin": "bana stok işini hallet kardeşim", "oturum": o}); yap("[[IS]] stok", tur="sohbet"); durum(o); yap("1. Kaç çeşit?", S, "is"); durum(o)
sorulu("t2"); j = P("/api/jarvis/sor", {"metin": "boş ver gerek yok", "oturum": "t2"}); d("vazgeçince iş açılmaz", "bıraktım" in j["cevap"] and dp.al("is") is None, j)
sorulu("t3"); j = P("/api/jarvis/sor", {"metin": "saat kaç?", "oturum": "t3"}); d("başka soru cevap sanılmaz", not j.get("is_verildi"), j)
def bosalt():
    while (x := dp.al(None)): dp.bitir(x["id"], "cevap", "tamam", "", False, None)
bosalt()
# ---- kullanıcı az önce konuştu: deneme karışmaz
d("kullanıcı konuşurken deneme başlamaz", K("merhaba nasılsın").get("mesgul"), "")
# ---- ham.py: baştan sona
bosalt(); P("/api/jarvis/sor", {"metin": "merhaba nasılsın", "oturum": "t5"}); yap("YouTube'u açtım.", tur="sohbet"); y = durum("t5"); d("sohbette boş «açtım» olduğu gibi gitmez", y and "yapmadım" in y[0]["cevap"], y)
P("/api/jarvis/sor", {"metin": "bana kasa tablosu hazırla kardeşim", "oturum": "t6"}); yap("Tabii, kasa tablonuzu hazırladım.", tur="sohbet"); durum("t6"); x = dp.al("is"); d("boş «hazırladım» gerçek işe döner", x and "kasa tablosu" in x["metin"], x); x and dp.bitir(x["id"], "cevap", "Hazır.", "", False, None)
import glob
vtp = [p for p in glob.glob("/tmp/dt/**/*.sqlite", recursive=True, include_hidden=True)]
for p in vtp:
    try:
        b = sqlite3.connect(p, timeout=20); b.execute("UPDATE jarvis_mesaj SET zaman = '2020-01-01 00:00:00' WHERE oturum NOT LIKE 'deneme-%'"); b.commit(); b.close()
    except sqlite3.Error: pass
import pathlib; H.YER[0] = pathlib.Path(os.environ["BILGIN_EKIP_KOK"]) / "s.json"; H.YER[0].write_text(json.dumps([{"ad": "a", "sozler": ["ya bana bir un takibi yapsana", "iki çeşit"]}], ensure_ascii=False), encoding="utf-8")
class I: depo = dp
def dondur(n=40):
    for _ in range(n):
        H._S["bak"] = 0; s = H.adim(I); 
        x = dp.al(None)
        if x: dp.bitir(x["id"], "cevap", "[[IS]] un" if x["tur"] == "sohbet" else "1. Kaç çeşit?" if "Cevabım" not in x["metin"] else "Hazır.", "", False, None, S if x["tur"] != "sohbet" and "Cevabım" not in x["metin"] else None); kim.add(x.get("kim"))
        if not s and not x: return
kim = set(); dondur(); z = IY._json(H._yer(), {})["sonuclar"]; d("ham söz: söz → soru → cevap → sonuç, kullanıcının gördüğü gibi", len(z) == 1 and z[0]["durum"] == "bitti" and [q["cevap"][:6] for q in z[0]["cevaplar"]][-1] == "Hazır." and len(z[0]["konusma"]) == 2, z)
d("deneme işi kullanıcının işine yol verir", all(str(q).startswith("Gece denemesi") for q in kim), kim); H._S["bak"] = 0; d("aynı sürümde yeniden koşmaz", H.adim(I) is False)
print("SONUÇ", ok, "geçti", hata, "kaldı", "HATASIZ" if not hata else ""); os._exit(bool(hata))
