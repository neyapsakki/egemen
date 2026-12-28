"""1.0.44: yapay zekâ uygulamasında «gönder» deyince sormadan gönderir; kutuda eski yazı varsa ya da ayar kapalıysa sorar. Alarm sorusu alarm kurmaz. /tmp/deneme.apk /tmp/grok.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
kendi = lambda: [q["t"] or q["m"] for q in dokum()]; yazi_ = lambda: [q["t"] or q["m"] for q in agac_()]
G = "com.bilgin.egemen.grok/com.bilgin.egemen.ornekc.YapayActivity"
def ac(ad): sh("am force-stop com.bilgin.egemen.grok; am start -W -n %s --es kip claude --es ad '%s'" % (G, ad)); time.sleep(2.5); ana()
def s(m, sn=12): c = soyle(m, sn); time.sleep(.8); y = kendi(); print("SNC not:", m, "→", (c or "")[:200].replace("\n", " / "), flush=True); return " ".join([c or ""] + y)
try:
    adb("install", "-r", "/tmp/grok.apk"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false")
    ac("Gönder"); y = s("KUCUK Grok'u aç, merhaba yaz, gönder", 20); time.sleep(1.5); z = yazi_(); gor("sormadan"); d("sormadan gönderdi", any("GİTTİ: Merhaba" in q for q in z), z[:8]); d("onay sorusu çıkmadı", "Göndereyim mi" not in y and "Gönderdim" in " ".join(kendi()), kendi()[-6:]); bas2("✕")
    ac(""); y = s("KUCUK Grok'u aç, selam yaz, gönder", 20); time.sleep(1); y = " ".join(kendi()); z = yazi_(); d("adsız düğmede ilk sefer sordu", "Basayım mı" in y and not any("GİTTİ" in q for q in z), y[-200:]); bas2("Evet, yap"); time.sleep(3); z = yazi_(); d("onayla gitti", any("GİTTİ: Selam" in q for q in z), z[:8]); bas2("✕")
    ac(""); y = s("KUCUK Grok'u aç, günaydın yaz, gönder", 20); time.sleep(1.5); z = yazi_(); gor("ogrendi"); d("ikincide sormadan gitti", any("GİTTİ: Günaydın" in q for q in z), (z[:8], kendi()[-5:])); bas2("✕")
    ac("Gönder"); sh("am force-stop com.bilgin.egemen.grok; am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -n com.bilgin.egemen.grok/com.bilgin.egemen.ornekc.Ac2"); time.sleep(2.5); ana()      # gerçek hayattaki gibi simgesinden açılır; yoksa her «aç» yeni, boş sayfa getirir
    y = s("KUCUK Grok'u aç, eski yazı yaz", 20); time.sleep(1); bas2("✕")
    d("eski yazı kutuda hazır", any("ski yazı" in q for q in yazi_()), yazi_()[:8]); y = s("KUCUK Grok'u aç, merhaba yaz, gönder", 20); time.sleep(1); y = " ".join(kendi()); z = yazi_(); gor("eski"); d("kutuda eski yazı varken sordu", "Göndereyim mi" in y and not any("GİTTİ" in q for q in z), (y[-200:], z[:8])); bas2("Hayır"); bas2("✕")
    yay("--es ayar yz_sormadan --ez v false"); ac("Gönder"); y = s("KUCUK Grok'u aç, merhaba yaz, gönder", 20); time.sleep(1); y = " ".join(kendi()); d("ayar kapalıyken sordu", "Göndereyim mi" in y, y[-200:]); bas2("Hayır"); bas2("✕"); ana()
    y = s("KUCUK Yarın sabah hangi alarmlar kurulu"); d("soru alarm kurmadı", "kurulu hatırlatma yok" in y.lower() or "hatırlatma yok" in y.lower(), y[-200:]); y = s("Yarın yedide alarm kur"); y = s("Yarın için alarm kurdum mu"); d("kurulu alarmı söyledi", "1 hatırlatma" in y and "07:00" in y, y[-250:])
    y = s("İzmir için hava durumuna bak", 25); d("İzmir'in havası", "İzmir" in y.split("bak")[-1], y[-250:]); y = s("Euro kuru nedir", 25); d("döviz", "euro" in y.split("nedir")[-1].lower(), y[-250:])
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
