"""Paylaşılan sesli mesaj, kullanıcı gibi: WhatsApp biçimi (opus) ve başka telefonların kaydı (m4a) yazıya dökülür, nota kaydedilir. İnternet kapalıyken. /tmp/deneme.apk"""
import os
BU = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(BU, "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def ui(): sh("uiautomator dump --compressed /sdcard/u.xml"); return [__import__("html").unescape(x) for x in re.findall(r'text="([^"]+)"', sh("cat /sdcard/u.xml"))]
def dok(m):
    for t in re.findall(r"<node[^>]*>", sh("uiautomator dump --compressed /sdcard/u.xml; cat /sdcard/u.xml")):
        if 'text="%s"' % m in t or 'content-desc="%s"' % m in t: a = [int(q) for q in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', t).groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(1.5); return True
    return False
def koy(f): adb("push", BU + "/" + f, "/sdcard/Music/" + f); sh("content call --uri content://media --method scan_volume --arg external_primary"); time.sleep(3); r = re.findall(r"_id=(\d+)", sh("content query --uri content://media/external/audio/media --projection _id:_display_name --where \"_display_name='%s'\"" % f)); return r and "content://media/external/audio/media/" + r[-1]
def paylas(u, t, p=PK): return sh("am start -a android.intent.action.SEND -d %s -t %s --eu android.intent.extra.STREAM %s --grant-read-uri-permission -n %s/com.bilgin.egemen.ekran.SesliMesajActivity" % (u, t, u, p))
def bekle(s=60):
    b = time.time()
    while time.time() - b < s:
        y = ui()
        if any("hiçbir yere" in x or "bulamadım" in x or "dökülemedi" in x or "açılamadı" in x or "açamıyor" in x for x in y): return y, time.time() - b
        time.sleep(1)
    return ui(), s
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS")]
    d("paylaş menüsünde var", "SesliMesajActivity" in sh("cmd package query-activities --brief -a android.intent.action.SEND -t audio/ogg")); u = koy("ad.ogg"); print("SNC not:", u, flush=True); print("SNC not:", paylas(u, "audio/ogg"), flush=True); time.sleep(3); gor("ilk"); y = ui(); d("ses tanıma yokken söylüyor", any("bir kez iner" in x or "iniyor" in x for x in y), y); dok("İndir ve yazıya dök"); b = time.time()
    while time.time() - b < 280 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s find . -name tamam" % PK), "%d sn" % (time.time() - b)); y, s = bekle(); gor("whatsapp"); m = " ".join(y); d("inince kendiliğinden yazdı", "Xiaomi" in m and "Kablo geldi" in m, y); d("Nota kaydet", dok("Nota kaydet")); gor("kaydedildi"); d("Notu aç", dok("Notu aç")); time.sleep(2); gor("not"); n = defter(); d("nota yazıldı", n and n[0]["baslik"].startswith("Sesli mesaj") and "Xiaomi" in str(n[0]["satirlar"]), n)
    sh("svc wifi disable; svc data disable; input keyevent HOME"); time.sleep(3); u = koy("ses.m4a"); paylas(u, "audio/mp4"); y, s = bekle(); gor("m4a"); print("SNC not: m4a %d sn" % s, y, flush=True); d("internetsiz, m4a", sum(len(x) for x in y) > 60 and not any("dökülemedi" in x or "açılamadı" in x for x in y), y); d("Kopyala", dok("Kopyala")); sh("input keyevent BACK"); time.sleep(1); d("geri tuşu kapattı", "SesliMesaj" not in sh("dumpsys activity activities | grep topResumed"))
    adb("shell", "echo bozuk > /sdcard/Music/bozuk.ogg"); sh("content call --uri content://media --method scan_volume --arg external_primary"); time.sleep(3); r = re.findall(r"_id=(\d+)", sh("content query --uri content://media/external/file --projection _id:_display_name --where \"_display_name='bozuk.ogg'\"")); paylas("content://media/external/file/" + (r[-1] if r else "999999"), "audio/ogg"); y, s = bekle(20); gor("bozuk"); d("bozuk dosyayı söyledi", any("açılamadı" in x or "ses yok" in x or "dökülemedi" in x or "açamıyor" in x for x in y), y); sh("svc wifi enable; svc data enable")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
