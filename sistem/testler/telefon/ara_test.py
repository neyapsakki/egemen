"""Sesle arama: arama yapılan uygulamada «aç ve … yaz» da aramadır, mesaj simgesine basılmaz; başka uygulamada arama yerine yazılıp aratılır. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
onde = lambda: (re.search(r"topResumedActivity=.*?u0 ([\w.]+)/", sh("dumpsys activity activities")) or [0, ""])[1]
def ui(): sh("uiautomator dump /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; yay("--es ayar sesli --ez v false"); yardimci(); ana()
    c = soyle("YouTube'u aç ve Orhan yaz. YouTube'da Orhan'ı ara.", 10); time.sleep(6); gor("youtube"); u = ui(); d("YouTube'da arandı", "YouTube'da «Orhan» arandı" in c, c); d("YouTube önde (uygulama ya da sayfa)", onde() in ("com.google.android.youtube", "com.android.chrome"), onde()); print("SNC not: ekranda", re.findall(r'text="([^"]{2,40})"', u)[:14], flush=True)
    ana(); c = soyle("YouTube'u aç, oraya Barış Manço yaz.", 10); time.sleep(3); gor("youtube2"); d("aç + yaz da arama", "«Barış Manço» arandı" in c, c)
    ana(); c = soyle("Örnek uygulama'yı aç, ekmek tarifi ara.", 18); time.sleep(3); gor("ornek"); u = ui(); d("başka uygulamada arama yerine yazıldı", "ekmek tarifi" in u.lower(), c); d("aratıldı", "arandi ekmek tarifi" in u.lower() or "arandi Ekmek" in u, re.findall(r"DURUM[^\"]*", u)); d("söylediği doğru", "arandı" in c, c)
    ana(); c = soyle("Ayarlar'da pil ara.", 8); time.sleep(3); gor("ayarlar"); d("pil ayarı açıldı", "Pil ayarları açıldı" in c and onde() == "com.android.settings", c)
    # ---- uygulama içi işler
    ana(); c = soyle("YouTube'da kek tarifi ara, ilk videoyu aç.", 30); time.sleep(5); gor("ilk_video"); u = ui(); print("SNC not: ilk video", c, onde(), re.findall(r'text="([^"]{2,60})"', u)[:20], flush=True); d("aradı ve sıraya baktı", "«kek tarifi» arandı" in c and ("açıldı" in c or "siz dokunun" in c), c)
    ana(); c = soyle("En yakın eczaneye yol tarifi ver.", 8); time.sleep(6); gor("yol"); d("yol tarifi", "eczane" in c and "açılamadı" not in c, c); print("SNC not: yol", onde(), flush=True)
    ana(); c = soyle("Trendyol'da powerbank ara.", 8); time.sleep(6); gor("trendyol"); d("trendyol", "powerbank" in c and "açılamadı" not in c, c); print("SNC not: trendyol", onde(), re.findall(r'text="([^"]{2,60})"', ui())[:12], flush=True)
    ana(); c = soyle("Spotify'da Tarkan çal.", 20); time.sleep(3); gor("cal"); d("spotify yokken YouTube'da aradı", "Tarkan" in c and "YouTube" in c, c)
    ana(); c = soyle("Fotoğraf çek.", 6); time.sleep(3); gor("kamera"); d("kamera", "Kamera açıldı" in c, c)
    ana(); c = soyle("WhatsApp'ta kardeşimi aç.", 8); gor("whatsapp"); d("whatsapp yokken doğru söyledi", "açılamadı" in c, c)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
