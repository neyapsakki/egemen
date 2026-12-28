"""1.0.52: konuşurken mikrofonun yanında ✕: söyleneni siler, kutu eski hâline döner, geri alınır; çift dokunuşta çıkmaz; ayardan kapanır. Tarayıcıda ve Egemen'in notunda. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_test.py"); k_ = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k_[:k_.rindex("\ntry:\n")], P, "exec"))
S = "Söylediğimi sil"
def bekle(f, s, ara=.3):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(ara)
def agac():
    v = yay("--ez agac true"); return json.loads(base64.b64decode(v)) if re.fullmatch(r"[A-Za-z0-9+/=]+", v or "") else []
def abul(m, s=6): return bekle(lambda: next((q for q in agac()[::-1] if m in (q["m"], q["t"]) and (m != "Geri al" or q["t"] == m)), None), s)
def abas(m, s=6): x = abul(m, s); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1); return x
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO" % PK); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); servis(); d("yardımcı bağlandı", hazirla(True)); b = time.time()
    while time.time() - b < 280 and "tamam" not in sh("run-as %s ls files/ses-1" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s ls files/ses-1" % PK)); konus("ad.pcm")
    for t, ph, ad, once in (("1", "Gemini'a sorun", "Gemini gibi", ""), ("3", "Mesaj yazın", "düz kutu, önünde yazı", "Merhaba")):
        m = ac(t, ph); d(ad + " · düğme", m, dokum())
        if not m: continue
        if once: sh("input text " + once); time.sleep(1.5)
        d(ad + " · konuşmadan çarpı yok", not bul(S, 1)); bas(m); x = bul(S, 5); d(ad + " · çarpı çıktı", x, dokum()); bekle(lambda: "xiaomi" in (kutu() or "").lower(), 20); time.sleep(1); gor(ad + "-carpi"); dolu = kutu(); print("SNC not: dolu", dolu, flush=True)
        x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.2); gor(ad + "-silindi"); d(ad + " · silindi, eski yazı duruyor", (kutu() or "") == once, kutu()); d(ad + " · çarpı gitti, dinleme bitti", not bul(S, 1) and not bul("Bitir", 1), dokum()); time.sleep(2); d(ad + " · geç gelen yazı geri getirmedi", (kutu() or "") == once, kutu())
        g = bul("Geri al", 3); d(ad + " · geri al var", g, dokum()); g and sh("input tap %d %d" % (g["x"], g["y"])); time.sleep(1.2); gor(ad + "-geri"); d(ad + " · geri geldi", "xiaomi" in (kutu() or "").lower() and (kutu() or "").startswith(once), kutu()); yolla(); time.sleep(1)
    m = ac("1", "Gemini'a sorun"); m and sh("input tap %d %d; input tap %d %d" % ((m["x"], m["y"]) * 2)); time.sleep(2); gor("cift"); d("çift dokunuşta çarpı çıkmadı", not bul(S, 1), dokum()); x = bul("Asistanı kapat", 3) or bul("Paneli kapat", 1); x and bas(x)
    # Egemen'in kendi notu
    sh("input keyevent HOME"); time.sleep(2); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac notlar" % PK); time.sleep(3); d("konuşarak not", abas("Konuşarak not")); x = abul(S, 8); d("notta çarpı çıktı", x); time.sleep(6); gor("not-carpi"); abas(S); time.sleep(.5); gor("not-silindi"); d("nottaki söz silindi", not any("xiaomi" in q["t"].lower() for q in agac() if q["yaz"]), [q["t"] for q in agac() if q["yaz"]]); d("notta geri al", abas("Geri al")); gor("not-geri"); d("nottaki söz geri geldi", any("xiaomi" in q["t"].lower() for q in agac() if q["yaz"]), [q["t"] for q in agac() if q["yaz"]])
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
