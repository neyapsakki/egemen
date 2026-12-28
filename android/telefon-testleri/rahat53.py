"""1.0.53: insanın konuştuğu gibi söylenen işler, sebebiyle birlikte. Sanal telefonda sırayla söylenir, sonucuna (cevap, not, ses, fener) bakılır. İnternetsiz iş görür. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "goz52.py"); k_ = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k_[:k_.rindex("\ntry:\n")], P, "exec"))
def soyle(m, bekle=8):      # kart en eski sözleri attığı için sayı yetmez; sözün kendisi ve cevabı aranır
    gun = lambda: [x["m"] for x in dokum() if x["m"].startswith(("Cevap: ", "Siz: "))]
    o = gun(); t = time.time(); yay("--es soz " + base64.b64encode(m.encode()).decode())
    while time.time() - t < bekle:
        g = gun()
        if g != o and g and g[-1].startswith("Cevap: ") and "Siz: " + m.replace("KUCUK ", "")[:30] in " | ".join(g[-4:]): return g[-1][7:]
        time.sleep(.15)
    return "CEVAP YOK " + str(gun()[-6:])
def govde(): return " | ".join(n["baslik"] + " " + json.dumps(n, ensure_ascii=False) for n in defter())
SOZ = [("Yarın sekiz gibi dişçiyi hatırlat", "08:00"), ("Beni akşam on gibi bir dürt, kapıyı kilitleyeceğim", "22:00"), ("Ya kardeşim yarın sabah yedide beni bir uyandır, bak unutma ha", "07:00"), ("Yarın sabah için alarm kur, altı buçuk olsun", "06:30"), ("On dakikaya kadar bana haber ver, ocakta yemek var", "ocakta yemek var"),
       ("Bana şunu not al, un fiyatı dokuz yüz lira olmuş", "not aldım"), ("Şunu bir kenara yaz, anahtar komşuda kaldı", "not aldım"), ("Evde yumurta kalmamış, alışveriş listesine yaz", "yumurta"), ("Evet", ""), ("Süt, ekmek, bir de çay yaz listeye", "süt"), ("Yumurtayı aldım, onu çiz listeden", "yumurta"), ("Listede ne vardı, bir okusana", "ekmek"),
       ("Telefonun sesi çok yüksek, kıs biraz", "ses"), ("Feneri yak, karanlık burası", "fener"), ("Lamba açık kalmış, kapat onu", "fener"), ("Bin iki yüzü altı kişiye böl", "200"), ("Yüzde yirmi indirimle bin beş yüz lira kaça gelir", "1.200"), ("Bugün ayın kaçıydı, çek yazacağım", "aralık"), ("Bugün ne yapacaktım ben", ""), ("Yarınki alarmı iptal et, gitmeyeceğim", ""), ("Kıyma alınacak bir kilo, listeye atıver", "kıyma"), ("Orhan'ı arar mısın bir, sesini duyayım", ""), ("Masrafa otuz lira simit yaz", "masraf"), ("Bugün en fazla kaç derece olur", ""), ("Bana bir fıkra anlat, canım sıkkın", "demiş"), ("Her sabah tansiyon ölçeceğim, sekizde bana haber ver", "08:00"),
       ("Bana gübre almayı hatırlat", ""), ("Yarın on gibi", "10:00: «gübre"), ("Bana bidonu almayı hatırlat", ""), ("Gece on iki", "00:00: «bidonu"), ("Yarım saat sonra çamaşırı asacağım, haber ver", "çamaşırı asacağım"), ("Karpuz al, limon al, listeye yaz bunları", "karpuz")]
try:
    E = ""; sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "CAMERA")]; yardimci(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana(); iyi = 0
    for m, ist in SOZ:
        y = s("KUCUK " + m, 9); o = not y.startswith("CEVAP YOK") and ist in y.lower(); iyi += o; d("söz: " + m, o, y); gor("rahat"); time.sleep(.6)
    g = govde().lower(); d("yumurta listeye girdi, sonra çıktı", "süt" in g and "ekmek" in g and "yumurta" not in g, g[:600]); d("notlar duruyor", "un fiyatı" in g and "anahtar komşuda" in g, g[:600]); d("«Evd» adında birine mesaj sorulmadı", not any("Evd" in x for x in cevaplar()), "")
    yay("--es soz " + base64.b64encode("KUCUK Sabahki alarmı kapat, tatil yarın".encode()).decode()); time.sleep(4); gor("alarmkapat"); q_ = [x["m"] or x["t"] for x in dokum()]; d("alarm denince yalnız alarmlar soruldu", any("06:30 «Alarm»" in x for x in q_) and any("«Uyanma vakti»" in x for x in q_) and not any(x.startswith("yarın 08:00") for x in q_), q_[-9:]); bas2("Vazgeç"); time.sleep(1)
    s("KUCUK Üçte çocuğu okuldan alacağım, hatırlat", 9); yz_ = [x["m"] or x["t"] for x in dokum()]; d("gündüz düğmesi var", any("Gündüz 15:00" in q for q in yz_), yz_[-8:]); bas2("Gündüz 15:00 olsun"); time.sleep(1.5); gor("gunduz"); d("gündüze alındı", "15:00" in (cevaplar() or [""])[-1], cevaplar()[-2:])
    sh("am force-stop %s" % PK); time.sleep(1); yardimci(); ev(); bas("Hatırlatmalar"); time.sleep(1.5); gor("hatirlatmalar"); y = " ".join(yz()); d("hatırlatmalar sayfasında saatler doğru", "08:00" in y and "22:00" in y, y[:500])
    t_ = [x.split("EgemenSoz: ", 1)[1] for x in adb("logcat", "-d", "-s", "EgemenSoz").splitlines() if "EgemenSoz: " in x]; print("SNC not: süre", t_, flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
