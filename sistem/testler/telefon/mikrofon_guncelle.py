"""1.0.17 — sanal telefonda: klavye üstündeki mikrofon, internetsiz hatırlatma, ekran kapalıyken kendiliğinden güncelleme. /tmp/a1.apk (1), /tmp/a2.apk (2), /tmp/a3.apk (3)"""
import asyncio, base64, hashlib, http.server, json, os, re, subprocess, sys, threading, time, traceback
import websockets
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); ok = hata = 0; PK = "com.bilgin.egemen.deneme"; OR = "com.bilgin.egemen.ornek"; sn_ = [0]
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1
    else: hata += 1; gor("hata-%d" % hata)
    print("SNC", "OK  " if k else "HATA", ad, "" if k else str(ek)[:700], flush=True)
def adb(*a, ham=False, sure=60): r = subprocess.run(["adb", *a], capture_output=True, timeout=sure); return r.stdout if ham else r.stdout.decode("utf-8", "replace")
sh = lambda q, **k: adb("shell", q, **k)
def gor(ad): sn_[0] += 1; open("%s/%02d-%s.png" % (O, sn_[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def yay(*ek):
    r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
def dokum(ekran=False):
    v = yay("--ez ekran true" if ekran else ""); return json.loads(base64.b64decode(v)) if v not in ("", "YOK") and re.fullmatch(r"[A-Za-z0-9+/=]+", v) else []
def bul(m, sn=12, tam=False):
    b = time.time()
    while time.time() - b < sn:
        for x in dokum():
            if (x["m"] == m or x["t"] == m) if tam else (m in x["m"] or m in x["t"]): return x
        time.sleep(.4)
def dok(m, sn=12, tam=True):
    x = bul(m, sn, tam)
    if not x: raise AssertionError("bulunamadı: %s · %s" % (m, [q["m"][:40] for q in dokum()]))
    sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(.7); return x

YAYIN = {"n": 0}; WS = {"bas": "", "bayt": 0, "bitir": 0}
def yayin():
    n = YAYIN["n"]; f = "/tmp/a%d.apk" % n
    return {"tag_name": "v%d.0" % n, "assets": [{"name": "Egemen-%d.0.apk" % n, "browser_download_url": "http://10.0.2.2:5901/a%d.apk" % n, "size": os.path.getsize(f), "digest": "sha256:" + hashlib.sha256(open(f, "rb").read()).hexdigest()}]}
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path == "/yayin": b = json.dumps(yayin()).encode()
        elif re.fullmatch(r"/a\d\.apk", s.path): b = open("/tmp" + s.path, "rb").read()
        else: s.send_response(404); s.end_headers(); return
        s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 5901), B).serve_forever, daemon=True).start()
async def ws(w):
    WS["bas"] = w.request.headers.get("Authorization", "") + " " + w.request.path; j = lambda **k: w.send(json.dumps(k)); await j(t="hazir"); await j(t="canli", kesin="yarın", gecici="un")
    async for m in w:
        if isinstance(m, bytes): WS["bayt"] += len(m)
        elif json.loads(m).get("t") == "bitir": WS["bitir"] += 1; await j(t="son", metin="yarın un gelecek"); await j(t="iyi", metin="Yarın un gelecek."); await w.close(); return
def wsk():
    async def m():
        async with websockets.serve(ws, "0.0.0.0", 5902): await asyncio.Future()
    asyncio.run(m())
