"""Dağınık alışveriş sözü: öne gelen «bildirimleri aç» sayfası izin verilmeden kapatılır, arama yapılır; ayrı yazılan mağaza adı, baştan alınan söz, çok satanlar. /tmp/deneme.apk /tmp/magaza.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
ekran = lambda: sh("uiautomator dump /sdcard/u.xml >/dev/null; cat /sdcard/u.xml")
acilan = lambda: re.findall(r"https?://[^\s}\"]+", sh("dumpsys activity activities | grep -m6 'dat=http'")) or re.findall(r"dat=(\S+)", adb("logcat", "-d", "-s", "ActivityTaskManager"))[-2:]
try:
    kurulum(); adb("install", "-r", "-t", "/tmp/magaza.apk"); yay("--es ayar sesli --ez v false"); ana(); sh("logcat -c")
    c = soyle("KUCUK Örnek Mağaza'da powerbank ara", 30); time.sleep(1); gor("magaza"); u = ekran(); print("SNC not:", c, log("EgemenOrtu"), flush=True)
    d("öndeki sayfa kapandı", "güncel kalın" not in u, re.findall(r'text="([^"]+)"', u)[:12]); d("izin verilmedi", "İZİN VERİLDİ" not in u); d("aradı", "Sonuç: powerbank" in u or "powerbank" in u, re.findall(r'text="([^"]+)"', u)[:12]); d("cevap doğru", "arandı" in c, c); d("kapatma düğmesi seçildi", any("secilen=" in x and "secilen=-1" not in x for x in log("EgemenOrtu")), log("EgemenOrtu"))
    # tarayıcı ilk açılışta karşılama sayfası gösterir: istenen sayfa gelmediyse «açıldı» denmez
    for m, w in (("Trend yolda bugün popüler olan ürünleri göster bakalım", ("trendyol", "cok-satanlar")), ("Hepsi burada da şey bak iyisi mi sen bana, hepsi burada da en ucuz su ısıtıcı ara", ("hepsiburada", "artanfiyat"))):
        ana(); sh("logcat -c"); c = soyle("KUCUK " + m, 40); time.sleep(1); u = ekran(); a = re.findall(r"dat=(\S+)", adb("logcat", "-d")); print("SNC not:", c, a[:3], log("EgemenGoz")[-3:], flush=True); gor(w[0]); d(w[0] + " adresi", any(w[0] in x for x in a), a[:6]); d(w[0] + ": görmediğine oldu demedi", not ("Welcome" in u and "gelmedi" not in c and "okuyamadım" not in c), c)
except Exception: d("beklenmedik", False, traceback.format_exc()[-400:])
bitir_()
