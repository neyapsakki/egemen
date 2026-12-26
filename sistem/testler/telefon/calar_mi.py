"""Hatırlatmayı kullanıcı gibi dener: kurar, ekranı kapatır, çalmasını bekler, erteler, telefonu yeniden başlatır. /tmp/deneme.apk; internet kapalı."""
import base64, json, os, re, subprocess, sys, time, traceback
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; hata = 0; sn = [0]
def adb(*a, ham=False, s=180): r = subprocess.run(["adb", *a], capture_output=True, timeout=s); return r.stdout if ham else (r.stdout + r.stderr).decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, ("· " + str(ek)[:420].replace("\n", " / ")) if ek != "" else "", flush=True)
    if not k: gor("hata")
    return k
def yay(*ek): r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
def agac(): v = yay("--ez agac true"); return json.loads(base64.b64decode(v)) if re.fullmatch(r"[A-Za-z0-9+/=]+", v or "") else []
def bul(m, s=8, tam=False):
    b = time.time()
    while time.time() - b < s:
        for x in reversed(agac()):
            if (m in (x["m"], x["t"])) if tam else (m in x["m"] or m in x["t"]): return x
        time.sleep(.3)
def bas(m, s=8, tam=False):
    x = bul(m, s, tam)
    if x: sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(.9)
    return x
def anr():
    for _ in range(5):
        if "Not Responding" not in sh("dumpsys window | grep -i 'Application Not Responding'"): return
        sh("am force-stop com.google.android.apps.nexuslauncher"); time.sleep(3)
def ev(ne="hatirlat"): anr(); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac %s" % (PK, ne)); time.sleep(2.5); anr()
simdi = lambda: int(sh("date +%s").split()[0])
saat = lambda t: sh("date -d @%d +%%H:%%M" % t).strip()
def bildirim(m): b = sh("dumpsys notification --noredact"); return m in b and "pkg=" + PK in b
def bekle(m, s):
    t = time.time()
    while time.time() - t < s:
        if bildirim(m): return simdi()
        time.sleep(1)
