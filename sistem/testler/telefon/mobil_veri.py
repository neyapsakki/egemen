"""1.0.23 — Wi-Fi kapalı, yalnız mobil veri: internetsiz mikrofon dosyaları iner; ekran kapalıyken güncelleme kendiliğinden kurulur; tel kopunca kaldığı yerden sürer. /tmp/a1.apk, /tmp/a2.apk"""
import hashlib, http.server, json, os, re, subprocess, sys, threading, time, traceback
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; hata = 0; sn = [0]
def adb(*a, ham=False): r = subprocess.run(["adb", *a], capture_output=True, timeout=180); return r.stdout if ham else (r.stdout + r.stderr).decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, ("· " + str(ek)[:500]) if ek != "" else "", flush=True)
    if not k: gor("hata")
    return k
def yay(*ek): r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
A = open("/tmp/a2.apk", "rb").read(); IST = []; GIDEN = [0]
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path == "/yayin": b = json.dumps({"tag_name": "v2.0", "assets": [{"name": "Egemen-2.0.apk", "browser_download_url": "http://10.0.2.2:5901/a2.apk", "size": len(A), "digest": "sha256:" + hashlib.sha256(A).hexdigest()}]}).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b); return
        m = re.match(r"bytes=(\d+)-", s.headers.get("Range", "")); b = int(m[1]) if m else 0; IST.append(b)
        s.send_response(206 if b else 200); s.send_header("Content-Length", str(len(A) - b)); s.end_headers(); p = A[b:]
        if len(IST) <= 2: p = p[:len(A) * 2 // 5]; s.close_connection = True      # ilk iki seferde tel koptu
        s.wfile.write(p); s.wfile.flush(); GIDEN[0] += len(p)
        if len(IST) <= 2: s.connection.close()
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 5901), S).serve_forever, daemon=True).start()
srm = lambda: (re.search(r"versionName=(\S+)", sh("dumpsys package " + PK)) or ["", ""])[1]
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; svc wifi disable; svc data enable"); time.sleep(12)
    ag = sh("dumpsys connectivity | grep -A2 'Active default network'; dumpsys connectivity | grep -m3 'NetworkAgentInfo{'"); d("yalnız mobil veri var", "CELLULAR" in ag.upper() or "MOBILE" in ag.upper(), ag[:400])
    adb("install", "-r", "/tmp/a1.apk"); print("not:", adb("install", "-r", "-i", PK, "/tmp/a1.apk").strip())
    sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS; appops set %s REQUEST_INSTALL_PACKAGES allow" % (PK, PK, PK)); d("1.0 kurulu", srm() == "1.0", srm())
    yay("--es yayin http://10.0.2.2:5901/yayin")
    sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(6); t = time.time(); dos = ""
    sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3); gor("ayar")
    while time.time() - t < 240:
        dos = sh("run-as %s find . -name tamam" % PK)
        if "tamam" in dos: break
        time.sleep(3)
    d("mikrofon dosyaları mobil veride kendiliğinden indi (%d sn)" % (time.time() - t), "tamam" in dos, dos); gor("ayar-indi")
    d("ekran açıkken güncelleme araya girmedi", srm() == "1.0" and not IST, IST)
    sh("input keyevent HOME"); time.sleep(2); sh("input keyevent 223"); t = time.time()
    while time.time() - t < 260 and srm() != "2.0": time.sleep(4)
    d("ekran kapalıyken, mobil veride, dokunmadan güncellendi (%d sn)" % (time.time() - t), srm() == "2.0", sh("run-as %s cat shared_prefs/guncelle.xml" % PK))
    d("iki kopmada kaldığı yerden sürdü", len(IST) == 3 and IST[0] == 0 and 0 < IST[1] < IST[2], (IST, len(A), GIDEN[0]))
    time.sleep(8); kl = sh("run-as %s ls -l cache" % PK); d("geride büyük dosya kalmadı", "egemen-" not in kl, kl)
    sh("input keyevent 224; wm dismiss-keyguard; input keyevent 82"); time.sleep(3); sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(4); gor("sonra"); d("mikrofon dosyaları duruyor", "tamam" in sh("run-as %s find . -name tamam" % PK))
except Exception: d("beklenmedik", False, traceback.format_exc()[-800:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1200:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
