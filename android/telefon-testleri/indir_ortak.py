"""1.0.39 için ortak: ayar sayfasında satır bulma, indirme bekleme."""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ek_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.rindex("\ntry:\n")], __file__, "exec"))
def ana(): sh("input keyevent HOME"); time.sleep(1.5)
def ayar(): sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(2.5)
def ayarda(m, n=30, dokun=True, tam=False):
    """Ayarlar sayfasını kaydırarak satırı bulur, ekranın ortasındayken dokunur."""
    sh("input swipe 540 700 540 2300 60; input swipe 540 700 540 2300 60; input swipe 540 700 540 2300 60; input swipe 540 700 540 2300 60"); time.sleep(1)
    for _ in range(n):
        x = next((q for q in agac_() if (m in (q["m"], q["t"]) if tam else m in q["m"] or m in q["t"]) and 250 < q["y"] < 2150), None)
        if x: dokun and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.2); return x
        sh("input swipe 540 1700 540 900 250"); time.sleep(.9)
def durum(): return [x for x in yz() if "yüzde" in x or "Denetleniyor" in x or "bekleniyor" in x or "inemedi" in x or "boşaltın" in x or "bozuk" in x]
def insin(hazir, sn):
    b = time.time(); son = ""
    while time.time() - b < sn:
        u = yz()
        if any(hazir in x for x in u): return time.time() - b
        y = durum(); y and y[0] != son and (time.time() - b) % 20 < 3 and print("SNC not:", y[0], flush=True); son = y[0] if y else son; time.sleep(3)
def log(t): return [x.split(t + ": ", 1)[1] for x in adb("logcat", "-d", "-s", t).splitlines() if t + ": " in x]
def kurulum(): sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); d("yardımcı hazır", hazirla(True))
def bitir_():
    co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co.replace(PK + ":sohbet", ""), co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-400000:]); print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
