"""1.0.24 — internet yokken Egemen'e iş söyleme: hatırlatma, not, mesaj, arama, sayaç, düğmeye basma; internet gelince notların bir kez gitmesi. /tmp/deneme.apk, /tmp/ornek.apk"""
import base64, http.server, json, os, re, subprocess, sys, threading, time, traceback
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; OR = "com.bilgin.egemen.ornek"; hata = 0; sn = [0]; B = os.path.dirname(os.path.abspath(__file__)); NOT = []; ISLER = []; SURE = []
def adb(*a, ham=False): r = subprocess.run(["adb", *a], capture_output=True, timeout=180); return r.stdout if ham else (r.stdout + r.stderr).decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, ("· " + str(ek)[:420].replace("\n", " / ")) if ek != "" else "", flush=True)
    if not k: gor("hata")
    return k
def yay(*ek): r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
def dokum(ekran=False):
    v = yay("--ez ekran true" if ekran else ""); return json.loads(base64.b64decode(v)) if v not in ("", "YOK") and re.fullmatch(r"[A-Za-z0-9+/=]+", v) else ({} if ekran else [])
cevaplar = lambda: [x["m"][7:] for x in dokum() if x["m"].startswith("Cevap: ")]
def soyle(m, bekle=8):
    """Sözü verir, son cevabı döndürür."""
    n = len(cevaplar()); t = time.time(); yay("--es soz " + base64.b64encode(m.encode()).decode()); t1 = time.time()
    while time.time() - t < bekle:
        c = cevaplar()
        if len(c) > n: SURE.append(time.time() - t1); return c[-1]
        time.sleep(.15)
    return "CEVAP YOK " + str([x["m"][:60] for x in dokum()][:6])
