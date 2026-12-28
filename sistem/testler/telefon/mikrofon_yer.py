"""1.0.22 — klavye mikrofonu: sürüklenince bırakılan yerde kalır; internet yokken telefon kendisi yazar; konuşurken bağlantı koparsa söz kaybolmaz.
ses.pcm: Google FLEURS (tr_tr), CC BY 4.0 — «Bu bana mantıklı gelmedi. Kesinlikle adil olmadığını düşünüyorum. Uzaydaki uydu, çağrıyı alır…»"""
import asyncio, base64, json, os, re, subprocess, sys, threading, time, traceback
import websockets
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; OR = "com.bilgin.egemen.ornekc"; hata = 0; sn = [0]; B = os.path.dirname(os.path.abspath(__file__)); SUN = {"kopar": True, "ses": 0}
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
def mikmenu(x): sh("; ".join(["input tap %d %d" % (x["x"], x["y"])] * 3)); time.sleep(1.2); y = bul("Mikrofon", 3); y and bas(y); time.sleep(.6)
def uzun(x): sh("input swipe %d %d %d %d 1000" % (x["x"], x["y"], x["x"], x["y"])); time.sleep(.6)
yakin = lambda x, a, b, p=25: bool(x) and abs(x["x"] - a) < p and abs(x["y"] - b) < p
async def ws(w):
    await w.send(json.dumps({"t": "hazir"})); await w.send(json.dumps({"t": "canli", "kesin": "sunucudan", "gecici": "gelen"}))
    async for m in w:
        if isinstance(m, bytes):
            SUN["ses"] += 1
            if SUN["kopar"] and SUN["ses"] > 40: w.transport.abort(); return      # 4. saniyede tel koptu
        elif json.loads(m).get("t") == "bitir": await w.send(json.dumps({"t": "son", "metin": "yarın un gelecek"})); await w.send(json.dumps({"t": "iyi", "metin": "Yarın un gelecek."})); await w.close(); return
def wsk():
    async def m():
        async with websockets.serve(ws, "0.0.0.0", 5902): await asyncio.Future()
    asyncio.run(m())
threading.Thread(target=wsk, daemon=True).start()
def net(v): sh("svc wifi %s; svc data %s" % (("enable",) * 2 if v else ("disable",) * 2)); time.sleep(12 if v else 4)
def anr():      # sanal telefonun kendi ana ekranı donarsa penceresi her şeyi örtüyor
    for _ in range(4):
        if "Not Responding" not in sh("dumpsys window | grep -i 'Application Not Responding'"): return
        sh("am force-stop com.google.android.apps.nexuslauncher"); time.sleep(3)
