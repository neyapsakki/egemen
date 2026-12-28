"""1.0.40: kargo bildirimi ve «kargom nerede», tabloda kurala göre renk, söz bitişi. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
try:
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar sohbet --ez v false"); ana(); sh("logcat -c")
    c = soyle("KUCUK Kargom nerede?", 10); d("kapalıyken nereden açılacağını söyledi", "Ayarlar" in c, c); bas2("✕"); ayar(); x = ayarda("Kargo bildirimlerini izle"); d("ayar bulundu", x); gor("ayar"); ana()
    bildirim("k1", "Siparisiniz kargoya verildi", "12345678901 numarali gonderi yola cikti"); bildirim("k2", "Kargo bedava", "Bugun tum urunlerde kargo ucretsiz, hemen al"); c = soyle("KUCUK Kargom nerede?", 10); gor("kargo"); d("son hâli söyledi", "yola çıkmış" in c and c.count(":") <= 2, c)
    bildirim("k3", "Dagitima cikti", "12345678901 numarali kargo bugun adresinize gelecek"); c = soyle("kargo geldi mi", 10); d("dağıtıma çıkınca değişti", "dağıtıma" in c and "yola" not in c, c); bas2("✕")
    # ---- tablo: 500'den büyükse kırmızı
    sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); sayfa("Tablolar", tam=True); sayfa("Yeni tablo", tam=True); time.sleep(1); sayfa("Boş tablo", tam=True); time.sleep(2)
    for m in ("250", "700", "900"): sh("input text " + m); time.sleep(.6); sh("input keyevent 66"); time.sleep(.8)
    for _ in range(4): sh("input keyevent 19"); time.sleep(.2)
    sh("input keycombination 59 20"); sh("input keycombination 59 20"); time.sleep(.8); gor("secim"); sayfa("Satır ve sütun", tam=True); time.sleep(1); x = sayfa("Kurala göre renklendir", tam=True)
    if not x: sh("input swipe 540 1900 540 900 300"); time.sleep(1); x = sayfa("Kurala göre renklendir", tam=True)
    d("renk kuralı menüde", x); time.sleep(1); gor("kural"); sayfa("Renklendir", tam=True); y = yz(); d("boşken uyardı", any("Bir sayı" in q for q in y), y[-10:]); sayfa("Değer", tam=True); time.sleep(1); sh("input text 500"); time.sleep(.5); sh("input keyevent 4"); time.sleep(1); gor("kural2"); sayfa("Renklendir", tam=True); time.sleep(1.5); gor("renkli")
    try:
        from PIL import Image; f = sorted(q for q in os.listdir(O) if "renkli" in q)[-1]; im = Image.open(O + "/" + f).convert("RGB"); n = sum(1 for q in im.getdata() if q == (255, 199, 206)); d("iki kutu kırmızı", n > 8000, n)
    except ImportError: print("SNC not: PIL yok, resme bak", flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