def dugme(m):
    for _ in range(10):
        x = [q for q in dokum() if q["m"] == m]
        if x: sh("input tap %d %d" % (x[-1]["x"], x[-1]["y"])); time.sleep(.8); return True
        time.sleep(.4)
    return False
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def yaz(s, j): b = json.dumps(j).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.yaz({"ok": True, "hatirlatmalar": [{"id": 7, "metin": "Depodaki toplantı", "ms": int(time.time() * 1000) + 5 * 3600000, "tekrar": ""}]})
    def do_POST(s):
        g = json.loads(s.rfile.read(int(s.headers["Content-Length"])))
        if "/not?" in s.path: NOT.append((s.path.split("istek_id=")[1], g["metin"])); s.yaz({"ok": True, "baslik": "Telefondan", "satirlar": [1]})
        else: ISLER.extend(g.get("isler", [])); s.do_GET()
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 5902), S).serve_forever, daemon=True).start()
def net(v): sh("svc wifi %s; svc data %s" % (("enable",) * 2 if v else ("disable",) * 2)); time.sleep(12 if v else 4)
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/ornek.apk"); adb("install", "-r", "/tmp/deneme.apk")
    for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS"): sh("pm grant %s android.permission.%s" % (PK, i))
    for i, (ad, no) in enumerate((("Ahmet Yılmaz", "05321234567"), ("Annem", "05337654321")), 1):
        sh("content insert --uri content://com.android.contacts/raw_contacts --bind account_type:n: --bind account_name:n:"); r = re.findall(r"_id=(\d+)", sh("content query --uri content://com.android.contacts/raw_contacts --projection _id"))[-1]
        sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/name --bind data1:s:'%s'; content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/phone_v2 --bind data1:s:%s" % (r, ad, r, no))
    yay("--es qr 'http://10.0.2.2:5902/v1#anahtar=egm_%s'" % ("a" * 30)); yay("--es ayar sesli --ez v false")
    sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(8); t = time.time()
    while time.time() - t < 240 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(3)
    d("ses dosyaları indi", "tamam" in sh("run-as %s find . -name tamam" % PK)); time.sleep(4)
    net(False); sh("am start -W -n %s/com.bilgin.egemen.deneme.OrnekActivity" % OR); time.sleep(4)
    # ---- basılı tutunca dinler, sözü yazıya döker, bilmediğini dürüstçe söyler
    adb("push", B + "/ses.pcm", "/data/local/tmp/soz.pcm"); sh("chmod 644 /data/local/tmp/soz.pcm; run-as %s cp /data/local/tmp/soz.pcm files/soz.pcm" % PK)
    h = [x for x in dokum() if x["m"] == "Egemen"]; d("kenar düğmesi var", h, dokum()[:3])
    if h:
        sh("input swipe %d %d %d %d 900" % (h[0]["x"], h[0]["y"], h[0]["x"], h[0]["y"])); time.sleep(2.5); dr = [x["m"] for x in dokum() if x["m"] == "Durum"] and [x["t"] for x in dokum() if x["m"] == "Durum"][0]; gor("dinliyor"); t = time.time(); canli = dr
        while time.time() - t < 45 and not cevaplar(): canli = max([canli] + [x["t"] for x in dokum() if x["m"] == "Durum"], key=len); time.sleep(.4)
        c = cevaplar(); d("basılı tutunca dinledi, konuşurken yazdı", "mantıklı" in canli.lower() or "düşünüyorum" in canli.lower(), canli); d("internet yok: bilmediğini söyledi", c and "tek başıma yapamıyorum" in c[-1], c); gor("bilmedi"); d("sözü not olarak saklayabilir", dugme("Not olarak sakla") and "Telefonda duruyor" in (cevaplar() or [""])[-1], cevaplar()[-1:])
    sh("run-as %s rm files/soz.pcm" % PK)
    # ---- hatırlatma
    c = soyle("Yarın sabah 8'de un siparişini hatırlat."); d("hatırlatma kuruldu", "Kurdum: yarın saat 08:00: «Un siparişini»" in c, c); gor("kurdu"); d("telefonun alarmına girdi", PK in sh("dumpsys alarm | grep -A3 'Alarm clock'") or "HATIRLAT_CAL" in sh("dumpsys alarm"))
    c = soyle("Maya almayı hatırlat."); d("zamanı sordu", "ne zaman" in c, c); c = soyle("Yarın onda."); d("cevapla tamamladı", "yarın saat 10:00: «Maya almayı»" in c, c)
    c = soyle("Her gün saat 9'da ilacımı hatırlat."); d("tekrarlı kuruldu", "her gün saat 09:00" in c, c)
    c = soyle("Sekizde Ahmet'i aramayı, dokuzda depoyu kapatmayı hatırlat."); d("bir sözde iki hatırlatma", c.startswith("2 hatırlatma kurdum"), c); d("geri al", dugme("Geri al"))
    c = soyle("Hatırlatmalarım neler?"); d("liste doğru (geri alınan yok)", all(x in c for x in ("Un siparişini", "Maya almayı", "İlacımı")) and "depoyu" not in c.lower(), c); gor("liste")
    c = soyle("İlaç hatırlatmasını sil."); d("silmeden önce sordu", "silinsin mi" in c, c); gor("silsin-mi"); c = soyle("Evet."); d("evet deyince sildi", c == "Silindi.", c); c = soyle("Hatırlatmalarım neler?"); d("tekrarlı olan bütün günleriyle gitti", "İlacımı" not in c and "Un siparişini" in c, c)
    c = soyle("Un siparişi hatırlatmasını sil."); c2 = soyle("Hayır."); d("hayır deyince silmedi", "silinsin mi" in c and c2 == "Silmedim." and "Un siparişini" in soyle("Hatırlatmalarım neler?"), (c, c2))
    c = soyle("Cumaya üçe toplantı ayarla."); d("alışılmadık söyleyişi tahmin edip sordu", "Şöyle anladım" in c and "15:00" in c, c); soyle("Hayır.")
    # ---- mesaj, arama
    c = soyle("Ahmet'e geç kalacağım yaz."); d("mesajı gösterip nereden diye sordu", "Ahmet Yılmaz için: «Geç kalacağım»" in c, c); gor("mesaj"); d("SMS seçildi", dugme("SMS")); time.sleep(3); f = sh("dumpsys window | grep mCurrentFocus"); u = sh("uiautomator dump /sdcard/u.xml >/dev/null; cat /sdcard/u.xml"); gor("sms"); d("mesaj yazılı açıldı, gönderilmedi", "Geç kalacağım" in u or "messaging" in f.lower(), f)
    sh("input keyevent HOME"); time.sleep(1); c = soyle("Ahmet'i ara."); d("aramadan önce sordu", "aransın mı" in str([x["m"] for x in dokum()]), c); c = soyle("Hayır."); d("aramadı", c == "Aramadım.", c)
    c = soyle("Veli'ye geliyorum diye mesaj at."); d("rehberde olmayanı söyledi", "bulamadım" in c, c)
    # ---- hesap, telefon
    for m, b in (("250 çarpı 12 kaç eder?", "= 3.000"), ("480 liraya yüzde 20 zam yap.", "= 576"), ("Saat kaç?", "Saat "), ("Pilim ne kadar?", "Pil yüzde"), ("Sesi yüzde 40 yap.", "Ses %4"), ("Sesi kıs.", "kısıldı"), ("Müziği durdur.", "çalan bir şey yok"), ("Neler yapabilirsin?", "İnternet olmadan")): c = soyle(m); d(m, b in c, c)
    gor("yardim"); c = soyle("Feneri aç."); d("fener: çökmedi, durumu söyledi", "ener" in c, c); c = soyle("Bugün hava nasıl?"); d("internet isteyeni söyledi", "yapamıyorum" in c, c)
    # ---- ekrandaki düğme
    sh("am start -W -n %s/com.bilgin.egemen.deneme.OrnekActivity" % OR); time.sleep(3); c = soyle("Videolar'a bas."); time.sleep(1); e = dokum(True).get("yazi", ""); d("ekrandaki düğmeye bastı", "Videolar basildi" in e, (c, e[:80])); soyle("Sil düğmesine bas.", 3); e = dokum(True).get("yazi", ""); d("riskli düğmede sordu, basmadı", "Sil basildi" not in e and "basayım mı" in str([x["m"] + x["t"] for x in dokum()]), e[:60]); dugme("Hayır")
    # ---- not ve internet gelince
    c = soyle("Not al, Mehmet Bey 30 ekmek istedi."); d("not telefonda", "Telefonda duruyor" in c, c); d("internetsizken Depo'ya bir şey gitmedi", not NOT, NOT); net(True); c = soyle("Not al, yarın süt gelecek.", 25); d("internet varken not yazıldı", "Nota yazdım" in c, c); time.sleep(2)
    d("bekleyenler sırayla, birer kez gitti", [x[1] for x in NOT][-2:] == ["Mehmet Bey 30 ekmek istedi", "Yarın süt gelecek"] and len({x[0] for x in NOT}) == len(NOT), NOT); c = soyle("Hatırlatmalarım neler?"); d("Depo'daki ile telefondaki birlikte", "Depodaki toplantı" in c and "Un siparişini" in c, c)
    c = soyle("Toplantı hatırlatmasını sil."); soyle("Evet."); time.sleep(4); c = soyle("Hatırlatmalarım neler?"); d("Depo'daki silinince geri gelmiyor", "Depodaki" not in c and any(x["ne"] == "tamam" and x["id"] == 7 for x in ISLER), (c, ISLER))
    # ---- sayaç, ekran kapalı
    c = soyle("15 saniyelik sayaç kur."); d("sayaç", "15 saniye başladı" in c, c); sh("input keyevent 223"); time.sleep(20); b = sh("dumpsys notification --noredact"); d("ekran kapalıyken çaldı", "Süre doldu: 15 saniye" in b); sh("input keyevent 224; wm dismiss-keyguard; input keyevent 82"); time.sleep(1); gor("caldi")
    sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3)
    for _ in range(4): sh("input swipe 500 1700 500 600 300"); time.sleep(.6)
    gor("ayar")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1200:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
if SURE: print("SNC not: cevap süresi ortanca %.2f sn, en uzun %.2f sn (%d söz)" % (sorted(SURE)[len(SURE) // 2], max(SURE), len(SURE)))
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
