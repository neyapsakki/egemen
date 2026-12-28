"""1.0.25 — kutunun ipucusu yazıya karışmaz; bir solukta «aç, oraya yaz»; bilgisayar kapalıyken telefonun yolu; Sunucu geç kalınca telefon yazar, sonunda Sunucu'nunki yerine konur. /tmp/deneme.apk, /tmp/ornekc.apk; pip: aiohttp"""
import asyncio, base64, json, os, re, subprocess, sys, threading, time, traceback
from aiohttp import web, WSMsgType
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; OR = "com.bilgin.egemen.ornekc"; hata = 0; sn = [0]; B = os.path.dirname(os.path.abspath(__file__)); SURE = []; IST = []; SUN = {"gec": 0, "ses": 0, "beyin": False, "son": "yarın un gelecek", "iyi": "Yarın un gelecek."}
def adb(*a, ham=False): r = subprocess.run(["adb", *a], capture_output=True, timeout=180); return r.stdout if ham else (r.stdout + r.stderr).decode("utf-8", "replace")
sh = lambda q: adb("shell", q)
def gor(ad): sn[0] += 1; open("%s/%02d-%s.png" % (O, sn[0], ad), "wb").write(adb("exec-out", "screencap -p", ham=True))
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, ("· " + str(ek)[:420].replace("\n", " / ")) if ek != "" else "", flush=True)
    if not k: gor("hata")
    return k
def yay(*ek): r = sh("am broadcast -n %s/com.bilgin.egemen.deneme.Dokum %s" % (PK, " ".join(ek))); m = re.search(r'data="(.*)"', r, re.S); return m[1] if m else r
def dokum(ekran=False):
    v = yay("--ez ekran true" if ekran else ""); return json.loads(base64.b64decode(v)) if v not in ("", "YOK") and re.fullmatch(r"[A-Za-z0-9+/=]+", v) else ({} if ekran else [])
cevaplar = lambda: [x["m"][7:] for x in dokum() if x["m"].startswith("Cevap: ")]
def soyle(m, bekle=8):
    """Sözü verir, son cevabı döndürür."""
    n = len(cevaplar()); t = time.time(); yay("--es soz " + base64.b64encode(m.encode()).decode()); t1 = time.time()
    while time.time() - t < bekle:
        c = cevaplar()
        if len(c) > n: SURE.append(time.time() - t1); return c[-1]
        time.sleep(.15)
    return "CEVAP YOK " + str([x["m"][:60] for x in dokum()][:6])
def dugme(m):
    for _ in range(10):
        x = [q for q in dokum() if q["m"] == m]
        if x: sh("input tap %d %d" % (x[-1]["x"], x[-1]["y"])); time.sleep(.8); return True
        time.sleep(.4)
    return False
def bul(m, s=8):
    b = time.time()
    while time.time() - b < s:
        for x in dokum():
            if m in x["m"] or m in x["t"]: return x
        time.sleep(.3)
def bas(x): sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(.6)
async def ws(q):
    w = web.WebSocketResponse(); await w.prepare(q); b = []
    async def hazir(): await asyncio.sleep(SUN["gec"]); await w.send_json({"t": "hazir"}); await w.send_json({"t": "canli", "kesin": "sunucudan", "gecici": "gelen"})
    g = asyncio.create_task(hazir())
    async for m in w:
        if m.type == WSMsgType.BINARY: SUN["ses"] += len(m.data)
        elif m.type == WSMsgType.TEXT and json.loads(m.data).get("t") == "bitir": await w.send_json({"t": "son", "metin": SUN["son"]}); await asyncio.sleep(1); await w.send_json({"t": "iyi", "metin": SUN["iyi"]}); await w.close(); break
    return w
