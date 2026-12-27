"""Telefonun yardımcı hareketi (güç düğmesi / köşe) Egemen'i dinletir, öndeki uygulama kapanmaz. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
P2 = PK
rol = lambda: sh("cmd role get-role-holders android.app.role.ASSISTANT").strip()
on = lambda: sh("dumpsys activity activities | grep -m1 -E 'mResumedActivity|topResumedActivity'")
def yazilar(): return " | ".join((q["t"] or q["m"]) for q in agac())
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); yardimci()
    print("SNC not: önce", rol(), flush=True)
    sh("am start -n %s/com.bilgin.egemen.ekran.AyarActivity" % P2); time.sleep(2)
    for i in range(6):
        if bul("Güç düğmesine basılı tutunca", 1): break
        sh("input swipe 540 1700 540 900 300"); time.sleep(.8)
    d("ayar satırı", bul("Güç düğmesine basılı tutunca", 2), yazilar()[:300]); gor("ayar"); bas("Güç düğmesine basılı tutunca"); time.sleep(2.5); gor("telefon-ayari"); d("telefonun sayfası açıldı", "com.android.settings" in on() or "permissioncontroller" in on(), on())
    sh("cmd role add-role-holder android.app.role.ASSISTANT %s" % P2); time.sleep(2); d("telefon Egemen'i kabul etti", P2 in rol(), rol())
    sh("am start -a android.settings.SETTINGS"); time.sleep(2); once = on(); sh("input keyevent 219"); time.sleep(2.2); gor("dinliyor"); y = " | ".join(q["m"] or q["t"] for q in dokum())
    d("hareketle Egemen açıldı", "Durum" in y or "Konuş" in y, y[:300]); d("öndeki uygulama kapanmadı", "settings" in on(), (once, on())); d("«Dinliyorum» yazısı yok", "inliyorum" not in y, y[:300])
    sh("input keyevent 219"); time.sleep(1.5); gor("ikinci"); d("ikinci hareket çökertmedi", "settings" in on(), on())
    sh("am start -n %s/com.bilgin.egemen.ekran.AyarActivity" % P2); time.sleep(2)
    for i in range(6):
        if bul("Güç düğmesine basılı tutunca", 1): break
        sh("input swipe 540 1700 540 900 300"); time.sleep(.8)
    gor("ayar-secili"); d("ayarda Egemen yazıyor", "Egemen dinler" in yazilar(), yazilar()[:300])
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
