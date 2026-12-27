"""«Şunu araştır» on ayrı konuda üst üste: kaçında sonuç geliyor, konuyla ilgili mi. Gerçek internet. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rehber_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("\ntry:\n")], __file__, "exec"))
SORU = ["Asenkron motorda kalkış akımı kaç kat olur", "Ekşi maya neden kabarmaz", "Lityum pil soğukta neden çabuk biter", "Step motor ile servo motor farkı nedir", "Güneş paneli kaç derece eğimle kurulur", "Paslanmaz çelik neden paslanmaz", "Isı pompası kışın çalışır mı", "Rulman ömrü nasıl hesaplanır", "Buzdolabı kaç derecede olmalı", "Python öğrenmek kaç ay sürer"]
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS; am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % (PK, PK, PK)); time.sleep(3); yay("--es ayar sesli --ez v false"); yardimci(); n = 0
    for i, s in enumerate(SORU):
        ana(); sh("logcat -c"); t = time.time(); c = soyle(s + " araştır.", 45); var = c.count("•"); n += var > 0; gor("s%d" % i); print("SNC not: %d) %s · %.0f sn · %d madde · %s" % (i + 1, s, time.time() - t, var, c.replace("\n", " / ")), flush=True)
        if not var: print("SNC not: iz", [l[-70:] for l in adb("logcat", "-d", "-s", "EgemenSure").splitlines()][-14:], flush=True)
    d("onda en az dokuzunda sonuç geldi", n >= 9, "%d / %d" % (n, len(SORU)))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