async def is_(q):
    y = q.match_info["yol"]
    if q.method == "GET" or y not in ("ekran", "adim"): return web.json_response({"ok": True, "hatirlatmalar": [], "satirlar": [1], "baslik": "Telefondan"})
    g = await q.json(); IST.append((y, g.get("soru") or g.get("istek"))); j = {"hata": "Şu an düşünecek beyin yok: Asıl bilgisayar kapalı, ücretsiz bulut da kurulu değil."} if not SUN["beyin"] else {"cevap": "Sunucu cevabı"}
    return web.Response(text=json.dumps({"durum": "Bakıyorum…"}) + "\n" + json.dumps(j) + "\n", content_type="application/x-ndjson")
def sunucu():
    a = web.Application(client_max_size=2**27); a.router.add_get("/ws/ses", ws); a.router.add_route("*", "/v1/egemen/{yol}", is_); web.run_app(a, host="0.0.0.0", port=5902, handle_signals=False, print=None)
threading.Thread(target=sunucu, daemon=True).start()
def anr():
    for _ in range(4):
        if "Not Responding" not in sh("dumpsys window | grep -i 'Application Not Responding'"): return
        sh("am force-stop com.google.android.apps.nexuslauncher"); time.sleep(3)
kutular = lambda: "\n".join(o["yazi"] for o in dokum(True).get("ogeler", []) if o["yaz"])      # yalnız yazı kutularında ne var
def kutu(k): anr(); sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.ornekc.KutuActivity" % (OR, OR)); time.sleep(4); sh("input tap 500 %d" % int((60 + 100 * k + 50) * 2.625)); time.sleep(3); return bul("Konuşarak yaz", 8)
def konus(ad, sure):
    m = kutu(ad[1])
    if not d(ad[0] + ": düğme var", m): return "", []
    bas(m); t0 = time.time(); ara = []; ilk = 0
    while time.time() - t0 < sure:
        y = kutular(); ara.append(y)
        if not ilk and any(z in y.lower() for z in ("bu bana", "sunucudan")): ilk = time.time() - t0
        time.sleep(.3)
    gor("konusurken"); q = bul("Bitir", 5) or bul("Konuşmayı bitir", 1); t = time.time(); ds = t; y = ""
    if q: bas(q)
    while time.time() - t < 25:
        l = [z["m"] for z in dokum()]; y = kutular(); ara.append(y)
        if len(ara) > 1 and ara[-2] != y: ds = time.time()      # «Dinliyorum» yazısı 1.0.31'de kalktı: yazı 4 sn değişmeyince bitmiş sayılır
        if time.time() - max(t, ds) > 4: break
        time.sleep(.2)
    gor("yazildi"); print("SNC not:", ad[0], "· ilk yazı %.1f sn · bitirince %.1f sn ·" % (ilk, time.time() - t), repr(y[:300]), flush=True); return y, ara
