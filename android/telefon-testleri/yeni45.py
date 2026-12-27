"""1.0.45: müzik sözleri, saatin söylenişleri, hatırlatma yazısının temizliği, yapay zekâya «aç» demeden söz. /tmp/deneme.apk /tmp/grok.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
kendi = lambda: [q["t"] or q["m"] for q in dokum()]
def s(m, sn=12): c = soyle(m, sn); time.sleep(.8); print("SNC not:", m, "→", (c or "")[:200].replace("\n", " / "), flush=True); return c or ""
yazi_ = lambda: [q["t"] or q["m"] for q in agac_()]
try:
    adb("install", "-r", "/tmp/grok.apk"); sh("am start -W -n com.bilgin.egemen.grok/com.bilgin.egemen.ornekc.YapayActivity --es kip claude --es ad 'Gönder'; sleep 1; am force-stop com.bilgin.egemen.grok"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    for m, z in (("KUCUK Yarın sabah altı için alarm kur", "06:00"), ("Öğleden sonra dörde alarm kur", "16:00"), ("Yarın akşam beşteki toplantımı hatırlat", "17:00"), ("Yarın sabah yediye bir alarm kurabilir misin", "07:00")): y = s(m); d(m, z in y, y)
    d("alarmın yazısı temiz", "kurabilir" not in y.lower(), y); y = s("Hatırlatmalarım neler"); gor("liste"); d("dördü de kurulu", "4 hatırlatma" in y, y)
    y = s("Yarın akşam beşteki toplantımı iptal et"); gor("iptal"); d("iptal sözü yenisini kurmadı", "kuruldu" not in y, y); bas2("✕")
    y = s("KUCUK Arabesk müzik çal", 25); gor("muzik"); d("müzik için aradı", "rabesk" in y or "çal" in y.lower(), y); print("SNC not: önde", sh("dumpsys activity activities | grep -m1 topResumedActivity")[:150], flush=True)
    bas2("✕"); y = s("KUCUK Grok'a merhaba de", 20); time.sleep(1.5); z = yazi_(); gor("merhaba"); d("«merhaba de» gönderdi", any("GİTTİ: Merhaba" in q for q in z), z[:8]); y = s("Grok'a yarın hava nasıl diye sor", 20); time.sleep(1.5); z = yazi_(); d("hava söylemedi, ona sordu", any("GİTTİ: Yarın hava nasıl" in q for q in z), (z[:8], y)); y = s("Grok'a devam et yaz gönder", 20); time.sleep(1.5); z = yazi_(); d("yaz gönder", any("GİTTİ: Devam et" in q for q in z), z[:8])
    y = s("Grok'a selam yaz", 20); time.sleep(1); z = yazi_(); d("yalnız «yaz» denince göndermedi", not any("GİTTİ: Selam" in q for q in z) and any(q == "Selam" for q in z), z[:9])
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