threading.Thread(target=wsk, daemon=True).start()
srm = lambda: re.search(r"versionName=(\S+)", sh("dumpsys package " + PK))[1]; ek_ = lambda: adb("exec-out", "uiautomator dump /dev/tty")
def gorunen(m, sn=20):
    b = time.time()
    while time.time() - b < sn:
        e_ = ek_(); x = re.search(r'text="([^"]*%s[^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % m, e_)
        if not x and "responding" in e_:      # sanal telefonun KENDİ ana ekranı takılınca çıkan pencere (Egemen'le ilgisi yok) kapatılır
            k_ = re.search(r'text="Close app"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', e_); print("not: takılan pencere kapatıldı:", re.findall(r'text="([^"]*responding[^"]*)"', e_)[:1])
            if k_: sh("input tap %d %d" % ((int(k_[1]) + int(k_[3])) // 2, (int(k_[2]) + int(k_[4])) // 2)); time.sleep(2)
            continue
        if x: return x[1], (int(x[2]) + int(x[4])) // 2, (int(x[3]) + int(x[5])) // 2
        time.sleep(1)
yazi = lambda: dokum(True).get("yazi", "")
bildirim = lambda: sh("dumpsys notification --noredact")
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard; pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK))
    d("bağlandı", "true" in yay("--es qr 'http://10.0.2.2:5902/v1#anahtar=egm_%s'" % ("a" * 30)))
    sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(5)
    sh("am start -W -n %s/com.bilgin.egemen.deneme.OrnekActivity" % OR); time.sleep(3); d("klavye yokken mikrofon yok", not bul("Konuşarak yaz", 2))
    x = gorunen("Ara", 45)
    if not x: gor("ara-yok"); print("not: örnek ekran okunamadı, yeniden açılıyor", ek_()[:300]); sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.deneme.OrnekActivity" % (OR, OR)); time.sleep(5); x = gorunen("Ara", 60)
    sh("input tap %d %d" % x[1:]); m = bul("Konuşarak yaz", 15); time.sleep(3); gor("klavye-mikrofon")      # listede görünmesi çizildiği demek değil: yavaş sanal telefonda ilk çizim 1 sn sürüyor, basış altına düşüyordu (25.12)
    d("klavye açılınca mikrofon çıkar", m, dokum())
    if m:
        sh("input text selam"); time.sleep(1); sh("input tap %d %d" % (m["x"], m["y"])); d("dinliyor yazar", bul("Dinliyorum", 10), dokum()); time.sleep(2); gor("dinliyor"); d("söz anlık yazıldı", "selam yarın un" in yazi(), yazi()[:300])
        q = bul("Bitir", 5); sh("input tap %d %d" % (q["x"], q["y"])) if q else None; time.sleep(3); gor("bitti"); d("düzeltilmiş hâli yazıldı, önceki yazı durdu", "selam Yarın un gelecek." in yazi(), yazi()[:300]); d("ses gerçekten gitti, bir kez bitirildi, kimlikle", WS["bayt"] > 6000 and WS["bitir"] == 1 and WS["bas"].startswith("Bearer egm_") and "/ws/ses" in WS["bas"], WS)
        tut = 0      # yazı yazarken hemen basış: bir kez boşa gitmişti (25.12), sekiz ayrı aralıkla yinelenir
        for k in range(8):
            sh("input text a"); time.sleep(0.15 * k); m = bul("Konuşarak yaz", 10) or m; sh("input text b"); sh("input tap %d %d" % (m["x"], m["y"])); q = bul("Dinliyorum", 6); tut += bool(q); print("not: basış", k, bool(q))
            if q: q = bul("Bitir", 5); sh("input tap %d %d" % (q["x"], q["y"])) if q else None
            bul("Konuşarak yaz", 12); time.sleep(1)
        d("yazarken basış 8'de 8 tutar", tut == 8, tut)
        x = gorunen("•+") or gorunen("Parola", 3); sh("input tap %d %d" % x[1:]) if x else None; time.sleep(3); gor("parola"); d("şifre kutusunda çıkmaz", x and not bul("Konuşarak yaz", 2), dokum())
        sh("input keyevent BACK"); time.sleep(2); d("klavye kapanınca gider", not bul("Konuşarak yaz", 2), dokum())
    # ---- telefon yeniden açılınca hatırlatma durur mu: alarm kaydı
    yay("--es yayin http://10.0.2.2:5901/yayin")
    # ---- güncelleme: 1 → 2 (son kez dokunuş), 2 → 3 (ekran kapalı, kendiliğinden)
    YAYIN["n"] = 2; sh("appops set %s REQUEST_INSTALL_PACKAGES allow" % PK); sh("am start -W -f 0x10008000 -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3)
    for _ in range(9):
        if gorunen("Uygulama sürümü", 1): break
        sh("input swipe 500 1500 500 900 300"); time.sleep(1)
    x = gorunen("Uygulama sürümü", 5); d("yeni sürüm varken bölümü en üstte", bool(x) and x[2] < 700, x); gor("surum-karti"); x = gorunen("^Güncelle$|Güncelle\"", 5) or gorunen("Güncelle", 5); sh("input tap %d %d" % x[1:]) if x else None; t0 = time.time(); sordu = False
    while time.time() - t0 < 90 and srm() != "2.0":
        x = gorunen("^Update$|Update|Install|Yükle", 1) if time.time() - t0 > 8 else None
        if x: sordu = True; gor("telefon-sordu"); sh("input tap %d %d" % x[1:])
        time.sleep(2)
    d("1 → 2 güncellendi (telefon sordu: %s)" % sordu, srm() == "2.0", ek_()[:900]); time.sleep(8)
    sh("svc wifi enable")
    for _ in range(20):      # kural Wi-Fi ister; sanal telefon kimi zaman mobil ağda kalıyor (25.12: 3G iken haklı olarak güncellemedi)
        if re.search(r"NOT_METERED", sh("dumpsys connectivity | grep -i 'WIFI' | head -5")): break
        time.sleep(3)
    print("not: ağ", sh("dumpsys connectivity | grep -m1 -A3 'Active default network'")[:300]); YAYIN["n"] = 3; sh("dumpsys deviceidle force-idle; dumpsys deviceidle unforce"); sh("input keyevent HOME"); time.sleep(2); sh("input keyevent 223"); t0 = time.time()
    while time.time() - t0 < 200 and srm() != "3.0": time.sleep(5)
    d("2 → 3 ekran kapalıyken HİÇ dokunmadan (%d sn)" % (time.time() - t0), srm() == "3.0", sh("run-as %s cat shared_prefs/guncelle.xml" % PK) + sh("dumpsys power | grep -m2 -i wakefulness"))
    sh("input keyevent 224; wm dismiss-keyguard; input keyevent 82"); time.sleep(6); gor("sonra"); d("güncelleme sonrası bağlantı ve yardımcı duruyor", "10.0.2.2" in sh("run-as %s cat shared_prefs/egemen_ekran.xml" % PK) and bul("Egemen", 25, True)); d("ekranda pencere açılmadı", not gorunen("Update|Install", 2))
    # ---- internetsiz, ekran kapalı hatırlatma
    sh("svc wifi disable; svc data disable"); sh("cmd connectivity airplane-mode enable"); time.sleep(2); yay("--es hatirlat 1"); sh("input keyevent 223"); time.sleep(16); b = bildirim(); d("internet yok, ekran kapalı: hatırlatma çaldı", "Deneme: hatırlatma telefonda çalışıyor" in b, b[:300]); d("titreşim yok", re.search(r"egemen_hatirlatma.{0,900}?mVibrationEnabled=false", b, re.S), re.findall(r"egemen_hatirlatma.{0,500}", b, re.S)[:1])
    sh("cmd connectivity airplane-mode disable; svc wifi enable; svc data enable"); sh("input keyevent 224; wm dismiss-keyguard; input keyevent 82"); gor("hatirlatma"); time.sleep(12)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:]); print(traceback.format_exc())
co = adb("logcat", "-d", "-b", "crash"); d("uygulama hiç çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-400000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, "(%d OK)" % ok); sys.exit(bool(hata))
