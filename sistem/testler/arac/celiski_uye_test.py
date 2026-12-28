"""2.2 — çelişki: üye notları ana hesaba, ana hesabınki üyeye karışmaz; kendiliğinden (40 sn'de bir) tarama ve tek bildirim. Önce: sunucu.sh basla [pg]"""
import httpx, sys, time
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; h = 0
def d(ad, k, ek=""):
    global h; print("✔" if k else "✘", ad, "" if k else str(ek)[:500]); h += not k
def gir(a, p): c = httpx.Client(base_url=U, timeout=60); r = c.post("/api/giris", json={"ad": a, "parola": p}); assert r.status_code == 200, r.text; return c
def yaz(c, b, m): n = c.post("/api/notlar", json={"baslik": b}, headers=X).json(); r = c.post("/api/not/%d/satir" % (n.get("id") or n["not"]["id"]), json={"metin": m, "tur": "yazi"}, headers=X); assert r.status_code < 300, r.text
a = gir("furkan", "deneme.parola1"); r = a.post("/api/kullanicilar", json={"ad": "ornek", "parola": "uye.parola12", "klasor": "ornek", "kota_gb": 1}, headers=X); d("üye açıldı", r.status_code < 300, r.text)
u = gir("ornek", "uye.parola12")
yaz(a, "Fiyat", "Simit 10 TL"); yaz(u, "Benim", "Simit 11 TL"); yaz(u, "Kira", "Dükkân kirası 5000 TL"); yaz(u, "Kira 2", "Dükkân kirası 6000 TL"); yaz(a, "Un", "Çuval un 850 TL"); yaz(a, "Un yeni", "Çuval un 900 TL")
t = time.time(); L = lambda c: c.get("/api/celiski").json().get("liste") or []
while time.time() - t < 130 and not (L(a) and L(u)): time.sleep(4)
la, lu = L(a), L(u); d("kendiliğinden bulundu (%.0f sn)" % (time.time() - t), la and lu, (la, lu))
d("ana hesap yalnız kendi çelişkisini görüyor", len(la) == 1 and "un" in la[0]["eski"]["cumle"], la); d("üye yalnız kendininkini görüyor", len(lu) == 1 and "kira" in lu[0]["eski"]["cumle"], lu)
r = u.post("/api/celiski", json={"islem": "yoksay", "id": la[0]["id"]}, headers=X); d("üye ana hesabınkini kapatamaz", len(L(a)) == 1); print("SONUÇ:", "HATASIZ" if not h else h); sys.exit(bool(h))
