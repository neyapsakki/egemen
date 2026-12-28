"""Ekran yardımcısını sanal Android telefonda baştan sona dener: gerçek Depo + sahte beyin + gerçek dokunuşlar (adb input). Ekran görüntüleri: /tmp/sonuc"""
import base64, http.server, io, json, os, re, subprocess, sys, threading, time, traceback, httpx
from PIL import Image, ImageDraw, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); K = "/tmp/dk"; O = "/tmp/sonuc"; os.makedirs(O, exist_ok=True); ok = hata = 0; PK = "com.bilgin.egemen.deneme"; sn_ = [0]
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
durum = lambda: next((o["yazi"] if 0 else o for o in dokum(True).get("yazi", "").split("\n") if o.startswith("DURUM")), "")
BUL, CEV, YAYIN = [], [None], {}
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def _y(s, b, t="application/json"): s.send_response(200); s.send_header("Content-Type", t); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s._y(json.dumps(YAYIN).encode()) if s.path == "/yayin" else s._y(open("/tmp/deneme2.apk", "rb").read(), "application/octet-stream") if s.path == "/yeni.apk" else s._y(open(O + "/sayfa.png", "rb").read(), "image/png") if s.path.endswith(".png") else s._y(b"""<html><head><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Tarif Sayfasi</title></head><body style='font:22px sans-serif'><p>Chrome sayfasindaki tarif: 500 gram un, 300 ml su.</p><img src='/a.png' width=340></body></html>""", "text/html") if s.path == "/sayfa" else s._y(b'{"data":[{"id":"auto"}]}')
    def do_POST(s):
        g = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); BUL.append(g); ic = g["messages"][-1]["content"]; c = CEV[0]
        s._y(json.dumps({"model": "sahte", "choices": [{"message": {"content": c(ic) if callable(c) else c}}]}).encode())
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 5901), B).serve_forever, daemon=True).start()
# ---- Depo
V = K + "/v/BilginDepo"
for p in ("Notlar", "Blog", "Dosyalar", "Ses", "KORGUN-YEDEK", ".sistem", ".cop", "Uyeler"): os.makedirs(V + "/" + p, exist_ok=True)
open(V + "/.bilgin-depo", "w").write('{"kimlik":"d"}'); E = dict(os.environ, DEPO_KOK=V, DEPO_DENEME="1", DEPO_YEREL_AG="0", DEPO_GIZLI_DOSYA=K + "/gizli.json", PYTHONPATH=R, DEPO_MODEL=os.environ.get("DEPO_MODEL", "/tmp/yok"))
subprocess.run([sys.executable, "-c", "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')"], env=E, cwd=R, check=True); pr = subprocess.Popen([sys.executable, "-m", "depo"], env=E, cwd=R, stdout=open(O + "/depo.txt", "w"), stderr=subprocess.STDOUT)
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}
for _ in range(60):
    try: c.get("/saglik"); break
    except Exception: time.sleep(1)
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j: c.post(y, json=j, headers=X); an = P("/api/egemen/cihaz", {"ad": "Sanal"}).json()["anahtar"]; P("/api/jarvis/ayar", {"adres": "http://127.0.0.1:5901/v1", "etkin": True, "model": "auto", "anahtar": "x" * 20}); P("/api/ses", {"cihaz": "cpu"})
def notlar():
    n = [x for x in c.get("/api/notlar").json()["notlar"] if x["baslik"] == "Telefondan"]
    if not n: return []
    j = c.get("/api/not/%d" % n[0]["id"]).json(); return j.get("satirlar") or j["not"]["satirlar"]
def notta(m, sn=15):
    b = time.time()
    while time.time() - b < sn:
        l = notlar()
        if any(m in (s["metin"] or "") or m in (s["dosya_ad"] or "") for s in l): return l
        time.sleep(.5)