UZUN = "SUNUCU: Bu bana mantıklı gelmedi. Kesinlikle adil olmadığını düşünüyorum. Uzaydaki uydu, çağrıyı alır ve neredeyse anında aşağı doğru yansıtır."
def panelYok(): yay("--es soz " + base64.b64encode("Kapat".encode()).decode()); time.sleep(1.5)
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/ornekc.apk"); adb("install", "-r", "/tmp/deneme.apk")
    for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS"): sh("pm grant %s android.permission.%s" % (PK, i))
    sh("content insert --uri content://com.android.contacts/raw_contacts --bind account_type:n: --bind account_name:n:"); r = re.findall(r"_id=(\d+)", sh("content query --uri content://com.android.contacts/raw_contacts --projection _id"))[-1]
    sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/name --bind data1:s:'Ahmet Yılmaz'; content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/phone_v2 --bind data1:s:05321234567" % (r, r))
    yay("--es qr 'http://10.0.2.2:5902/v1#anahtar=egm_%s'" % ("a" * 30)); yay("--es ayar sesli --ez v false")
    adb("push", B + "/ses.pcm", "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm"); sh("run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
    sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(8); t = time.time()
    while time.time() - t < 240 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(3)
    d("ses dosyaları indi", "tamam" in sh("run-as %s find . -name tamam" % PK)); time.sleep(15); anr()
    # ---- kutunun ipucusu
    y, _ = konus(("boş kutu «Mesaj» derken", 3), 3); d("ipucu yazıya karışmadı", "Yarın un gelecek." in y and "Mesaj Yarın" not in y and "Mesaj yarın" not in y, y)
    y, _ = konus(("dolu kutu", 4), 3); d("dolu kutudaki yazı korundu", "Selam Yarın un gelecek." in y or "Selam yarın un gelecek." in y, y)
    y, _ = konus(("yeni tür kutu", 1), 3); d("yeni tür kutu bozulmadı", "Yarın un gelecek." in y, y)
    y, _ = konus(("eski tür kutu", 0), 3); d("eski tür kutuda ipucu yok", "Yarın un gelecek." in y and "Yazın Yarın" not in y, y)
    # ---- Sunucu geç kalınca
    SUN.update(gec=4, ses=0, son=UZUN.lower(), iyi=UZUN); y, ara = konus(("Sunucu 4 sn geç", 3), 17); d("beklemeden telefon yazdı", any("mantıklı" in q and "SUNUCU" not in q and "sunucu:" not in q for q in ara), ara[-3:]); d("sonunda Sunucu'nunki yerine kondu, bir kez", y.count("mantıklı gelmedi") == 1 and "SUNUCU: Bu bana" in y and "sunucudan" not in y, y); d("Sunucu sesin tamamını aldı", SUN["ses"] > 400000, SUN["ses"])
    SUN.update(gec=999, ses=0); y, ara = konus(("Sunucu hiç hazır olmaz", 4), 17); d("telefonunki kaldı, ipucu/yazı doğru", "Selam Bu bana mantıklı gelmedi" in y and "SUNUCU" not in y, y); SUN.update(gec=0, son="yarın un gelecek", iyi="Yarın un gelecek.")
    # ---- bir solukta birkaç iş
    sh("am force-stop %s; input keyevent HOME" % OR); time.sleep(2); c = soyle("Sana bir şey soracağım. Ornek Compose'u aç bakalım. Oraya bugün hava nasıl yaz.", 20); time.sleep(.3); y = kutular(); gor("ac-yaz"); d("açıp yazdı, göndermedi", "Bugün hava nasıl" in y and "yazdım" in c, (c, y[:200])); d("bilgisayara sorulmadı", not IST, IST); time.sleep(3); gor("sonra")
    c = soyle("Hadi bakalım, sesi biraz kıs ve aşağı kaydır.", 8); d("iki kısa iş", "kısıldı" in c, c); panelYok()
    # ---- bilgisayar kapalı
    c = soyle("Bana bu sayfayla ilgili güzel bir fikir ver.", 15); d("dürüst ve kısa söyledi", "bilgisayar kapalı" in c and "beyin" not in c, (c, IST)); l = [x["m"] for x in dokum()]; gor("beyin-yok"); d("düğmeler telefonun yaptıklarına döndü", "Neler yapabilirsin?" in l and "Özetle" not in l, l)
    c = soyle("Ornek Compose'u aç, oraya selam yaz, sonra bana güzel bir fikir ver.", 20); d("bilineni yaptı, bilmediğini söyledi", "«Selam» yazdım" in c and "fikir ver» kısmını anlayamadım" in c, c); c = soyle("Yarın sabah 8'de un siparişini hatırlat.", 10); d("hatırlatma yine çalışır", "Kurdum" in c, c)
    SUN["beyin"] = True; c = soyle("Bana bu sayfayla ilgili güzel bir fikir ver.", 15); d("bilgisayar açılınca yine ona sorar", c == "Sunucu cevabı", c); l = [x["m"] for x in dokum()]; d("düğmeler eskiye döndü", "Özetle" in l, l); gor("beyin-var")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1200:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
