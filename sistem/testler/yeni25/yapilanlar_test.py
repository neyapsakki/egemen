"""Depo 2.5.5: Yapılanlar sayfası (video oynar, sayfa çalışır, resim açılır), konuşma uygulamasının cihaz anahtarıyla ses bağlantısı. Sunucu: arac/sunucu.sh basla"""
import json, os, subprocess, sys, tempfile, time
import httpx
U = os.environ.get("U", "http://127.0.0.1:5800"); X = {"X-Depo": "1"}; hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
c = httpx.Client(base_url=U, timeout=30); d("giriş", c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}).json().get("ok"))
w = httpx.Client(base_url=U, timeout=30); k = c.post("/api/ekip/kod", headers=X).json()["kod"]; A = dict(X, **{"X-Ekip-Anahtar": w.post("/api/ekip/isci/eslestir", json={"kod": k, "ad": "Asıl"}, headers=X).json()["anahtar"]})
T = tempfile.mkdtemp(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=320x480:d=3", "-pix_fmt", "yuv420p", T + "/film.mp4"], check=True)
def is_(metin, durum="teslim", **dos):
    c.post("/api/ekip/isler", json={"metin": metin, "tur": "otomatik"}, headers=X); j = None
    for _ in range(20):
        j = w.post("/api/ekip/isci/al", headers=A).json()["is"]
        if j and j["metin"] == metin: break
    for ad, v in dos.items():
        ad = ad.replace("__", "-").rsplit("_", 1); r = w.post("/api/ekip/isci/is/%d/dosya?ad=%s" % (j["id"], ".".join(ad)), content=v, headers=A); assert r.json().get("ok"), r.text
    w.post("/api/ekip/isci/is/%d" % j["id"], json={"islem": "bitir", "durum": durum, "sonuc": "oldu"}, headers=A); return j["id"]
s_ = str(int(time.time())); OY = b"<html><head><title>Oyun</title></head><body><h1 id=a>bekliyor</h1><script>localStorage.setItem('a','7');document.getElementById('a').textContent='puan '+localStorage.getItem('a')</script></body></html>"
png = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../depo/statik/ikon-192.png"), "rb").read()
i1 = is_("Film yap " + s_, film_mp4=open(T + "/film.mp4", "rb").read(), film__kareler_jpg=png); i2 = is_("Oyun yap " + s_, oyun_html=OY); i3 = is_("Resim yap " + s_, resim_png=png); i4 = is_("Yarım iş " + s_, "danisma", uyg_apk=b"PK" * 50); i5 = is_("Boş iş " + s_); i6 = is_("Resim yap " + s_, resim_png=png)
l = c.get("/api/ekip/yapilanlar").json()["liste"]; b = {x["id"]: x for x in l}
d("dosyası olan bitmiş işler; aynı isteğin sonuncusu; ara ürün yok", i1 in b and i2 in b and i6 in b and i3 not in b and i5 not in b and [y["ad"] for y in b[i1]["dosyalar"]] == ["film.mp4"] and b[i4]["tam"] is False and b[i4]["tur"] == "uygulama", [b.get(i) for i in (i1, i2, i3, i4, i5, i6)])
r = c.get("/api/ekip/is/%d/dosya/film.mp4?ac=1" % i1, headers={"Range": "bytes=0-99"}); d("video yerinde açılır, ileri sarılır", r.status_code == 206 and "inline" in r.headers["content-disposition"] and r.headers["content-type"] == "video/mp4", r.headers); r = c.get("/api/ekip/is/%d/dosya/oyun.html?ac=1" % i2); d("sayfa dosyası Depo adresinde çalıştırılmaz (iner)", "attachment" in r.headers["content-disposition"], r.headers)
d("girişsiz görülmez", httpx.get(U + "/api/ekip/yapilanlar", follow_redirects=False).status_code in (401, 303, 302))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    t = p.chromium.launch(); s = t.new_context(viewport={"width": 390, "height": 800}); s.add_cookies([{"name": n, "value": v, "url": U} for n, v in c.cookies.items()]); s = s.new_page(); H = []; s.on("pageerror", lambda e: H.append(str(e)))
    s.goto(U + "/#ekip"); s.click("text=Yapılanlar", timeout=15000); s.wait_for_selector(".yap-sat"); time.sleep(1.5); s.screenshot(path="/tmp/yap1.png"); d("Asistan'dan tek dokunuşla açılır, taşma yok", s.evaluate("document.documentElement.scrollWidth") <= 390)
    s.click(".yap-sat:has-text('Film yap %s') >> text=İzle" % s_); s.wait_for_selector(".izleyici video"); time.sleep(1.5); d("video oynar", s.evaluate("document.querySelector('.izleyici video').currentTime") > 0 or s.evaluate("document.querySelector('.izleyici video').readyState") >= 2); s.screenshot(path="/tmp/yap2.png"); s.click(".izleyici button")
    s.click(".yap-cips >> text=Oyun ve sayfa"); d("türe göre süzülür", s.locator(".yap-sat:has-text('Film yap')").count() == 0); s.click(".yap-sat:has-text('Oyun yap %s') >> text=Çalıştır" % s_); f = s.wait_for_selector("iframe", timeout=10000).content_frame(); f.wait_for_selector("text=puan 7", timeout=10000); d("sayfa telefonda çalışır, kayıt tutar", True)
    d("sayfa hatası yok", not H, H); t.close()
# konuşma uygulaması: cihaz anahtarı
import asyncio, websockets
j = c.post("/api/egemen/cihaz", json={"ad": "Yaz"}, headers=X).json(); an = j["qr"].split("anahtar=")[1]
async def bag(h):
    try:
        async with websockets.connect(U.replace("http", "ws") + "/ws/ses?bicim=pcm&komut=1", additional_headers=h) as q:
            return json.loads(await asyncio.wait_for(q.recv(), 60))
    except Exception as e: return "%s %s" % (type(e).__name__, e)
r = asyncio.run(bag({"Authorization": "Bearer " + an})); d("cihaz anahtarıyla ses bağlantısı açılır", isinstance(r, dict), r); r = asyncio.run(bag({"Authorization": "Bearer egm_" + "x" * 40})); d("yanlış anahtar reddedilir", isinstance(r, str), r); r = asyncio.run(bag({"Authorization": "Bearer " + an, "Origin": "https://kotu.example"})); d("başka siteden anahtarla bile girilmez", isinstance(r, str), r)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
