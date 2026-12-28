"""1.0.45: mikrofon düğmesi: bir dokunuş yazar, çift dokunuş asistan, basılı tutma ayarlar, üç dokunuş menü; Ayarlar'dan değişir. «Ara», «bak» tarayıcıda açılır. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
def s(m, sn=15): c = soyle(m, sn); time.sleep(1.2); print("SNC not:", m, "→", (c or "")[:200].replace("\n", " / "), flush=True); return c or ""
pencere = lambda: [x for x in re.findall(r"Window #\d+ Window\{\w+ u\d+ ([^}]*)\}", sh("dumpsys window windows | grep 'Window #'")) if "gemen" in x and "/" not in x]
mt = lambda: [q["m"] or q["t"] for q in dokum()]; onde = lambda: sh("dumpsys activity activities | grep -m1 topResumedActivity")
def dok(x, n): sh("; ".join(["input tap %d %d" % (x["x"], x["y"])] * n))
def tut(x, ms=1100): sh("input swipe %d %d %d %d %d" % (x["x"], x["y"], x["x"], x["y"], ms))
def mik(): ana(); time.sleep(1); return bul("Konuşarak yaz", 10)
ACIK = "Asistan açık, durdur"
def kapa(): x = bul("Asistanı kapat", 2); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1)
try:
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); b = time.time()
    while time.time() - b < 300 and "tamam" not in sh("run-as %s find . -name tamam" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s find . -name tamam" % PK)); sh("input keyevent SLEEP; sleep 2; input keyevent WAKEUP; wm dismiss-keyguard"); time.sleep(12)
    m = mik(); d("mikrofon ekranda", m)
    dok(m, 2); time.sleep(1.5); gor("cift"); d("çift dokunuş asistanı açtı", "EgemenKart" in pencere(), (pencere(), mt()[:9])); kapa(); d("✕ kapattı", "EgemenKart" not in pencere())
    m = mik(); dok(m, 1); time.sleep(2); gor("tek"); d("tek dokunuş asistanı açmadı", "EgemenKart" not in pencere(), pencere())
    m = mik(); tut(m); time.sleep(2.5); gor("basili"); d("basılı tutunca ayarlar açıldı", "AyarActivity" in onde(), onde()); d("asistan açılmadı", "EgemenKart" not in pencere())
    m = mik(); dok(m, 3); time.sleep(1.5); gor("uc"); c = mt(); d("üç dokunuş menüyü açtı", all(q in c for q in ("Not al", "Ayarlar")), c[:12]); d("menüde asistan açılmadı", "EgemenKart" not in pencere())
    m = mik(); sh("input swipe %d %d %d %d 900" % (m["x"], m["y"], m["x"] - 250, m["y"] - 300)); time.sleep(1.5); n = bul("Konuşarak yaz", 4); d("sürükleyince taşındı", n and abs(n["y"] - m["y"]) > 150, (m, n)); d("sürüklerken ayarlar açılmadı", "AyarActivity" not in onde())
    # hızlı alışkanlık: 5 kez arka arkaya çift dokunuş
    say = 0
    for _ in range(5): m = mik(); dok(m, 2); time.sleep(1.3); say += "EgemenKart" in pencere(); kapa()
    d("çift dokunuş 5'te 5", say == 5, say)
    # ayarlardan değiştir
    ayar(); x = ayarda("Basılı tutma"); gor("ayar-hareket"); d("ayarda satır var", x); y = next((q for q in agac_() if "Asistan" == (q["t"] or q["m"])), None); d("seçeneklerde Asistan", y); y and sh("input tap %d %d" % (y["x"], y["y"])); time.sleep(1.2); gor("ayar-degisti"); d("ilk hâline getir çıktı", ayarda("İlk hâline getir", dokun=False))
    m = mik(); tut(m); time.sleep(1.5); gor("basili-asistan"); d("artık basılı tutunca asistan", "EgemenKart" in pencere() and "AyarActivity" not in onde(), pencere()); kapa()
    ayarda_ = ayar(); d("geri alındı", ayarda("İlk hâline getir")); m = mik(); tut(m); time.sleep(2.5); d("yine ayarlar", "AyarActivity" in onde(), onde())
    # ara, bak
    ana()
    for z in ("KUCUK Şuna bak iPhone 17 ne kadar", "Ekmek makinesi fiyatlarına bak", "Robot kol nasıl yapılır diye ara", "Asenkron motor araştır"):
        y = s(z); time.sleep(2.5); o = onde(); gor("ara"); d(z, "arandı" in y and "Google'da" in y and "gemen" not in o, (y, o[-90:]))
    s("Notlarıma bak"); time.sleep(1); d("notlar tarayıcıya gitmedi", "gemen" in onde(), onde()); y = s("KUCUK Saat kaç"); d("saat kartta", "arandı" not in y and any(q.isdigit() for q in y), y)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
