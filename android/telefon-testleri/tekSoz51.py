"""1.0.51: «… ve … diye not al / hatırlat» tek iştir, kimse aranmaz, listeye yazılmaz. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "goz52.py"); k_ = open(P, encoding="utf-8").read(); __file__ = P; exec(compile(k_[:k_.rindex("\ntry:\n")], P, "exec"))
def on(): return " ".join(re.findall(r"topResumedActivity=.*? ([\w.]+/[\w.]+)", sh("dumpsys activity activities")))
try:
    E = ""; sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); [sh("pm grant %s android.permission.%s" % (PK, i)) for i in ("RECORD_AUDIO", "POST_NOTIFICATIONS", "READ_CONTACTS", "CALL_PHONE")]; yardimci(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ana()
    for m, soz in (("Selim'i ara ve ekmek al diye not al", "ekmek al"), ("Orhan'ı ara, kapıyı kilitle diye not al", "kapıyı kilitle")):
        y = s(m); gor("not"); d(m, "Not aldım" in y and soz in y and "ialer" not in on(), (y, on())); d("nota tamamı yazıldı", any(soz in str(n).lower() and "ara" in str(n).lower() for n in defter()), [n["baslik"] for n in defter()][:4]); ana()
    y = s("Yarın onda parayı yatır ve makbuzu al diye bana haber ver"); gor("haber"); d("haber ver", "10:00" in y and "akbuzu al" in y, y); ana()
    y = s("Selim'i ara"); gor("ara"); d("yalnız ara deyince arama yolu duruyor", "Not aldım" not in y, (y, on()))
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
