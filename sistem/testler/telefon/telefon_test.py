"""2.3 — Telefonu yedekle. Önce: arac/sunucu.sh basla [pg] (ortam: DEPO_TELEFON_ORTAM, DEPO_ADB, PYTHONPATH'e testler/telefon/sahte). Gerçek telefon yok; şifreli yedek düzeni gerçektir, açma kodu gerçek pyiosbackup'tır."""
import os, sys, time, json, shutil, httpx, glob, inspect, subprocess, hashlib
H = os.path.dirname(os.path.abspath(__file__)); U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0; SF = "GizliSifre-Ğ7"; V = "/tmp/dt/v/BilginDepo/TELEFON-YEDEK"; UD = "00008120-001A2B3C4D5E601E"; I = "/tmp/sahte-iphone.json"; A = "/tmp/sahte-android"
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:900], flush=True)
def ip(**k): j = json.load(open(I)) if os.path.exists(I) else {}; j.update(k); json.dump(j, open(I, "w"))
if os.path.exists(I): os.remove(I)
shutil.rmtree(A, ignore_errors=True); os.makedirs(A + "/tmp"); ip(udid=UD, takili=False, kaynak=H, hiz=.15)
c = httpx.Client(base_url=U, timeout=120); d("girişsiz kapalı", c.get("/api/telefon").status_code == 401 and c.get("/api/guncelle").status_code == 401)
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda j: c.post("/api/telefon", json=j, headers=X)
def oku(cl=c): time.sleep(4.1); return cl.get("/api/telefon?cihaz=1").json()
def bitsin(cl=c, sn=90):
    for _ in range(sn * 2):
        j = cl.get("/api/telefon").json()
        if not (j["is"] or {}).get("suruyor"): return j
        time.sleep(.5)
    return j
