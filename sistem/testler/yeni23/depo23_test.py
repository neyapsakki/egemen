"""2.3 — Fişler, Uygulamalarım, Sözler, gece işi, uyandırma, yedek denemesi, özellik düğmeleri. Önce: arac/sunucu.sh basla [pg]"""
import io, os, sys, time, json, threading, sqlite3, glob, httpx, datetime as D
K = sys.argv[1] if len(sys.argv) > 1 else "/tmp/e23"; os.makedirs(K, exist_ok=True)
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:900], flush=True)
c = httpx.Client(base_url=U, timeout=180)
for y in ("/api/fis", "/api/uygulama", "/api/sozler", "/api/dugme", "/uygulama/1/", "/fis/1/resim"): d("girişsiz kapalı: " + y, c.get(y).status_code == 401)
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
P = lambda y, j=None, **k: c.post(y, json=j or {}, headers=X, **k)
d("başlıksız yazma reddedilir", c.post("/api/fis?ad=a.jpg", content=b"x").status_code == 403 and c.post("/api/dugme", json={"ad": "fis", "deger": False}).status_code == 403)
# ---------------- fiş
F = open("/tmp/f2/e/fatura.jpg", "rb").read()
def bekle(fid, sn=60):
    for _ in range(sn * 2):
        x = c.get("/api/fis/%d" % fid).json()["fis"]
        if x["durum"] != "okunuyor": return x
        time.sleep(.5)
    return x
i1 = c.post("/api/fis?ad=fatura.jpg", content=F, headers=X).json(); x = bekle(i1["id"])
d("fatura okundu: toplam, tarih, 3 kalem, sağlama tuttu", x["toplam"] == 4358150 and x["tarih"] == "2026-12-14" and len(x["kalemler"]) == 3 and x["durum"] == "tamam" and [k["tutar"] for k in x["kalemler"]] == [3400000, 624000, 291000], x)
d("fotoğrafın aslı aynen saklandı", c.get("/fis/%d/resim" % i1["id"]).content == F)
i2 = c.post("/api/fis?ad=bozuk.jpg", content=b"resim degil", headers=X).json(); x2 = bekle(i2["id"])
d("bozuk fotoğraf: uydurma yok, «bakın» der", x2["durum"] == "bak" and x2["toplam"] is None and "yeniden çekin" in x2["neden"], x2)
d("fotoğraf olmayan tür reddedilir", c.post("/api/fis?ad=a.exe", content=b"MZ", headers=X).status_code == 400 and c.post("/api/fis?ad=a.jpg", content=b"", headers=X).status_code == 400)
def fis(satici, tarih, kalem, toplam=None):
    q = c.post("/api/fis?ad=b.jpg", content=b"x", headers=X).json()["id"]; bekle(q)
    r = P("/api/fis/%d" % q, {"islem": "duzelt", "satici": satici, "tarih": tarih, "toplam": toplam or "%.2f" % sum(float(t) for _, t in kalem), "kalemler": [{"ad": a, "tutar": t} for a, t in kalem]}); assert r.status_code == 200, r.text; return q
