"""Depo 2.6.17 — sınav sözü gerçek iş açmaz; deneme işi «yaptım» diye anlatılmaz. Taze sunucu ister."""
import os, sys, tempfile, httpx, json
A = "http://127.0.0.1:5800"; c = httpx.Client(base_url=A, timeout=100); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j: c.post(y, json=j, headers={"X-Depo": "1"}).json(); h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:500])
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); from bilgin_ekip import ayar as EA, depo as DP
EA.yaz({"depo": {"internet": A, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(P("/api/ekip/kod", {})["kod"], {"mac": "aa:bb:cc:dd:ee:29", "ip": "192.168.1.9"}); dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır"})
for i, s in enumerate(("Onu demiyorum sen bilgisayardan yap bilgisayardan.", "Bilgisayarımda haftalık plan için bir Excel hazırla", "Notlarımda robot kol yazan yeri bul", "Bana bir oyun yap")):
    o = "deneme-77%d" % i; dp.istek("POST", "/api/ekip/isci/konus", {"metin": s, "oturum": o}); x = dp.al(); g = x and x["tur"] != "sohbet"
    if x and not g: dp.bitir(x["id"], "cevap", "[[IS]] şunu yap", "", False, None)
    m = dp.istek("GET", "/api/ekip/isci/konus?oturum=" + o)["mesajlar"][-1]["metin"]; y = dp.al(); d("gerçek iş açılmaz: " + s[:34], not g and not y and ("[deneme]" in m or "Hangi işi" in m), (x, m, y))
dp.istek("POST", "/api/ekip/isci/konus", {"metin": "Bana gizli deneme sayfası yap, robot çizsin", "oturum": "deneme-15"}); x = dp.al()
if x["tur"] == "sohbet": dp.bitir(x["id"], "cevap", "[[IS]] sayfa", "", False, None); dp.istek("GET", "/api/ekip/isci/konus?oturum=deneme-15"); x = dp.al()
d("ham söz denemesi iş açar (eskisi gibi)", x and x["kim"].startswith("Gece denemesi"), x); dp.bitir(x["id"], "teslim", "Yaptım.", "", False, None)
P("/api/jarvis/sor", {"metin": "bugün ne düşünüyorsun", "oturum": "k1"}); x = dp.al(); d("deneme işi kullanıcıya «bitirdiğin iş» diye geçmez", "gizli deneme sayfası" not in x["metin"], x["metin"][-900:])
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
