"""1.0.42: «Claude'u aç, merhaba yaz, gönder»: kart yazı kutusunu örtmüyor; gönder düğmesi adıyla, adı yoksa yeriyle bulunuyor; bulunamazsa kullanıcının bastığı yer öğreniliyor. /tmp/deneme.apk /tmp/grok.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
yazi_ = lambda: [q["t"] or q["m"] for q in agac_()]
kendi = lambda: [q["t"] or q["m"] for q in dokum()]
G = "com.bilgin.egemen.grok/com.bilgin.egemen.ornekc.YapayActivity"
def ac(ad): sh("am force-stop com.bilgin.egemen.grok; am start -W -n %s --es kip claude --es ad '%s'" % (G, ad)); time.sleep(2.5); ana()
def kart(): m = re.search(r"EgemenKart.*?frame=\[(\d+),(\d+)\]\[(\d+),(\d+)\]", sh("dumpsys window windows").replace("\n", " ")); return [int(x) for x in m.groups()] if m else None
def dene(ad, no):
    ac(ad); sh("logcat -c"); c = soyle("KUCUK Grok'u aç, merhaba yaz, gönder", 25); time.sleep(4); y = kendi(); z = yazi_(); gor("sor" + no); k = next((q for q in agac_() if q["yaz"]), None); kt = kart(); print("SNC not:", ad, "|", c, "| kart", kt, "| kutu", k and (k["ust"], k["y"]), "|", log("EgemenGonder")[-3:], flush=True); return y, z, k, kt
try:
    adb("install", "-r", "/tmp/grok.apk"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar yz_sormadan --ez v false"); yay("--es ayar beyin --ez v false")
    y, z, k, kt = dene("Gönder", "1"); d("adlı düğme: sordu", any("Göndereyim mi" in q for q in y), y[-6:]); d("sormadan göndermedi", not any("GİTTİ" in q for q in z), z[:8]); d("kart kutuyu örtmüyor", k and kt and kt[3] <= k["ust"] + 30, (kt, k)); bas2("Evet, yap"); time.sleep(3); z = yazi_(); y = kendi(); gor("gitti1"); d("gönderdi", any("GİTTİ: merhaba" in q.lower().replace("gi̇tti̇", "gitti") or "GİTTİ: Merhaba" in q for q in z), z[:8]); d("gönderdim dedi", any("Gönderdim" in q for q in y), y[-5:]); bas2("✕")
    y, z, k, kt = dene("", "2"); d("adsız düğme: yerinden bulup sordu", any("Basayım mı" in q for q in y), y[-6:]); yay("--es soz " + base64.b64encode("Gönder".encode()).decode()); time.sleep(3); z = yazi_(); gor("gitti2"); d("doğru düğmeye bastı", any("GİTTİ: Merhaba" in q for q in z) and not any("SES" in q for q in z), z[:8]); bas2("✕")
    y, z, k, kt = dene("Dikte tamam", "3"); d("yabancı adda uydurmadı, siz basın dedi", any("Siz basın" in q for q in y), y[-5:]); x = next((q for q in agac_() if q["m"] == "Dikte tamam"), None); print("SNC not: yer", x, flush=True); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(4); y = kendi(); gor("ogrendi"); d("yerini öğrendi", any("yerini öğrendim" in q for q in y), y[-6:]); bas2("✕")
    y, z, k, kt = dene("Dikte tamam", "4"); d("ikincide kendisi buldu", any("Göndereyim mi" in q for q in y), y[-6:]); bas2("Evet, yap"); time.sleep(3); z = yazi_(); d("öğrendiği yerden gönderdi", any("GİTTİ: Merhaba" in q for q in z), z[:8]); bas2("✕")
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
