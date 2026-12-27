"""1.0.40: beni izle (işi öğretme ve yaptırma), kapatmayı öğrenme, düzeltmeyi hatırlama, sözlüğe elle düzeltmeden ad girmesi. /tmp/deneme.apk /tmp/magaza.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
M = "com.bilgin.egemen.magaza"; MA = M + "/com.bilgin.egemen.ornekc.MagazaActivity"
# uiautomator ekran yardımcısını o an kapatır, öğretme yarıda kalır: ekran Egemen'in kendi gözünden okunur
yazi_ = lambda: [q["t"] or q["m"] for q in agac_()]
def yer(m):
    x = next((q for q in agac_() if m in q["t"] or m in q["m"]), None); return x and (x["x"], x["y"])
def dok(m, bek=1.8): x = yer(m); x and sh("input tap %d %d" % x); time.sleep(bek); return x
kendi = lambda: [q["t"] or q["m"] for q in dokum()]
def temiz(): sh("am force-stop " + M); ana(); sh("logcat -c")
try:
    kurulum(); adb("install", "-r", "-t", "/tmp/magaza.apk"); yay("--es ayar sesli --ez v false"); yay("--es ayar sohbet --ez v false"); ana(); sh("logcat -c")
    # ---- 1) işi öğret: aç, kapat, ara
    sh("am start -W -n %s --es onde yok" % MA); time.sleep(2); temiz()
    c = soyle("KUCUK Beni izle, mağaza araması", 8); time.sleep(4); y = kendi(); print("SNC not:", c, y[-6:], flush=True); d("izleme çubuğu çıktı", any("izliyorum" in x for x in y), y)
    sh("monkey -p %s -c android.intent.category.LAUNCHER 1" % M); time.sleep(3); gor("izle1"); sh("input tap 1000 206"); time.sleep(2); d("dokunuş uygulamaya geçti", "Vitrin" in yazi_(), yazi_()[:8])
    dok("Marka, ürün"); sh("input tap 540 295"); time.sleep(2.5); sh("input text powerbank"); time.sleep(1.5); gor("izle2"); sh("input keyevent 66"); time.sleep(1.5); print("SNC not:", kendi()[-6:], yazi_()[:6], flush=True)
    bas2("Bitti"); time.sleep(2.5); y = kendi(); gor("bitti"); print("SNC not:", y[-14:], flush=True); d("adımları gördü", any("Şunları gördüm" in x and "powerbank" in x for x in y), y[-10:]); bas2("Her seferinde ben söyleyeyim"); time.sleep(1.5); c = (cev() or [""])[-1]; d("işi öğrendi", "öğrendim" in c, c)
    # ---- 2) yaptır: başka sözle aranır
    temiz(); c = soyle("KUCUK Mağaza araması: tencere", 45); time.sleep(2); y = yazi_(); gor("yaptir"); print("SNC not:", c, log("EgemenBeceri")[-6:], flush=True); d("öğrendiği işi yaptı", any("Sonuç: tencere" in x for x in y) and "tamam" in c, [c, y[:8]]); d("izin vermedi", not any("İZİN" in x for x in y))
    # ---- 3) tanınmayan reklam: önce takılır, kullanıcı kapatınca öğrenir, sonra kendisi kapatır
    sh("am start -W -n %s --es onde tuhaf" % MA); time.sleep(2); temiz(); c = soyle("KUCUK Örnek Mağaza'da defter ara", 45); time.sleep(1.5); print("SNC not:", c, log("EgemenOrtu")[-3:], flush=True); y = yazi_(); d("yanlış düğmeye basmadı", not any("İZİN" in x for x in y), y[:14]); gor("tuhaf")
    if yer("Alışverişe dön"): dok("Alışverişe dön", 3); y = kendi(); d("kapatmayı öğrendi", any("kapatmayı öğrendim" in x for x in y), [y[-6:], log("EgemenOgren")]); d("dokunuş geçti", "Vitrin" in yazi_(), yazi_()[:6])
    else: d("reklam ekranda kaldı", False, yazi_()[:10])
    temiz(); c = soyle("KUCUK Örnek Mağaza'da defter ara", 45); time.sleep(1.5); y = yazi_(); gor("tuhaf2"); print("SNC not:", c, log("EgemenOrtu")[-4:], flush=True); d("ikincide kendisi kapattı ve aradı", any("Sonuç: defter" in x or x == "defter" for x in y) and not any("İZİN" in x for x in y), [c, y[:8]])
    # ---- 4) düzeltme: aynı söz yeniden söylenince doğrusu yapılır
    ana(); c1 = soyle("KUCUK şu gıcır işi hallet", 25); c2 = soyle("Öyle demedim, feneri aç", 15); print("SNC not:", c1, "/", c2, log("EgemenOgren")[-2:], flush=True); bas2("✕"); time.sleep(1); c3 = soyle("KUCUK şu gıcır işi hallet", 15); d("düzeltmeyi hatırladı", "ener" in c3 and "ener" in c2, [c2, c3])
    c1 = soyle("KUCUK pırıltıyı uçur bakalım", 25); c2 = soyle("Öyle demedim", 12); d("doğrusunu sordu", "Ne yapmamı" in c2, c2); c3 = soyle("saat kaç", 12); c4 = soyle("KUCUK pırıltıyı uçur bakalım", 12); d("sonradan söylenen doğrusu öğrenildi", "aat" in c4, [c3, c4])
    # ---- not: bağ, etiket, dış klavye
    bas2("✕"); time.sleep(1); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); sayfa("Yeni not", tam=True); time.sleep(1.5); sh("input text Birinci"); sh("input keyevent 66"); time.sleep(1); sh("input text '#ev%sboyasi'"); time.sleep(1.5); sh("input keyevent 111"); time.sleep(.8); sh("input keyevent 111"); time.sleep(1.5); gor("etiket"); y = yz(); d("etiket düğmesi çıktı, Esc notu kapattı", "#ev" in y, y[:14])
    sh("input keycombination 113 42"); time.sleep(2); sh("input text Ikinci"); sh("input keyevent 66"); time.sleep(1); sh("input text 'bak%s>>'"); time.sleep(2.5); gor("bagsec"); y = yz(); d("nota bağla sayfası açıldı", any("Hangi nota" in x for x in y), y[-8:]); sayfa("Birinci", tam=True); time.sleep(2); gor("bag"); y = yz(); d("bağ yazıldı", any("↗Birinci" in x for x in y), y)
    x = next((q for q in agac_() if "↗Birinci" in q["m"] + q["t"]), None); print("SNC not: bağ yeri", x, flush=True); sh("input tap 235 %d" % (x["ust"] + (30 if x["t"].startswith("bak") else 104) if x else 601)); time.sleep(2); gor("bagla-git"); y = yz(); d("bağa dokununca o not açıldı", any(x.startswith("Birinci\n#ev") for x in y), y); ana()
    # ---- 5) ayarlarda görünür ve silinir
    ayar(); x = ayarda("Ezberlediği işler", dokun=False); y = yz(); gor("ayar"); d("ayarlarda duruyor", any("Ezberlediği işler: 1" in q for q in y) and any("Düzelttiğiniz sözler: 2" in q for q in y), [q for q in y if "zber" in q or "üzelt" in q or "Kapatmayı" in q])
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
