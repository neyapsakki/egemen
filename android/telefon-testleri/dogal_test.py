"""Doğal ses: ayarlardan iner, üç ses seçilir, asistanın cevabını okur; susturunca kesilir. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
try:
    kurulum(); ayar(); x = ayarda("Doğal Türkçe ses"); gor("indir"); d("indirme satırı", x); t = insin("Kapalıyken telefonun kendi sesi", 600); d("indi", t, durum()); print("SNC not: %.0f sn'de indi" % (t or 0), flush=True)
    ayarda("8 numara"); gor("sesler"); time.sleep(25); l = log("EgemenSes"); print("SNC not:", l, flush=True); d("seçince örnek okudu", any("sn ses" in x for x in l), l); d("üretim hatası yok", not any("üretilemedi" in x or "çalınamadı" in x for x in l), l); ayarda("10 numara"); time.sleep(15); ayarda("Hızlı", tam=True); time.sleep(10)
    yay("--es ayar sesli --ez v true"); ana(); sh("logcat -c"); c = soyle("KUCUK Saat kaç"); b = time.time(); r = bekle(lambda: log("EgemenSes"), 40); print("SNC not:", c, r, "%.1f sn" % (time.time() - b), flush=True); d("cevabı doğal ses okudu", r and any("sn ses" in x for x in r), r)
    sh("logcat -c"); soyle("KUCUK Neler yapabilirsin"); time.sleep(8); bas2(ACIK); bas2("Asistanı kapat"); time.sleep(2); n = len(log("EgemenSes")); time.sleep(6); m = len(log("EgemenSes")); d("kapatınca okuma durdu", m - n <= 1, (n, m, log("EgemenSes")[-4:])); time.sleep(3); d("sonra yeni ses üretmedi", len(log("EgemenSes")) == m)
    print("SNC not: bellek", bellek(), flush=True); ayar(); ayarda("Doğal ses", tam=True); time.sleep(1); d("kapatınca seçenekler gitti", not any("Hangi ses" in x for x in yz()), yz()[-20:]); gor("kapali")
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
bitir_()
