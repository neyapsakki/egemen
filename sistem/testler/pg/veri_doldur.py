"""Taşıma testi için gerçekçi veri: Türkçe notlar, üye, üyenin notu, hatırlatma."""
import httpx
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
c = httpx.Client(base_url=U, timeout=30); assert c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}).json()["ok"]
for b, satirlar in [("Un siparişleri", ["Perşembe 40 çuval un", "Şeker 2 çuval", "Fatura: ÖRNEK Değirmen"]),
                    ("İş listesi", ["Fırın bakımı", "Çay ocağı temizliği", "ğüşiöç ĞÜŞİÖÇ İı harfleri"]),
                    ("Boş not", [])]:
    nid = c.post("/api/notlar", json={"baslik": b}, headers=X).json()["id"]
    for s in satirlar:
        r = c.post("/api/not/%d/satir" % nid, json={"metin": s}, headers=X).json(); assert r.get("ok"), r
r = c.post("/api/kullanicilar", json={"ad": "ornekuye", "parola": "uye.parola1", "klasor": "Uyeler/ornek"}, headers=X).json(); assert r.get("ok"), r
u = httpx.Client(base_url=U, timeout=30); assert u.post("/api/giris", json={"ad": "ornekuye", "parola": "uye.parola1", "klasor": "Uyeler/ornek"}).json()["ok"]
nid = u.post("/api/notlar", json={"baslik": "Üyenin özel notu"}, headers=X).json()["id"]
u.post("/api/not/%d/satir" % nid, json={"metin": "Bu satırı yalnız üye görür: ÖZEL"}, headers=X)
print("veri hazır")
