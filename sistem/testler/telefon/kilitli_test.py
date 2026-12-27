"""Telefon gece yeniden başlar, kilit açılmaz: hatırlatma yine çalar; kilit açılınca kayıt sürer. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calar_mi.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("\ntry:")], __file__, "exec"))
def acildi(s=240):
    b = time.time(); adb("wait-for-device", s=s)
    while time.time() - b < s and sh("getprop sys.boot_completed").strip() != "1": time.sleep(2)
    return time.time() - b
kilitliMi = lambda: "RUNNING_LOCKED" in sh("dumpsys activity users | grep -iE 'state|User #0' ; am get-started-user-state 0")
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.POST_NOTIFICATIONS; settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % (PK, PK)); time.sleep(4)
    t = kur("un al", 6); ev(); bas("Yeni hatırlatma", tam=True); time.sleep(1); sh("input text 'yarin%ssaat%s12%sde%smaya%sbak'"); time.sleep(1.6); sh("input keyevent 111"); time.sleep(.6); bas("Kur", tam=True); time.sleep(1); gor("ikinci"); d("ikisi de listede", bul("Maya bak", 4) and bul("Un al", 2)); print("SNC not: ikinci yarın (gece yarısını aşan saat bugün sayılmıyor)", flush=True); sh("locksettings set-pin 1357"); time.sleep(1); print("SNC not: yeniden başlıyor", saat(t), flush=True); adb("reboot"); time.sleep(8); s = acildi(); time.sleep(6); d("telefon açıldı, kilit açılmadı", kilitliMi(), sh("am get-started-user-state 0")); print("SNC not: açılış %.0f sn" % s, flush=True); gor("kilitli")
    z = bekle("Un al", max(5, t - simdi()) + 40); gor("caldi"); d("kilit açılmadan çaldı", z, z and "%d sn sonra" % (z - t)); d("hâlâ kilitliydi", kilitliMi())
    sh("input keyevent WAKEUP; wm dismiss-keyguard"); time.sleep(1.5); sh("input text 1357; input keyevent ENTER"); time.sleep(8); d("kilit açıldı", not kilitliMi(), sh("am get-started-user-state 0")); sh("locksettings clear --old 1357"); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac hatirlat" % PK); time.sleep(4); gor("acildi")
    a = sh("dumpsys alarm | grep -A3 'com.bilgin.egemen.deneme'"); d("sonraki hatırlatma duruyor", bool(bul("Maya bak", 12)), agac()[:12] and [x["t"] for x in agac()][:14]); d("çalan bir daha listede yok", not any(x["t"].strip().lower() == "un al" for x in agac()), [x["t"] for x in agac()][:14])
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