B = D.date.today(); gecen = (B.replace(day=1) - D.timedelta(days=3)).isoformat()
f1 = fis("Migros", B.isoformat(), [("Ekmek", "25.00"), ("Süt", "40.50")]); f2 = fis("Shell", gecen, [("Motorin", "1500.00")]); f3 = fis("SEDAŞ Elektrik", gecen, [("Elektrik bedeli", "2300.75")]); f4 = fis("Unlu Mamuller Kırtasiye", B.isoformat(), [("Defter", "99.00")])
S = lambda q: P("/api/jarvis/sor", {"metin": q, "oturum": "t"}).json()
r = S("Una bu ay ne verdim?"); d("«una bu ay ne verdim»: iki un kalemi 40.240,00; «Unlu» sayılmadı", "40.240,00 TL" in r["cevap"] and r["beyin"] == "fis" and "1 fişten" in r["cevap"] and "KDV hariç" in r["cevap"], r)
r = S("geçen ay elektriğe ne kadar ödedim"); d("geçen ay elektrik", "2.300,75 TL" in r["cevap"], r)
r = S("Migros'a bu ay kaç lira verdim?"); d("satıcıya göre fiş toplamı", "65,50 TL" in r["cevap"], r)
r = S("bu ay ne kadar harcadım"); d("bu ay toplam (fiş toplamları)", "43.746,00 TL" in r["cevap"] and "bir bakın" in r["cevap"], r)
r = S("kahveye bu ay ne verdim"); d("olmayan: uydurmaz", "kayıt yok" in r["cevap"], r)
r = S("not al: una zam geldi"); d("not alma bozulmadı", r["beyin"] == "komut" and "Not aldım" in r["cevap"], r)
d("hatalı tutar reddedilir", P("/api/fis/%d" % f1, {"islem": "duzelt", "toplam": "abc"}).status_code == 400)
P("/api/fis/%d" % f1, {"islem": "sil"}); l = c.get("/api/fis").json()["fisler"]; d("silinen listeden düşer, geri gelir", f1 not in [q["id"] for q in l] and P("/api/fis/%d" % f1, {"islem": "geri"}).status_code == 200 and f1 in [q["id"] for q in c.get("/api/fis").json()["fisler"]])
d("fiş arama (kaleme göre)", [q["id"] for q in c.get("/api/fis?q=motorin").json()["fisler"]] == [f2])
# ---------------- üye ayrımı
u = P("/api/kullanicilar", {"ad": "ayse", "parola": "uye.parola22", "klasor": "ornek", "kota_gb": 5}); m = httpx.Client(base_url=U, timeout=60); g = m.post("/api/giris", json={"ad": "ayse", "parola": "uye.parola22"})
d("üye girdi", g.status_code == 200 and u.status_code == 200, (u.text, g.text))
d("üye yöneticinin fişini göremez", m.get("/api/fis").json()["fisler"] == [] and m.get("/api/fis/%d" % i1["id"]).status_code == 400 and m.get("/fis/%d/resim" % i1["id"]).status_code == 400)
mi = m.post("/api/fis?ad=f.jpg", content=F, headers=X).json()["id"]
for _ in range(80):
    q = m.get("/api/fis/%d" % mi).json()["fis"]
    if q["durum"] != "okunuyor": break
    time.sleep(.5)
