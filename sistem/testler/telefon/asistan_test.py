"""Asistan işleri, kullanıcı gibi: tabloya satır ekleme, tablo açma, haber, kısa bilgi, en ucuz, yakınını öğrenme. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def ui(): sh("uiautomator dump /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
hepsi = lambda: [x["t"] or x["m"] for x in dokum()]
def dugme(m):
    x = next((q for q in dokum() if m in (q["m"], q["t"]) or m in q["m"]), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.8); return x
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/deneme.apk"); adb("install", "-r", "/tmp/ornek.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]
    for ad, no in (("Ahmet Yılmaz", "05321112233"), ("Ayşe Kaya", "05334445566")): sh("content insert --uri content://com.android.contacts/raw_contacts --bind account_type:n: --bind account_name:n:"); r = re.findall(r"_id=(\d+)", sh("content query --uri content://com.android.contacts/raw_contacts --projection _id"))[-1]; sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/name --bind data1:s:'%s'" % (r, ad)); sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/phone_v2 --bind data1:s:%s" % (r, no))
    yay("--es ayar sesli --ez v false"); yardimci(); ana()
    # tablo
    c = soyle("Masraf tablosuna 450 TL benzin ekle.", 8); gor("tablo-yok"); d("olmayan tabloyu sordu", "yok" in c and "ekleyeyim mi" in c, c); dugme("Evet, aç"); h = hepsi(); d("eklendi", any("tablosuna ekledim" in x for x in h), h[-8:]); ana()
    c = soyle("Masraf tablosuna dün 1.250,50 lira elektrik faturası yaz.", 8); gor("tablo-ekle"); d("ikinci satır", "ekledim" in c and "Elektrik faturası" in c, c); ana(); c = soyle("Masraf tablosunu aç.", 8); time.sleep(3); gor("tablo"); u = [x["t"] or x["m"] for x in agac()]; print("SNC not: tablo", u[:20], flush=True); d("tablo açıldı", "Masraf" in " ".join(u), u[:12])
    # haber ve bilgi
    ana(); c = soyle("Bugünkü haberler neler?", 14); gor("haber"); h = hepsi(); d("haber başlıkları geldi", sum("önce" in x or "dün" in x or "\n" in x for x in h) >= 3, h[-12:]); [sh("input swipe 540 1750 540 1200 300") for _ in range(3)]; time.sleep(1); dugme("Başlıkları nota kaydet"); time.sleep(1); gor("haber-not"); d("haberler nota kaydedildi", any("haberler" in n["baslik"].lower() for n in defter()), [n["baslik"] for n in defter()][:3]); ana()
    c = soyle("Çankırı haberleri.", 14); h = hepsi(); gor("haber2"); d("konulu haber", "Çankırı" in " ".join(h) and "ulaşamadım" not in c, h[-10:]); ana()
    c = soyle("Asenkron motor nedir?", 14); gor("bilgi"); d("kısa bilgi", "Vikipedi" in c and "motor" in c.lower() and len(c) > 80, c); ana(); c = soyle("Mimar Sinan kimdir?", 14); d("kişi", "Vikipedi" in c and "Sinan" in c, c); ana()
    c = soyle("Zurtlapan nedir?", 14); d("bulamayınca uydurmadı", "bulamadım" in c, c); ana()
    # en ucuz
    c = soyle("Trendyol'da en ucuz powerbank ne kadar?", 10); time.sleep(8); gor("ucuz"); u = ui(); d("ucuzdan pahalıya açıldı", "ucuzdan" in c, c); print("SNC not: trendyol", re.findall(r'text="([^"]{3,60})"', u)[:25], flush=True); ana(); c = soyle("En ucuz powerbank bul.", 10); time.sleep(8); gor("karsilastir"); print("SNC not: akakçe", c, re.findall(r'text="([^"]{3,60})"', ui())[:25], flush=True); ana()
    # yakınını öğrenme
    c = soyle("Kardeşimi ara.", 8); gor("yakin"); d("kim olduğunu sordu", "Kardeşiniz rehberde" in c, c); c = soyle("Ahmet Yılmaz", 8); h = hepsi(); d("öğrendi, aramadan önce sordu", any("aransın mı" in x for x in h), h[-8:]); dugme("Vazgeç"); ana(); c = soyle("Kardeşime geç kalacağım yaz.", 8); h = hepsi(); d("bir daha sormadı", any("Ahmet Yılmaz" in x and "Nereden" in x for x in h), h[-8:]); ana()
    print("SNC not: ağ", adb("logcat", "-d", "-s", "EgemenAg").splitlines()[-6:], flush=True)
    # internet yokken sorulan
    sh("svc wifi disable; svc data disable"); time.sleep(5); print("SNC not: ping", sh("ping -c1 -W2 8.8.8.8 | tail -2"), flush=True); c = soyle("Transistör nedir?", 14); gor("netsiz"); d("internet yok dedi", "ulaşamadım" in c, c); d("sonra bakmayı önerdi", dugme("İnternet gelince bak")); gor("netsiz2"); n0 = len(defter()); sh("svc wifi enable; svc data enable")
    for i in range(30):
        time.sleep(4)
        if len(defter()) > n0: break
    print("SNC not: internet gelince %d sn" % (i * 4 + 4), flush=True); n = defter(); d("internet gelince nota yazıldı", len(n) > n0 and "transist" in n[0]["baslik"].lower(), [x["baslik"] for x in n][:3]); d("bildirim geldi", "egemen_arastir" in sh("dumpsys notification --noredact | grep egemen_arastir | head -2")); ana()
    # başka uygulamada arama (Google Kişiler; deneme uygulamasıyla aynı adı taşımayan gerçek bir uygulama)
    print("SNC not: uygulamalar", sh("cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER | grep /").split()[:30], flush=True)
    c = soyle("Contacts'ı aç, Ayşe ara.", 20); time.sleep(2); gor("kisiler"); u = ui(); d("uygulamanın arama kutusuna yazdı", re.search(r'text="Ayşe"[^>]*EditText|class="android.widget.EditText"[^>]*', u) and 'text="Ayşe"' in u, c); print("SNC not: iz", adb("logcat", "-d", "-s", "EgemenYaz").splitlines()[-8:], flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
