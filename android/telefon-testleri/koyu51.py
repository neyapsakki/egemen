"""1.0.51 koyu görünüm. büyük yazı (1,3 kat), koyu görünüm ve dar ekranda bütün sayfalar; gözle bakmak için resim çeker. Yazarken / konuşurken not, hatırlatmanın çalması, çıktı. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def bas2(m, sn=2):
    b = time.time()
    while time.time() - b < sn:
        x = next((q for q in dokum()[::-1] if m == q["m"] or m == q.get("t")), None)
        if x: sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.5); return x
        time.sleep(.3)
def yz(): return [x["t"] or x["m"] for x in agac()]
def ayar(): sh("am start -W -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(2.5)
def s(m, sn=12): c = soyle(m, sn); time.sleep(1.2); print("SNC not:", m, "→", (c or "")[:200].replace("\n", " / "), flush=True); return c or ""
def geri(n=1):
    for _ in range(n): sh("input keyevent BACK"); time.sleep(1)
def listeye():
    for _ in range(5):
        l = [(x["t"] or x["m"]) for x in agac()]
        if "Yeni not" in l and "Not menüsü" not in l: return True
        geri()
def adim(ad, f):
    try: f()
    except Exception: d("adım: " + ad, False, traceback.format_exc()[-300:].replace("\n", " / "))
def notlar():
    ev(); gor(E + "notlar"); d(E + "not aç", bas("Fırın bakımı")); time.sleep(1); gor(E + "not"); bas("Not menüsü"); time.sleep(.8); gor(E + "not-menu"); geri(); bas("Klavye", 3, tam=True); time.sleep(1); gor(E + "not-klavye"); listeye()
def hatirlat():
    ev(); bas("Hatırlatmalar", tam=True); time.sleep(1); gor(E + "hatirlatmalar"); bas("Yeni hatırlatma", tam=True); time.sleep(1.2); gor(E + "yeni-hatirlatma"); geri(2); listeye()
def tablo():
    ev(); bas("Tablolar", tam=True); time.sleep(1.2); gor(E + "tablolar"); bas("Un alımı"); time.sleep(1.8); gor(E + "tablo"); geri(2); listeye()
def cikti():
    ev(); bas("Fırın bakımı"); time.sleep(1); bas("Not menüsü"); time.sleep(.8); bas("Çıktı al"); time.sleep(3); gor(E + "cikti"); geri(2); listeye()
def ayarlar():
    ayar(); gor(E + "ayar1")
    for i in range(2, 6): sh("input swipe 540 1900 540 500 300"); time.sleep(1); gor(E + "ayar%d" % i)
    ana()
def panel():
    ana(); s("KUCUK Yarın sabah dokuzda fırıncıyı ara ve listeye un ekle diye hatırlat"); gor(E + "panel1"); d(E + "tek hatırlatma, sözün tamamı", "un ekle" in (cevaplar() or [""])[-1], (cevaplar() or [""])[-1]); s("Hayır"); n = nott("Alışveriş listesi"); d(E + "hayır deyince listeye bir şey yazılmadı", n and "atırlat" not in str(n), n); s("KUCUK Kurduğum hatırlatmaları göster"); gor(E + "panel2"); s("Beş yüz ekmek on beş liradan ne eder"); gor(E + "panel3"); bas2("✕"); ana()
def calar():
    ana(); s("Bir dakika sonra fırının kapağını kapat ve elektrikçiyi ara diye hatırlat"); bas2("Evet, kur"); bas2("✕"); sh("input keyevent 26"); b = time.time(); x = None
    while time.time() - b < 100 and not x:
        time.sleep(4); x = "mWakefulness=Awake" in sh("dumpsys power | grep mWakefulness=")
    time.sleep(3); gor(E + "calar"); d(E + "ekran kapalıyken çaldı", x, round(time.time() - b)); t = bul("Tamam", 6); d(E + "Tamam düğmesi var", t, yz()[:12]); t and sh("input tap %d %d" % (t["x"], t["y"])); time.sleep(1.5); gor(E + "calar-tamam"); sh("input keyevent 82; wm dismiss-keyguard"); time.sleep(1); ana()
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard; setprop persist.sys.timezone Europe/Istanbul"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS")]; yardimci(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana(); E = ""
    s("Not al fırın bakımı için usta perşembe gelecek kapağın contası ve iki rezistans değişecek toplam dört bin yedi yüz lira", 10); s("Yeni tablo yap adı un alımı"); ana(); s("Un alımı tablosuna elli çuval un sekiz yüz elli liradan ekle"); s("Alışveriş listesine süt ekmek yumurta ekle"); bas2("Evet, aç"); time.sleep(1); s("Yarın dokuzda banka onda noter on birde vergi dairesi hatırlat"); bas2("Evet, kur"); time.sleep(1); print("SNC not: notlar", [n["baslik"] for n in defter()], flush=True)
    for E, k in (("k-", ""),):
        yay("--es ayar koyu --ez v true"); sh("am force-stop %s" % PK); time.sleep(1)
        yardimci()
        for f in (notlar, hatirlat, tablo, cikti, ayarlar, panel): adim(E + f.__name__, f)
        def menu():
            ana(); x = next((q for q in dokum() if q["m"] == "Konuşarak yaz"), None); d("mikrofon var", x, dokum()); sh("; ".join(["input tap %d %d" % (x["x"], x["y"])] * 3)); time.sleep(2); gor(E + "menu"); geri(); ana()
        def soru():
            ana(); s("KUCUK Masraf tablosuna 1500 lira mazot ekle"); gor(E + "soru1"); s("Hayır"); s("KUCUK Selim'i ara ve ekmek al diye not al"); gor(E + "soru2"); s("KUCUK Banka hatırlatmasını sil"); gor(E + "soru3"); s("Hayır"); bas2("✕"); ana()
        adim("menu", menu); adim("soru", soru)
        adim(E + "calar", calar)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
sh("wm density reset; settings put system font_scale 1.0"); co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