d("üyenin fişi kendi alanında okundu; yöneticide çoğalmadı", q["toplam"] == 4358150 and len(c.get("/api/fis").json()["fisler"]) == 6, (q, len(c.get("/api/fis").json()["fisler"])))
d("üye düğmeleri değiştiremez", m.post("/api/dugme", json={"ad": "fis", "deger": False}, headers=X).status_code == 403)
# ---------------- işçi + uygulama
kod = P("/api/ekip/kod").json()["kod"]; w = httpx.Client(base_url=U, timeout=60)
an = w.post("/api/ekip/isci/eslestir", json={"kod": kod, "ad": "Asıl", "mac": "AA:BB:CC:DD:EE:FF", "ip": "127.0.0.1"}, headers=X).json()["anahtar"]; W = {"X-Depo": "1", "X-Ekip-Anahtar": an}
W_ = lambda y, j=None: w.post(y, json=j or {}, headers=W).json()
nb = W_("/api/ekip/isci/nabiz", {"surum": "2.4.0", "bilgi": {}}); d("nabız düğmeleri ve uykuyu taşır (30 dk)", nb["ayarlar"]["uyku"] is True and nb["ayarlar"]["uyku_dk"] == 30 and "planlayici" in nb["ayarlar"] and "fis" not in nb["ayarlar"], nb)
P("/api/dugme", {"ad": "uyku_dk", "deger": 60}); P("/api/dugme", {"ad": "sema", "deger": False}); nb = W_("/api/ekip/isci/nabiz", {}); d("düğme değişince işçiye gider", nb["ayarlar"]["uyku_dk"] == 60 and nb["ayarlar"]["sema"] is False)
d("geçersiz düğme / süre reddedilir", P("/api/dugme", {"ad": "x", "deger": 1}).status_code == 400 and P("/api/dugme", {"ad": "uyku_dk", "deger": 7}).status_code == 400); P("/api/dugme", {"ad": "sema", "deger": True}); P("/api/dugme", {"ad": "uyku_dk", "deger": 30})
iid = P("/api/ekip/isler", {"metin": "Sayaç uygulaması yap", "tur": "kod", "karsi": False}).json()["id"]; x = W_("/api/ekip/isci/al")["is"]; assert x["id"] == iid
H = """<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sayaç &amp; Not</title></head><body><button id="b">+</button><p id="n"></p><pre id="s"></pre>
<script>var n=0;try{n=+(localStorage.getItem('n')||0)}catch(e){document.getElementById('s').textContent='LS '+e}document.getElementById('n').textContent=n;document.getElementById('b').onclick=function(){n++;localStorage.setItem('n',n);localStorage.ad='Çörek "ü" </script>';document.getElementById('n').textContent=n};
(async function(){var o=[];try{var r=await fetch('/api/notlar');o.push('fetch:'+r.status)}catch(e){o.push('fetch:engel')}try{o.push('cerez:'+document.cookie)}catch(e){o.push('cerez:engel')}try{o.push('ust:'+parent.document.title)}catch(e){o.push('ust:engel')}
try{await new Promise(function(c,h){var i=new Image();i.onload=c;i.onerror=h;i.src='/statik/sw.js?x='+Math.random()});o.push('img:yuklendi')}catch(e){o.push('img:engel')}document.getElementById('s').textContent=o.join(' | ')})();</script></body></html>""".replace("</script>';", "<\\/script>';")
w.post("/api/ekip/isci/is/%d/dosya?ad=sayac.html" % iid, content=H.encode(), headers=W); W_("/api/ekip/isci/is/%d" % iid, {"islem": "bitir", "durum": "dogrulandi", "sonuc": "## Hazır\n\n**Sayaç** yapıldı.\n\n| Ad | Tutar |\n|---|---|\n| Un | 1.250,50 |\n\n- bir\n- iki <img src=x onerror=alert(1)>", "dogrulama": "deneme", "dogrulama_gecti": True, "motor": {"kanit": "kesin", "ozet": "Sayaç hazır. Toplam 1.250,50 TL."}})
r = P("/api/uygulama", {"is_id": iid, "dosya": "sayac.html"}).json(); uid = r["id"]; d("uygulama eklendi, adı başlıktan", c.get("/api/uygulama").json()["uygulamalar"][0]["ad"] == "Sayaç & Not", r)
h = c.get("/uygulama/%d/" % uid); csp = h.headers["content-security-policy"]; d("kilitli kutu başlığı: sandbox, aynı köken yok, ağ yok", "sandbox" in csp and "allow-same-origin" not in csp and "connect-src 'none'" in csp, csp)
d("başka kişinin uygulaması açılmaz", m.get("/uygulama/%d/" % uid).status_code == 400 and m.post("/api/uygulama/%d/veri" % uid, json={"islem": "yaz", "anahtar": "n", "deger": "9"}, headers=X).status_code == 400 and m.post("/api/uygulama", json={"is_id": iid, "dosya": "sayac.html"}, headers=X).status_code == 403)
d("html olmayan / yol dışına çıkan eklenmez", P("/api/uygulama", {"is_id": iid, "dosya": "../../depo.sqlite"}).status_code == 400 and P("/api/uygulama", {"yol": "../x.html"}).status_code >= 400)
d("kayıt sınırı 2 MB", P("/api/uygulama/%d/veri" % uid, {"islem": "yaz", "anahtar": "b", "deger": "a" * 2100000}).status_code == 400)
# ---------------- söz
n = P("/api/notlar", {"baslik": "Tedarikçi"}).json(); nid = n.get("id") or n["not"]["id"]
c.post("/api/not/%d/satir" % nid, json={"metin": "Ahmet teklifi cumaya yollayacak", "tur": "yazi"}, headers=X)
yarin = (B + D.timedelta(days=1)).isoformat()
j = w.post("/api/ekip/isci/soz", json={"is_id": iid, "sozler": [{"kim": "Veli", "metin": "Kasayı sayacak", "tarih": yarin}, {"kim": "", "metin": "eski", "tarih": "2020-01-01"}, {"metin": "bozuk", "tarih": "xx"}]}, headers=W).json(); d("toplantı sözü aday oldu (geçmiş ve bozuk tarih alınmadı)", j.get("eklenen") == 1, j)
j2 = w.post("/api/ekip/isci/soz", json={"is_id": iid, "sozler": [{"kim": "Veli", "metin": "Kasayı sayacak", "tarih": yarin}]}, headers=W).json(); d("aynı söz ikinci kez eklenmez", j2.get("eklenen") == 0)
a = c.get("/api/sozler").json()["aday"]; d("aday listede; hatırlatma KURULMADI", len(a) == 1 and a[0]["kim"] == "Veli" and not any("Kasayı" in q["metin"] for q in c.get("/api/hatirlatma").json()["hatirlatmalar"]), a)
P("/api/sozler", {"id": a[0]["id"], "islem": "takip"}); ht = [q for q in c.get("/api/hatirlatma").json()["hatirlatmalar"] if "Kasayı" in q["metin"]]; d("«Takip et»: hatırlatma o günün sabahı 09.00", len(ht) == 1 and ht[0]["zaman"] == yarin + " 09:00", ht)
s = c.get("/api/sozler").json(); P("/api/sozler", {"id": s["takip"][0]["id"], "islem": "bitti"}); d("«Oldu»: hatırlatma kalkar", not any("Kasayı" in q["metin"] for q in c.get("/api/hatirlatma").json()["hatirlatmalar"]) and not c.get("/api/sozler").json()["takip"])
d("olmayan söz: anlaşılır hata", P("/api/sozler", {"id": 99999, "islem": "takip"}).status_code == 400)
# ---------------- gece / uyandırma
t = time.localtime(); gi = P("/api/ekip/isler", {"metin": "Gece işi", "gece": True, "karsi": True}).json()["id"]; g_ = c.get("/api/ekip/is/%d" % gi).json()["is"]
gece = t.tm_hour >= 22 or t.tm_hour < 6
if not gece:
    d("gece işi 22.00'yi bekler; işçi almaz", (g_["zaman"] or "")[11:16] == "22:00" and W_("/api/ekip/isci/al")["is"] is None, g_["zaman"])
    P("/api/ekip/is/%d" % gi, {"islem": "hemen"})
