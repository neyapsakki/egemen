"""1.0.50: telefonun kendi yazısı yeni ses tanımaya geçer: inene kadar eskisi yazar, inince yenisi, dosyası bozulursa yine eskisi. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
var = lambda y: "tamam" in sh("run-as %s ls files/%s" % (PK, y))
def bekle(f, s):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(1)
def yazdir(ad):
    m = ac("1", "Gemini'a sorun"); d(ad + " · mikrofon var", m, dokum())
    if not m: return ""
    sh("logcat -c"); bas(m); bekle(lambda: "geldi" in (kutu() or "").lower(), 25); x = bul("Bitir", 3); x and bas(x); time.sleep(7); gor(ad); y = kutu() or ""; print("SNC not:", ad, "→", y, log("EgemenSes"), flush=True); d(ad + " · yazdı", "geldi" in y.lower() and "telefon" in y.lower(), y); d(ad + " · iki kez yazmadı", y.lower().count("geldi") == 1, y); return y
try:
    sh("settings put global window_animation_scale 0; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); kurulum(); konus("ad.pcm")
    if not bekle(lambda: var("ses-1"), 300): d("ses tanıma inmedi (ortam), deneme yapılamadı", False); bitir_()
    d("yenisi kendiliğinden indi", bekle(lambda: var("ses-2"), 420), sh("run-as %s ls -l files files/ses-2" % PK)); print("SNC not:", sh("run-as %s ls -l files/ses-2" % PK), flush=True)
    yazdir("yeni"); d("yenisi kullanıldı", "ayar.txt" in sh("run-as %s ls files/ses-2" % PK), sh("run-as %s ls files/ses-2" % PK))
    ayar(); x = ayarda("Hep telefonda yaz", dokun=False); gor("ayar"); d("gereksiz ayar satırı kalktı", x and not ayarda("Yabancı adları ikinci kez", 14, dokun=False), yz()[:20])
    sh("run-as %s sh -c 'echo bozuk > files/ses-2/cozucu.onnx'; am force-stop %s" % (PK, PK)); time.sleep(2); hazirla(True); time.sleep(8); yazdir("bozuk dosyada"); y = log("EgemenSes"); print("SNC not: açılan", y, flush=True)
    sh("run-as %s rm -rf files/ses-2" % PK); time.sleep(1); d("silince de yazıyor", yazdir("yenisi yokken"))
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
