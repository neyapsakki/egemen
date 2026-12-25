"""1.0.19 — Compose ile yazılmış uygulamada klavye üstündeki mikrofon. Önce ESKİ sürüm (/tmp/a0.apk; hata yeniden üretilir), sonra yenisi (/tmp/a1.apk). Kutular elle verilen yerlere basılarak açılır:
«uiautomator dump» kutuları kendisi uyandırıp hatayı gizleyebilir, bu yüzden bakılmadan önce kullanılmaz."""
import asyncio, base64, json, os, re, subprocess, sys, threading, time, traceback
import websockets
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; OR = "com.bilgin.egemen.ornekc"; hata = 0; sn = [0]
def adb(*a, ham=False): r = subprocess.run(["adb", *a], capture_output=True, timeout=90); return r.stdout if ham else r.stdout.decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, "" if k else str(ek)[:500], flush=True)
    if not k: gor("hata")
def yay(*ek): r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
def dokum(ekran=False):
    v = yay("--ez ekran true" if ekran else ""); return json.loads(base64.b64decode(v)) if v not in ("", "YOK") and re.fullmatch(r"[A-Za-z0-9+/=]+", v) else []
def bul(m, s=8):
    b = time.time()
    while time.time() - b < s:
        for x in dokum():
            if m in x["m"] or m in x["t"]: return x
        time.sleep(.4)
async def ws(w):
    await w.send(json.dumps({"t": "hazir"})); await w.send(json.dumps({"t": "canli", "kesin": "yarın", "gecici": "un"}))
    async for m in w:
        if not isinstance(m, bytes) and json.loads(m).get("t") == "bitir": await w.send(json.dumps({"t": "son", "metin": "yarın un gelecek"})); await w.send(json.dumps({"t": "iyi", "metin": "Yarın un gelecek."})); await w.close(); return
def wsk():
    async def m():
        async with websockets.serve(ws, "0.0.0.0", 5902): await asyncio.Future()
    asyncio.run(m())
threading.Thread(target=wsk, daemon=True).start()
def hazirla(apk):
    adb("install", "-r", apk); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); yay("--es qr 'http://10.0.2.2:5902/v1#anahtar=egm_%s'" % ("a" * 30))
    sh("settings put secure enabled_accessibility_services ''; sleep 1; settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(6)
def ac(k):
    sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.ornekc.KutuActivity" % (OR, OR)); time.sleep(4); sh("input tap 500 %d" % int((60 + 100 * k + 50) * 2.625)); time.sleep(3); return bul("Konuşarak yaz", 8)
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard")
    adb("install", "-r", "/tmp/ornekc.apk"); hazirla("/tmp/a0.apk")
    for k, ad in enumerate(("eski tür kutu", "yeni tür kutu")): x = ac(k); gor("eski-surum-%d" % k); print("SNC not: ESKİ sürümde mikrofon,", ad, ":", "çıktı" if x else "ÇIKMADI", flush=True)
    hazirla("/tmp/a1.apk")
    for k, ad in enumerate(("eski tür kutu", "yeni tür kutu")):
        m = ac(k); gor("yeni-surum-%d" % k); d(ad + ": mikrofon çıkar", m, dokum())
        if not m: continue
        sh("input text selam"); time.sleep(1); sh("input tap %d %d" % (m["x"], m["y"])); d(ad + ": dinler", bul("Dinliyorum"), dokum()); time.sleep(2); q = bul("Bitir", 5)
        if q: sh("input tap %d %d" % (q["x"], q["y"]))
        time.sleep(3); y = adb("exec-out", "uiautomator dump /dev/tty"); gor("yazildi-%d" % k); d(ad + ": söz yerine yazıldı", "selam Yarın un gelecek." in y, re.findall(r'text="([^"]{3,60})"', y)[:12])
    x = ac(2); gor("sifre"); d("şifre kutusunda çıkmaz", not x, dokum())
    d("uygulama çökmedi", "FATAL EXCEPTION" not in sh("logcat -d -s AndroidRuntime:E | grep -A3 egemen"), "")
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
