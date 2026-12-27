"""1.0.47: olumsuz alarm sözleri, önceden hatırlatma, sayfa özeti, en alta in, beğen, kısa Ayarlar listesi. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
import http.server, threading
P = ["Doğukapı belediyesi bugün yeni ekmek fabrikasının mart ayında açılacağını duyurdu. Açılışa herkes davet edildi.", "Fabrika günde on bin ekmek üretecek ve yüz kişiye iş verecek. Belediye başkanı fabrikanın ekmek fiyatını düşüreceğini söyledi.", "Ekmek fabrikasının temeli geçen yıl belediye meclisinin kararıyla atılmıştı. Yapımı on dört ay sürdü."] + ["Sitemizin %d. bölümünde bahçe bitkilerinin bakımı ve sulama saatleri üzerine kısa notlar bulunuyor." % i for i in range(1, 30)]
Y = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Fabrika</title><body style='font-size:20px'><h1>Ekmek fabrikası açılıyor</h1><button onclick=\"this.textContent='Beğenildi'\">Beğen</button>" + "".join("<p>%s</p>" % p for p in P) + "<p>Sayfanın sonu burası.</p>"
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(self): b = Y.encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 8123), S).serve_forever, daemon=True).start()
def s(m, sn=12): c = soyle(m, sn); time.sleep(1.2); y = " ".join([c or ""] + [q["t"] or q["m"] for q in dokum()]); print("SNC not:", m, "→", y[:260].replace("\n", " / "), flush=True); return y
yz_ = lambda: [q["t"] or q["m"] for q in agac_()]
def bolum(ad):
    for _ in range(14):
        x = next((q for q in agac_() if q["m"].startswith(ad + ", ") or q["t"] == ad), None)
        if x and 250 < x["y"] < 2250: sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.5); return x
        sh("input swipe 540 1700 540 1000 250"); time.sleep(.9)
try:
    sh("echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    y = s("KUCUK Yarın sabah yediye alarm kur"); d("alarm kuruldu", "07:00" in y, y); y = s("Yarın beni uyandırma"); gor("uyandirma"); d("silmeyi soruyor, kurmuyor", "silinsin mi" in y and "Kurayım" not in y, y); bas2("Evet, sil"); time.sleep(1); y = s("Alarmlarım neler"); d("alarm gitti", y.startswith("Kurulu hatırlatma yok"), y)
    y = s("Sabah alarm kurma"); d("kurulu alarm yokken kurmadı", "yok" in y and "Kurayım" not in y, y); y = s("Yarın ikide toplantı var on beş dakika önce hatırlat"); gor("once"); d("önceden hatırlatma", "13:45" in y and "14:00" in y, y)
    y = s("Dişçiden yarım saat önce hatırlat"); d("zamanı soruyor", "zaman" in y.lower(), y); y = s("Yarın dörtte"); gor("birlesti"); d("cevapla birleşti", "15:30" in y, y); y = s("Dişçiyi iptal et"); d("adıyla iptali soruyor", "silinsin mi" in y[-300:], y[-300:]); bas2("Evet, sil"); time.sleep(1); y = s("Toplantıyı dörde al"); gor("kaydi"); d("toplantı dörde alındı, haberi 15:45", "15:45" in y and "(16:00)" in y, y[-300:]); y = s("Bütün hatırlatmaları sil"); bas2("Evet, sil"); time.sleep(1); bas2("✕"); ana()
    sh("am start -a android.intent.action.VIEW -d http://10.0.2.2:8123/a -p com.android.chrome"); time.sleep(7); gor("sayfa")
    y = s("KUCUK Bu sayfayı özetle", 15); gor("ozet"); d("özet sayfanın kendisinden", "abrika" in y and "en önemli cümleler" in y, y); d("özette menü yok", "bölümünde" not in y.split("en önemli")[-1][:900], y); bas2("✕"); y = s("KUCUK Videoyu beğen", 12); gor("begen"); d("beğen düğmesine bastı", "bastım" in y or "Beğenildi" in " ".join(yz_()), y); bas2("✕"); d("sayfada beğenildi", any("Beğenildi" in q for q in yz_()), yz_()[:12])
    y = s("KUCUK En alta in", 20); time.sleep(5); bas2("✕"); time.sleep(1); gor("alt"); d("en alta indi", any("sonu burası" in q for q in yz_()), yz_()[-6:]); y = s("KUCUK En üste çık", 20); time.sleep(5); bas2("✕"); time.sleep(1); gor("ust"); d("en üste çıktı", any("fabrikası açılıyor" in q for q in yz_()), yz_()[:12])
    ana(); y = s("KUCUK Ramazana kaç gün var"); d("ramazan", "8 Şubat 2027" in y, y); y = s("Bugün 300 lira mazot aldım"); gor("masraf"); d("tek soru: tablo açayım mı", "Yeni tablo açıp" in y and "yazayım mı" not in y, y[-300:]); bas2("Evet, aç"); time.sleep(2); y = s("Elektriğe 250 lira ödedim"); d("tablo varken yazayım mı", "250 lira elektrik" in y and "yazayım mı" in y, y[-300:]); bas2("Evet, yaz"); time.sleep(2); y = s("Bu ay ne kadar harcadım"); gor("masraf-yazildi"); d("masraf yazıldı", "550" in y[:160], y[:300])
    y = s("Un siparişleri diye bir not aç"); time.sleep(2); gor("yeninot"); d("adıyla not açıldı", any("Un siparişleri" in q for q in yz_()), yz_()[:15])
    ana(); y = s("KUCUK Bir dakika sonraya alarm kur"); print("SNC not: alarm", y[-160:], flush=True); b = time.time()
    while time.time() - b < 100 and "calServisi" not in sh("dumpsys activity services com.bilgin.egemen.deneme").replace("CalServisi", "calServisi"): time.sleep(3)
    time.sleep(3); gor("caliyor"); y = s("KUCUK Sustur"); gor("sustu"); d("çalarken sustur", "Susturdum" in y or "Kapattım" in y, y[-300:]); time.sleep(2); d("ses kesildi", "CalServisi" not in sh("dumpsys activity services com.bilgin.egemen.deneme"), ""); bas2("✕")
    ana(); yay("--es ayar ayar_hepsi --ez v false"); ayar(); gor("liste"); l = yz_(); d("bölümler kısa liste", sum(1 for q in agac_() if q["m"].endswith(", kapalı")) >= 3, l[:40]); d("Görünüm kapalı", "Renk" not in l, l[:30]); bolum("Görünüm"); gor("acik"); d("Görünüm açıldı", "Renk" in yz_() or any("Koyu" in q for q in yz_()), yz_()[:30]); x = bolum("Sesli cevap"); gor("ikinci"); z = [q for q in agac_() if q["m"].startswith("Sesli cevap, açık")]; d("ikinci açılınca yeri kaymadı", x and z and abs(z[0]["y"] - x["y"]) < 200, (x and x["y"], z and z[0]["y"])); d("yalnız biri açık", sum(1 for q in agac_() if q["m"].endswith(", açık")) == 1, yz_()[:30])
    bolum("Sesli cevap"); gor("kapandi"); d("yeniden kapandı", not any(q["m"].endswith(", açık") for q in agac_()), yz_()[:30]); sh("input swipe 540 1900 540 500 200; input swipe 540 1900 540 500 200"); time.sleep(1.5); gor("son")
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
