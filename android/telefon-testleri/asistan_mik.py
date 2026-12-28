"""1.0.36 — tek düğme ve asistan kipi: basılı tutunca asistan açılır ve sürekli dinler, sesli cevap verir, altta yazar; basınca durur, yazı kalır; yine basınca sürer; ✕ kapatır; kısa dokunuş açmaz; üç kez basınca menü. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.rindex("\ntry:\n")], __file__, "exec"))
pencere = lambda: [x for x in re.findall(r"Window #\d+ Window\{\w+ u\d+ ([^}]*)\}", sh("dumpsys window windows | grep 'Window #'")) if "gemen" in x and "/" not in x]
mt = lambda: [q["m"] or q["t"] for q in dokum()]
ACIK = "Asistan açık, durdur"
def tut(x, ms=700): sh("input swipe %d %d %d %d %d" % (x["x"], x["y"], x["x"], x["y"], ms))
def uc(x): sh("; ".join(["input tap %d %d" % (x["x"], x["y"])] * 3))
def ses(v): adb("push", BU + "/ses.pcm", "/data/local/tmp/soz.pcm"); sh("chmod 644 /data/local/tmp/soz.pcm; run-as %s sh -c '%s'" % (PK, "mkdir -p files; cp /data/local/tmp/soz.pcm files/soz.pcm" if v else "rm -f files/soz.pcm"))
def olay():
    return [(float(m[1]), m[2]) for m in (re.match(r"\s*([\d.]+)\s.*EgemenSure: (\w+)", s) for s in adb("logcat", "-d", "-v", "epoch", "-s", "EgemenSure").splitlines()) if m]
def bellek(): m = re.search(r"TOTAL PSS:\s*(\d+)", sh("dumpsys meminfo %s" % PK)); return m and int(m[1]) // 1024
def anaE(): sh("input keyevent HOME"); time.sleep(3); anr(); return bul("Konuşarak yaz", 10)
def bekle(f, s):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(.3)
siz = lambda: [q for q in mt() if q.startswith("Siz: ")]; cev = lambda: [q for q in mt() if q.startswith("Cevap: ")]
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS; run-as %s mkdir -p files; run-as %s touch files/bellek" % (PK, PK, PK, PK)); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); hazirla(); b = time.time()
    while time.time() - b < 300 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s find . -name tamam" % PK)); m = anaE(); time.sleep(3); p = pencere(); d("ekranda tek düğme var", p == ["EgemenMik"], (p, mt()))
    sh("input keyevent SLEEP; sleep 2; input keyevent WAKEUP; wm dismiss-keyguard"); time.sleep(15); m = anaE(); print("SNC not: hazır beklerken bellek MB", bellek(), flush=True)
    yay("--es ayar eski_hareket")      # 1.0.45: bu betik basılı tutunca asistan seçeneğini dener; yeni varsayılanı dugme.py dener
    # kısa dokunuş asistanı açmaz
    ses(False); bas(m); time.sleep(2.5); d("kısa dokunuş asistanı açmadı", "EgemenKart" not in pencere() and not bul(ACIK, 1), pencere()); gor("kisa")
    # basılı tut: açılır, dinler, cevap verir, kendisi yeniden dinler
    ses(True); sh("logcat -c"); t0 = float(sh("date +%s.%N").strip()); tut(m); time.sleep(.8); d("basılı tutunca asistan açıldı", bul(ACIK, 3), mt()); gor("acildi"); z = [t for t, a in olay() if a == "dinliyor"]; d("hemen dinledi", z and z[0] - t0 < 1.3, z and "parmak değdikten %.2f sn sonra" % (z[0] - t0)); d("yazı kutusu ve fazladan düğme yok", not any(q in ("Soru kutusu", "Gönder", "Notlarım") for q in mt()), mt())
    time.sleep(3.5); gor("konusurken"); print("SNC not: konuşurken", mt(), flush=True); d("cevap verdi, ne anladığı yazıyor", bekle(lambda: cev() and siz(), 40), mt()); gor("cevap"); ses(False)
    d("kendisi yeniden dinledi", bekle(lambda: sum(a == "basladi" for _, a in olay()) >= 2, 25), olay()); d("asistan hâlâ açık", bul(ACIK, 2)); o = olay(); print("SNC not: olaylar", [(round(t - o[0][0], 1), a) for t, a in o], flush=True); time.sleep(6)
    # dur: yazılar kalır, başka uygulamaya girilir
    m = bul(ACIK, 3); n = len(siz()); m and bas(m); d("bir basışta durdu", bul("Konuşarak yaz", 3), mt()); d("yazılar duruyor", siz() and cev(), mt()); time.sleep(1); d("mikrofon kapandı", "running" not in sh("cmd appops get %s RECORD_AUDIO" % PK), sh("cmd appops get %s RECORD_AUDIO" % PK)); sh("am start -W -n com.android.settings/.Settings"); time.sleep(4); gor("baska-uygulama"); d("başka uygulamada da duruyor", "EgemenKart" in pencere() and siz(), pencere()); c0 = sum(a == "basladi" for _, a in olay()); time.sleep(4); d("durmuşken dinlemedi", sum(a == "basladi" for _, a in olay()) == c0)
    # sürdür
    ses(True); m = bul("Konuşarak yaz", 5); m and bas(m); d("basınca sürdü", bul(ACIK, 3), mt()); d("yeni söz eklendi", bekle(lambda: len(siz()) > n, 40), siz()); ses(False); gor("surdu"); time.sleep(2)
    # söz söylenirken basmak: o sözün cevabı gelir, sonra susar
    m = bul(ACIK, 2); m and bas(m); time.sleep(9); ses(True); n = len(cev()); m = bul("Konuşarak yaz", 4); sh("input tap %d %d; sleep 2.2; input tap %d %d" % (m["x"], m["y"], m["x"], m["y"])); ses(False); d("söz ortasında basınca cevap verdi", bekle(lambda: len(cev()) > n, 25), (n, len(cev()), mt()[-6:])); print("SNC not: basışlar", [l[-90:] for l in adb("logcat", "-d", "-s", "EgemenSure").splitlines()][-14:], flush=True); time.sleep(4); d("sonra kendiliğinden dinlemedi", not bul(ACIK, 1), mt())
    # ✕
    x = bul("Asistanı kapat", 3); x and bas(x); time.sleep(1); d("✕ kapattı", "EgemenKart" not in pencere(), pencere())
    # üç kez basınca menü
    m = anaE(); uc(m); time.sleep(1.5); gor("menu"); c = mt(); d("üç kez basınca menü açıldı", all(q in c for q in ("Not al", "Notlarım", "Hatırlatmalar", "Ayarlar")), c); d("asistan açılmadı", "EgemenKart" not in pencere(), pencere()); x = bul("Notlarım", 2); x and bas(x); time.sleep(3); d("Notlarım açıldı", "EvActivity" in sh("dumpsys activity activities | grep -m1 ResumedActivity"))
    m = anaE(); uc(m); time.sleep(1.5); x = bul("Mikrofon", 2); x and bas(x); time.sleep(1.2); d("mikrofonun kendi ayarları menüden", bul("Yerini başa al", 2), mt()); sh("input tap 100 1250"); time.sleep(1)
    # yazı kutusunda
    konus("ad.pcm"); m = ac("1", "Gemini'a sorun"); d("klavyede düğme var", m)
    if m:
        uc(m); time.sleep(2); gor("kutu-uc"); d("yazarken üç kez: menü açıldı", "Notlarım" in mt(), mt()); time.sleep(3); d("kutuya bir şey yazılmadı", not kutu(), kutu()); sh("input tap 60 1400"); time.sleep(2); m = ac("1", "Gemini'a sorun")
        sh("input tap %d %d; input tap %d %d" % (m["x"], m["y"], m["x"], m["y"])); time.sleep(8); x = bul("Bitir", 2); d("çift basış yazmayı kesmedi", x or kutu(), (kutu(), mt())); x and bas(x); time.sleep(4); gor("kutu-cift"); d("yazdı", kutu() and "geldi" in kutu().lower(), kutu())
        ses(True); m = bul("Konuşarak yaz", 5); y0 = kutu(); tut(m); d("klavye açıkken de asistan açıldı", bul(ACIK, 3), mt()); time.sleep(2); gor("klavyede-asistan"); d("cevap geldi", bekle(lambda: cev(), 40), mt()); ses(False); gor("klavyede-cevap"); d("kutuya yazılmadı", kutu() == y0, kutu()); x = bul("Asistanı kapat", 3); x and bas(x); time.sleep(1)
    # sürüklemek asistan açmaz
    m = anaE(); sh("input swipe %d %d %d %d 900" % (m["x"], m["y"], m["x"] - 200, m["y"] - 300)); time.sleep(1.5); d("sürükleyince taşındı, asistan açılmadı", "EgemenKart" not in pencere()); n = bul("Konuşarak yaz", 3); d("yeni yerinde", n and abs(n["y"] - m["y"]) > 150, (m, n))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
