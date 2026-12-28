"""Depo'nun API'den görünen hâlinin özeti (taşıma öncesi / sonrası karşılaştırmak için)."""
import httpx, json, sys, hashlib
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
def giris(ad, p):
    c = httpx.Client(base_url=U, timeout=30); r = c.post("/api/giris", json={"ad": ad, "parola": p}).json(); assert r.get("ok"), r; return c
o = {}
c = giris("furkan", "deneme.parola1")
nl = c.get("/api/notlar").json()["notlar"]
o["notlar"] = sorted((n["id"], n["baslik"], n.get("satir_sayisi")) for n in nl)
o["not_icerik"] = {n["id"]: [(s["id"], s["metin"], s.get("bicim"), s.get("tamam")) for s in c.get("/api/not/%d" % n["id"]).json()["not"]["satirlar"]] for n in nl}
for q in ["çuval", "CUVAL", "siparis", "Sipariş", "fatura", "un sip"]:
    o["ara:" + q] = sorted(n["id"] for n in c.get("/api/notlar", params={"q": q}).json()["notlar"])
o["hatirlatma"] = sorted((h["id"], h["metin"], h["zaman"], h["durum"]) for h in c.get("/api/hatirlatma?hepsi=1").json()["hatirlatmalar"])
o["isler"] = sorted((i["id"], i["durum"], i["tur"]) for i in c.get("/api/ekip/isler").json()["isler"])
o["kullanicilar"] = sorted((u["id"], u["ad"], u.get("rol")) for u in c.get("/api/kullanicilar").json()["kullanicilar"])
o["egemen_cihaz"] = sorted((x["id"], x["ad"]) for x in c.get("/api/egemen/cihaz").json()["cihazlar"])
o["gecmis_sayi"] = len(c.get("/api/gecmis").json().get("gecmis", []))
u = giris("ornekuye", "uye.parola1")
ul = u.get("/api/notlar").json()["notlar"]
o["uye_notlar"] = sorted((n["id"], n["baslik"]) for n in ul)
o["uye_ara"] = sorted(n["id"] for n in u.get("/api/notlar", params={"q": "ÖZEL"}).json()["notlar"])
s = json.dumps(o, ensure_ascii=False, sort_keys=True, default=str)
open(sys.argv[1], "w").write(s)
print("özet:", hashlib.sha256(s.encode()).hexdigest()[:16], "| not:", len(o["notlar"]), "| satır:", sum(len(v) for v in o["not_icerik"].values()),
      "| ara çuval:", o["ara:çuval"], "| üye not:", len(o["uye_notlar"]), "| iş:", len(o["isler"]))
