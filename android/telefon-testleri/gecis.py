"""Yayımlanmış son sürümün üstüne yenisi kurulunca: ekran yardımcısı açık kalıyor mu, hatırlatmalar duruyor mu, simge yeni ekranı açıyor mu? İkisi de aynı deneme anahtarıyla yeniden imzalanır."""
import json, os, re, subprocess, time, traceback
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen"; hata = 0; sn = [0]
def adb(*a, ham=False, s=300): r = subprocess.run(["adb", *a], capture_output=True, timeout=s); return r.stdout if ham else (r.stdout + r.stderr).decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, ("· " + str(ek)[:420].replace("\n", " / ")) if ek != "" else "", flush=True)
    return k
def agac():
    for _ in range(4):
        sh("uiautomator dump --compressed /sdcard/u.xml"); x = sh("cat /sdcard/u.xml")
        z = re.search(r'text="Close app"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', x)      # sanal telefonun kendi ana ekranı donarsa
        if z: a = [int(q) for q in z.groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(2); continue
        if "<node" in x: return [(t, [int(q) for q in b]) for t, *b in re.findall(r'(<node[^>]*?)bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', x)]
        time.sleep(2)
    return []
def bas(m):
    for t, b in agac():
        if 'text="%s"' % m in t or 'content-desc="%s"' % m in t: sh("input tap %d %d" % ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)); time.sleep(1.5); return True
SERVIS = PK + "/com.bilgin.egemen.ekran.EkranServisi"
def simge(): sh("monkey -p %s -c android.intent.category.LAUNCHER 1" % PK); time.sleep(8)
try:
    adb("root"); time.sleep(4); adb("wait-for-device"); sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; setprop persist.sys.timezone Europe/Istanbul")
    print("SNC not: eski", adb("install", "/tmp/eski-g.apk").strip()[-80:], flush=True); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS")]
    print("SNC not:", re.findall(r"versionName=\S+|versionCode=\d+", sh("dumpsys package " + PK)), flush=True)      # eski sürüm yalnız gerçek telefon işlemcisinde açılır; burada yalnız kurulur
    uid = sh("stat -c %u:%g /data/data/" + PK).strip(); sh("mkdir -p /data/data/%s/shared_prefs; chown %s /data/data/%s/shared_prefs; chmod 771 /data/data/%s/shared_prefs" % (PK, uid, PK, PK)); ms = (int(sh("date +%s")) + 3600) * 1000
    xml = "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map><string name=\"liste\">%s</string></map>" % json.dumps([{"id": 0, "metin": "Eski hatirlatma", "ms": ms, "tekrar": "", "yerel": True}]).replace('"', "&quot;")
    open("/tmp/h.xml", "w").write(xml); adb("push", "/tmp/h.xml", "/data/data/%s/shared_prefs/egemen_hatirlat.xml" % PK); sh("mkdir -p /data/data/%s/files/models; dd if=/dev/zero of=/data/data/%s/files/models/x.gguf bs=1M count=30; chown -R %s /data/data/%s/files/models /data/data/%s/shared_prefs/egemen_hatirlat.xml; restorecon -R /data/data/%s" % (PK, PK, uid, PK, PK, PK))
    r = adb("install", "-r", "/tmp/yeni-g.apk"); adb("logcat", "-c", "-b", "crash"); d("üstüne kuruldu", "Success" in r, r[-200:]); time.sleep(12)
    simge(); gor("yeni"); x = str(agac()); d("simge yeni ekranı açıyor", "Notlar" in x and "Hatırlatmalar" in x, x[:300]); bas("Hatırlatmalar"); gor("hatirlatmalar"); d("eski hatırlatma duruyor", "Eski hatirlatma" in str(agac()))
    sh("am start -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3); gor("ayar"); [sh("input swipe 500 1900 500 300 200") for _ in range(16)]; time.sleep(1.5); gor("ayar-alt"); bas("Eski bölümlerden kalanlar"); time.sleep(1.5); d("eski dosyaları silme çıktı", bas("Eski sohbet dosyalarını sil")); gor("sor"); d("önce sordu", bas("Emin misiniz? Yeniden dokunun")); time.sleep(3); gor("silindi"); d("eski dosya silindi", "x.gguf" not in sh("ls /data/data/%s/files/models 2>&1" % PK)); d("sürüm adı", re.findall(r"versionName=\S+", sh("dumpsys package " + PK)))
    print("SNC not: açılış", re.findall(r"TotalTime: \d+", sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK)), flush=True)
    sh("settings put secure enabled_accessibility_services %s; settings put secure accessibility_enabled 1" % SERVIS); time.sleep(8); y = lambda: sh("dumpsys accessibility | grep -A3 'Bound services'"); d("yardımcı açıldı", "EkranServisi" in y() or "Egemen" in y(), y()); sh("input keyevent HOME"); r = adb("install", "-r", "/tmp/yeni-g.apk"); time.sleep(15)      # açık yardımcıyla güncelleme
    d("güncellenince yardımcı izni kaldı", SERVIS in sh("settings get secure enabled_accessibility_services")); d("güncellenince yardımcı kendiliğinden çalıştı", "EkranServisi" in y() or "Egemen" in y(), y()); d("güncellenince alarm kurulu (uygulama açılmadan)", "HATIRLAT_CAL" in sh("dumpsys alarm")); d("hatırlatma duruyor", "Eski hatirlatma" in sh("cat /data/data/%s/shared_prefs/egemen_hatirlat.xml" % PK)); gor("guncellendi")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
