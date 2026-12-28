"""Mikrofon hep ekranda: klavye açılmadan yazar, klavye inince konuşma kesilmez, ana ekranda Egemen dinler. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.rindex("\ntry:\n")], __file__, "exec"))
klavye = lambda: "mInputShown=true" in sh("dumpsys input_method | grep mInputShown")
def sayfa(t, ph): D.update(kutu=None, gitti=[], iz=[]); anr(); sh("am start -a android.intent.action.VIEW -d 'http://10.0.2.2:8099/%s/%s/%d' com.android.chrome" % (t, quote(ph, safe=""), int(time.time()))); time.sleep(6)
def kapat_pencere():
    for _ in range(3):
        x = dug(ekran(), r'text="(?:Close app|No thanks|Use without an account|No, thanks|Got it|Accept &amp; continue|Skip|Not now)"')
        if not x: break
        sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(2)
    time.sleep(3.5)
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO" % PK); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); hazirla(); b = time.time()
    while time.time() - b < 280 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s find . -name tamam" % PK)); konus("ad.pcm")
    sayfa("1", "Gemini'a sorun"); kapat_pencere(); sayfa("1", "Gemini'a sorun"); m = bul("Konuşarak yaz", 12); gor("klavyesiz"); d("klavye kapalıyken mikrofon ekranda", m and not klavye(), dokum())
    if m: bas(m); time.sleep(7); y = kutu(); gor("klavyesiz-yazdi"); d("klavye açılmadan yazdı", y and "Gemini" not in y, y); d("klavye açılmadı", not klavye())
    x = bul("Bitir", 2); x and bas(x); time.sleep(4); print("SNC not:", kutu(), flush=True)
    # konuşurken klavye indirilir
    m = ac("1", "Claude'a sorun"); d("klavyeyle açıldı", m and klavye(), klavye()); m and bas(m); time.sleep(2); once = kutu(); sh("input keyevent BACK"); time.sleep(1.5); gor("klavye-indi"); d("klavye indi, hâlâ dinliyor", not klavye() and bul("Bitir", 2), dokum()); time.sleep(7); x = bul("Bitir", 1); x and bas(x); time.sleep(5); y = kutu(); gor("sonuc"); d("konuşmanın sonu da yazıldı", y and "geldi" in y.lower() and "Ugreen" in y, (once, y))
    # ana ekran: konuşma biter, düğme kalır; basınca Egemen dinler
    m = ac("1", "Gemini'a sorun"); m and bas(m); time.sleep(3); sh("input keyevent HOME"); time.sleep(4); gor("ana-ekran"); d("ana ekranda dinleme bitti", not bul("Bitir", 1), dokum()); m = bul("Konuşarak yaz", 5); d("ana ekranda düğme duruyor", m)
    if m: bas(m); time.sleep(2); gor("ana-dinliyor"); y = [q["m"] or q["t"] for q in dokum()]; d("yazı yeri yokken asistan kendiliğinden açılmadı", "Asistanı kapat" not in y, y[:8]); sh("input keyevent BACK"); x = bul("Kapat", 2); x and bas(x)
    time.sleep(2); p = sh("pidof %s" % PK).split()[0]; t0 = sh("cat /proc/%s/stat" % p).split(); time.sleep(20); t1 = sh("cat /proc/%s/stat" % p).split(); yuk = (int(t1[13]) + int(t1[14]) - int(t0[13]) - int(t0[14])) / 20; d("boşta beklerken telefonu yormuyor", yuk < 5, "yüzde %.1f" % yuk)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
