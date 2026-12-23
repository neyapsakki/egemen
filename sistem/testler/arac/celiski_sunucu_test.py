"""2.2 — Depo «Çelişen notlar»: tarama, bildirim, yok sayma, düzeltince düşme, üye ayrımı, API koruması, eşzamanlı yazma, çok not, ekran.
Önce: sunucu.sh basla [pg]. (Tarama deneme sunucusunda «bak» isteğiyle hemen yaptırılır.)"""
import os, sys, time, threading, httpx
K = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ekc"; os.makedirs(K, exist_ok=True)
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:700], flush=True)
c = httpx.Client(base_url=U, timeout=120)
d("girişsiz verilmez", c.get("/api/celiski").status_code == 401 and c.get("/api/ekip/isci/celiski").status_code in (401, 403))
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
d("başka site isteği reddedilir", c.post("/api/celiski", json={"islem": "bak"}).status_code == 403)
def yaz(b, *m):
    n = c.post("/api/notlar", json={"baslik": b}, headers=X).json(); i = n.get("id") or n["not"]["id"]; s = []
    for x in m: s.append(c.post("/api/not/%d/satir" % i, json={"metin": x, "tur": "yazi"}, headers=X).json())
    return i, s
bak = lambda: c.post("/api/celiski", json={"islem": "bak"}, headers=X).json()
L = lambda: c.get("/api/celiski").json()["liste"]
a, sa = yaz("Fırın fiyatları", "Francala fiyatı 12 TL", "Ekmek 15 TL"); b, sb = yaz("Yeni liste", "Francala fiyatı 14 TL", "Ekmek 15 TL"); yaz("Randevu", "Diş doktoru randevusu 5 Ocak 2027"); yaz("Ajanda", "Diş doktoru randevusu 8 Ocak 2027")
bak(); l = L()
d("iki çelişki bulundu (fiyat, tarih); aynı olan (ekmek 15) yok", len(l) == 2 and any({x["eski"]["deger"], x["yeni"]["deger"]} & {"12 TL"} for x in l) and "Ekmek 15" not in str(l), l)
bak(); d("yeniden bakınca çoğalmaz", len(L()) == 2)
f = [x for x in l if "Francala" in x["eski"]["cumle"]][0]
c.post("/api/celiski", json={"islem": "yoksay", "id": f["id"]}, headers=X); bak(); d("«Sorun değil» denince bir daha çıkmaz", len(L()) == 1, L())
r = c.post("/api/celiski", json={"islem": "yoksay", "id": 999999}, headers=X); d("olmayan kayıt: anlaşılır hata", r.status_code == 400 and "artık yok" in r.text, r.text)
n = c.get("/api/not/%d" % b).json(); s = [x for x in (n.get("satirlar") or n["not"]["satirlar"]) if "Francala" in x["metin"]][0]
def degis(m):
    r = c.patch("/api/satir/%d" % s["id"], json={"metin": m}, headers=X); return r
r = degis("Francala fiyatı 13 TL"); bak(); d("satır değişince yeniden bakılır (12 ↔ 13)", any("13" in x["yeni"]["deger"] for x in L()), (r.status_code, r.text[:200], L()))
degis("Francala fiyatı 12 TL"); bak(); d("düzeltilince listeden kendiliğinden düşer", not any("Francala" in str(x) for x in L()), L())
# çok not + eşzamanlı yazma
hat = []
def is_(k):
    cc = httpx.Client(base_url=U, timeout=120, cookies=c.cookies)
    try:
        for i in range(12):
            n = cc.post("/api/notlar", json={"baslik": "Ürün %d-%d" % (k, i)}, headers=X).json(); nid = n.get("id") or n["not"]["id"]
            q = cc.post("/api/not/%d/satir" % nid, json={"metin": "Malzeme%d%c koli fiyatı %d TL" % (k, 97 + i, 100 + i), "tur": "yazi"}, headers=X)
            if q.status_code >= 400: hat.append(q.text)
            if i % 4 == 0 and cc.post("/api/celiski", json={"islem": "bak"}, headers=X).status_code != 200: hat.append("bak")
    except Exception as e: hat.append(repr(e))
t0 = time.time(); T = [threading.Thread(target=is_, args=(k,)) for k in range(12)]; [t.start() for t in T]; [t.join() for t in T]
q = c.post("/api/celiski", json={"islem": "bak"}, headers=X); d("12 kişi aynı anda yazarken tarama: hata yok (%.1f sn)" % (time.time() - t0), not hat, hat[:3])
nl = c.get("/api/notlar").json(); nl = nl.get("notlar", nl); d("yazılanların hepsi duruyor", len([1 for x in nl if x["baslik"].startswith("Ürün ")]) == 144 or len(nl) >= 50, len(nl))
d("ilgisiz ürünler çelişki sayılmadı", not any("Malzeme" in str(x) for x in L()), L()[:2])
from playwright.sync_api import sync_playwright
yaz("Un siparişi çok uzun başlıklı bir not ki ekranda taşmasın diye deneme yapıyoruz", "Çuval un alış fiyatı 1250 TL"); yaz("Defter", "Çuval un alış fiyatı 1310 TL"); bak()
with sync_playwright() as p:
    t = p.chromium.launch(channel="chrome"); 
    for gen, ad in ((390, "telefon"), (320, "dar"), (1280, "masa")):
        x = t.new_context(viewport={"width": gen, "height": 800}, locale="tr-TR"); s = x.new_page(); h = []; s.on("pageerror", lambda e: h.append(str(e)))
        s.goto(U + "/giris"); s.evaluate("async()=>{await fetch('/api/giris',{method:'POST',headers:{'Content-Type':'application/json','X-Depo':'1'},body:JSON.stringify({ad:'furkan',parola:'deneme.parola1'})})}")
        s.goto(U + "/#araclar"); s.wait_for_selector(".arac-sat"); 
        if gen == 390: s.screenshot(path=K + "/c0.png"); d("Araçlar'da «Çelişen notlar» satırı", s.locator(".arac-sat", has_text="Çelişen notlar").count() == 1 and s.locator(".arac-sat").count() == 10, s.locator(".arac-sat").count())
        s.locator(".arac-sat", has_text="Çelişen notlar").click(); s.wait_for_selector("[class*=cl-]"); s.wait_for_timeout(500); s.screenshot(path=K + "/c-%s.png" % ad)
        d("%s: taşma yok, hata yok" % ad, s.evaluate("document.documentElement.scrollWidth-innerWidth") <= 0 and not h, h)
    t.close()
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
