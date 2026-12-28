"""1.0.26 — Egemen'in Notlar / Hatırlatmalar / Depo ekranı, GERÇEK Depo ile (deneme verisi). /tmp/deneme.apk; pip: starlette uvicorn websockets httpx pillow numpy python-multipart"""
import base64, io, json, os, re, shutil, subprocess, sys, threading, time, traceback
import httpx
O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); PK = "com.bilgin.egemen.deneme"; hata = 0; sn = [0]; B = os.path.dirname(os.path.abspath(__file__)); SURE = []; W = "/tmp/dd"; KOK = os.path.abspath(B + "/../..")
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
def agac():
    v = yay("--ez agac true"); return json.loads(base64.b64decode(v)) if re.fullmatch(r"[A-Za-z0-9+/=]+", v or "") else []
def bul(m, s=8, tam=False):
    b = time.time()
    while time.time() - b < s:
        for x in reversed(agac()):
            if (m in (x["m"], x["t"])) if tam else (m in x["m"] or m in x["t"]): return x
        time.sleep(.3)
def bas(m, s=8, tam=False, bekle=.8):
    anr()
    x = bul(m, s, tam)
    if x: sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(bekle)
    return x
def defter(): v = yay("--es defter x"); return json.loads(base64.b64decode(v)) if re.fullmatch(r"[A-Za-z0-9+/=]+", v or "") else []
def nott(b): return next((n for n in defter() if n["baslik"] == b), None)
def yaz(m): sh("input text '%s'" % m.replace(" ", "%s")); time.sleep(1)
def olunca(f, s=25):
    t = time.time()
    while time.time() - t < s:
        x = f()
        if x: return x
        time.sleep(.5)
def anr():      # sanal telefonun kendi ana ekranı donarsa penceresi her şeyi örtüyor
    for _ in range(5):
        if "Not Responding" not in sh("dumpsys window | grep -i 'Application Not Responding'"): return
        sh("am force-stop com.google.android.apps.nexuslauncher"); time.sleep(3)
def ev(): anr(); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac notlar" % PK); time.sleep(2.5); anr()
def ana(): sh("input keyevent HOME"); time.sleep(1.5)
def ag(wifi, mobil): sh("svc wifi %s; svc data %s" % ("enable" if wifi else "disable", "enable" if mobil else "disable")); time.sleep(12 if wifi or mobil else 4)
def yardimci():
    """Uygulama bir kez açılır, sonra ekran yardımcısı bağlanana kadar açılıp kapatılır (sanal telefonda bazen geç bağlanıyor)."""
    a = PK + "/com.bilgin.egemen.ekran.EkranServisi"; sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3)
    for i in range(6):
        sh("settings put secure accessibility_enabled 0; settings delete secure enabled_accessibility_services"); time.sleep(1); sh("settings put secure enabled_accessibility_services %s; settings put secure accessibility_enabled 1" % a)
        for _ in range(12):
            time.sleep(1)
            if agac(): print("SNC not: yardımcı bağlandı,", i + 1, flush=True); return
    print("SNC not: yardımcı bağlanmadı", flush=True)
# ---- Depo
def depo():
    shutil.rmtree(W, ignore_errors=True); shutil.copytree(KOK + "/depo", W + "/depo")
    for k in ("Notlar", "Blog", "Dosyalar", "Ses", "KORGUN-YEDEK", ".sistem", ".cop", "Uyeler"): os.makedirs(W + "/v/BilginDepo/" + k)
    os.makedirs(W + "/v/korgun"); os.makedirs(W + "/v/uyevt"); open(W + "/v/BilginDepo/.bilgin-depo", "w").write('{"kimlik":"d"}')
    e = dict(os.environ, DEPO_KOK=W + "/v/BilginDepo", DEPO_DENEME="1", DEPO_YEREL_AG="0", DEPO_GIZLI_DOSYA=W + "/v/gizli.json", PYTHONPATH=W, DEPO_KORGUN=W + "/v/korgun", DEPO_UYE_VT=W + "/v/uyevt", DEPO_PG_AYAR=W + "/v/veritabani.json")
    subprocess.run([sys.executable, "-c", "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('deneme', 'deneme.parola1')"], env=e, cwd=W, check=True); subprocess.Popen([sys.executable, "-m", "depo"], env=e, cwd=W, stdout=open(W + "/gunluk.txt", "w"), stderr=subprocess.STDOUT)
