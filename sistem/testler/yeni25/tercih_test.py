"""Depo 2.6.8 — kalıcı sözler. Önce: arac/sunucu.sh basla"""
import os, sys, tempfile, httpx, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depo import tercih as T
C = str.maketrans("çğıöşüâîûİI", "cgiosuaiuii"); duz = lambda s: s.translate(C).lower(); ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:500], flush=True)
for s, b in (("Bundan sonra bana kısa cevap ver", 1), ("Bir daha bana güncelle deme", 1), ("Her zaman önce sorarak ilerle", 1), ("Hep böyle yaz, uzatma", 1), ("sakın bana uzun uzun anlatma", 1), ("bir daha ne zaman gelir", 0), ("Ahmet her zaman geç gelir", 0),
             ("bundan sonra ne yapacağız, biliyor musun", 0), ("her zaman sabah 8'de ilacı hatırlat", 0), ("ekmek nasıl yapılır", 0), ("bana un takibi hazırla", 0), ("bundan sonra gelen siparişleri not al", 0)): d(s, T.kalici_mi(duz(s)) == bool(b))
U = "http://127.0.0.1:5800"; c = httpx.Client(base_url=U, timeout=100); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j: c.post(y, json=j, headers={"X-Depo": "1"}).json(); J = lambda m, o="k1": P("/api/jarvis/sor", {"metin": m, "oturum": o})
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); from bilgin_ekip import ayar as EA, depo as DP
EA.yaz({"depo": {"internet": U, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(P("/api/ekip/kod", {})["kod"], {"mac": "aa:bb:cc:dd:ee:29", "ip": "192.168.1.9"}); dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır"})
j = J("Bundan sonra bana kısa cevap ver"); d("saklandığını söyler", "aklımda" in j["cevap"], j)
J("ekmek neden kabarır", "k2"); x = dp.al("sohbet"); y = json.loads(x["metin"])["sistem"]; d("başka sohbette de yapay zekâya hatırlatılır", "Bundan sonra bana kısa cevap ver" in y, y[-600:]); dp.bitir(x["id"], "cevap", "Maya gaz çıkarır.", "", False, None); c.get("/api/jarvis/durum?oturum=k2")
J("Bu konuda sen de biraz da sorarak ilerle. Doğru anlıyor mu anlamıyor mu, anladın mı?", "k3"); x = dp.al("sohbet"); dp.bitir(x["id"], "cevap", "Anladım. Bundan sonra önce soracağım.", "", False, None); q = c.get("/api/jarvis/durum?oturum=k3").json()["yeni"]; d("verdiği söz havada kalmaz", q and "aklıma yazdım" in q[0]["cevap"], q)
j = J("neleri aklında tutuyorsun"); d("listeler", "1. Bundan sonra" in j["cevap"] and "2. Bu konuda" in j["cevap"], j); j = J("1'i unut"); d("birini unutur", "kısa cevap" in j["cevap"], j); j = J("neleri aklında tutuyorsun"); d("kalan durur", "kısa cevap" not in j["cevap"] and "sorarak" in j["cevap"], j)
j = J("bundan sonra tabloları sade yap, şimdi bana un tablosu hazırla", "k4"); d("içinde iş varsa iş de sürer", j["beyin"] == "bekliyor", j)
# 2.6.11: «öyle demedim» denen gerçek söz havuza girer, bilgisayardaki parça okuyabilir
x = dp.al("sohbet"); dp.bitir(x["id"], "cevap", "Olur.", "", False, None) if x else None
J("ekmek niye kabarmıyor kışın", "k9"); x = dp.al("sohbet"); dp.bitir(x["id"], "cevap", "Ekmek fırında 220 derecede pişer.", "", False, None); r9 = c.get("/api/jarvis/durum?oturum=k9").json(); d("cevap geldi", "220" in json.dumps(r9, ensure_ascii=False), (json.loads(x["metin"]).get("soru"), x["id"], r9)); J("yok ya öyle demedim, yanlış anladın, mayayı soruyorum", "k9")
q = dp.istek("GET", "/api/ekip/isci/sozler")["sozler"]; d("yanlış anlaşılan söz havuzda", len(q) == 1 and "kışın" in q[0]["soz"] and "220" in q[0]["cevap"] and "mayayı" in q[0]["duzeltme"], q)
print("SONUÇ", ok, hata, "HATASIZ" if not hata else ""); os._exit(bool(hata))
