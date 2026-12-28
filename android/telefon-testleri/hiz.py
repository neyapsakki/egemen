"""1.0.43: «Grok'u aç, merhaba yaz, gönder» kaç saniye sürüyor (uygulama kapalıyken ve açıkken). Önce/sonra karşılaştırması. /tmp/deneme.apk /tmp/grok.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
kendi = lambda: [q["t"] or q["m"] for q in dokum()]; yazi_ = lambda: [q["t"] or q["m"] for q in agac_()]
G = "com.bilgin.egemen.grok/com.bilgin.egemen.ornekc.YapayActivity"
def sure():
    o = {}
    for x in re.finditer(r"(\d+):(\d+):(\d+\.\d+).*?EgemenSure.*?SURE (\w+)", sh("logcat -d -s EgemenSure")): o.setdefault(x[4], int(x[1]) * 3600 + int(x[2]) * 60 + float(x[3]))
    return o
def kendisi(soguk):      # uygulamanın kendi açılışı: makinenin hızı
    ana(); soguk and (sh("am kill com.bilgin.egemen.grok"), time.sleep(1)); m = re.search(r"TotalTime: (\d+)", sh("am start -W -n %s" % G)); return int(m[1]) / 1000 if m else None
def tur(ad, soguk):
    ref = kendisi(soguk)
    sh("am start -W -n %s --es kip claude --es ad 'Gönder'" % G); time.sleep(1.5); ana()
    if soguk: sh("am kill com.bilgin.egemen.grok"); time.sleep(1)
    sh("logcat -c"); soyle("KUCUK Grok'u aç, merhaba yaz, gönder", 25)
    for _ in range(20):
        if "soruldu" in sure(): break
        time.sleep(.5)
    time.sleep(1.2); bas2("Evet, yap")
    for _ in range(12):
        if "gonderildi" in sure(): break
        time.sleep(.5)
    s = sure(); z = yazi_(); y = kendi(); f = lambda a, b: round(s[b] - s[a], 2) if a in s and b in s else None
    print("SNC not:", ad, "kendi acilisi", ref, "acilma", f("soz", "acildi"), "yazma", f("acildi", "yazildi"), "dugme", f("yazildi", "soruldu"), "| sorana kadar", f("soz", "soruldu"), "| onaydan sonra", f("onay", "gonderildi"), flush=True)
    d(ad + ": gönderdi", any("GİTTİ: Merhaba" in q for q in z) and sum("GİTTİ" in q for q in z) >= 1, z[:8]); d(ad + ": gönderdim dedi", any("Gönderdim" in q for q in y), y[-5:]); bas2("✕"); return f("soz", "soruldu") and f("soz", "soruldu"), f("onay", "gonderildi"), ref
try:
    adb("install", "-r", "/tmp/grok.apk"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar yz_sormadan --ez v false"); yay("--es ayar beyin --ez v false"); a = []; b = []
    for i in range(4): a.append(tur("acik %d" % i, False))
    for i in range(4): b.append(tur("kapali %d" % i, True))
    for ad, l in (("uygulama açıkken", a), ("uygulama kapalıyken", b)): t = sorted(x[0] for x in l if x[0]); u = sorted(x[1] for x in l if x[1]); r_ = sorted(x[2] for x in l if x[2]); print("SNC not: ORTANCA", ad, "uygulamanın kendi açılışı", r_ and r_[len(r_) // 2]); print("SNC not: ORTANCA", ad, "sorana kadar", t and t[len(t) // 2], "| onaydan sonra", u and u[len(u) // 2], flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()



