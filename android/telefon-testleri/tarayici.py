"""1.0.44: haber ve internet sayfaları kullanıcının seçtiği tarayıcıda açılır; sözle ve ayarlardan seçilir. /tmp/deneme.apk /tmp/grok.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
kendi = lambda: [q["t"] or q["m"] for q in dokum()]
def on(): return re.findall(r"topResumedActivity=.*? ([\w.]+)/", sh("dumpsys activity activities"))
def s(m, sn=25): c = soyle(m, sn); time.sleep(1.5); y = kendi(); print("SNC not:", m, "→", (c or "")[:200].replace("\n", " / "), "| önde", on(), flush=True); return " ".join([c or ""] + y)
try:
    adb("install", "-r", "/tmp/grok.apk"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    print("SNC not: tarayıcılar", sh("cmd package query-activities --brief -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -d http://")[:600], flush=True)
    y = s("KUCUK Haberler neler", 30); gor("haber"); d("başlıklar listelendi", "Bugünün" in y or "aberler" in y, y[-300:]); d("varsayılan belli değilken kendiliğinden açmadı, seç dedi", "Tarayıcımı seç" in y, (on(), y[-200:])); bas2("✕"); ana()
    y = s("KUCUK Tarayıcımı seç"); gor("sec"); d("seçenek sordu", "Sayfaları hangi tarayıcıda" in y, y[-300:]); d("iki tarayıcı da listede", "Ornek Compose" in y and "Chrome" in y, y[-300:])
    bas2("✕"); y = s("KUCUK Tarayıcımı Ornek Compose yap"); d("sözle seçildi", "Ornek Compose uygulamasında açacağım" in y, y[-300:]); y = s("Haberleri bul", 30); gor("ornek"); d("haber seçilen tarayıcıda", any("grok" in q or "ornekc" in q for q in on()), on()); y = s("Google'da kek tarifi ara"); d("arama seçilen tarayıcıda", any("grok" in q or "ornekc" in q for q in on()), on()); bas2("✕")
    ayar(); x = ayarda("Tarayıcı", dokun=False); gor("ayar"); d("ayarlarda tarayıcı bölümü", x, yz()[:20]); ayarda("Chrome", tam=True); time.sleep(1.5); gor("chrome-secildi"); ana(); y = s("KUCUK Haberleri bul", 30); d("ayardan Chrome'a döndü", any("chrome" in q for q in on()), on())
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
