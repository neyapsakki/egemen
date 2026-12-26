"""Egemen'de yazı yerine dokununca önce mikrofon, aynı yere bir daha dokununca klavye; konuşulan yabancı ad doğru yazılır. Kullanıcı gibi, ekrandan. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
kl = lambda: "mInputShown=true" in sh("dumpsys input_method")
def tik(x, dy=0): sh("input tap %d %d" % (x["x"], x["y"] + dy)); time.sleep(1.4)
def model(): return "tamam" in sh("run-as %s find . -name tamam" % PK)
def konus(ad, dosya="ad.pcm"): adb("push", B + "/" + dosya, "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm; run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS")]; yardimci()
    ev(); x = bul("Her şeyde ara", 5); tik(x); gor("modelsiz"); d("ses modeli yokken klavye her zamanki gibi", kl() or model(), kl()); sh("input keyevent BACK"); time.sleep(1); d("ses modeli indi", olunca(model, 260)); konus("ad")
    ana(); ev(); x = bul("Her şeyde ara", 5); tik(x); gor("ara"); d("aramada klavye gelmedi, mikrofon geldi", not kl() and bul("Konuşarak yaz", 3, True) and bul("Klavye", 2, True)); tik(bul("Her şeyde ara", 5)); gor("ara-klavye"); d("aynı yere bir daha: klavye geldi", kl()); sh("input text un"); time.sleep(1); d("klavyeyle yazılıyor", bul("un", 3, True))
    sh("input keyevent BACK"); time.sleep(1.2); gor("klavye-kapandi"); d("klavye kapanınca mikrofon döndü", not kl() and bul("Konuşarak yaz", 3, True)); bas("Bitti", tam=True); time.sleep(1); d("Bitti deyince şerit kapandı, bölümler geldi", bul("Hatırlatmalar", 3, True) and not bul("Klavye", 1, True))
    ana(); ev(); [bas("Aramayı temizle", 1)]; bas("Yeni not", tam=True); time.sleep(1); gor("yeni-not"); d("yeni notta da önce mikrofon", not kl() and bul("Konuşarak yaz", 3, True)); bas("Konuşarak yaz", tam=True); d("dinliyor", bul("Dinliyorum", 6)); time.sleep(5); gor("dinliyor"); bas("Bitir", tam=True); y = olunca(lambda: next((n for n in defter() if "Xiaomi" in str(n["satirlar"])), None), 25); gor("konustu"); d("yabancı ad doğru yazıldı", y, [[s["metin"] for s in n["satirlar"]] for n in defter()][:3]); print("SNC not:", y and [s["metin"] for s in y["satirlar"]], flush=True)
    d("dinleme bitince klavye çıkmadı", not kl()); bas("Geri al", tam=True); time.sleep(1); d("konuşulan tek «Geri al» ile gitti", not any("Xiaomi" in str(n["satirlar"]) for n in defter()), defter()[:1]); bas("Yinele", tam=True); time.sleep(1)
    bas("Klavye", tam=True); time.sleep(1.2); gor("not-klavye"); d("Klavye düğmesi", kl()); yaz("ek yazi"); d("klavyeyle eklendi", any("ek yazi" in str(n["satirlar"]) for n in defter()), defter()[:1])
    sh("input keyevent BACK"); time.sleep(1); sh("input keyevent BACK"); time.sleep(1); d("geri tuşu listeye döndü", bul("Yeni not", 3, True)); bas("Hatırlatmalar", tam=True); bas("Yeni hatırlatma", tam=True); time.sleep(1.2); gor("hatirlat"); d("hatırlatmada da önce mikrofon", not kl() and bul("Konuşarak yaz", 3, True) and bul("Kur", 2, True)); sh("input keyevent BACK"); time.sleep(1); d("sayfa kapanınca şerit gitti", not bul("Klavye", 1, True))
    # ikisi birden
    sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(2)
    for _ in range(6):
        if bul("Klavye ve mikrofon", 1, True): break
        sh("input swipe 500 1500 500 700 300"); time.sleep(.8)
    gor("ayar"); d("ayarda seçildi", bas("Klavye ve mikrofon", tam=True)); sh("input keyevent BACK"); time.sleep(1); ev(); tik(bul("Her şeyde ara", 5)); time.sleep(1.5); gor("ikisi"); d("ikisi birden: klavye hemen geldi", kl()); d("klavyenin yanında mikrofon da var", olunca(lambda: any(q["m"] == "Konuşarak yaz" for q in dokum()), 8), dokum())
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
