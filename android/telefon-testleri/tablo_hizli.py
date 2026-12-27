"""KS-38: dış klavyeyle Tab / Enter'dan sonra hızlı yazılan sayının ilk rakamı düşüyor mu. 60 kutu, 3 ve 4 basamak. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablo_test.py"); k = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k[:k.index("\ntry:\n")], P, "exec"))
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; yardimci(); ev(); bas("Tablolar", tam=True); time.sleep(1); bas("Yeni tablo", tam=True); time.sleep(1); bas("Boş tablo", tam=True); time.sleep(2)
    bek = {}
    for r in range(20):
        for c, m in enumerate((str(100 + r * 7), str(1000 + r * 31), "Un%d" % r)):
            bek["ABC"[c] + str(r + 1)] = m; sh("input text %s; input keyevent %d" % (m, 61 if c < 2 else 66)); time.sleep((0, .15, .6)[r % 3])
        sh("input keyevent 21; input keyevent 21")
    time.sleep(2); gor("hizli"); x = tb("Tablo")["sayfalar"][0]["h"]; yanlis = [(a, m, (x.get(a) or [None, None])[1]) for a, m in bek.items() if (x.get(a) or [None, None])[1] != m]
    print("SNC not: %d kutunun %d'i doğru · yanlış: %s" % (len(bek), len(bek) - len(yanlis), yanlis[:12]), flush=True); d("hiçbir rakam düşmedi", not yanlis, yanlis[:12])
except Exception: d("beklenmedik", False, traceback.format_exc()[-700:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1200:]); print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
