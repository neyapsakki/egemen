"""Derlenen gerçek Egemen APK'sı sanal telefonda: açılıyor mu, Ayarlar'da «Ekran yardımcısı» var mı, düğme çıkıyor mu? python gercek_apk.py <apk>"""
import os, re, subprocess, sys, time
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen"; ok = hata = 0
sh = lambda k: subprocess.run(["adb", "shell", k], capture_output=True, text=True, timeout=90).stdout
def d(a, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("SNC", "OK  " if k else "HATA", a, "" if k else str(e)[:1500], flush=True)
def gor(a): open("%s/apk-%s.png" % (O, a), "wb").write(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True, timeout=60).stdout)
def agac():
    for _ in range(4):
        sh("uiautomator dump --compressed /sdcard/u.xml"); x = sh("cat /sdcard/u.xml")
        if "<node" in x: return x
        time.sleep(2)
    return ""
def kutu(m, x=None):
    x = x or agac(); r = re.search(r'(?:text|content-desc)="%s"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % m, x)
    return r and ((int(r[1]) + int(r[3])) // 2, (int(r[2]) + int(r[4])) // 2)
def dok(m, sn=25):
    b = time.time()
    while time.time() - b < sn:
        k = kutu(m)
        if k: sh("input tap %d %d" % k); time.sleep(2); return True
        time.sleep(1.5)
    return False
yaz = lambda x: sorted(set(t for t in re.findall(r'(?:text|content-desc)="([^"]+)"', x)))[:60]
sh("settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); r = subprocess.run(["adb", "install", "--no-incremental", "-r", sys.argv[1]], capture_output=True, text=True); d("APK kuruldu", "Success" in r.stdout, r.stdout + r.stderr)
# sanal telefon x86; uygulamanın arm kitaplıkları yalnız klasöre açılırsa bulunur (gerçek telefonda gerekmez)
import zipfile; zipfile.ZipFile(sys.argv[1]).extractall("/tmp/ay", [x for x in zipfile.ZipFile(sys.argv[1]).namelist() if x.startswith("lib/arm64-v8a/")])
subprocess.run(["adb", "root"]); time.sleep(4); subprocess.run(["adb", "wait-for-device"]); y = sh("pm path " + PK).strip().split(":", 1)[1].rsplit("/", 1)[0]; sh("mkdir -p %s/lib/arm64" % y)
r = subprocess.run("adb push /tmp/ay/lib/arm64-v8a/* %s/lib/arm64/" % y, shell=True, capture_output=True, text=True); print("not:", r.stdout[-200:], r.stderr[-200:]); sh("chmod -R 755 %s/lib; chown -R system:system %s/lib; restorecon -R %s/lib" % (y, y, y))
print("not:", y, sh("ls -laZ %s/lib/arm64 | head -5; ls -ldZ %s %s/lib; getenforce; id; grep -c . /proc/version" % (y, y, y)).replace("\n", " | "), flush=True); sh("setenforce 0")
sh("logcat -c; am start -W -n %s/com.pocketpal.MainActivity" % PK); time.sleep(45); gor("acilis"); x = agac(); d("Egemen açıldı", PK in x and "FATAL" not in sh("logcat -d -b crash"), sh("logcat -d -b crash")[:1500] or yaz(x)); print("not:", yaz(x), flush=True)
d("Egemen Türkçe açıldı", re.search("hoş geldiniz|Beni gezdir|Atla", x), yaz(x))
kimlik = lambda k, x: (lambda r: r and ((int(r[1]) + int(r[3])) // 2, (int(r[2]) + int(r[4])) // 2))(re.search(r'resource-id="[^"]*%s"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % k, x))
for _ in range(6):
    x = agac(); m = kimlik("menu-button", x)
    if m: break
    k = kutu("Atla", x) or kutu("Şimdilik atla", x) or kutu("Tamam", x) or kutu("Kapat", x)
    if k: sh("input tap %d %d" % k)
    time.sleep(3)
print("not:", yaz(x), flush=True); gor("sohbet")
if m: sh("input tap %d %d" % m); time.sleep(3)
x = agac(); gor("menu"); print("not:", yaz(x), flush=True); a = dok("Ayarlar", 12); time.sleep(3); var = None
for _ in range(25):
    x = agac(); var = kutu("Kur", x) or kutu("Ayarları aç", x)
    if "Ekran yardımcısı" in x and var: break
    sh("input swipe 500 1800 500 700 300"); time.sleep(1.2)
gor("ayarlar"); d("Ayarlar'da «Ekran yardımcısı» kartı", a and "Ekran yardımcısı" in x and var, (a, yaz(x)))
if var:
    sh("input tap %d %d" % var); time.sleep(4); x = agac(); gor("ekran-yardimcisi"); d("«Kur» ekran yardımcısının sayfasını açtı", "Egemen ekran yardımcısı" in x and "Ekranı görme izni" in x, yaz(x))
sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1; am start -W -a android.settings.SETTINGS" % PK); time.sleep(6)
gor("dugme"); w = sh("dumpsys window windows"); d("izin verilince düğme başka uygulamanın üstünde (gerçek APK)", re.search(r"ty=ACCESSIBILITY_OVERLAY[\s\S]{0,1500}|package=com.bilgin.egemen[\s\S]{0,400}ACCESSIBILITY_OVERLAY", w), [l.strip() for l in w.split("\n") if "egemen" in l or "ty=" in l][:20])
c = sh("logcat -d -b crash"); d("çökme yok", PK not in c, c[:2000]); print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, "(%d OK)" % ok); open(O + "/apk-logcat.txt", "w").write(sh("logcat -d -t 3000")); sys.exit(bool(hata))
