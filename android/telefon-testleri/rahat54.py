"""1.0.54: ezan vaktine göre hatırlatma, işin saati ile haberin saati ayrı söz, söz anlama dosyası inmişken rahat söz. Sanal telefonda sırayla söylenir, cevabına ve resmine bakılır. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rahat53.py"); k_ = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k_[:k_.rindex("\ntry:\n")], P, "exec"))
ONCE = [("Akşam ezanında haber ver bana, iftarlık alacağım", "hangi şehrin"), ("Ankara", "iftarlık alacağım"), ("Yarın sekizde servis kapıda olacak, yediye alarm koy", "07:00"), ("Evet", "alarm kuruldu"), ("Çorbanın altını on beş dakika sonra kapat diye hatırlat", "çorbanın altını kapat"), ("Listeye üç paket makarna yaz, bir de salça", ""), ("Zeytin bitmek üzere, listeye ilave et", "zeytin")]
KAFA = [("Bulgur tükenmiş, mercimek de az kalmış, listeye al onları", "mercimek"), ("Şunu geçir deftere, kayış numarası altmış iki on", "kayış numarası altmış iki on"), ("Usta malzemeyi salı getirecekmiş, not düşüver", "usta malzemeyi salı getirecekmiş"), ("Tanesi on iki buçuktan seksen ekmek ne kadar tutar", "1.000"), ("Yedi kişiyiz, hesap iki bin yüz geldi, adam başı kaç", "300"), ("Merdiven karanlık, ışık tut", "fener"), ("Işığı kapatabilirsin, buldum", "fener"),
        ("Hesap makinesini açsana, bir şey hesaplayacağım", ""), ("Terazinin garantisi ne zaman bitiyordu, bir bakıver notlara", "terazi"), ("Bu hafta cebimden ne kadar çıktı", ""), ("Şu ekranda yazanı bana sesli oku", "")]
try:
    E = ""; sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "CAMERA")]; yardimci(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana(); iyi = 0
    for m, ist in ONCE:
        y = s("KUCUK " + m, 12); d("söz: " + m, not y.startswith("CEVAP YOK") and ist in y.lower(), y); gor("rahat"); time.sleep(.6)
    b = time.time()
    while time.time() - b < 300 and "kafa-1" not in sh("run-as %s ls files" % PK): time.sleep(4)
    d("söz anlama dosyası indi", "kafa-1" in sh("run-as %s ls files" % PK), "%.0f sn" % (time.time() - b)); time.sleep(3)
    for m, ist in KAFA:
        y = s("KUCUK " + m, 14); d("söz: " + m, not y.startswith("CEVAP YOK") and ist in y.lower(), y); gor("kafa"); time.sleep(.6)
        if y.rstrip().endswith("?") and ("mi" in y[-12:] or "mı" in y[-12:]): y2 = s("Evet", 9); d("evet: " + m, not y2.startswith("CEVAP YOK"), y2)
        if "Hesap mak" in m: ana(); time.sleep(1)
    g = govde().lower(); d("listede bulgur ve mercimek", "bulgur" in g and "mercimek" in g and "kalmış" not in g, g[:500]); d("notlar temiz", "usta malzemeyi salı getirecekmiş" in g and "düşüver" not in g and "kayış numarası" in g, g[:900])
    sh("am force-stop %s" % PK); time.sleep(1); yardimci(); ev(); bas("Hatırlatmalar"); time.sleep(1.5); gor("hatirlatmalar"); y = " ".join(yz()); d("hatırlatmalar doğru", "07:00" in y and "servis kapıda" in y.lower() and "iftarlık" in y.lower(), y[:600])
    t_ = [x.split("EgemenKafa: ", 1)[1] for x in adb("logcat", "-d", "-s", "EgemenKafa").splitlines() if "EgemenKafa: " in x]; print("SNC not: kafa", t_[-14:], flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
