"""1.0.48: gece on iki, iki saat birden, gün hariç, liste boşaltma, 112 ve numara yazma, alarm sesi sayfası. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
def s(m, sn=12): c = soyle(m, sn); time.sleep(1.2); y = " ".join([c or ""] + [q["t"] or q["m"] for q in dokum()]); print("SNC not:", m, "→", (c or "")[:260].replace("\n", " / "), flush=True); return c or ""
yz_ = lambda: [q["t"] or q["m"] for q in agac_()]
def on(): return " ".join(re.findall(r"topResumedActivity=.*? ([\w.]+/[\w.$]+)", sh("dumpsys activity activities")))
try:
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    y = s("KUCUK Gece on ikide alarm kur"); gor("gece"); d("gece yarısına kurdu", "bu gece saat 00:00" in y, y[:300]); y = s("Yarın sabah altı ve yediye alarm kur"); gor("iki"); d("iki alarm kurdu", "06:00" in y and "07:00" in y, y[:300]); y = s("Pazar hariç her gün altı buçukta uyandır"); gor("haric"); d("pazar hariç", "06:30" in y and "pazar hariç her gün" in y, y[:300])
    y = s("Kaçta kalkacağım"); gor("kalkis"); d("alarmları saydı", "00:00" in y and "07:00" in y, y[:400]); y = s("Bütün alarmları sil"); bas2("Evet, sil"); time.sleep(1); y = s("Alarmlarım neler"); d("alarmlar gitti", y.startswith("Kurulu hatırlatma yok"), y[:200])
    y = s("Yarın sabah ekmek al"); d("hatırlatayım mı", "Kurayım mı" in y, y[-300:]); bas2("Peki"); y = s("Hayır")
    y = s("Alışveriş listesine süt ve yumurta ekle"); d("liste açmayı sordu", "Açıp içine" in y, y); bas2("Evet, aç"); time.sleep(1.5); y = s("Alışveriş listesini temizle"); gor("temizle"); d("silmeden sordu", "silinsin mi" in y, y[-300:]); bas2("Evet, sil"); time.sleep(1); y = s("Alışveriş listesinde ne var"); gor("bos"); d("liste boş", "Süt" not in y[:120] and "süt" not in y[:120], y[:200])
    bas2("✕"); y = s("KUCUK Polisi ara", 8); time.sleep(2); gor("112"); o = on(); d("arama ekranı açıldı, aramadı", "dialer" in o.lower() and any("112" in q for q in yz_()), (o, yz_()[:15])); d("yardımcı kapandı, yeşil düğme görünür", not any("112" in q["t"] for q in dokum()), [q["t"] for q in dokum()][:6]); ana()
    y = s("KUCUK Şu numarayı ara 0532 111 22 33", 8); time.sleep(2); gor("numara"); d("numara yazıldı", any(re.sub(r"\D", "", q).endswith("5321112233") for q in yz_()), yz_()[:15]); ana()
    y = s("KUCUK Alarmın sesini değiştir", 8); time.sleep(2); gor("alarmsesi"); d("alarm sesi sayfası", any("Alarm sesi" in q for q in yz_()), yz_()[:15]); ana()
    sh("am start -W -a android.settings.SETTINGS"); time.sleep(2); sh("am start -a android.settings.WIFI_SETTINGS"); time.sleep(3); o1 = on(); y = s("KUCUK Geri git", 8); time.sleep(2); o2 = on(); gor("gerigit"); d("geri git önceki ekrana döndü", o1 != o2 and "Şu an çalan" not in y, (o1, o2, y[-120:])); ana()
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