# gerçek kütüphanenin imzası taklitle aynı mı
k = subprocess.run([os.environ.get("TEL_ORTAM", "/tmp/tv") + "/bin/python", "-c", "import inspect;from pymobiledevice3.services.mobilebackup2 import Mobilebackup2Service as M;from pymobiledevice3.lockdown import create_using_usbmux as C;from pymobiledevice3.usbmux import list_devices as L;import pymobiledevice3.lockdown as K\ninspect.signature(M.backup).bind(0,full=False,backup_directory='',progress_callback=1);inspect.signature(M.change_password).bind(0,'',new='');inspect.signature(M.get_will_encrypt).bind(0);inspect.signature(C).bind(serial='',autopair=True,pair_timeout=1);inspect.signature(L).bind();LC=K.LockdownClient;inspect.signature(LC.get_value).bind(0,domain='x');inspect.signature(LC.set_value).bind(0,True,'d','k');assert 'all_values' in inspect.getsource(K) and hasattr(M,'__aenter__') and inspect.iscoroutinefunction(M.backup) and inspect.iscoroutinefunction(LC.close);print('OK')"], capture_output=True, text=True, env={"PATH": os.environ["PATH"]})
d("gerçek pymobiledevice3 11.82 aynı çağrıları kabul ediyor", k.stdout.strip() == "OK", k.stderr[-1500:].replace('^', ''))
j = oku(); d("telefon yokken boş liste", j["cihazlar"] == [] and j["kurulu"]["iphone"] and j["kurulu"]["android"], j)
ip(takili=True, kilitli=True); j = oku(); d("kilitli telefon listede, ne yapılacağı yazıyor", len(j["cihazlar"]) == 1 and "kilidini" in j["cihazlar"][0]["not"], j["cihazlar"])
ip(kilitli=False); j = oku(); q = j["cihazlar"][0]; d("iPhone görünüyor (kablo + Wi-Fi tek satır), model adı çözüldü", len(j["cihazlar"]) == 1 and q["model"] == "iPhone 14 Pro Max" and q["yol"] == "kablo", j["cihazlar"])
d("kısa şifre / geçersiz telefon reddedilir", P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": "12"}).status_code == 400 and P({"islem": "basla", "tur": "iphone", "kimlik": "../..", "sifre": SF}).status_code == 400 and P({"islem": "basla", "tur": "x", "kimlik": UD, "sifre": SF}).status_code == 400)
ip(reddet=True); P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); j = bitsin(); d("«Güvenme» denirse anlaşılır söz", "Güven" in j["yedekler"][0]["hata"] and j["yedekler"][0]["durum"] == "hata", j["yedekler"])
ip(reddet=False, dolu=10**15); P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); j = bitsin(); d("diskte yer yetmezse baştan söyler", "yer" in j["yedekler"][0]["hata"], j["yedekler"])
ip(dolu=50000, kop=True, hiz=.3); r = P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); time.sleep(2.5); s = c.get("/api/telefon").json()["is"]; d("ilerleme yüzdesi akıyor", 0 < s["yuzde"] < 60 and "alınıyor" in s["asama"], s)
d("aynı anda ikinci yedek başlamaz", P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}).status_code == 400)
j = bitsin(); ip(hiz=.1); d("kablo koparsa: kaldığı yerden sürer der, tamam demez", j["yedekler"][0]["durum"] == "hata" and "koptu" in j["yedekler"][0]["hata"], j["yedekler"])
P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); j = bitsin(); y = j["yedekler"][0]; s = y["ozet"].get("sayilar", {})
d("yedek tamam: şifreli yedek açıldı, hepsi sayıldı", y["durum"] == "tamam" and (s["kişi"], s["SMS / iMessage"], s["arama kaydı"], s["not"], s["fotoğraf ve video"], s["WhatsApp sohbeti"], s["WhatsApp fotoğraf ve dosyası"]) == (412, 1893, 77, 2, 40, 58, 9), y)
d("WhatsApp mesajları -wal dosyasındakilerle birlikte tam: 5231", s.get("WhatsApp mesajı") == 5231, s); d("tek yedek satırı (4 deneme aynı telefon)", len(j["yedekler"]) == 1)
g = subprocess.run("grep -rlF '%s' /tmp/dt --include=* 2>/dev/null; ps aux | grep -F '%s' | grep -v grep" % (SF, SF), shell=True, capture_output=True, text=True).stdout; d("yedek şifresi diskte, günlükte, süreç listesinde YOK", not g, g)
d("çözülmüş geçici dosya kalmadı", not glob.glob(V + "/**/tel-*", recursive=True) and set(os.listdir(V + "/iphone")) == {UD}, os.listdir(V + "/iphone"))
r = P({"islem": "incele", "id": y["id"], "sifre": "yanlis"}); d("yanlış şifre: açılmaz, kayıt bozulmaz", r.status_code == 400 and "yanlış" in r.text and c.get("/api/telefon").json()["yedekler"][0]["durum"] == "tamam", r.text)
P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": "baskaSifre"}); j = bitsin(); y = j["yedekler"][0]; d("telefonda eski yedek şifresi varsa: yedek alındı, doğru şifreyi ister", y["durum"] == "bakin" and "doğru şifreyle" in y["hata"], y)
r = P({"islem": "incele", "id": y["id"], "sifre": SF}); d("doğru şifreyle açılıp tamam olur", r.status_code == 200 and r.json()["yedekler"][0]["durum"] == "tamam", r.text)
ip(eksik=True); P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); y = bitsin()["yedekler"][0]; d("eksik dosya yakalanır («tamam» demez)", y["durum"] == "bakin" and "2 dosya eksik" in y["hata"], y)
p = glob.glob(V + "/iphone/" + UD + "/*/*"); P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); bitsin()
r = P({"islem": "apple", "id": y["id"]}); L = glob.glob(os.path.expanduser("~/Apple/MobileSync/Backup/*")); d("iTunes'un yedek listesine bağlandı (kopyasız)", r.status_code == 200 and L and os.path.samefile(L[0], V + "/iphone/" + UD), (r.text, L)); [os.unlink(x) for x in L]; [os.unlink(x) for x in glob.glob(os.path.expanduser("~/Apple Computer/MobileSync/Backup/*"))]
ip(hiz=.4); P({"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}); time.sleep(3); P({"islem": "durdur"}); y = bitsin()["yedekler"][0]; d("Durdur çalışır, önceki dosyalar durur", "Durduruldu" in y["hata"] and os.path.exists(V + "/iphone/" + UD + "/Manifest.db"), y); ip(hiz=.05)
# üye ayrımı
c.post("/api/kullanicilar", json={"ad": "kardes", "parola": "uye.parola22", "klasor": "ornek", "kota_gb": 5}, headers=X); m = httpx.Client(base_url=U, timeout=60); m.post("/api/giris", json={"ad": "kardes", "parola": "uye.parola22"})
d("üye yöneticinin yedeğini görmez, açamaz, silemez", m.get("/api/telefon").json()["yedekler"] == [] and all(m.post("/api/telefon", json={"islem": q, "id": y["id"], "sifre": SF}, headers=X).status_code == 400 for q in ("sil", "incele", "apple")))
m.post("/api/telefon", json={"islem": "basla", "tur": "iphone", "kimlik": UD, "sifre": SF}, headers=X); v = c.get("/api/telefon").json(); d("üyenin süren yedeğini yönetici durdurmaz, adını görmez", v["is"].get("baskasi") and P({"islem": "durdur"}).status_code == 400, v["is"])
w = bitsin(m); w = m.get("/api/telefon").json(); v = c.get("/api/telefon").json(); o = [z for z in v["yedekler"] if not z["benim"]]; d("üyenin yedeği kendi klasöründe; yönetici içindekilerin sayısını görmez", w["yedekler"][0]["durum"] == "tamam" and len(v["yedekler"]) == 2 and o and o[0]["ozet"] == {} and any(z.startswith("iphone-") for z in os.listdir(V)), (w, o)); d("üye Güncelle'ye erişemez", m.get("/api/guncelle").status_code == 403 and m.post("/api/guncelle", json={"surum": "9"}, headers=X).status_code == 403)
# ---------------- Android
D = {"DCIM/Camera/IMG_1.jpg": 5000, "DCIM/Camera/VID ğüş 2.mp4": 900000, "Download/Fatura: kasım?.pdf": 700, "Documents/con.txt": 12, "Music/şarkı's.mp3": 3000, "Android/media/com.whatsapp/WhatsApp/Databases/msgstore.db.crypt15": 40000, "Android/media/com.whatsapp/WhatsApp/Media/a.jpg": 100, "DCIM/.thumbnails/x.jpg": 10, "Android/data/com.x/files/y": 10, "Bos/bos.txt": 0}
for a, n in D.items(): q = A + "/sdcard/" + a; os.makedirs(os.path.dirname(q), exist_ok=True); open(q, "wb").write(os.urandom(n)); os.utime(q, (time.time() - 5 * 86400,) * 2)
open(A + "/com.android.contacts_data.txt", "w").write("Row: 0 raw_contact_id=1, display_name=Ayşe, Yılmaz, mimetype=vnd.android.cursor.item/phone_v2, data2=2, data1=+90 555 111\nRow: 1 raw_contact_id=1, display_name=Ayşe, Yılmaz, mimetype=vnd.android.cursor.item/note, data2=NULL, data1=satır 1\nsatır 2; x\nRow: 2 raw_contact_id=2, display_name=Mehmet, mimetype=vnd.android.cursor.item/email_v2, data2=1, data1=m@x.tr\n")
open(A + "/sms.txt", "w").write("Row: 0 _id=1, address=+90555, date=1766000000000, type=1, body=Merhaba, date=yarın\nikinci satır\nRow: 1 _id=2, address=BANKA, date=1766000000001, type=1, body=Kodunuz\n"); open(A + "/call_log_calls.txt", "w").write("Row: 0 number=+90555, date=1766, duration=12, type=1, name=NULL\n")
ip(takili=False); open(A + "/durum", "w").write("unauthorized"); j = oku(); d("Android izin verilmemişse ne yapılacağı yazıyor", j["cihazlar"][0]["guven"] is False and "İzin ver" in j["cihazlar"][0]["not"], j["cihazlar"])
open(A + "/durum", "w").write("device"); j = oku(); q = j["cihazlar"][0]; d("Android görünüyor", q["guven"] and q["surum"] == "15" and "SM-S918B" in q["model"], q)
AB = lambda: P({"islem": "basla", "tur": "android", "kimlik": q["kimlik"]}); Z = V + "/android/" + q["kimlik"]; an = lambda: next(z for z in bitsin()["yedekler"] if z["tur"] == "android" and z["benim"])
open(A + "/kop", "w"); AB(); y = an(); d("yarıda kopan aktarım: eksik sayılır, tamam demez", y["durum"] == "bakin" and "dosya eksik" in y["hata"], y)
os.remove(A + "/koptu"); AB(); y = an(); s = y["ozet"]["sayilar"]; d("yeniden başlatınca tamamlandı", y["durum"] == "tamam" and s["dosya"] == 8 and s["kişi"] == 2 and s["SMS"] == 2 and s["arama kaydı"] == 1 and s["uygulama kurulum dosyası"] == 2 and s["fotoğraf ve video"] == 2, y)
es = lambda a, b: open(A + "/sdcard/" + a, "rb").read() == open(Z + "/dosyalar/" + b, "rb").read(); d("dosyalar bire bir aynı; Windows'ta geçersiz adlar düzeltildi", all(es(a, a) for a in ("DCIM/Camera/IMG_1.jpg", "DCIM/Camera/VID ğüş 2.mp4", "Music/şarkı's.mp3", "Bos/bos.txt")) and es("Download/Fatura: kasım?.pdf", "Download/Fatura_ kasım_.pdf") and es("Documents/con.txt", "Documents/_con.txt"))
vc = open(Z + "/kisiler.vcf", newline="").read(); sm = json.load(open(Z + "/sms.json")); d("kişiler .vcf ve SMS doğru (virgül, çok satır)", "FN:Ayşe\\, Yılmaz" in vc and "NOTE:satır 1\\nsatır 2\\; x" in vc and "TEL;TYPE=CELL:+90 555 111" in vc and sm[0]["body"] == "Merhaba, date=yarın\nikinci satır", (vc, sm))
d("WhatsApp'ın eski yedeği için uyarır", any("WhatsApp" in x for x in y["ozet"]["uyari"]), y["ozet"]["uyari"])
t0 = os.stat(Z + "/dosyalar/DCIM/Camera/IMG_1.jpg").st_ino; open(A + "/sdcard/DCIM/yeni.jpg", "wb").write(b"yeni"); open(A + "/eski-tar", "w"); open(A + "/izin-yok", "w"); AB(); y = an(); d("ikinci yedekte yalnız yeni dosya iner; eski Android yolu; SMS izni yoksa söyler", y["durum"] == "tamam" and os.stat(Z + "/dosyalar/DCIM/Camera/IMG_1.jpg").st_ino == t0 and open(Z + "/dosyalar/DCIM/yeni.jpg").read() == "yeni" and any("SMS" in x for x in y["ozet"]["uyari"]), y)
d("önceki SMS dosyası silinmedi", os.path.exists(Z + "/sms.json"))
# ---------------- ekran
ip(takili=True); from playwright.sync_api import sync_playwright
os.makedirs("/tmp/etel", exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome") + [None])[0])
    for gen in (390, 320, 1280):
        x = b.new_context(viewport={"width": gen, "height": 800}, locale="tr-TR"); s = x.new_page(); h = []; s.on("pageerror", lambda e: h.append(str(e)))
        s.goto(U + "/giris"); s.evaluate("async()=>{await fetch('/api/giris',{method:'POST',headers:{'Content-Type':'application/json','X-Depo':'1'},body:JSON.stringify({ad:'furkan',parola:'deneme.parola1'})})}")
        for sy, se in (("telefon", ".tel-ana >> nth=1"), ("araclar", ".arac-sat"), ("dosyalar", "text=Telefonu yedekle"), ("ayarlar", "#guI .dugme")):
            s.goto(U + "/#" + sy); s.wait_for_selector(se, timeout=20000); s.wait_for_timeout(300)
            if sy == "telefon": [z.click() for z in s.locator(".tel-not summary").all()]
            if sy == "ayarlar": s.locator("#guI").scroll_into_view_if_needed()
            s.screenshot(path="/tmp/etel/%d-%s.png" % (gen, sy), full_page=sy == "telefon"); t_ = s.evaluate("document.documentElement.scrollWidth-innerWidth"); d("%d %s taşma/hata yok" % (gen, sy), t_ <= 0 and not h, (t_, h)); h.clear()
        if gen == 390:
            ip(hiz=.25); s.goto(U + "/#telefon"); s.locator(".tel-ana", has_text="iPhone").click(); s.fill("#tsA", "abcd1234"); s.fill("#tsB", "abcd"); s.click("[data-t]"); d("iki şifre tutmazsa başlamaz", "aynı değil" in s.locator("#tsH").inner_text()); s.screenshot(path="/tmp/etel/390-sifre.png")
            s.fill("#tsA", SF); s.fill("#tsB", SF); s.click("[data-t]"); s.wait_for_selector("text=yedekleniyor"); s.wait_for_timeout(3000); s.screenshot(path="/tmp/etel/390-suruyor.png")
            bt = s.locator("button", has_text="Durdur"); bt.click(); s.wait_for_timeout(2800); d("Durdur: ilk dokunuş sorar, yenileme soruyu silmez", s.locator("[data-emin]").count() == 1); s.wait_for_selector("text=Aç ve say >> nth=0", timeout=40000); d("bitince yedek kartı geldi", s.locator("text=Açıldı, sayıldı").count() >= 1)
    b.close()
y = [z for z in c.get("/api/telefon").json()["yedekler"] if z["benim"] and z["tur"] == "iphone"][0]; P({"islem": "sil", "id": y["id"]}); d("Sil: yalnız o telefonun klasörü gider", not os.path.exists(V + "/iphone/" + UD) and os.path.exists(Z) and any(z.startswith("iphone-") and os.listdir(V + "/" + z) for z in os.listdir(V)))
c.post("/api/dugme", json={"ad": "telefon", "deger": False}, headers=X); d("özellik kapatılınca çalışmaz", c.get("/api/telefon").json()["acik"] is False and P({"islem": "basla", "tur": "android", "kimlik": q["kimlik"]}).json().get("acik") is False); c.post("/api/dugme", json={"ad": "telefon", "deger": True}, headers=X)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
