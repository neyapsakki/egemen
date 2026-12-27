"""1.0.38 — ilk «Tamam» susturur, 3 dakika sonra yine çalar; ikinci «Tamam» tamamen kapatır. Hiç basılmazsa 3 dakikada bir, 10 kez çalar, sonra susar ve «cevap verilmedi» yazar. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def ui(): sh("uiautomator dump /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
hepsi = lambda: [x["m"] or x["t"] for x in dokum()]
pencere = lambda: [x for x in re.findall(r"Window #\d+ Window\{\w+ u\d+ ([^}]*)\}", sh("dumpsys window windows | grep 'Window #'")) if "gemen" in x and "/" not in x]
def ses(): m = re.search(r"STREAM_ALARM:.*?streamVolume:(\d+)", sh("dumpsys audio"), re.S); return int(m[1]) if m else -1
EN = lambda: int(re.search(r"STREAM_ALARM:.*?Max: (\d+)", sh("dumpsys audio"), re.S)[1])
def caliyor(): return any("USAGE_ALARM" in l and "state:started" in l for l in sh("dumpsys audio | grep -i AudioPlaybackConfiguration").splitlines())
def bekle(f, s):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(.5)
def dugme(m, tam=False):
    x = next((q for q in dokum() if (m == q["m"] or m == q["t"] if tam else m in q["m"] or m in q["t"])), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1); return x
def udugme(m):
    for t in re.findall(r"<node[^>]*>", ui()):
        if re.search(r'text="[^"]*%s' % m, t) or m == "Show roots" and m in t: a = [int(q) for q in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', t).groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(1.5); return True
    return False
gorunen = lambda: [w for w in re.split(r"(?=  Window #\d+ Window\{)", sh("dumpsys window windows")) for w in [re.search(r"Window\{\w+ u\d+ (Egemen\w+)\}", w) and "mViewVisibility=0x0" in w and re.search(r"(Egemen\w+)\}", w)[1]] if w]
onde = lambda: sh("dumpsys activity activities | grep -m1 ResumedActivity")
def sayfada(m):      # Egemen'in kendi sayfasındaki öğe (ekran okuyan araç yardımcıyı kapatıyor; bu kapatmaz)
    x = next((q for q in agac() if m in (q["m"] or "") or m in (q["t"] or "")), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.2); return x
simdi = lambda: int(sh("date +%s").strip())
hazirla = lambda: (sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put global auto_time 0; input keyevent 82; wm dismiss-keyguard"))
try:
    adb("root"); time.sleep(4); adb("wait-for-device"); hazirla(); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); yay("--es ayar sesli --ez v false"); yardimci(); ana()
    # 1) ekran kapalıyken çalar, ilk basış susturur, gerçekten 3 dakika sonra yine çalar, ikinci basış kapatır
    c = soyle("KUCUK Bir dakika sonra beni uyandır, fırına gideceğim", 10); d("kuruldu", c.startswith("Alarm kuruldu"), c); sh("input keyevent SLEEP"); d("çaldı", bekle(caliyor, 90)); time.sleep(2); gor("ilk"); u = [x["t"] or x["m"] for x in agac()]; d("sayfada «3 dakika sonra bir daha çalar» yazıyor", "3 dakika sonra bir daha çalar" in u, u); sayfada("Tamam"); t0 = time.time(); time.sleep(1.5); d("ilk basışta sustu", not caliyor()); sh("wm dismiss-keyguard; input keyevent 82"); time.sleep(2); gor("sustu"); h = hepsi(); d("kartta yeniden çalacağı yazıyor", any("3 dakika sonra bir daha" in x for x in h) and "Tamam, kapat" in h, h); sh("input keyevent SLEEP")
    d("bir daha çaldı", bekle(caliyor, 215), "%.0f sn" % (time.time() - t0)); g = time.time() - t0; d("arası 3 dakika", 170 < g < 200, "%.0f sn" % g); time.sleep(2); gor("ikinci"); u = [x["t"] or x["m"] for x in agac()]; d("bu kez tamamen kapanır diyor", "Bu kez tamamen kapanır" in u and "Tamam, kapat" in u, u); sayfada("Tamam, kapat"); time.sleep(2); d("sustu", not caliyor()); sh("wm dismiss-keyguard; input keyevent 82"); time.sleep(2); gor("kapandi"); d("kart da kalmadı", "EgemenUyari" not in pencere(), pencere()); d("bildirim de kalmadı", "Fırına gideceğim" not in sh("dumpsys notification --noredact | grep android.title"))
    sh("date @%d" % (simdi() + 170)); d("kapatılan bir daha çalmadı", not bekle(caliyor, 40))
    # 2) karttan: kart düğmesi susturunca bekliyor, beklerken «Tamam, kapat» ile çalmadan kapanır
    ana(); soyle("KUCUK Bir dakika sonra hamuru hatırlat", 10); dugme("Asistanı kapat", True); d("kart çaldı", bekle(caliyor, 90)); time.sleep(1.5); dugme("Tamam", True); time.sleep(1); d("karttan sustu, kart duruyor", not caliyor() and "EgemenUyari" in pencere(), pencere()); gor("kart-bekliyor"); dugme("Tamam, kapat", True); d("beklerken kapatıldı", "EgemenUyari" not in pencere(), pencere()); sh("date @%d" % (simdi() + 170)); d("çalmadı", not bekle(caliyor, 40))
    # sessiz hatırlatma: ilk «Tamam»da kart gider, 3 dakika sonra bir kez daha çıkar, ses çıkmaz; ikincide biter
    ana(); soyle("KUCUK Bir dakika sonra suyu hatırlat", 10); dugme("Sessiz olsun"); dugme("Emin misiniz"); dugme("Asistanı kapat", True); d("sessiz kart çıktı", bekle(lambda: "EgemenUyari" in pencere(), 90), pencere()); time.sleep(1); gor("sessiz-kart"); dugme("Tamam", True); time.sleep(1); d("ilk Tamam'da kart gitti", "EgemenUyari" not in pencere(), pencere()); sh("date @%d" % (simdi() + 172)); d("kart bir daha çıktı", bekle(lambda: "EgemenUyari" in pencere(), 45)); d("ses çıkmadı", not caliyor()); gor("sessiz-yine"); dugme("Tamam, kapat", True); d("ikincide bitti", "EgemenUyari" not in pencere(), pencere())
    # 3) hiç basılmazsa: ses kendiliğinden biter, 3 dakikada bir, toplam 10 kez (aradaki bekleme saat ileri alınarak geçilir)
    ana(); soyle("KUCUK Bir dakika sonra beni uyandır, kapıyı aç", 10); dugme("Asistanı kapat", True); sh("input keyevent SLEEP"); kac = 0
    for n in range(12):
        if not bekle(caliyor, 90 if n == 0 else 45): break
        kac += 1; b = time.time(); d("%d. ses kendiliğinden bitti" % kac, bekle(lambda: not caliyor(), 100), "%.0f sn" % (time.time() - b)); time.sleep(2)
        if kac == 1: d("arada hemen çalmıyor", not bekle(caliyor, 15))
        sh("date @%d" % (simdi() + 172))
    d("tam 10 kez çaldı", kac == 10, kac); sh("input keyevent WAKEUP; wm dismiss-keyguard; input keyevent 82"); time.sleep(3); gor("cevapsiz"); h = hepsi(); d("«cevap verilmedi» yazıyor", any("cevap verilmedi" in x for x in h), h); dugme("Hatırlatmayı kaldır", True); d("✕ kaldırdı", "EgemenUyari" not in pencere(), pencere())
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