def kur(m, dk):
    """Yeni hatırlatma sayfasından, saati yazarak kurar. Döner: çalması gereken an."""
    t = (simdi() // 60 + dk) * 60; ev(); bas("Yeni hatırlatma", tam=True); time.sleep(1); sh("input text '%s'" % ("bugun saat %s de %s" % (saat(t), m)).replace(" ", "%s")); time.sleep(1.6); gor("yazildi"); sh("input keyevent 111"); time.sleep(.6); bas("Kur", tam=True); time.sleep(1); gor("kuruldu"); return t
def uyu(): sh("input keyevent HOME; input keyevent SLEEP; dumpsys battery unplug; dumpsys deviceidle enable; dumpsys deviceidle force-idle"); time.sleep(1); print("SNC not: uyku", sh("dumpsys deviceidle get deep").strip(), flush=True)
def uyan(): sh("dumpsys deviceidle unforce; dumpsys battery reset; input keyevent WAKEUP; wm dismiss-keyguard"); time.sleep(1.5)
def dugmeye(m):
    """Bildirim gölgesindeki düğmeye basar."""
    sh("cmd statusbar expand-notifications"); time.sleep(2); gor("golge"); sh("uiautomator dump /sdcard/u.xml"); x = sh("cat /sdcard/u.xml"); k = re.search(r'text="%s"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(m), x, re.I)
    if k: a = [int(q) for q in k.groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(1.5)
    sh("cmd statusbar collapse"); time.sleep(1); return bool(k)
def ileri(t): sh("date @%d" % t); time.sleep(1); return simdi()
def basla():
    adb("root"); time.sleep(4); adb("wait-for-device"); sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; settings put global auto_time 0; cmd alarm set-timezone Europe/Istanbul; input keyevent 82; wm dismiss-keyguard")
def yardimci():
    """Uygulama bir kez açılır, sonra ekran yardımcısı bağlanana kadar açılıp kapatılır (sanal telefonda bazen geç bağlanıyor)."""
    a = PK + "/com.bilgin.egemen.ekran.EkranServisi"; sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3)
    for i in range(6):
        sh("settings put secure accessibility_enabled 0; settings delete secure enabled_accessibility_services"); time.sleep(1); sh("settings put secure enabled_accessibility_services %s; settings put secure accessibility_enabled 1" % a)
        for _ in range(12):
            time.sleep(1)
            if agac(): print("SNC not: yardımcı bağlandı,", i + 1, flush=True); return
    print("SNC not: yardımcı bağlanmadı", flush=True)
try:
    basla(); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.POST_NOTIFICATIONS; svc wifi disable; svc data disable" % PK); yardimci()
    g = int(sh("date -d '%s 10:00:00' +%%s" % sh("date +%F").strip()).split()[0]); ileri(g); ev(); gor("ilk")
    # 1: kur, ekranı kapat, uykudayken çalsın
    t = kur("firini kapat", 2); d("listede", bul("Firini kapat", 4), [x["m"] or x["t"] for x in agac()][:12]); uyu(); z = bekle("Firini kapat", 170); d("ekran kapalı, telefon uykuda, internetsiz: çaldı", z, saat(t)); z and d("zamanında (en çok 5 sn)", abs(z - t) <= 5, z - t); uyan(); d("ses kanalı alarm, titreşim yok", "mVibrationEnabled=false" in sh("dumpsys notification --noredact | grep egemen_hatirlatma"))
    # 2: 10 dakika sonra
    d("«10 dakika sonra» düğmesi", dugmeye("10 dakika sonra")); s1 = simdi(); d("erteleyince bildirim gitti", not bildirim("Firini kapat")); ev(); gor("ertelendi"); d("ertelenen listede", bul("Firini kapat", 3)); uyu(); ileri(s1 + 585); z = bekle("Firini kapat", 40); d("10 dakika sonra yeniden çaldı", z and 595 <= z - s1 <= 612, z and z - s1); uyan()
    # 3: basılmazsa 5 dakika sonra yine
    s2 = simdi(); sh("service call notification 1"); ileri(s2 + 285); time.sleep(25); b = sh("dumpsys alarm | grep -A3 HATIRLAT_CAL | head -8"); d("basılmazsa yine çalıyor", bildirim("Firini kapat"), b); d("«Tamam»", dugmeye("Tamam")); d("tamam deyince bitti", not bildirim("Firini kapat")); ileri(simdi() + 700); time.sleep(8); d("tamamdan sonra bir daha çalmıyor", not bildirim("Firini kapat"))
    # 4: yarının sabah özeti, uykudayken
    ev(); t = kur("un siparisi", 60 * 9); g2 = int(sh("date -d @%d +%%s" % (g + 86400 - 7200 - 20)).split()[0]); yay("--ez x true"); uyu(); ileri(t - 15); z = bekle("Un siparisi", 40); d("saatler sonra da çaldı", z and abs(z - t) <= 5, z and z - t); uyan(); dugmeye("Tamam"); ev(); bas("Yeni hatırlatma", tam=True); time.sleep(1); sh("input text 'yarin%saksam%salti%sbucukta%sekmek%sayir'"); time.sleep(1.6); gor("yarin"); sh("input keyevent 111"); time.sleep(.6); bas("Kur", tam=True); d("harfsiz yazılan anlaşıldı", bul("18:30", 4), [x["m"] or x["t"] for x in agac()][:14]); uyu(); ileri(g2); z = bekle("Bugün 1 hatırlatma", 60); d("sabah 08:00 özeti", z and abs(z - g2 - 20) <= 60, z and saat(z)); uyan(); sh("cmd statusbar expand-notifications"); time.sleep(2); gor("sabah-ozeti"); sh("cmd statusbar collapse")
    # 5: telefon kapanıp açılınca
    t = kur("doktoru ara", 6); print("SNC not: yeniden başlatılıyor", flush=True); adb("reboot"); time.sleep(20); adb("wait-for-device", s=300)
    b = time.time()
    while time.time() - b < 240 and sh("getprop sys.boot_completed").strip() != "1": time.sleep(3)
    time.sleep(15); basla(); time.sleep(10); print("SNC not: açıldı, saat", saat(simdi()), "çalacağı", saat(t), flush=True); b = sh("dumpsys alarm | grep -c HATIRLAT_CAL"); d("yeniden başlayınca alarm kurulu (uygulama açılmadan)", int(b.strip() or 0) > 0 or bildirim("⏰ Doktoru ara"), b)
    if simdi() < t - 15: ileri(t - 15)
    z = bekle("⏰ Doktoru ara", 60); d("yeniden başladıktan sonra çaldı", z, saat(t)); gor("son")
    # 6: bildirime dokununca açılan sayfa, «Yarın sabah»
    sh("cmd statusbar expand-notifications"); time.sleep(2); sh("uiautomator dump /sdcard/u.xml"); k = re.search(r'text="⏰ Doktoru ara"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', sh("cat /sdcard/u.xml")); d("bildirim gölgede", k); d("saat dilimi doğru", sh("date +%z").strip() == "+0300", sh("date")); a = [int(q) for q in k.groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(3); gor("caldi"); d("çalan hatırlatmanın sayfası açıldı", bul("Sonra hatırlat", 5))
    bas("Yarın sabah 09:00", tam=True); time.sleep(1); gor("yarin-sabah"); d("yarın sabaha ertelendi", bul("09:00 Doktoru ara", 4)); d("bildirim gitti", not bildirim("⏰ Doktoru ara"))
    # 7: «Kapatana kadar çal»: kilitli ekranda tam sayfa, ses sürer, iki dakikada susar, Tamam deyince kapanır
    ev(); t = (simdi() // 60 + 3) * 60; bas("Yeni hatırlatma", tam=True); time.sleep(1); sh("input text '%s'" % ("bugun saat %s de ilacini al" % saat(t)).replace(" ", "%s")); time.sleep(1.6); sh("input keyevent 111"); time.sleep(.6); bas("Kapatana kadar çal", tam=True); gor("israr-kur"); bas("Kur", tam=True); time.sleep(1); d("listede yazıyor", bul("Kapatana kadar çalar", 3)); uyu(); ileri(t - 10); z = bekle("Ilacini al", 40); time.sleep(6); gor("israr"); print("SNC not: tam sayfa izni", sh("cmd appops get %s USE_FULL_SCREEN_INTENT" % PK).strip(), re.findall(r"flags=[^\n]{0,120}|fullScreenIntent=[^\n]{0,80}", sh("dumpsys notification --noredact | grep -A40 'NotificationRecord.*%s'" % PK))[:4], flush=True); d("ekran açıldı, tam sayfa geldi", "CalActivity" in sh("dumpsys activity activities | grep -i resumed"), sh("dumpsys activity activities | grep -i resumed"))
    d("ses sürüyor (ısrarlı)", "INSISTENT" in sh("dumpsys notification --noredact | grep -A40 'NotificationRecord.*%s'" % PK)); bas("Tamam", tam=True); time.sleep(1.5); d("Tamam deyince kapandı", not bildirim("Ilacini al") and "CalActivity" not in sh("dumpsys activity activities | grep -i resumed")); uyan()
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-400000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
