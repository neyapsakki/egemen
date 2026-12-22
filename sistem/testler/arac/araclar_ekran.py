"""2.1 — Araçlar ekranları (gerçek tarayıcı, telefon boyu) deneme Depo'suna karşı."""
import shutil, sys, time
from playwright.sync_api import sync_playwright
import httpx
K = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ekr"; import os; os.makedirs(K, exist_ok=True)
U = "http://127.0.0.1:5800"; ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:500], flush=True)
D = "/tmp/dt/v/BilginDepo/Dosyalar/"; shutil.copy("/tmp/f3c/f3-chair_p.glb", D + "koltuk.glb"); shutil.copy("/tmp/pr/plaka.stl", D + "plaka.stl")
c = httpx.Client(base_url=U, timeout=60); X = {"X-Depo": "1"}
d("girişsiz /linux dosyası verilmez", c.get("/linux/cekirdek.bin").status_code == 303 and c.get("/api/takip").status_code == 401)
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
d("başka site isteği reddedilir", c.post("/api/arac", json={"kur": "linux"}).status_code == 403)
d("dosya adı kaçışı yok", c.get("/linux/..%2f..%2fgizli.json").status_code in (404, 303) and c.get("/linux/gizli.json").status_code == 404)
d("iç adres takibi reddi", "bakılamaz" in c.post("/api/takip", json={"adres": "http://127.0.0.1:5800/saglik", "islem": "dene"}, headers=X).text)
for b, m in (("Fiyat kararı", "Ocak başında ekmeğe zam yaptık, 12 liradan 15 liraya çıktı"), ("Araba", "Kamyonetin fren balataları değişti"), ("Doktor", "Tansiyon ilacı sabah aç karnına")):
    n = c.post("/api/notlar", json={"baslik": b}, headers=X).json(); c.post("/api/not/%d/satir" % (n.get("id") or n["not"]["id"]), json={"metin": m, "tur": "yazi"}, headers=X)
with sync_playwright() as p:
    t = p.chromium.launch(channel="chrome", args=["--enable-unsafe-swiftshader"]); b = t.new_context(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True, locale="tr-TR", timezone_id="Europe/Istanbul")
    s = b.new_page(); h = []; s.on("pageerror", lambda e: h.append(str(e))); s.on("console", lambda m: h.append(m.text) if m.type == "error" else None)
    s.goto(U + "/giris"); s.evaluate("""async()=>{await fetch('/api/giris',{method:'POST',headers:{'Content-Type':'application/json','X-Depo':'1'},body:JSON.stringify({ad:'furkan',parola:'deneme.parola1'})})}""")
    tas = lambda: s.evaluate("document.documentElement.scrollWidth - innerWidth")
    s.goto(U + "/#araclar"); s.wait_for_selector(".arac-sat"); s.screenshot(path=K + "/1-araclar.png"); d("Araçlar açıldı, taşma yok", s.locator(".arac-sat").count() == 8 and tas() <= 0, tas())
    for ad in ("Linux", "Anlamıyla"): s.locator(".arac-sat", has_text=ad).locator("button").click(); s.wait_for_timeout(700)
    s.screenshot(path=K + "/2-kurulurken.png"); t0 = time.time()
    s.wait_for_function("document.querySelectorAll('.arac-sat .dugme').length===0", timeout=240000); d("Linux ve anlam modeli ekrandan kuruldu (%.0f sn)" % (time.time() - t0), True); s.screenshot(path=K + "/3-kuruldu.png")
    s.evaluate("location.hash='#dosyalar/Dosyalar'"); s.wait_for_selector("text=koltuk.glb"); s.click("text=koltuk.glb"); s.wait_for_function("/üçgen/.test(document.querySelector('.uc-bilgi').textContent)", timeout=60000); s.wait_for_timeout(1200); s.screenshot(path=K + "/4-koltuk.png"); d("GLB açıldı", True); print("  ", s.inner_text(".uc-bilgi"))
    s.click(".izleyici [data-k]"); s.click("text=plaka.stl"); s.wait_for_function("/üçgen/.test(document.querySelector('.uc-bilgi').textContent)", timeout=60000); s.wait_for_timeout(800); s.screenshot(path=K + "/5-plaka.png"); d("STL açıldı, ölçü doğru", "80 × 50 × 5 mm" in s.inner_text(".uc-bilgi"), s.inner_text(".uc-bilgi")); s.click(".izleyici [data-k]")
    s.evaluate("location.hash='#takip'"); s.wait_for_selector("#tkYeni"); s.click("#tkYeni"); s.fill("#tkAdres", "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"); s.click("[data-t]"); s.wait_for_selector("#tkAd, .hata-yazi", timeout=60000); s.screenshot(path=K + "/6-takip-ekle.png"); print("  ", s.inner_text("#tkSonuc")[:200].replace("\n", " | "))
    d("gerçek siteden fiyat okundu", s.locator("#tkAd").count() == 1)
    s.fill("#tkHedef", "40"); s.click("[data-t]"); s.wait_for_selector(".arac-sat"); s.wait_for_timeout(3000); s.screenshot(path=K + "/7-takip.png"); d("takip listede, taşma yok", s.locator(".arac-sat").count() == 1 and tas() <= 0)
    s.locator(".arac-sat").click(); s.wait_for_selector("[data-sil]"); s.screenshot(path=K + "/8-takip-ac.png"); s.click("[data-sil]"); d("silmede iki dokunuş", "Emin" in s.inner_text("[data-sil]")); s.click("[data-sil]"); s.wait_for_selector(".bos"); d("silindi", True)
    s.wait_for_timeout(1000); t1 = time.time()
    while time.time() - t1 < 60 and not c.get("/api/ara", params={"q": "ekmek ücretini artırmıştık"}).json().get("yakin"): time.sleep(3)
    s.evaluate("location.hash='#ara/'+encodeURIComponent('ekmek ücretini artırmıştık')"); s.wait_for_selector("text=Anlamca yakın", timeout=20000); s.screenshot(path=K + "/9-ara.png"); d("anlamıyla arama ekranda doğru notu buldu", "Fiyat kararı" in s.inner_text("#icerik"), s.inner_text("#icerik"))
    s.goto(U + "/#araclar"); s.wait_for_selector(".arac-sat"); s.locator(".arac-sat", has_text="Linux").first.click(); s.wait_for_selector("[data-t=sade]", timeout=20000); s.click("[data-t=sade]"); s.wait_for_function("document.getElementById('durum').textContent==='hazır'", timeout=200000); s.wait_for_timeout(500); s.screenshot(path=K + "/10-linux.png"); d("Depo'nun içinden Linux açıldı", True)
    s.click("#geri"); s.wait_for_timeout(1500); d("Geri düğmesi Depo'ya döndü", "#araclar" in s.url, s.url)
    d("ekranda hata yok", not [x for x in h if "favicon" not in x], h); t.close()
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