def servis(): sh("settings put secure enabled_accessibility_services ''; sleep 1; settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(6)
def ac(k):
    anr()
    sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.ornekc.KutuActivity" % (OR, OR)); time.sleep(4); sh("input tap 500 %d" % int((60 + 100 * k + 50) * 2.625)); time.sleep(3); return bul("Konuşarak yaz", 8)
def konus(ad, sure):
    m = ac(0)
    if not d(ad + ": düğme var", m, ""): return "", 0
    bas(m); x = bul("Bitir", 8); dr = x["m"] if x else ""; time.sleep(sure / 2); gor("konusurken"); time.sleep(sure / 2); q = bul("Bitir", 5); t = time.time()
    if q: bas(q)
    y = ""
    while time.time() - t < 25:
        l = [z["m"] for z in dokum()]; y = dokum(True).get("yazi", "")
        if not any("Dinliyorum" in z or "Düzeltiyorum" in z for z in l): break
        time.sleep(.5)
    gor("yazildi"); print("SNC not:", ad, "· durum «%s» · bitirince %.1f sn ·" % (dr, time.time() - t), repr(y[:260]), flush=True); return y, dr
DOGRU = ("mantıklı gelmedi", "düşünüyorum", "uydu", "çağrıyı alır")
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard")
    adb("install", "-r", "/tmp/ornekc.apk"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK))
    yay(); time.sleep(20); anr(); servis(); d("yardımcı açık", yay() != "YOK")
    adb("push", B + "/ses.pcm", "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm"); sh("run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
    d("dosyalar inmeden ve Depo bağlı değilken çıkmaz", not ac(0))
    sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3); t = time.time(); gor("ayar-iniyor")
    while time.time() - t < 240 and "tamam" not in sh("run-as %s ls files/ses-1" % PK): time.sleep(2)
    d("dosyalar kendiliğinden indi (%d sn)" % (time.time() - t), "tamam" in sh("run-as %s ls files/ses-1" % PK), sh("run-as %s ls -la files/ses-1" % PK)); time.sleep(1); gor("ayar-hazir")
    # --- yer
    net(False); m = ac(0); gor("ilk-yer"); ilk = m
    if d("internet yokken düğme çıkar", m, m):
        cek(m, 250, 900); y1 = bul("Konuşarak yaz"); gor("tasindi"); d("sürüklenen yerde durur", yakin(y1, 250, 900), y1); d("sürüklemek dinlemeyi başlatmaz", not bul("Bitir", 1)); time.sleep(2); d("az sonra da orada", yakin(bul("Konuşarak yaz"), 250, 900), bul("Konuşarak yaz"))
        d("uygulama kapanıp açılınca aynı yerde", yakin(ac(0), 250, 900)); d("başka kutuda da aynı yerde", yakin(ac(1), 250, 900)); d("şifre kutusunda çıkmaz", not ac(2))
        m = ac(0); cek(m, 540, 1950); y2 = bul("Konuşarak yaz"); gor("klavyenin-uzerinde"); d("klavyenin üzerine de konabilir", yakin(y2, 540, 1950, 40), y2)
        mikmenu(y2); x = bul("Yerini başa al", 3); gor("menu"); d("menüden mikrofon ayarları açılır", x, dokum())
        if x: bas(x); d("yerini başa al", yakin(bul("Konuşarak yaz"), ilk["x"], ilk["y"], 15), (ilk, bul("Konuşarak yaz")))
    # --- internetsiz yazma
    y, dr = konus("internetsiz", 17); d("internetsiz olduğunu söyler", "internetsiz" in str(dr), dr); d("söz doğru ve noktalı yazıldı", all(q in y.replace("Ç", "ç") for q in DOGRU) and "Bu bana" in y and "." in y, y[:300])
    # --- bu uygulamada gösterme
    m = ac(0); mikmenu(m); x = bul("Bu uygulamada gösterme", 3)
    if d("menüde gizle var", x, ""): bas(x); d("gizlenince gider", not bul("Konuşarak yaz", 2)); d("yeniden açınca da çıkmaz", not ac(0))
    sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(2); gor("ayar-gizlenen"); m = re.search(r'text="Gizlenen 1 uygulamada yeniden göster"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', adb("exec-out", "uiautomator dump /dev/tty"))
    if d("ayarda geri açma düğmesi var", m): sh("input tap %d %d" % ((int(m[1]) + int(m[3])) // 2, (int(m[2]) + int(m[4])) // 2)); time.sleep(1)
    servis(); d("geri açılınca yine çıkar", ac(0))
    # --- Sunucu
    net(True); yay("--es qr 'http://10.0.2.2:5902/v1#anahtar=egm_%s'" % ("a" * 30)); sh("am force-stop %s" % PK); servis()
    y, dr = konus("konuşurken kopunca", 18); d("bağlantı koptu, baştan sona söz yazıldı", SUN["ses"] > 40 and all(q in y.replace("Ç", "ç") for q in DOGRU) and "sunucudan" not in y, (SUN, y[:300]))
    SUN["kopar"] = False; y, dr = konus("internet varken", 4); d("internet varken eskisi gibi Sunucu yazar", "Yarın un gelecek." in y and "internetsiz" not in str(dr), (dr, y[:200]))
    c = sh("logcat -d -s AndroidRuntime:E | grep -A8 egemen"); d("uygulama çökmedi", "FATAL EXCEPTION" not in c, c[:600]); print("SNC not bellek:", " ".join(sh("dumpsys meminfo %s | grep -E 'TOTAL PSS|TOTAL:'" % PK).split()[:4]), sh("logcat -d | grep -i 'Egemen  *: ses' | tail -5"))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
