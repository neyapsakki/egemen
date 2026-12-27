"""1.0.41: araştırmada bulunan cümlelerden telefondaki beyin kısa cevap yazıyor mu. Gerçek internet, küçük beyin. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
S = ["Güneş paneli kaç derece eğimle kurulur", "Asenkron motorda kalkış akımı kaç kat olur", "Paslanmaz çelik neden paslanmaz", "Buzdolabı kaç derecede olmalı", "Hamur neden ekşir", "Isı pompası kışın çalışır mı", "Rulman ömrü nasıl hesaplanır", "Lifepo4 batarya kaç yıl dayanır"]
try:
    sh("echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS")
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ayar(); ayarda("Küçük sohbet beyni"); t = insin("Hazır işlere uymayan", 1500); d("beyin indi", t, durum()); ana(); kisa = 0
    for i, m in enumerate(S):
        n = len(cev()); yay("--es soz " + base64.b64encode(("KUCUK " + m + " araştır").encode()).decode()); b = time.time(); bekle(lambda: any("•" in x for x in cev()[n:]) or any("çıkaramadım" in x for x in cev()[n:]), 60); t1 = time.time() - b; bekle(lambda: any(x.replace("Cevap: ", "").startswith("Kısaca") or "Kısa bir cevap" in x or "uygun bir bilgi" in x for x in cev()[n:]), 90); t2 = time.time() - b
        y = cev()[n:]; k = [x for x in y if "Kısaca" in x]; kisa += bool(k); print("SNC not: %s · cümleler %.0f sn, kısa cevap %.0f sn → %s" % (m, t1, t2, " || ".join(y).replace("\n", " / ")[:1500]), log("EgemenSohbet")[-2:], flush=True); gor("ozet%d" % i); bas2("✕"); ana(); time.sleep(2)
    d("sekizde en az yedisinde kısa cevap", kisa >= 7, kisa)
except Exception: d("beklenmedik", False, traceback.format_exc()[-500:])
bitir_()