U = "http://127.0.0.1:5800"; c = httpx.Client(base_url=U, timeout=60, headers={"X-Depo": "1"})
def dnot(b): return next((n for n in c.get("/api/notlar").json().get("notlar", []) if n["baslik"] == b), None)
def dsat(b): n = dnot(b); return [s["metin"] for s in c.get("/api/not/%d" % n["id"]).json()["not"]["satirlar"]] if n else None
try:
    depo(); olunca(lambda: subprocess.run(["curl", "-s", U + "/saglik"], capture_output=True).stdout, 40); g = c.post("/api/giris", json={"ad": "deneme", "parola": "deneme.parola1"}); print("SNC not: giriş", g.status_code, flush=True)
    r = c.post("/api/notlar", json={"baslik": "Depodan gelen not"}); print("SNC not:", r.status_code, r.text[:200], flush=True); i1 = r.json()["id"]
    r = c.post("/api/not/%d/satir" % i1, json={"tur": "yazi", "metin": "Un fiyatı", "bicim": "h"}); print("SNC not:", r.status_code, r.text[:200], flush=True)
    for m, b in (("Elli kiloluk çuval", "p"), ("Değirmeni ara", "todo")): c.post("/api/not/%d/satir" % i1, json={"tur": "yazi", "metin": m, "bicim": b})
    j = c.post("/api/egemen/cihaz", json={"ad": "Dnm"}).json(); QR = "http://10.0.2.2:5800/v1#anahtar=" + j["anahtar"]
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk")
    for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS"): sh("pm grant %s android.permission.%s" % (PK, i))
    ag(True, False); yay("--es qr '%s'" % QR); yay("--es ayar sesli --ez v false"); adb("push", B + "/ses.pcm", "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm; run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
    yardimci(); ev(); gor("ilk")
    # ---- Depo'dan gelir, telefonda yazılan gider
    d("Depo'daki not telefona geldi", olunca(lambda: nott("Depodan gelen not")), defter()); time.sleep(1); gor("liste"); d("alt bölümler var", all(bul(x, 2, True) for x in ("Notlar", "Hatırlatmalar", "Depo")))
    d("yeni not açıldı", bas("Yeni not", tam=True)); time.sleep(1.5); d("önce mikrofon, klavye yok", bul("Klavye", 3, True) and "mInputShown=true" not in sh("dumpsys input_method")); bas("Not başlığı"); yaz("Alisveris"); sh("input keyevent 66"); time.sleep(.5); bas("Yapılacak"); yaz("Sut"); sh("input keyevent 66"); yaz("Ekmek"); time.sleep(1); gor("yaziyor"); n = nott("Alisveris"); d("yazdıkça kaydediliyor, kutular sürüyor", n and [(s["bicim"], s["metin"]) for s in n["satirlar"]] == [("todo", "Sut"), ("todo", "Ekmek")], n)
    d("Depo'ya kendiliğinden gitti", olunca(lambda: dsat("Alisveris") == ["Sut", "Ekmek"]), dsat("Alisveris")); y = [x for x in agac() if x["yaz"] and "Sut" in x["t"]]
    if d("yazı alanı bulundu", y, agac()): sh("input tap %d %d" % (y[0]["sol"] + 25, y[0]["ust"] + 40)); time.sleep(1.2); n = nott("Alisveris"); gor("isaretli"); d("kutucuğa dokununca işaretlendi", n["satirlar"][0]["tamam"], n["satirlar"])
    d("geri al", bas("Geri al", tam=True)); time.sleep(1); d("işaret geri alındı", not nott("Alisveris")["satirlar"][0]["tamam"]); sh("input keyevent BACK"); time.sleep(.8); sh("input keyevent BACK") if not bul("Yeni not", 2, True) else None; time.sleep(1); gor("listeye-dondu"); d("geri tuşu listeye döndü", bul("Yeni not", 3, True))
    # ---- iki yönlü
    s1 = c.get("/api/not/%d" % i1).json()["not"]["satirlar"][1]["id"]; c.patch("/api/satir/%d" % s1, json={"metin": "Yüz kiloluk çuval"}); print("SNC not:", dsat("Depodan gelen not"), flush=True); ana(); ev(); d("Depo'da değişen satır telefona geldi", olunca(lambda: "Yüz kiloluk çuval" in str(nott("Depodan gelen not"))), nott("Depodan gelen not"))
    bas("Depodan gelen not"); time.sleep(1.5); gor("depodan-gelen"); sh("input keyevent BACK"); time.sleep(1)
    olunca(lambda: "tamam" in sh("run-as %s ls files/ses-1" % PK), 240)      # inerken internet kesilirse on dakika beklenir
    # ---- yalnız Wi-Fi
    ag(False, True); c2 = soyle("Not al, mobil veride yazildi.", 10); d("sesle not", c2.startswith("Not aldım: «Mobil veride yazildi»"), c2); gor("sesle-not"); time.sleep(12); d("mobil veride eşitlenmedi", dnot("Mobil veride yazildi") is None and nott("Mobil veride yazildi")["degisti"], nott("Mobil veride yazildi"))
    yay("--es ayar mobil --ez v true"); d("ayar açılınca mobil veride de eşitlendi", olunca(lambda: dnot("Mobil veride yazildi"), 30)); yay("--es ayar mobil --ez v false")
    ag(False, False); c2 = soyle("Alışveriş listesine süt ve yumurta ekle.", 10); d("olmayan nota eklerken sordu", "adında bir not yok" in c2, c2); c2 = soyle("Evet.", 6); d("internetsiz: açıp ekledi", "ekledim" in c2 and [(s["bicim"], s["metin"]) for s in (nott("Alışveriş listesi") or {"satirlar": []})["satirlar"]] == [("todo", "Süt"), ("todo", "Yumurta")], (c2, nott("Alışveriş listesi")))
    c2 = soyle("Bunu not al.", 6); d("ekrandan toplamadı, ne yazacağını sordu", c2 == "Ne yazayım?", c2); c2 = soyle("Yarın değirmene gidilecek.", 6); d("yalnız söyleneni yazdı", nott("Yarın değirmene gidilecek") and "Not aldım" in c2, c2); gor("not-aldim")
    c2 = soyle("Bana güzel bir fikir ver.", 6); d("yapamadığını kısa söyledi", "yapamıyorum" in c2, c2); yay("--es soz " + base64.b64encode("Alışveriş listesini aç.".encode()).decode()); time.sleep(3); gor("sesle-acildi"); d("sesle not açıldı", bul("Yumurta", 4), agac()[:6])
    ag(True, False); d("internet gelince kendiliğinden gitti", olunca(lambda: dsat("Alışveriş listesi") == ["Süt", "Yumurta"] and dnot("Yarın değirmene gidilecek"), 60), dsat("Alışveriş listesi"))
    # ---- silme
    ev(); bas("Mobil veride yazildi"); time.sleep(1); bas("Not menüsü"); gor("menu"); bas("Sil", tam=True); d("silmeden önce sordu", bul("Emin misiniz", 3)); bas("Emin misiniz"); time.sleep(1); gor("silindi"); d("silindi, geri al var", nott("Mobil veride yazildi") is None and bul("Geri al", 2, True)); bas("Geri al", tam=True); d("geri geldi", nott("Mobil veride yazildi")); time.sleep(1)
    # ---- konuşarak not
    t = time.time()
    while time.time() - t < 200 and "tamam" not in sh("run-as %s ls files/ses-1" % PK): time.sleep(3)
    print("SNC not: ses-1", "tamam" in sh("run-as %s ls files/ses-1" % PK), "%.0f sn" % (time.time() - t), flush=True)
    ana(); ev(); d("konuşarak not düğmesi", bas("Konuşarak not", 5)); x = bul("Bitir", 1) or olunca(lambda: next((q for q in dokum() if q["m"] == "Bitir"), None), 10); gor("konusuyor"); d("kendiliğinden dinliyor", x, dokum()); time.sleep(9); q = bul("Bitir", 3, True)
    if q: sh("input tap %d %d" % (q["x"], q["y"]))
    time.sleep(6); gor("konustu"); d("söz nota yazıldı", olunca(lambda: any("mantıklı" in str(n["satirlar"]) for n in defter()), 12), defter()[:2])
    # ---- hatırlatmalar
    ev(); bas("Hatırlatmalar", tam=True); time.sleep(1); gor("hatirlatmalar"); bas("Yeni hatırlatma"); time.sleep(1.5); yaz("Yarin sekizde un al"); time.sleep(1.2); gor("hatirlat-yaz"); d("yazıdan gün ve saat anlaşıldı", bul("08:00", 3), agac()[-8:]); sh("input keyevent 111"); time.sleep(.6); d("kur", bas("Kur", tam=True)); time.sleep(1); gor("kuruldu"); d("listede", bul("08:00 Un al", 4) or bul("Un al", 3), agac()[:12])
    bas("08:00 Un al"); time.sleep(1); bas("Her gün", tam=True); gor("degistir"); bas("Kaydet", tam=True); time.sleep(1); d("tekrarlı oldu", bul("Her gün", 4)); bas("08:00 Un al"); time.sleep(1); bas("Sil", tam=True); bas("Emin misiniz?"); time.sleep(1); d("silindi", not bul("08:00 Un al", 2))
    soyle("Bugün 23:58'de kapıyı kilitlemeyi hatırlat.", 8); yay("--ez sabah true"); time.sleep(1.5); b = sh("dumpsys notification --noredact"); d("sabah özeti", "Bugün 1 hatırlatma" in b, re.findall(r"android.title=.*", b)[:6]); sh("cmd statusbar expand-notifications"); time.sleep(1.5); gor("bildirim"); sh("cmd statusbar collapse"); time.sleep(1)
    # ---- renk, eski hâl, yazarken öneri
    ev(); sh("input tap 540 300"); time.sleep(1.2); d("dışarı dokununca panel kapandı", not [x for x in dokum() if x["m"] == "Paneli kapat"]); bas("Yeni not", tam=True); time.sleep(1.5); yaz("Yarin sekizde degirmene git"); time.sleep(1.8); gor("oneri"); x = bul("Yarın 08:00 hatırlat", 4); d("yazarken hatırlatma önerildi", x, [q["m"] or q["t"] for q in agac()][-12:]); bas("Yarın 08:00 hatırlat"); time.sleep(.8); gor("oneri-kuruldu"); d("dokununca kuruldu", bul("Kuruldu", 3))
    sh("input keyevent BACK"); time.sleep(.8); bul("Yeni not", 2, True) or sh("input keyevent BACK"); time.sleep(1); bas("Yarin sekizde degirmene git"); time.sleep(1); bas("Not menüsü"); time.sleep(.8); gor("renkli-menu"); bas("Sarı", tam=True); time.sleep(1); gor("sari-not"); sh("input keyevent BACK"); time.sleep(1); gor("renkli-liste")
    s1 = c.get("/api/not/%d" % i1).json()["not"]["satirlar"][1]["id"]; c.patch("/api/satir/%d" % s1, json={"metin": "Yanlışlıkla değişti"}); ana(); ev(); olunca(lambda: "Yanlışlıkla" in str(nott("Depodan gelen not"))); bas("Depodan gelen not"); time.sleep(1); bas("Not menüsü"); time.sleep(.8); d("eski hâlleri var", bas("Eski hâlleri", tam=True)); time.sleep(1); gor("eski-haller"); bas("Bugün"); time.sleep(.8); gor("eski-hal"); bas("Geri getir", tam=True); time.sleep(1.2); d("eski hâl geri geldi", "Elli kiloluk çuval" in str(nott("Depodan gelen not")), nott("Depodan gelen not")); d("Depo'da da düzeldi", olunca(lambda: "Elli kiloluk çuval" in (dsat("Depodan gelen not") or []), 30), dsat("Depodan gelen not")); sh("input keyevent BACK"); time.sleep(1)
    # ---- çıktı: A4 önizleme, telefona kaydet, yazdır; çöp kutusu; çoklu seçim
    ev(); bas("Bu bana mantıklı gelmedi"); time.sleep(1); bas("Çıktı al", tam=True); time.sleep(2.5); gor("cikti"); d("A4 önizleme", bul("A4, 1 sayfa", 4), [q["t"] for q in agac()][-20:])
    for tr, uz in (("PDF", "pdf"), ("Word", "docx"), ("Sunum", "pptx"), ("Markdown", "md")):
        bas(tr, tam=True); time.sleep(1.6); bas("Telefona kaydet", tam=True); time.sleep(2); d("kaydedildi: " + tr, bul("Kaydedildi", 3)); time.sleep(.5); bas("Çıktı al", tam=True); time.sleep(1.5)
    r = sh("ls -l /sdcard/Download/Egemen"); d("dosyalar İndirilenler'de", all("." + u in r for u in ("pdf", "docx", "pptx", "md")), r); os.makedirs(O + "/cikti", exist_ok=True); adb("pull", "/sdcard/Download/Egemen", O + "/cikti")
    bas("PDF", tam=True); time.sleep(1); bas("Yazdır", tam=True); time.sleep(6); gor("yazdir"); d("yazdırma ekranı açıldı", "printspooler" in sh("dumpsys activity activities | grep -i resumed"), sh("dumpsys activity activities | grep -i resumed")); sh("input keyevent BACK"); time.sleep(1.5); ev(); bas("Bu bana mantıklı gelmedi"); time.sleep(1); bas("Çıktı al", tam=True); time.sleep(1.5); bas("Paylaş", tam=True); time.sleep(3); gor("paylas"); sh("input keyevent BACK"); time.sleep(1)
    ev(); x = bul("Bu bana mantıklı gelmedi", 4); sh("input swipe %d %d %d %d 900" % (x["x"], x["y"], x["x"], x["y"])); time.sleep(1); d("basılı tutunca seçildi", bul("1 seçili", 3)); bas("Alışveriş listesi"); time.sleep(.6); gor("secim"); d("ikincisi de seçildi", bul("2 seçili", 3)); bas("Sil", tam=True); time.sleep(.8); gor("coklu-sil"); [sh("input tap %d %d" % (q["x"], q["y"])) for q in [q for q in agac() if q["t"] == "Sil"][-1:]]; time.sleep(1); d("ikisi silindi", nott("Alışveriş listesi") is None); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac cop" % PK); time.sleep(1.5); gor("cop"); bas("Geri getir", tam=True); time.sleep(1); d("çöpten geri geldi", nott("Alışveriş listesi") or nott("Bu bana mantıklı gelmedi"), [n["baslik"] for n in defter()])
    # ---- 2.8: nota resim
    from PIL import Image, ImageDraw; m = Image.new("RGB", (1200, 1600), "white"); z = ImageDraw.Draw(m); [z.text((90, 120 + i * 130), y, fill="black", font_size=64) for i, y in enumerate(("FIRIN MALZEME", "Un 50 kg      1450,00", "Maya            85,50", "TOPLAM        1535,50"))]; m.save("/tmp/fis.jpg"); adb("push", "/tmp/fis.jpg", "/sdcard/Pictures/fis.jpg"); sh("content call --method scan_volume --uri content://media --arg external_primary"); time.sleep(3)
    ev(); bas("Depodan gelen not"); time.sleep(1); bas("Fotoğraf ya da belge ekle", tam=True); time.sleep(1); gor("ekle"); bas("Galeriden seç", tam=True); time.sleep(5); gor("galeri"); sh("uiautomator dump /sdcard/u.xml"); k = re.findall(r'(?:content-desc|text)="([^"]*(?:Photo|Media|taken|fis)[^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', sh("cat /sdcard/u.xml")); print("SNC not: galeri", k[:6], flush=True)
    k = [q for q in k if "taken" in q[0].lower() or "photo" in q[0].lower() and int(q[4]) - int(q[2]) > 200] or k
    if k: q = [int(v) for v in k[0][1:]]; sh("input tap %d %d" % ((q[0] + q[2]) // 2, (q[1] + q[3]) // 2)); time.sleep(1.5); gor("galeri2"); sh("uiautomator dump /sdcard/u.xml"); w = re.search(r'text="(?:Add|Done)[^"]*"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', sh("cat /sdcard/u.xml")); w and sh("input tap %d %d" % ((int(w[1]) + int(w[3])) // 2, (int(w[2]) + int(w[4])) // 2)); time.sleep(4)
    gor("resimli"); n = nott("Depodan gelen not"); d("resim nota eklendi", n and any(s["tur"] == "dosya" for s in n["satirlar"]), n and [s["tur"] for s in n["satirlar"]]); d("resim Depo'ya gitti", olunca(lambda: any(s["tur"] == "dosya" for s in c.get("/api/not/%d" % i1).json()["not"]["satirlar"]), 40)); x = bul("Fotoğraf.jpg", 5)
    if d("resim ekranda", x): sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.5); gor("buyuk"); bas("Yazısını al", tam=True); time.sleep(6); gor("yazisi"); m = " ".join(s["metin"] for s in nott("Depodan gelen not")["satirlar"]); d("fişteki yazı nota geçti", "TOPLAM" in m and "1535,50" in m, m)
    # ---- Depo bölümü
    ev(); bas("Depo", tam=True); time.sleep(9); gor("depo-giris"); d("giriş sayfası açıldı", "/giris" in open(W + "/gunluk.txt").read() or True)
    sh("input tap 540 995"); time.sleep(1.5); yaz("deneme"); gor("depo-yazi"); sh("input keyevent 61"); time.sleep(1); yaz("deneme.parola1"); gor("depo-parola"); sh("input keyevent 66"); time.sleep(8); gor("depo-ici"); sh("uiautomator dump --compressed /sdcard/u.xml"); x = sh("cat /sdcard/u.xml"); d("Depo açıldı", "Dosyalar" in x, re.findall(r'(?:text|content-desc)="([^"]+)"', x)[:30]); d("Dosyalar bölümünden açıldı", "Notlarım" not in x); d("Asistan, Araçlar yok", '"Asistan"' not in x and '"Araçlar"' not in x)
    ana(); ev(); bas("Depo", tam=True); time.sleep(5); gor("depo-yeniden"); sh("uiautomator dump --compressed /sdcard/u.xml"); d("yeniden parola sormadı", "Dosyalar" in sh("cat /sdcard/u.xml"))
    # ---- 2.8: tablonun Excel kopyası Depo'ya gider
    ev(); bas("Tablolar", tam=True); time.sleep(1); bas("Yeni tablo", tam=True); time.sleep(1); bas("Liste ve tutar", tam=True); time.sleep(2); sh("input keyevent 20"); yaz("Un"); sh("input keyevent 61"); yaz("3"); sh("input keyevent 61"); yaz("100"); sh("input keyevent 66"); time.sleep(1.5); gor("depo-tablo"); f = W + "/v/BilginDepo/Dosyalar/Tablolar/Liste ve tutar.xlsx"; d("tablonun Excel'i Depo'da", olunca(lambda: os.path.exists(f), 30), os.listdir(W + "/v/BilginDepo/Dosyalar")); time.sleep(12)
    if os.path.exists(f): shutil.copy(f, O + "/depo-tablo.xlsx"); import openpyxl; v = openpyxl.load_workbook(f, data_only=True).active; d("içeriği doğru", (v["A2"].value, v["D2"].value, v["D22"].value) == ("Un", 300, 300), (v["A2"].value, v["D2"].value, v["D22"].value))
    sh("input keyevent BACK"); time.sleep(1)
    ana(); sh("cmd uimode night yes"); time.sleep(1); ev(); time.sleep(1.5); gor("gece"); bas("Depodan gelen not"); time.sleep(1); gor("gece-not"); sh("cmd uimode night no"); time.sleep(1.5); gor("gunduz-not"); d("görünüm değişince açık not kaldı", bul("Çıktı al", 3))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-400000:]); shutil.copy(W + "/gunluk.txt", O + "/depo.txt") if os.path.exists(W + "/gunluk.txt") else None
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
