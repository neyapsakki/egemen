"""1.0.26 — telefon yan çevrilip düzelince klavye mikrofonu ekranda mı, sürüklenebiliyor mu. Önce eski sürüm (/tmp/eski.apk) hatayı gösterir, sonra yenisi (/tmp/deneme.apk)."""
import base64, json, os, re, subprocess, sys, time, traceback
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; OR = "com.bilgin.egemen.ornekc"; hata = 0; sn = [0]
def adb(*a, ham=False): r = subprocess.run(["adb", *a], capture_output=True, timeout=120); return r.stdout if ham else r.stdout.decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, ("· " + str(ek)[:300]) if ek != "" else "", flush=True)
    if not k: gor("hata")
    return k
def yay(*ek): r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
def dokum(ekran=False):
    v = yay("--ez ekran true" if ekran else ""); return json.loads(base64.b64decode(v)) if v not in ("", "YOK") and re.fullmatch(r"[A-Za-z0-9+/=]+", v) else ({} if ekran else [])
def bul(m, s=8):
    b = time.time()
    while time.time() - b < s:
        for x in dokum():
            if m in x["m"] or m in x["t"]: return x
        time.sleep(.3)
def bas(x): sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(.6)
def cek(x, a, b): sh("input swipe %d %d %d %d 700" % (x["x"], x["y"], a, b)); time.sleep(1.2)
def uzun(x): sh("input swipe %d %d %d %d 1000" % (x["x"], x["y"], x["x"], x["y"])); time.sleep(.6)
yakin = lambda x, a, b, p=25: bool(x) and abs(x["x"] - a) < p and abs(x["y"] - b) < p
def anr():      # sanal telefonun kendi ana ekranı donarsa penceresi her şeyi örtüyor
    for _ in range(4):
        if "Not Responding" not in sh("dumpsys window | grep -i 'Application Not Responding'"): return
        sh("am force-stop com.google.android.apps.nexuslauncher"); time.sleep(3)
def servis(): sh("settings put secure enabled_accessibility_services ''; sleep 1; settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(6)
def ac(k):
    anr()
    sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.ornekc.KutuActivity" % (OR, OR)); time.sleep(4); sh("input tap 500 %d" % int((60 + 100 * k + 50) * 2.625)); time.sleep(3); return bul("Konuşarak yaz", 8)
def don(v): sh("settings put system accelerometer_rotation 0; settings put system user_rotation %d" % v); time.sleep(3)
def ekranda(x): g, y = map(int, re.findall(r"cur=(\d+)x(\d+)", sh("dumpsys window displays"))[0]); return bool(x) and 0 < x["x"] < g and 0 < x["y"] < y, (g, y)
def senaryo(ad, apk, say):
    global hata; h0 = hata; sh("am force-stop %s; pm uninstall %s" % (PK, PK)); adb("install", "-r", apk); sh("pm grant %s android.permission.RECORD_AUDIO" % PK); don(0); yay("--es qr 'http://10.0.2.2:5902/v1#anahtar=egm_%s'" % ("a" * 30)); servis()
    m = ac(0); d(ad + " · dikte çıkar", m); boy = lambda: yay("--ez boy true")[:70]
    for t, (a, b) in enumerate(((250, 900), (-400, 900), (1500, 300), (1500, 2900), (540, 1200))):
        if m: cek(m, max(1, min(a, 1078)), max(1, min(b, 2398))); m = bul("Konuşarak yaz", 5); o, e = ekranda(m); d("%s · sürükleme %d ekranda kalır" % (ad, t + 1), o, (m, e))
    for t in range(3):
        don(1); m = ac(0) if t else bul("Konuşarak yaz", 5); o, e = ekranda(m) if m else (None, ""); print("SNC not:", ad, "yan", t, m, e, boy(), flush=True); gor(ad + "-yan")
        don(0); m = bul("Konuşarak yaz", 3) or ac(0); o, e = ekranda(m); gor(ad + "-dik"); d("%s · yan çevirip düzeltince %d ekranda" % (ad, t + 1), o, (m, e, boy()))
        if m and o: cek(m, 300, 800 + 100 * t); m2 = bul("Konuşarak yaz", 4); d("%s · düzelince sürüklenir %d" % (ad, t + 1), yakin(m2, 300, 800 + 100 * t, 30), m2)
    # yalnız yan çalışan uygulamadan sonra
    sh("input keyevent HOME"); don(1); time.sleep(2); don(0); m = ac(0); o, e = ekranda(m); d(ad + " · klavye kapalıyken çevrilince de", o, (m, e, boy()))
    if not say: print("SNC not: ESKİ sürümde %d madde kaldı" % (hata - h0), flush=True); hata = h0
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/ornekc.apk"); time.sleep(20); anr()
    senaryo("eski", "/tmp/eski.apk", False); senaryo("yeni", "/tmp/deneme.apk", True)
    c = sh("logcat -d -s AndroidRuntime:E | grep -A8 egemen"); d("uygulama çökmedi", "FATAL EXCEPTION" not in c, c[:600])
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