x = W_("/api/ekip/isci/al")["is"]; d("«Beklemeden başlat»: işçi aldı, karşı görüş işareti geldi", x and x["id"] == gi and x["secenek"].get("karsi") is True, x)
W_("/api/ekip/isci/is/%d" % gi, {"islem": "bitir", "durum": "cevap", "sonuc": "ok"})
# ---------------- yedek denemesi
y = P("/api/yedek", {"islem": "depo_dene"}).json()["yedek"]["deneme"]; d("yedek açıldı ve sayıldı (yönetici + üye), eksik yok", y["durum"] == "tamam" and y["ayrinti"]["kisiler"]["yönetici"]["fiş"] >= 6 and "ayse" in y["ayrinti"]["kisiler"], y)
print("SONUÇ-API:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok, flush=True)
# ---------------- ekran
from playwright.sync_api import sync_playwright
c.post("/api/ekip/isci/soz", json={}, headers=W)
w.post("/api/ekip/isci/soz", json={"is_id": iid, "sozler": [{"kim": "Zeynep", "metin": "Uzun mu uzun bir söz ki telefonda taşmasın diye yazıyoruz, raf etiketlerini basacak", "tarih": yarin}]}, headers=W)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for gen, ad in ((390, "telefon"), (320, "dar"), (1280, "masa")):
        x = b.new_context(viewport={"width": gen, "height": 800}, locale="tr-TR"); s = x.new_page(); h = []; s.on("pageerror", lambda e: h.append(str(e))); s.on("dialog", lambda q: (h.append("PENCERE " + q.message), q.dismiss()))
        s.goto(U + "/giris"); s.evaluate("async()=>{await fetch('/api/giris',{method:'POST',headers:{'Content-Type':'application/json','X-Depo':'1'},body:JSON.stringify({ad:'furkan',parola:'deneme.parola1'})})}")
        for sy, se in (("araclar", ".arac-sat"), ("fisler", "#fsL .kart"), ("fis/%d" % i1["id"], ".fis-kalem"), ("uygulamalar", ".arac-sat"), ("uygulama/%d" % uid, "iframe"), ("sozler", ".soz-kart"), ("ekip", "#ekL .ekip-is"), ("ekip/%d" % iid, "#eiS table"), ("ayarlar", "#ozL .anahtar"), ("yedek", "#depoDene")):
            s.goto(U + "/#" + sy); s.wait_for_selector(se, timeout=15000); s.wait_for_timeout(350)
            if sy == "ayarlar": s.locator("#ozL").scroll_into_view_if_needed()
            if sy.startswith("ekip/"): s.locator("#eiS").scroll_into_view_if_needed()
            s.screenshot(path="%s/%s-%s.png" % (K, ad, sy.replace("/", "_")))
            t_ = s.evaluate("document.documentElement.scrollWidth-innerWidth")
            if t_ > 0 or h: d("%s %s" % (ad, sy), False, (t_, h)); h.clear()
        if gen == 390:
            s.goto(U + "/#uygulama/%d" % uid); f = s.frame_locator("iframe"); f.locator("#b").click(); f.locator("#b").click(); s.wait_for_timeout(900); so = f.locator("#s").inner_text()
            d("kutudaki program nota, çereze, sayfaya, ağa erişemez", "fetch:engel" in so and "ust:engel" in so and "img:engel" in so and "depo" not in so.split("cerez:")[1].split("|")[0], so)
            s.goto(U + "/#notlar"); s.wait_for_timeout(500)
            y2 = b.new_context(viewport={"width": 390, "height": 800}); s2 = y2.new_page(); s2.goto(U + "/giris"); s2.evaluate("async()=>{await fetch('/api/giris',{method:'POST',headers:{'Content-Type':'application/json','X-Depo':'1'},body:JSON.stringify({ad:'furkan',parola:'deneme.parola1'})})}"); s2.goto(U + "/#uygulama/%d" % uid); s2.wait_for_timeout(900)
            d("kayıt başka telefonda da duruyor", s2.frame_locator("iframe").locator("#n").inner_text() == "2" and "Çörek" in c.get("/uygulama/%d/" % uid).text, s2.frame_locator("iframe").locator("#n").inner_text())
            s.goto(U + "/#ekip/%d" % iid); s.wait_for_selector("#eiS table"); d("sonuç biçimli; içindeki HTML çalışmadı", s.locator("#eiS h4").count() == 1 and s.locator("#eiS img").count() == 0 and s.locator("#eiS td.sg").count() == 1)
            s.goto(U + "/#fisler"); s.fill("#fsAra", "una bu ay ne verdim"); s.click("#fsSor"); s.wait_for_selector(".fis-cevap"); d("Fişler sayfasında soru cevaplandı", "40.240,00" in s.locator(".fis-cevap").inner_text())
            s.goto(U + "/#ekip"); s.wait_for_selector("#ekGece"); s.click("#ekGece"); s.click("#ekKarsi"); d("Geceye bırak / Karşı görüş seçilir ve açıklar", "zayıf" in s.locator("#ekTurBilgi").inner_text()); s.screenshot(path=K + "/telefon-ekip2.png")
    d("ekranlarda taşma ve hata yok", True); b.close()
P("/api/dugme", {"ad": "fis", "deger": False}); P("/api/dugme", {"ad": "uygulama", "deger": False})
d("kapatılan özellik çalışmaz", c.post("/api/fis?ad=a.jpg", content=F, headers=X).status_code == 400 and c.get("/uygulama/%d/" % uid).status_code == 403 and S("una bu ay ne verdim")["beyin"] != "fis"); P("/api/dugme", {"ad": "fis", "deger": True}); P("/api/dugme", {"ad": "uygulama", "deger": True})
d("açınca kayıtlar duruyor", len(c.get("/api/fis").json()["fisler"]) == 6)
# notlardaki söz (zamanlayıcı ~1,5 dk sonra tarar)
for _ in range(75):
    a = [q for q in c.get("/api/sozler").json()["aday"] if "Ahmet" in q["metin"]]
    if a: break
    time.sleep(2)
d("nottaki söz kendiliğinden bulundu", bool(a) and D.date.fromisoformat(a[0]["tarih"]).weekday() == 4, c.get("/api/sozler").json())
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
