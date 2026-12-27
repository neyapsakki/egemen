"""Kilitli not, kullanıcı gibi: kilitle, listede ve aramada gizli mi, telefonun kilidiyle açılıyor mu, çıkınca yeniden kapanıyor mu. Sanal telefonun kendi deneme kilidi kullanılır. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
SAYI = "2468"      # yalnız bu geçici sanal telefonun kilidi
def tik(x, y): sh("input tap %d %d" % (x, y)); time.sleep(1.3)
def yazilar(): return " | ".join((q["t"] or q["m"]) for q in agac())
def on(): return sh("dumpsys activity activities | grep -E 'topResumedActivity'")
def kilit_gec(): time.sleep(2.5); gor("telefon-kilidi"); v = "ConfirmDevice" in on() or "ConfirmLock" in on() or "settings" in on().lower() or "biometric" in sh("dumpsys window windows | grep -i 'mCurrentFocus\\|BiometricPrompt'").lower(); sh("input text " + SAYI); time.sleep(.6); sh("input keyevent ENTER"); time.sleep(2.5); return v
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure spell_checker_enabled 0; input keyevent 82; wm dismiss-keyguard; svc power stayon true"); print("SNC not:", sh("locksettings set-pin " + SAYI), flush=True); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; yardimci()
    ev(); bas("Yeni not", tam=True); time.sleep(1); bul("Klavye", 2, True) and bas("Klavye", tam=True); tik(400, 760); yaz("cok gizli sozler"); time.sleep(1); bas("Not menüsü", tam=True); time.sleep(1); gor("menu"); d("Kilitle var", bas("Kilitle", tam=True)); time.sleep(1.5); gor("kilitlendi"); y = yazilar(); d("listede yazısı görünmüyor", "cok gizli" not in y and "Kilitli not" in y, y[:300])
    bas("Her şeyde ara", tam=True); time.sleep(1); bul("Klavye", 2, True) and bas("Klavye", tam=True); yaz("gizli"); time.sleep(1.5); gor("arama"); y = yazilar(); d("aramada çıkmıyor", "Kilitli not" not in y, y[:300]); sh("input keyevent BACK"); sh("input keyevent BACK"); ev(); time.sleep(1.5)
    bas("Kilitli not", tam=True); d("telefonun kilidi soruldu", kilit_gec(), on()); gor("acildi"); y = yazilar(); d("doğru kilitle açıldı", "cok gizli" in y, y[:300])
    r = adb("shell", "dumpsys window | grep -c 'SECURE'"); print("SNC not: gizli ekran", r, flush=True)
    sh("input keyevent HOME"); time.sleep(5); ev(); time.sleep(1.5); y = yazilar(); d("kısa ayrılınca açık kaldı", "cok gizli" in y, y[:200]); sh("input keyevent HOME"); time.sleep(36); ev(); time.sleep(2); gor("geri-gelince"); y = yazilar(); d("uzun ayrılınca kapandı", "cok gizli" not in y and "Kilitli not" in y, y[:300])
    bas("Kilitli not", tam=True); time.sleep(2.5); sh("input keyevent BACK"); time.sleep(2); y = yazilar(); d("vazgeçince açılmadı", "cok gizli" not in y, y[:300]); gor("vazgecti")
    bas("Kilitli not", tam=True); kilit_gec(); bas("Not menüsü", tam=True); time.sleep(1); d("Kilidi kaldır var", bas("Kilidi kaldır", tam=True)); time.sleep(1); sh("input keyevent BACK"); time.sleep(1); ev(); y = yazilar(); d("kilit kalkınca listede görünüyor", "cok gizli" in y, y[:300]); gor("son")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:]); sh("locksettings clear --old " + SAYI)
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
