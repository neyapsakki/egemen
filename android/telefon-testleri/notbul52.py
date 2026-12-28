"""Not alıp günler sonra başka sözle bulmak: konuşur gibi 8 not, 14 soru; ekrandan arama kutusu da. İnternetsiz. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "goz52.py"); k_ = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k_[:k_.rindex("\ntry:\n")], P, "exec"))
NOT = ["Not al dolabın kapı contası elli iki santim beyaz olacak", "Not al değirmenci Orhan'ın verdiği un fiyatı çuvalı sekiz yüz elli lira", "Not al arabanın lastikleri yüz doksan beş altmış beş on beş", "Not al kiracı anahtarı komşuya bırakacak", "Not al internet şifresi dolabın arkasındaki kâğıtta", "Not al makineye üç numara altıgen vida lazım", "Not al salı günü elektrikçi panoya bakacak", "Not al annemin tansiyon ilacı bitmek üzere"]
SOR = [("Dolabın contası kaç santimdi", "elli iki|52"), ("Orhan unu kaça veriyordu", "850|sekiz yüz elli"), ("Un fiyatı neydi", "850|sekiz yüz elli"), ("Araba lastiği hangi ölçüydü", "195|yüz doksan beş"), ("Lastik ölçüsünü söyle", "195|yüz doksan beş"), ("Anahtarı kime bırakacaktı", "komşu"), ("Anahtar kimde", "komşu"), ("İnternet şifresi neredeydi", "dolab"), ("Makineye hangi vida lazımdı", "altıgen"), ("Elektrikçi ne zaman gelecekti", "salı"), ("Panoya kim bakacaktı", "elektrikçi"), ("Notlarımda vida diye ne var", "altıgen"), ("Vidayla ilgili notu aç", "altıgen"), ("Annemin hangi ilacı bitiyordu", "tansiyon")]
try:
    E = ""; sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS")]; yardimci(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    for m in NOT: s("KUCUK " + m)
    d("sekiz not alındı", len(defter()) == 8, [n["baslik"] for n in defter()]); ana(); gec = 0
    for m, ist in SOR:
        y = s("KUCUK " + m, 14 if "notu aç" not in m else 4); y = " ".join(yz()) if "notu aç" in m else "" if y.startswith("CEVAP YOK") else y; o = any(q in y.lower() for q in ist.split("|")); gec += o; print("SNC bul:", "✓" if o else "✗", m, "→", y[:220].replace("\n", " / "), flush=True); gor("bul"); ana()
    for m in ("Dolar kaç lira", "Ekmek kaç kalori", "Yarın hava nasıl", "Mazota ne kadar verdim"): y = s("KUCUK " + m, 14); print("SNC bul: ilgisiz", m, "→", y[:160].replace("\n", " / "), flush=True); d("ilgisiz soruya not gösterilmedi: " + m, "otunuzda" not in y and "otlarınızda:" not in y, y); ana()
    s("KUCUK Fırın bakımı için aldığım notlar", 5); y = " ".join(yz()); print("SNC not: konulu", y[:300], flush=True); gor("konulu"); d("«… için aldığım notlar» tek nota boş cevap vermedi", "fırın bakımı" in y, y[:300]); ana()
    s("KUCUK Lastik hakkında yazdığım notlar", 5); y = " ".join(yz()); gor("konulu2"); d("«lastik hakkında yazdığım notlar» notu açtı", "yüz doksan beş" in y or "195" in y, y[:300]); ana()
    y = s("KUCUK Feneri aç sonra not al", 6); gor("bosnot"); hep_ = cevaplar(); d("«sonra not al»: neyin yazılacağı soruldu", "ne yazacağımı" in y or any("ne yazacağımı" in q for q in hep_), [y, hep_[-12:]]); ana(); d("boş nottan not olmadı", len(defter()) == 8, [n["baslik"] for n in defter()])
    d("sorulan notu buldu (kaçta kaç)", gec >= 13, "%d/%d" % (gec, len(SOR)))
    sh("am force-stop %s" % PK); time.sleep(1); yardimci(); ev(); bas("Her şeyde ara"); time.sleep(1); bas("Klavye", 3, tam=True); yaz("lastik"); time.sleep(1.5); gor("arama"); d("arama kutusu buldu", any("lastik" in q.lower() for q in yz()), yz()[:12])
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
