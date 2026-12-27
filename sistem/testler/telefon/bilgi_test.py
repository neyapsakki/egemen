"""Bilgi sorusuna Vikipedi'den cümle; tutarı boş kalmış masraf satırlarını doldurma. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def s(ad, m, *v, sn_=15): c = soyle(m, sn_); gor(re.sub(r"\W+", "-", ad)); d(ad, any(x.lower() in c.lower() for x in v), c); return c
def dokun(ad):
    q = next((q for q in dokum() if (q["t"] or q["m"]) == ad), None)
    if q: sh("input tap %d %d" % (q["x"], q["y"])); time.sleep(2)
    return q
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; setprop persist.sys.timezone Europe/Istanbul"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS; pm grant %s android.permission.READ_CONTACTS" % (PK, PK, PK)); yardimci(); time.sleep(5)
    for m, *v in (("Everest kaç metre?", "8.84"), ("Ağrı Dağı'nın yüksekliği ne kadar?", "5.1"), ("Türkiye'nin başkenti neresi?", "Ankara"), ("İstanbul ne zaman fethedildi?", "1453", "yapamıyorum"), ("Atatürk ne zaman doğdu?", "1881"), ("Telefonu kim icat etti?", "Bell", "yapamıyorum"), ("Kapadokya nerede?", "bölge", "Nevşehir"), ("Kızılırmak kaç kilometre?", "1.355", "1355", "1.1"), ("Fransa'nın başkenti neresi?", "Paris"), ("Türkiye Cumhuriyeti ne zaman kuruldu?", "1923", "yapamıyorum"), ("Van Gölü'nün derinliği ne kadar?", "derin", "yapamıyorum"), ("İzmir'in nüfusu kaç?", "nüfus"), ("Tuz Gölü nerede?", "Anadolu", "yapamıyorum"), ("Fatih Sultan Mehmet ne zaman öldü?", "1481", "yapamıyorum"), ("Dünya'nın çevresi ne kadar?", "yapamıyorum"), ("Ampulü kim icat etti?", "Edison", "Swan", "yapamıyorum"), ("Nil Nehri kaç kilometre?", "6650", "6.6", "yapamıyorum"), ("Tuna Nehri'nin uzunluğu ne kadar?", "2.8", "yapamıyorum"), ("Japonya'nın başkenti neresi?", "Tokyo", "yapamıyorum"), ("Titanik ne zaman battı?", "1912", "yapamıyorum")): s(m, m, *v); time.sleep(3)
    s("uydurmaz", "Hamur neden ekşir?", "yapamıyorum")
    # konuşur gibi hatırlatma
    s("düzeltme", "Yarın yedide, yok pardon sekizde dişçiyi hatırlat.", "yarın saat 08:00: «Dişçi»"); s("sekiz gibi", "Yarın dokuz gibi kargoyu hatırlat.", "yarın saat 09:00"); s("iki saat", "Yarın sekizde ve akşam altıda ilacımı hatırlat.", "yarın saat 08:00"); d("ikincisi de kuruldu", "yarın saat 18:00" in cevaplar()[-1] and cevaplar()[-1].startswith("2 hatırlatma"), cevaplar()[-1:]); gor("iki-saat"); s("bir buçuk saat", "Bir buçuk saat sonra fırına bak diye hatırlat.", "Kurdum")
    # eski sürümden kalma, tutarı yazıyla yazılmış satır
    s("tablo aç", "Masraf ekle simit yirmi lira.", "tablo yok", "ekle"); s("evet", "Evet.", "ekledim")
    s("iki masraf", "Markete iki yüz elli kasaba dört yüz verdim masrafa yaz.", "250", "400"); soyle("Masraflarım ne kadar?", 8); d("ikisi de toplandı", any("Toplam 670 TL" in x for x in cevaplar()), cevaplar()[-2:]); s("tutarsız", "Masraf tablosuna Elektrikçi geldi ekle.", "ekledim"); s("toplam", "Masraflarım ne kadar?", "670 TL", "tutarı boş"); time.sleep(1); l = cevaplar(); d("toplam söylendi", any("Toplam 670 TL" in x for x in l), l[-3:]); d("boş tutar söylendi", any("tutarı boş" in x for x in [q["t"] or q["m"] for q in dokum()]), l[-3:]); gor("bos-tutar")
    yay("--es soz " + base64.b64encode("Kapat".encode()).decode()); time.sleep(2)
    # anlaşılmayan sözler Ayarlar'da, paylaşılabilir
    sh("am start -n %s/com.bilgin.egemen.ekran.AyarActivity" % PK); time.sleep(5); w = bul("Wait", 1); w and sh("input tap %d %d" % tuple(w[:2])) if isinstance(w, (list, tuple)) else None; time.sleep(1)
    for i in range(18):
        if bul("Anlamadığım sözler", 1): break
        sh("input swipe 540 1700 540 900 300"); time.sleep(.8)
    x = bul("Anlamadığım sözler", 2); gor("anlamadiklari"); d("anlamadıkları listede", x, x)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-6000:][:3000]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC not: ağ", [l.split("EgemenAg:")[-1][:110] for l in adb("logcat", "-d", "-s", "EgemenAg").splitlines()][-26:], flush=True)
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
