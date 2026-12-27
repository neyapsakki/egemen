"""1.0.37 — kenar paneli: mikrofon dışarı itilince kenarda çizgi olur; içeri çekince panel açılır; paneldeki Asistan ve Yaz çalışır; basılı tutup taşıyınca eski mikrofona döner. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "asistan_mik.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.rindex("\ntry:\n")], __file__, "exec"))
G, Y = 1080, 2400
def cizgi(s=5): return bul("Kenar paneli", s)
def cek(x, sag=True, ms=160): sh("input swipe %d %d %d %d %d" % (x["x"], x["y"], x["x"] + (-420 if sag else 420), x["y"] + 10, ms)); time.sleep(1.2)
def tasi(x, hx, hy): sh("input motionevent DOWN %d %d" % (x["x"], x["y"])); time.sleep(.8); [sh("input motionevent MOVE %d %d" % (x["x"] + (hx - x["x"]) * i // 5, x["y"] + (hy - x["y"]) * i // 5)) for i in range(1, 6)]; sh("input motionevent UP %d %d" % (hx, hy)); time.sleep(1.5)
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); hazirla(); b = time.time()
    while time.time() - b < 300 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    m = anaE(); time.sleep(2); d("mikrofon ekranda", m)
    # sağa it
    sh("input swipe %d %d %d %d 300" % (m["x"], m["y"], G - 2, m["y"])); time.sleep(1.5); gor("saga-itildi"); c = cizgi(); d("sağ kenarda çizgi oldu", c and c["x"] > G - 80, (c, pencere())); d("düğme kalktı", not bul("Konuşarak yaz", 1))
    # içeri çek: panel, geri hareketi sayılmaz
    sh("am start -W -n com.android.settings/.Settings"); time.sleep(3); c = cizgi(); cek(c); gor("panel"); h = mt(); d("içeri çekince panel açıldı", all(q in h for q in ("Asistan", "Yaz", "Not al", "Notlarım", "Ayarlar")), h[:12]); d("telefon geri gitmedi", "settings" in sh("dumpsys activity activities | grep -m1 ResumedActivity").lower()); ses(True); x = bul("Asistan", 2); x and bas(x); d("Asistan hemen dinledi", bul(ACIK, 4), mt()); d("cevap verdi, altta yazdı", bekle(lambda: cev(), 40), mt()); gor("panelden-asistan"); ses(False); x = bul("Asistanı kapat", 3); x and bas(x); time.sleep(1.5); d("asistan kapanınca yine çizgi", cizgi() and not bul("Konuşarak yaz", 1), mt())
    # paneldeki Yaz ve çizgiye dokunma
    konus("ad.pcm"); ac("1", "Gemini'a sorun"); time.sleep(1); c = cizgi(); d("yazı yazarken de kenarda", c, mt()); c and cek(c); x = bul("Yaz", 2); x and bas(x); time.sleep(8); gor("panelden-yaz"); x = bul("Bitir", 2); d("Yaz yazdırdı", x or kutu(), (kutu(), mt())); x and bas(x); time.sleep(4); d("sözüm kutuda", kutu() and "geldi" in kutu().lower(), kutu()); d("bitince yine çizgi", cizgi(), mt())
    konus("ad.pcm"); ac("1", "Claude'a sorun"); time.sleep(1); c = cizgi(); c and bas(c); time.sleep(7); x = bul("Bitir", 2); d("çizgiye dokununca yazdı", x or kutu(), (kutu(), mt())); x and bas(x); time.sleep(3)
    # basılı tutup ekrana taşı: eski mikrofon
    sh("input keyevent HOME"); time.sleep(3); c = cizgi(); tasi(c, 540, 1300); gor("ekrana-tasindi"); m = bul("Konuşarak yaz", 4); d("ekrana taşıyınca eski mikrofon", m and abs(m["x"] - 540) < 200, (m, mt())); d("çizgi kalktı", not cizgi(1)); uc(m); time.sleep(1.5); d("üç basış yine menü", "Notlarım" in mt() and "Asistan" not in mt(), mt()[:8]); sh("input tap 100 1250"); time.sleep(1.5)
    # sola it, telefonu kapat aç
    m = bul("Konuşarak yaz", 5); sh("input swipe %d %d 2 %d 400" % (m["x"], m["y"], m["y"])); time.sleep(1.5); c = cizgi(); print("SNC not: kenar izi", m, [l[-110:] for l in adb("logcat", "-d", "-s", "EgemenKenarIz").splitlines()][-8:], flush=True); d("solda da olur", c and c["x"] < 80, c); cek(c, False); gor("sol-panel"); d("soldan panel", "Asistan" in mt(), mt()[:6]); x = bul("Düğmeye dön", 2); x and bas(x); time.sleep(1.5); d("«Düğmeye dön» geri getirdi", bul("Konuşarak yaz", 3) and not cizgi(1), mt())
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
