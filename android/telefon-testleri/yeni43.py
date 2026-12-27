"""1.0.43: önceki işi sürdüren eksik söz, sözle «geri al», namaz vakti (internetsiz), deprem (AFAD). /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
kendi = lambda: [q["t"] or q["m"] for q in dokum()]
def s(m, sn=12): c = soyle(m, sn); time.sleep(.8); y = kendi(); print("SNC not:", m, "→", (c or "")[:300].replace("\n", " / "), flush=True); return " ".join([c or ""] + y)
try:
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    y = s("KUCUK Yarın 9'a alarm kur"); d("alarm kuruldu", "09:00" in y, y[-300:]); y = s("8 yap"); gor("devam"); d("«8 yap» sekize aldı", "08:00" in y, y[-300:]); y = s("yok yedi buçuk olsun"); d("«yedi buçuk olsun»", "07:30" in y, y[-300:]); y = s("Hatırlatmalarım neler"); d("tek alarm, yeni saatte", "1 hatırlatma" in y and "07:30" in y, y[-300:])
    y = s("Geri al"); d("arada başka söz olunca eski iş geri alınmaz", "geri alınacak bir iş yok" in y, y[-200:]); y = s("Hatırlatmalarım neler?"); d("alarm duruyor", "07:30" in y.split("geri alınacak")[-1], y[-200:])
    y = s("Alışveriş listesi aç, süt ekle"); y = s("Alışveriş listesine yumurta ekle"); y = s("peynir de"); d("«peynir de» aynı listeye", "Peynir" in y and "lışveriş" in y, y[-300:]); y = s("geri al"); gor("gerial"); d("sözle geri aldı", "Geri aldım" in y, y[-300:]); soyle("KUCUK Alışveriş listesini aç", 12); time.sleep(2.5); gor("liste"); z = [q["t"] or q["m"] for q in agac_()] + kendi(); d("peynir çıktı, yumurta duruyor", any("☐" in q and "umurta" in q and "eynir" not in q for q in z), z[:30]); ana()
    y = s("İftar kaçta?"); d("şehri bir kez sordu", "Hangi şehir" in y, y[-300:]); y = s("Ankara", 20); gor("iftar"); d("iftarı söyledi", "İftar" in y and "telefonda hesaplandı" in y, y[-300:]); y = s("peki yarın"); d("«peki yarın»", "Yarın İftar" in y, y[-300:]); sh("svc wifi disable; svc data disable"); time.sleep(3); y = s("Namaz vakitleri"); gor("namaz"); d("internetsiz bütün vakitler", "İmsak" in y and "Yatsı" in y, y[-400:]); y = s("Deprem mi oldu?"); d("internetsiz deprem: söyledi", "internet gerekiyor" in y, y[-300:]); sh("svc wifi enable; svc data enable"); time.sleep(12)
    y = s("Son depremler", 30); gor("deprem"); print("SNC not: AG", log("EgemenAg")[-3:], flush=True); d("deprem listesi", "(AFAD)" in y, y[-500:]); y = s("Deprem mi oldu?", 30); d("çevreyi de söyledi", "Ankara çevresinde" in y, y[-500:])
    y = s("Hava nasıl", 25); y = s("peki yarın?", 25); d("hava sürdü", "arın" in y and "Open-Meteo" in y, y[-300:])
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