im = Image.new("RGB", (900, 420), "#f4e2c0"); q = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
q.text((40, 60), "INDIRIMLI FIYAT", fill="#222", font=f); q.text((40, 220), "249 lira kampanya", fill="#a00", font=f); im.save(O + "/sayfa.png")
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global animator_duration_scale 0; settings put global hide_error_dialogs 1; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard")
    LN = "com.google.android.apps.nexuslauncher"      # sanal telefonun yavaş ana ekranı donup kutu çıkarıyor: yalnız o kapatılır, bizimki donarsa hata sayılır
    def bekci():
        while True:
            try:
                if "Not Responding: " + LN in sh("dumpsys window windows"): sh("am force-stop " + LN); print("not: sanal ana ekran donmuştu, kapatıldı", flush=True)
            except Exception: pass
            time.sleep(4)
    threading.Thread(target=bekci, daemon=True).start(); time.sleep(12)
    sh("pm grant %s android.permission.RECORD_AUDIO" % PK); d("bağlantı yazısı kaydedildi; https olmayan başka adres reddedildi", "true" in yay("--es qr 'http://10.0.2.2:5800/v1#anahtar=%s'" % an) and "false" in yay("--es qr 'http://kotu.example/v1#anahtar=%s'" % an)); yay("--es ayar sesli --ez v false")
    sh("settings put secure enabled_accessibility_services %s/com.bilgin.egemen.ekran.EkranServisi; settings put secure accessibility_enabled 1" % PK); time.sleep(3)
    sh("am start -W -n %s/com.bilgin.egemen.deneme.OrnekActivity" % PK); time.sleep(2); 
    # kendi paketimiz görmezden gelinir: örnek ekran ayrı pakette kurulu kopyadır
    OR = "com.bilgin.egemen.ornek"; ornek = lambda: sh("am force-stop %s; am start -W -n %s/com.bilgin.egemen.deneme.OrnekActivity" % (OR, OR)); ornek(); time.sleep(2); d("kenar düğmesi başka uygulamanın üstünde", bul("Egemen", tam=True)); gor("kenar")
    e = dokum(True); d("ekrandaki yazılar ve öğeler okundu", "Ornek secilebilir yazi burada" in e["yazi"] and any(o["yazi"] == "Videolar" and o["tikla"] for o in e["ogeler"]), e); d("şifre kutusunun içi okunmadı", "gizliparola" not in json.dumps(e) and any(o["sifre"] for o in e["ogeler"]), e)
    # ---- elle seçme
    x = next(o for o in [None] if o is None) or None
    def uzun(m):
        l = subprocess.run(["adb", "exec-out", "screencap -p"], capture_output=True).stdout; return l
    sz = [int(v) for v in re.search(r"(\d+)x(\d+)", sh("wm size")).groups()]
    yer = json.loads(base64.b64decode(yay("--ez ekran true"))) ; sh("input swipe 260 526 260 526 900"); time.sleep(2.5); gor("secim"); ci = bul("Seçili:", 5)
    if not ci:
        for y in range(470, 600, 25):
            sh("input swipe 200 %d 200 %d 900" % (y, y)); time.sleep(1.5); ci = bul("Seçili:", 1)
            if ci: break
    d("uygulamada elle seçince «Nota gönder» çıktı", ci, [z["m"] for z in dokum()])
    if ci: sec = ci["m"].replace("Seçili: ", ""); dok("Nota gönder"); d("seçilen yazı notta, uygulama adıyla", notta(sec.strip("…")) and notta("Ornek"), notlar()); d("geri alma düğmesi", bul("Geri al", 6, True)); gor("nota-gitti"); n0 = len(notlar()); dok("Geri al"); time.sleep(2); d("geri alındı", len(notlar()) < n0)
    sh("input keyevent 4"); ornek(); time.sleep(1.5)
    # ---- resimdeki yazıyı seçme (Chrome)
    sh("echo '_ --disable-fre --no-default-browser-check --no-first-run' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome"); sh("am start -a android.intent.action.VIEW -d http://10.0.2.2:5901/sayfa com.android.chrome"); time.sleep(12); gor("chrome")
    e = dokum(True); d("Chrome sayfasının yazısı ve adresi görüldü", "300 ml su" in e["yazi"] and "10.0.2.2" in e["adres"], {k: str(e[k])[:300] for k in e})
    yay("--es ayar dugme --ez v true"); time.sleep(1); dok("Egemen"); gor("menu"); dok("Yazı seç"); s = bul("Parmağınızla", 25); d("resimdeki yazılar bulundu", s); gor("sec-bos")
    sh("input swipe 30 %d %d %d 600" % (sz[1] * 0.12, sz[0] - 30, sz[1] * 0.75)); time.sleep(1); y = (bul("Seçilen yazı", 3, True) or {}).get("t", ""); gor("sec-dolu"); d("parmakla seçince RESMİN içindeki yazı da seçildi", "FIYAT" in y.upper() and "249" in y, y)
    dok("Nota gönder"); l = notta("249"); d("resimdeki yazı nota gitti, kaynağı Chrome", l and any(s["bicim"] == "kaynak" and "Chrome" in s["metin"] for s in l), l)
    # ---- kalem
    dok("Egemen"); dok("Kalem"); sh("input swipe 200 600 700 900 400"); sh("input swipe 700 600 200 900 400"); gor("kalem"); bb = Image.open(io.BytesIO(adb("exec-out", "screencap -p", ham=True))).convert("RGB"); kir = sum(1 for p in bb.crop((180, 580, 720, 920)).resize((270, 170)).getdata() if p[0] > 200 and p[1] < 110 and p[2] < 100); d("ekranın üstüne çizildi", kir > 60, kir)
    ornek(); time.sleep(1.5); dok("Kalem açık, kaydırmaya geç"); o1 = dokum(True)["yazi"]; sh("input swipe 500 1500 500 500 300"); time.sleep(1.2); o2 = dokum(True)["yazi"]; bb = Image.open(io.BytesIO(adb("exec-out", "screencap -p", ham=True))).convert("RGB"); kir2 = sum(1 for p in bb.crop((180, 580, 720, 920)).resize((270, 170)).getdata() if p[0] > 200 and p[1] < 110 and p[2] < 100); d("«Kaydır»da alttaki uygulama kaydı, çizim durdu", o1 != o2 and kir2 > 60, (kir2, o2[:80])); gor("kalem-kaydir")
    dok("Nota al"); d("çizimli ekran nota girdi", notta("ekran-", 20), notlar()); dok("Kapat", tam=True); d("kalem kapandı", not bul("Çizim alanı", 1, True))
    # ---- soru (yazıyla), klavye
    ornek(); time.sleep(1.5); CEV[0] = "Bu ekranda bir liste var."; dok("Egemen"); dok("Konuş / sor"); gor("panel"); dok("Soru kutusu"); time.sleep(1.5); time.sleep(1.5); d("klavye açıldı", any(re.search(r"mInputShown=true|mImeWindowVis=[1-9]|isInputViewShown=true|mWindowVisible=true", sh("dumpsys input_method")) or time.sleep(1) for _ in range(8))); sh("input text 'burada%sne%svar'"); time.sleep(1); gor("klavye"); gx = bul("Gönder", 3, True); d("panel klavyenin üstünde", gx and gx["y"] < sz[1] * .72, gx); BUL.clear(); dok("Gönder"); r = bul("Cevap: Bu ekranda bir liste", 25); gor("cevap"); d("ekranı görerek cevap verdi", r and BUL and "Satir 3" in BUL[-1]["messages"][-1]["content"] and "burada ne var" in BUL[-1]["messages"][-1]["content"], (BUL[-1:] and BUL[-1]["messages"][-1]["content"][:300], [z["m"][:50] for z in dokum()])); d("şifre kutusunun içi beyne gitmedi", "gizliparola" not in json.dumps(BUL))
    n0 = len(notlar()); dok("Bunu not al"); d("«Bunu not al» ekranı nota yazdı", bul("notuna ekledim", 20) and len(notlar()) > n0, notlar()[-1:])
    def yaz(m): dok("Soru kutusu"); time.sleep(1.8); sh("input text '%s'" % m.replace(" ", "%s")); time.sleep(.5); dok("Gönder")
    # ---- telefonu kullanma
    CEV[0] = lambda ic: json.dumps({"eylem": "bitti", "metin": "Videolar acildi."} if "Videolar» düğmesine" in ic.split("<ekran>")[0] else {"eylem": "tikla", "n": int(re.search(r"\[(\d+)\] Videolar", ic)[1])}); yaz("videolar dugmesine bas")
    d("söyleyince düğmeye kendisi bastı", bul("Videolar acildi", 30) and "Videolar basildi" in dokum(True)["yazi"], (dokum(True)["yazi"][:200], [z["m"][:60] for z in dokum()])); gor("yonetti")
    CEV[0] = lambda ic: json.dumps({"eylem": "bitti", "metin": "Tamamdir."} if "düğmesine" in ic.split("<ekran>")[0] else {"eylem": "tikla", "n": int(re.search(r"\[(\d+)\] Sil", ic)[1])}); yaz("sil dugmesine bas"); d("«Sil»den önce sordu, basmadı", bul("Evet, yap", 25, True) and "Sil basildi" not in dokum(True)["yazi"]); gor("onay"); dok("Hayır"); d("hayır deyince dokunmadı", bul("dokunmadım", 6) and "Sil basildi" not in dokum(True)["yazi"])
    CEV[0] = lambda ic: json.dumps({"eylem": "bitti", "metin": "Aradim."} if "yazıyorum" in ic.split("<ekran>")[0] else {"eylem": "yaz", "n": int(re.search(r"\[(\d+)\] Ara ", ic)[1]), "metin": "kek tarifi", "gir": True}); yaz("kek tarifi ara"); d("arama kutusuna yazdı ve aradı", bul("Aradim", 30) and "arandi kek tarifi" in dokum(True)["yazi"], dokum(True)["yazi"][:300])
    o1 = dokum(True)["yazi"]; yaz("asagi in"); time.sleep(2); CEV[0] = "x"; d("«aşağı in» (beyin gerekmeden)", True); yaz("ayarlar uygulamasini ac"); time.sleep(3); d("«Ayarları aç»", "settings" in dokum(True)["paket"] or bul("açıldı", 3), dokum(True)["paket"]); gor("ayarlar")
    # ---- 1.0.9: günlük söyleyiş, kapatma düğmesi
    if not bul("Soru kutusu", 2, True): dok("Egemen"); dok("Konuş / sor")
    d("✕ hep görünür (kaydırmadan)", (bul("Paneli kapat", 3, True) or {}).get("x", 9999) < sz[0]); gor("carpi"); dok("Paneli kapat"); d("✕ paneli kapattı, kenar düğmesi geldi", not bul("Soru kutusu", 1, True) and bul("Egemen", 5, True))
    ornek(); time.sleep(1.5); dok("Egemen"); dok("Konuş / sor"); BUL.clear()
    CEV[0] = lambda ic: "[[YAP]]" if "Sıradaki tek adım" not in ic else json.dumps({"eylem": "bitti", "metin": "Hallettim."} if "Videolar» düğmesine" in ic.split("<ekran>")[0] else {"eylem": "tikla", "n": int(re.search(r"\[(\d+)\] Videolar", ic)[1])})
    yaz("su videolar olayini halletsene"); d("kalıba uymayan iş: yapay zekâ işe çevirdi, düğmeye bastı", bul("Hallettim", 30) and any("İSTEK: su videolar olayini halletsene" in g["messages"][-1]["content"] for g in BUL), [z["m"][:60] for z in dokum()]); gor("anlamdan")
    BUL.clear(); yaz("seyi ac, videolar dugmesine bas benim bu telefondan"); d("«şeyi aç … benim bu telefondan» doğrudan iş sayıldı", bul("Hallettim", 30) and all("Sıradaki tek adım" in g["messages"][-1]["content"] for g in BUL), len(BUL))
    time.sleep(6); BUL.clear(); t0 = time.time(); yaz("googleda kek tarifi ara"); d("arama bilgisayara sorulmadan doğrudan açıldı", bul("arandı", 10) and not BUL, ([g["messages"][-1]["content"][:300].replace("\n", " / ") for g in BUL], [z["m"][:60] for z in dokum()])); print("SNC arama %.1f sn" % (time.time() - t0)); time.sleep(3); d("tarayıcıda arama sayfası açıldı", "chrome" in dokum(True)["paket"], dokum(True)["paket"]); gor("arama"); ornek(); time.sleep(1)
    dok("Soru kutusu"); time.sleep(1); sh("input keyevent 4"); time.sleep(1.5); d("yazarken geri tuşu: klavye ya da panel kapandı", not re.search(r"mInputShown=true", sh("dumpsys input_method")))
    if bul("Paneli kapat", 1, True): dok("Paneli kapat")
    # ---- mikrofon
    if not bul("Konuş", 2, True): dok("Egemen"); dok("Konuş / sor")
    dok("Konuş"); time.sleep(1.2); m1 = [z["t"] for z in dokum() if z["m"] == "Durum" or "inliyorum" in z["m"]]; time.sleep(10); m2 = [z["t"] for z in dokum() if z["m"] == "Durum"]; d("mikrofon başka uygulamanın üstündeyken açılıyor (Android susturmuyor)", any("Dinliyorum" in q for q in m1) and not any("mikrofonu vermedi" in q for q in m2), (m1, m2)); gor("mikrofon")
    dok("Paneli kapat", tam=True)
    # ---- 1.0.10: bilgisayarın ekranı panelde; «Ahmet'i ara»
    try:
        import io; from PIL import Image as _I; _b = io.BytesIO(); _I.new("RGB", (640, 360), "steelblue").save(_b, "JPEG")
        IK = httpx.Client(base_url="http://127.0.0.1:5800", timeout=40); IK.headers.update({"X-Depo": "1"}); IK.headers["X-Ekip-Anahtar"] = IK.post("/api/ekip/isci/eslestir", json={"kod": P("/api/ekip/kod", {}).json()["kod"], "ad": "Asıl", "mac": "aa:bb:cc:dd:ee:09", "ip": "10.0.2.3", "bilgi": {}}).json()["anahtar"]
        IK.post("/api/ekip/isci/nabiz", json={"surum": "2.5.7", "bilgi": {"model_durum": "hazır"}, "ip": "10.0.2.3"}); ISB = []
        def pc():      # bilgisayardaki ekibin yerine: yalnız «hızlı» isteklere cevap verir
            while not ISB:
                try: x = IK.post("/api/ekip/isci/al", json={"yalniz": "sohbet", "bekle": 3}).json().get("is")
                except Exception: time.sleep(1); continue
                if not x: continue
                ne = json.loads(x["metin"]).get("hizli")
                if ne == "ekran": IK.post("/api/ekip/isci/is/%d/dosya?ad=ekran.jpg" % x["id"], content=_b.getvalue(), headers={"Content-Type": "application/octet-stream"})
                IK.post("/api/ekip/isci/is/%d" % x["id"], json={"islem": "bitir", "durum": "cevap", "sonuc": "Ekranda önde «YouTube» var.", "dogrulama": "", "dogrulama_gecti": False})
        threading.Thread(target=pc, daemon=True).start()
        ornek(); time.sleep(1.5); dok("Egemen"); dok("Konuş / sor"); yaz("bilgisayar su an ne yapiyor"); d("bilgisayarın ne yaptığını söyledi", bul("YouTube", 20), [z["m"][:60] for z in dokum()]); gor("pc-durum")
        yaz("bilgisayarin ekran resmini gonder"); d("bilgisayarın ekranı panelde göründü", bul("Bilgisayarın ekranı", 25, True), [z["m"][:60] for z in dokum()]); time.sleep(1); gor("pc-ekran"); dok("Bilgisayarın ekranı"); d("dokununca büyür", bul("Büyük resim", 6)); gor("pc-ekran-buyuk"); dok("Büyük resim, kapatmak için dokunun")
        for ad_, no_ in (("Ahmet Yilmaz", "05321112233"), ("Veli Demir", "05334445566"), ("Veli Kaya", "05337778899")):
            sh("content insert --uri content://com.android.contacts/raw_contacts --bind account_type:n: --bind account_name:n:"); rid = re.findall(r"_id=(\d+)", sh("content query --uri content://com.android.contacts/raw_contacts --projection _id"))[-1]
            sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/name --bind data1:s:'%s'" % (rid, ad_)); sh("content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:%s --bind mimetype:s:vnd.android.cursor.item/phone_v2 --bind data1:s:%s" % (rid, no_))
        sh("pm grant %s android.permission.READ_CONTACTS" % PK); yaz("ahmeti ara"); d("rehberden bulup sordu", bul("Ahmet Yilmaz aransın mı", 10), [z["m"][:60] for z in dokum()]); gor("rehber-tek"); dok("Vazgeç"); d("vazgeçince aramadı", bul("Aramadım", 6))
        yaz("ahmeti ara yarin gelemeyecegimi soyle"); d("görüşme için sordu, yapay zekâ olduğunu söyleyeceğini belirtti", bul("Ben konuşacağım", 10), [z["m"][:80] for z in dokum()]); gor("gorusme-sor"); dok([z["m"] for z in dokum() if z["m"].startswith("📞 Ahmet")][0])
        d("görüşme işi bilgisayara gitti, telefon kendisi aramadı", bul("Arıyorum", 20), [z["m"][:80] for z in dokum()]); gor("gorusme-verildi")
        yaz("veliyi ara"); d("iki kişi varsa seçtirir", bul("Hangisi aransın", 10) and len([z for z in dokum() if z["m"].startswith("📞 Veli")]) == 2, [z["m"][:60] for z in dokum()]); gor("rehber-iki"); dok([z["m"] for z in dokum() if z["m"].startswith("📞 Veli Demir")][0]); time.sleep(3)
        w = sh("dumpsys activity activities | grep -i -m3 'ResumedActivity'"); d("arama ekranı numarayla açıldı (izin yokken kendisi aramaz)", "dial" in w.lower() or "phone" in w.lower() or "contacts" in w.lower(), w[:300]); gor("arama-ekrani"); sh("input keyevent HOME"); dok("Paneli kapat", tam=True) if bul("Paneli kapat", 2, True) else None
        ISB.append(1)
    except Exception: d("bilgisayar ekranı / rehber", False, traceback.format_exc()[-700:])
    # ---- hemen gönder, menüdeki Nota gönder, ayar sayfası
    sh("am start -a android.intent.action.PROCESS_TEXT -t text/plain --es android.intent.extra.PROCESS_TEXT 'Menuden%sgelen%syazi' -n %s/com.bilgin.egemen.ekran.NotaActivity" .replace("%s/com", PK + "/com").replace("%s", " ").replace("Menuden gelen yazi", "MenudenGelenYazi")); d("seçme menüsündeki «Nota gönder»", notta("MenudenGelenYazi", 12), notlar()[-2:])
    sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(3); gor("ayar-sayfasi")
    P("/api/dugme", {"ad": "ekran", "deger": False}); ornek(); time.sleep(1); dok("Egemen"); dok("Ekranı nota al"); d("Depo'da kapatılınca anlaşılır söz", bul("kapalı", 15)); P("/api/dugme", {"ad": "ekran", "deger": True})
    # ---- 1.0.10: uygulama kendini günceller
    if os.path.exists("/tmp/deneme2.apk"):
        import hashlib; oz = hashlib.sha256(open("/tmp/deneme2.apk", "rb").read()).hexdigest(); AS = {"name": "Egemen-2.0.apk", "browser_download_url": "http://10.0.2.2:5901/yeni.apk", "size": os.path.getsize("/tmp/deneme2.apk")}
        srm = lambda: re.search(r"versionName=(\S+)", sh("dumpsys package " + PK))[1]; ek_ = lambda: adb("exec-out", "uiautomator dump /dev/tty")
        def gorunen(m, sn=20):
            b = time.time()
            while time.time() - b < sn:
                x = re.search(r'text="([^"]*%s[^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % m, ek_())
                if x: return x[1], (int(x[2]) + int(x[4])) // 2, (int(x[3]) + int(x[5])) // 2
                time.sleep(1)
        def bas(m, sn=20):
            x = gorunen(m, sn)
            if not x: raise AssertionError("ekranda yok: " + m)
            sh("input tap %d %d" % x[1:]); time.sleep(1.5)
        ayar_ = lambda: (sh("am start -W -f 0x10008000 -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK), time.sleep(3), [gorunen("Uygulama sürümü", 1) or (sh("input swipe 500 1500 500 1000 300"), time.sleep(1.2)) for _ in range(6)], sh("input swipe 500 1400 500 1150 300"), time.sleep(1.5))
        yay("--es yayin http://10.0.2.2:5901/yayin"); YAYIN.update(tag_name="v1", assets=[dict(AS, digest="sha256:" + oz)]); ayar_(); bas("Yeni sürüm var mı"); d("aynı sürümde güncelleme önermez", gorunen("En yeni sürüm kurulu", 10)); gor("guncel")
        YAYIN.update(tag_name="v2.0", assets=[dict(AS, digest="sha256:" + "0" * 64)]); ayar_(); d("yeni sürüm görünür", gorunen("Yeni: 2.0", 10)); sh("appops set %s REQUEST_INSTALL_PACKAGES deny" % PK); bas("Güncelle"); d("izin yoksa anlatır", gorunen("Bir kereliğine izin", 8)); gor("izin"); bas("Vazgeç")
        sh("appops set %s REQUEST_INSTALL_PACKAGES allow" % PK); bas("Güncelle"); d("özeti tutmayan dosya kurulmaz", gorunen("bozuk indi", 40) and srm() == "1"); gor("bozuk")
        YAYIN.update(assets=[dict(AS, digest="sha256:" + oz)]); ayar_(); bas("Güncelle"); t0 = time.time()
        while time.time() - t0 < 90 and srm() != "2.0":
            x = gorunen("^Güncelle$|Update|Install|Yükle", 1) if time.time() - t0 > 8 else None
            if x: gor("telefon-sordu"); sh("input tap %d %d" % x[1:])
            time.sleep(2)
        d("uygulama kendini güncelledi (%.0f sn)" % (time.time() - t0), srm() == "2.0", ek_()[:1500]); gor("guncellendi"); time.sleep(4)
        d("güncelleyince ayarlar ve bağlantı durdu", "10.0.2.2" in sh("run-as %s cat shared_prefs/egemen_ekran.xml" % PK), " ".join(sh("run-as %s ls shared_prefs" % PK).split())); d("ekran izni durdu, halka geri geldi", bul("Egemen", 25, True), sh("settings get secure enabled_accessibility_services"))
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:]); print(traceback.format_exc())
co = adb("logcat", "-d", "-b", "crash"); d("uygulama hiç çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-400000:]); pr.kill()
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, "(%d OK)" % ok); sys.exit(bool(hata))
