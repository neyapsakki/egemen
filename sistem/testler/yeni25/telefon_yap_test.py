"""Depo 2.5.6: Egemen uygulamasının içindeki «Yapılanlar» (bilet kapısı): iş verme, gidişi görme, dosyayı açma; başka hiçbir yere geçit yok. Sunucu: arac/sunucu.sh basla"""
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
j = c.post("/api/egemen/cihaz", json={"ad": "Telefon"}, headers=X).json(); an, cid = j["qr"].split("anahtar=")[1], j["id"]; t = httpx.Client(base_url=U, timeout=30)
d("anahtarsız bilet yok", t.post("/v1/bilet").status_code == 401 and t.post("/v1/bilet", headers={"Authorization": "Bearer egm_" + "x" * 40}).status_code == 401)
Y = t.post("/v1/bilet", headers={"Authorization": "Bearer " + an}).json()["yol"]; d("bilet alınır", Y.startswith("/v1/yap/") and len(Y) > 45, Y)
l = t.get(Y + "liste").json(); d("liste: yapılanlar + işler", {i1, i2, i6} <= {x["id"] for x in l["yapilan"]} and any(x["id"] == i5 for x in l["isler"]), l)
d("uydurma bilet geçmez", t.get("/v1/yap/" + "a" * 43 + "/liste").status_code == 401 and t.get("/v1/yap/" + "a" * 43 + "/d/%d/film.mp4" % i1).status_code == 401)
d("bilet başka kapıyı açmaz", all(t.get(p, follow_redirects=False).status_code in (401, 303, 302, 403, 404) for p in ("/api/notlar", "/api/dosyalar", "/api/ekip/isler", "/api/dugme", Y + "../../../api/notlar")) and not t.cookies)
d("klasör dışına çıkılmaz", t.get(Y + "d/%d/..%%2f..%%2fdepo.db" % i1).status_code in (400, 404)); d("form ile iş verilemez (başka siteden)", t.post(Y + "is", data={"metin": "x"}).status_code == 415)
r = t.get(Y + "d/%d/uyg.apk" % i4); d("APK kurulabilir türde iner", r.headers["content-type"] == "application/vnd.android.package-archive" and "attachment" in r.headers["content-disposition"], r.headers)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); s = b.new_page(viewport={"width": 390, "height": 800}); H = []; s.on("pageerror", lambda e: H.append(str(e))); s.on("console", lambda e: e.type == "error" and H.append(e.text))
    s.goto(U + Y); s.wait_for_selector(".i"); time.sleep(1); s.screenshot(path="/tmp/ty1.png"); d("taşma yok", s.evaluate("document.documentElement.scrollWidth") <= 390)
    s.click(".i:has-text('Film yap %s') >> text=İzle" % s_); s.wait_for_selector("#ic video"); time.sleep(1.5); d("video açılır", s.evaluate("document.querySelector('#ic video').readyState") >= 2); s.click("#iz button"); time.sleep(.5); d("kapanır, sayfa kalır", s.locator("#iz").is_hidden() and s.locator(".i").count() > 0)
    s.click(".i:has-text('Oyun yap %s') >> text=Çalıştır" % s_); f = s.wait_for_selector("#ic iframe").content_frame(); f.wait_for_selector("text=puan 7"); time.sleep(1); d("oyun çalışır", True); s.go_back(); time.sleep(.5); d("geri tuşu oyunu kapatır", s.locator("#iz").is_hidden())
    s.click(".i:has-text('Oyun yap %s') >> text=Çalıştır" % s_); s.wait_for_selector("#ic iframe"); u = s.evaluate("document.querySelector('#ic iframe').src"); d("oyunun kaydı saklanır", '"a": "7"' in t.get(u.replace(U, "")).text, t.get(u.replace(U, "")).text[:300]); s.click("#iz button")
    s.fill("textarea", "Uçak oyunu yap " + s_); s.click("text=Yap >> nth=0") if False else s.click("button.a:text-is('Yap')"); s.wait_for_selector("text=Ne yapıyor"); n = w.post("/api/ekip/isci/al", headers=A).json()["is"]; d("telefondan iş verilir", n and n["metin"] == "Uçak oyunu yap " + s_, n)
    w.post("/api/ekip/isci/is/%d" % n["id"], json={"islem": "olay", "tur": "adim", "metin": "Uçağı çiziyorum"}, headers=A); s.wait_for_selector("text=Uçağı çiziyorum", timeout=8000); d("ne yaptığı canlı görünür", True); s.screenshot(path="/tmp/ty2.png")
    w.post("/api/ekip/isci/is/%d/dosya?ad=ucak.html" % n["id"], content=OY, headers=A); w.post("/api/ekip/isci/is/%d" % n["id"], json={"islem": "bitir", "durum": "teslim", "sonuc": "Oyun hazır."}, headers=A); s.wait_for_selector("text=Oyun hazır.", timeout=8000); s.wait_for_selector("text=Çalıştır", timeout=5000); d("biten iş yerinde çalıştırılır", True); s.fill("#duz", "Uçak büyük olsun"); s.click("text=Düzelt"); s.wait_for_selector("text=Ne yapıyor", timeout=8000); n2 = w.post("/api/ekip/isci/al", headers=A).json()["is"]; d("düzeltme istenir", n2 and n2["id"] == n["id"] and n2["talimat"] == "Uçak büyük olsun", n2)
    s.click("text=Bırak"); s.click("text=Emin misin"); time.sleep(1); d("iki dokunuşla bırakılır", w.get("/api/ekip/isci/is/%d" % n["id"], headers=A).json().get("iptal") or c.get("/api/ekip/is/%d" % n["id"]).json()["is"]["iptal"]); w.post("/api/ekip/isci/is/%d" % n["id"], json={"islem": "bitir", "durum": "iptal", "sonuc": ""}, headers=A)
    d("sayfa hatası yok", not H, H); b.close()
c.post("/api/egemen/cihaz", json={"kaldir": cid}, headers=X); d("telefon kaldırılınca bilet de ölür", t.get(Y + "liste").status_code == 401 and t.get(Y + "d/%d/film.mp4" % i1).status_code == 401)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
