"""Haftalık yedek, kullanıcı gibi: klasör seç, yedekle, uygulamayı silip yeniden kur, yedekten geri al. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def ui(): sh("uiautomator dump --compressed /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
def dok(m, s=8):
    b = time.time()
    while time.time() - b < s:
        for t in re.findall(r"<node[^>]*>", ui()):
            if re.search(r'(?:text|content-desc)="(?:%s)"' % m, t): a = [int(q) for q in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', t).groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(2); return True
        time.sleep(.5)
    return False
def ayar(): sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(2)
def inenekadar(m):
    for _ in range(8):
        if re.search(r'text="%s"' % m, ui()): return True
        sh("input swipe 540 1700 540 900 400"); time.sleep(1)
    return False
def kur(): adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure spell_checker_enabled 0; input keyevent 82; wm dismiss-keyguard; mkdir -p /sdcard/Documents/Egemen"); kur(); yardimci()
    ev(); bas("Yeni not", tam=True); time.sleep(1); bul("Klavye", 2, True) and bas("Klavye", tam=True); sh("input tap 400 760"); time.sleep(1); yaz("yedeklenecek not"); time.sleep(1.5); ev(); d("not yazıldı", len(defter()) == 1)
    ayar(); d("Yedek bölümü", inenekadar("Haftalık yedek")); gor("yedek-bos"); dok("Haftalık yedek"); time.sleep(3); gor("klasor"); dok("Egemen", 5); time.sleep(1); gor("klasor2"); d("klasör seçildi", dok("USE THIS FOLDER|Use this folder")); time.sleep(1.5); gor("izin"); d("izin verildi", dok("ALLOW|Allow")); time.sleep(4); gor("alindi"); l = sh("find /sdcard/Documents -name 'Egemen-yedek*'"); d("yedek dosyası klasörde", l.count(".zip") == 1, l); sh("cp %s /data/local/tmp/y.zip" % l.split()[0]); print("SNC not:", sh("unzip -l /data/local/tmp/y.zip"), flush=True)
    inenekadar("Şimdi yedekle"); u = ui(); d("son yedek yazıyor", "Son:" in u and "1 not" in u, re.findall(r'text="([^"]*Son[^"]*)"', u)); d("haftalık iş kuruldu", "4032" in sh("dumpsys jobscheduler | grep -E 'YedekServisi|4032' | head -4"))
    sh("pm uninstall " + PK); kur(); yardimci(); ev(); time.sleep(2); d("yeni kurulumda not yok", len(defter()) == 0); ayar(); inenekadar("Yedekten geri al"); dok("Yedekten geri al"); time.sleep(3); gor("dosya-sec")
    if not dok("Egemen-yedek.*", 4): dok("Show roots"); time.sleep(1); gor("kokler"); dok("Documents|sdk_gphone.*"); time.sleep(1); dok("Documents", 3); dok("Egemen", 4); dok("Egemen-yedek.*", 6)
    time.sleep(3); gor("geri-alindi"); u = ui(); d("ne eklendiğini söyledi", "Eklenen: 1 not" in u, re.findall(r'text="([^"]{3,80})"', u)[:14]); dok("Tamam", 3); ev(); time.sleep(1.5); n = defter(); d("not geri geldi", len(n) == 1 and "yedeklenecek" in str(n), n); gor("son")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
