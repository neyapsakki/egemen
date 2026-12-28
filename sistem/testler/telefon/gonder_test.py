"""Gönderilen mesaj kutuya geri yazılmaz: konuşmadan (mikrofona yanlışlıkla dokununca), konuşurken ve bitirince. Kullanıcı gibi, ekrandan. /tmp/deneme.apk /tmp/ornekc.apk"""
import os
BU = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(BU, "mikrofon_don.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("def senaryo(")], __file__, "exec"))
def ekran(): sh("uiautomator dump --compressed /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
def kutu(u): m = re.search(r'<node[^>]*class="android.widget.EditText"[^>]*>', u); t = re.search(r' text="([^"]*)"', m[0])[1] if m else None; return "" if t in ("Buraya sorun",) else t
def yolla(): x = ubul("Yolla", 6); x and sh("input tap %d %d" % (x["x"], x["y"])); return x
def konus(dosya): adb("push", BU + "/" + dosya, "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm; run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
def basla(kapat): anr(); sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.ornekc.YapayActivity --ez kapat %s" % (OR, OR, str(kapat).lower())); time.sleep(3); x = ubul("Buraya sorun", 8); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(3); return bul("Konuşarak yaz", 8)
def izle(ad, sn_=9):      # gönderdikten sonra kutu hep boş kalmalı
    g = []; b = time.time()
    while time.time() - b < sn_: g.append(kutu(ekran())); time.sleep(.4)
    gor(ad); u = ekran(); d(ad + " · gönderilen kutuya dönmedi", len(g) > 2 and not any(g), [x for x in g if x][:2]); d(ad + " · bir kez gitti", u.count("GİTTİ:") == 1, re.findall(r"GİTTİ: [^\"]*", u)); d(ad + " · mikrofon açık kalmadı", not any("Dinliyorum" in x["t"] or x["m"] == "Bitir" for x in dokum()), dokum())
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/ornekc.apk"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO" % PK); servis(); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK)
    b = time.time()
    while time.time() - b < 280 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    d("ses modeli indi", "tamam" in sh("run-as %s find . -name tamam" % PK), "%.0f sn" % (time.time() - b))
    for kapat in (False, True):
        e = "klavye kapanır" if kapat else "klavye kalır"
        sh("run-as %s rm -f files/mik.pcm" % PK); m = basla(kapat); sh("input text yarin%sotuz%sekmek%slazim"); time.sleep(1.5); m = bul("Konuşarak yaz", 5); m and bas(m); time.sleep(1.5); d(e + " · yanlış dokunuş: dinlemeye başladı", bul("Bitir", 4), dokum()); d(e + " · yazı duruyor", "yarin otuz" in (kutu(ekran()) or ""), kutu(ekran())); yolla(); izle(e + " · konuşmadan")
        konus("ad.pcm"); m = basla(kapat); m and bas(m); time.sleep(6); y = kutu(ekran()); gor("konusuyor"); d(e + " · konuşunca yazdı", y, y); yolla(); izle(e + " · konuşurken")
        m = basla(kapat); m and bas(m); time.sleep(6); x = bul("Bitir", 3); x and bas(x); time.sleep(.2); yolla(); izle(e + " · bitirince")
    sh("run-as %s rm -f files/mik.pcm" % PK); m = basla(False); m and bas(m); d("konuşulmadan açıldı", bul("Bitir", 4)); time.sleep(24); d("ses gelmeyince mikrofon kendiliğinden kapandı", not any(x["m"] == "Bitir" for x in dokum()), dokum())
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
