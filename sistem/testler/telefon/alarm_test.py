"""1.0.36 — alarm ve hatırlatma: ses kısıkken ve ekran kapalıyken en yüksek sesle çalar, susturulana kadar; susturulan her uygulamanın üstünde ✕'e kadar durur; hatırlatma iki dokunuşla sessiz olur; şarkı seçilir; saat doğrudan seçilir. /tmp/deneme.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
def ui(): sh("uiautomator dump /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
hepsi = lambda: [x["m"] or x["t"] for x in dokum()]
pencere = lambda: [x for x in re.findall(r"Window #\d+ Window\{\w+ u\d+ ([^}]*)\}", sh("dumpsys window windows | grep 'Window #'")) if "gemen" in x and "/" not in x]
def ses(): m = re.search(r"STREAM_ALARM:.*?streamVolume:(\d+)", sh("dumpsys audio"), re.S); return int(m[1]) if m else -1
EN = lambda: int(re.search(r"STREAM_ALARM:.*?Max: (\d+)", sh("dumpsys audio"), re.S)[1])
def caliyor(): return any("USAGE_ALARM" in l and "state:started" in l for l in sh("dumpsys audio | grep -i AudioPlaybackConfiguration").splitlines())
def bekle(f, s):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(.5)
def dugme(m, tam=False):
    x = next((q for q in dokum() if (m == q["m"] or m == q["t"] if tam else m in q["m"] or m in q["t"])), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1); return x
def udugme(m):
    for t in re.findall(r"<node[^>]*>", ui()):
        if re.search(r'text="[^"]*%s' % m, t) or m == "Show roots" and m in t: a = [int(q) for q in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', t).groups()]; sh("input tap %d %d" % ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2)); time.sleep(1.5); return True
    return False
gorunen = lambda: [w for w in re.split(r"(?=  Window #\d+ Window\{)", sh("dumpsys window windows")) for w in [re.search(r"Window\{\w+ u\d+ (Egemen\w+)\}", w) and "mViewVisibility=0x0" in w and re.search(r"(Egemen\w+)\}", w)[1]] if w]
onde = lambda: sh("dumpsys activity activities | grep -m1 ResumedActivity")
def sayfada(m):      # Egemen'in kendi sayfasındaki öğe (ekran okuyan araç yardımcıyı kapatıyor; bu kapatmaz)
    x = next((q for q in agac() if m in (q["m"] or "") or m in (q["t"] or "")), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.2); return x
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); yay("--es ayar sesli --ez v false"); yardimci(); ana()
    en = EN(); sh("cmd media_session volume --stream 4 --set 1"); time.sleep(1); print("SNC not: alarm sesi %d / %d" % (ses(), en), flush=True); az = ses(); d("alarm sesi kısıldı", az < en, (az, en))
    # uyandır: ekran kapalıyken, ses kısıkken
    c = soyle("KUCUK Bir dakika sonra beni uyandır, fırına gideceğim", 10); gor("kuruldu"); d("alarm kuruldu dedi", c.startswith("Alarm kuruldu") and "Fırına gideceğim" in c, c); d("alarmda sessiz düğmesi yok", not any("Sessiz olsun" in x for x in hepsi()), hepsi()); sh("logcat -c; input keyevent SLEEP"); t0 = time.time(); d("ekran kapalıyken çaldı", bekle(caliyor, 90), "%.0f sn" % (time.time() - t0)); time.sleep(2); d("ses en yükseğe çıktı", ses() == en, (ses(), en)); gor("caliyor"); d("tam sayfa açıldı", "CalActivity" in onde(), onde()); print("SNC not:", adb("logcat", "-d", "-s", "EgemenAlarm").splitlines()[-1:], flush=True)
    time.sleep(35); d("35 sn sonra hâlâ çalıyor", caliyor()); sh("input keyevent 25; input keyevent 25; input keyevent 25"); time.sleep(2.5); d("ses düğmesi kısamadı", ses() == en, ses()); d("kart alarmın üstünü örtmedi", "EgemenKart" not in gorunen(), gorunen()); u = [x["t"] or x["m"] for x in agac()]; d("nedeni ekranda", "Fırına gideceğim" in u, u); sayfada("Sustur"); time.sleep(1.5); d("susturunca ses kesildi", not caliyor()); d("telefonun sesi eski hâline döndü", ses() == az, (ses(), az)); sh("wm dismiss-keyguard; input keyevent 82"); time.sleep(2)
    d("susturulan ekranda duruyor", bekle(lambda: "EgemenUyari" in pencere(), 5), pencere()); sh("am start -W -n com.android.settings/.Settings"); time.sleep(3); gor("susturulmus-baska-uygulama"); d("başka uygulamanın üstünde", "EgemenUyari" in pencere() and any("Fırına gideceğim" in x for x in hepsi()), hepsi()[:6]); sh("input keyevent SLEEP; sleep 2; input keyevent WAKEUP; wm dismiss-keyguard"); time.sleep(3); d("ekran kapanıp açılınca da duruyor", "EgemenUyari" in pencere(), pencere())
    dugme("Hatırlatmayı kaldır", True); d("✕ bir basışta kaldırdı", "EgemenUyari" not in pencere(), pencere()); ana()
    # hatırlatma: sesli, iki dokunuşla sessiz
    c = soyle("KUCUK Bir dakika sonra çayı hatırlat", 10); d("hatırlatma kuruldu dedi", c.startswith("Hatırlatma kuruldu"), c); gor("hatirlatma"); dugme("Sessiz olsun"); d("ilk dokunuşta sordu", any("Emin misiniz" in x for x in hepsi()), hepsi()); gor("emin"); dugme("Emin misiniz"); d("ikinci dokunuşta sessiz", any("sessiz" in x and "sesli yap" in x for x in hepsi()), hepsi()); gor("sessiz"); d("sessiz: ekranda göründü", bekle(lambda: "EgemenUyari" in pencere(), 90)); time.sleep(3); d("sessiz: ses çıkmadı", not caliyor()); gor("sessiz-geldi"); dugme("Hatırlatmayı kaldır", True); ana()
    c = soyle("KUCUK Bir dakika sonra hamuru hatırlat", 10); dugme("Asistanı kapat", True); sh("am start -W -n com.android.settings/.Settings"); d("sesli hatırlatma çaldı", bekle(caliyor, 90)); time.sleep(1.5); gor("uygulamada-caliyor"); d("çalan kartta Sustur var", "Sustur" in hepsi(), hepsi()); d("ses en yüksekte", ses() == en, ses()); d("kullanırken sayfa kapatılmadı, kart çıktı", "EgemenUyari" in pencere() and "Settings" in onde(), (pencere(), onde())); dugme("10 dk sonra"); time.sleep(1); d("erteleyince sustu ve kart gitti", not caliyor() and "EgemenUyari" not in pencere(), pencere())
    # arayla tekrar
    ana(); c = soyle("KUCUK Gün aşırı akşam dokuzda ilacımı hatırlat", 10); d("gün aşırı kuruldu", "gün aşırı" in c and "21:00" in c, c); c = soyle("KUCUK İki haftada bir cuma günü saat onda çöpleri çıkar diye hatırlat", 10); d("iki haftada bir kuruldu", "2 haftada bir" in c and "cuma" in c, c); dugme("Asistanı kapat", True)
    # sayfa: saat seçme, liste
    sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac hatirlat" % PK); time.sleep(3); gor("liste"); u = [x["t"] or x["m"] for x in agac()]; d("listede Sesli yazıyor", "Sesli" in u, u[:20]); d("listede gün aşırı yazıyor", any("ün aşırı" in x for x in u), u[:30]); sayfada("Yeni hatırlatma"); time.sleep(1.5); "mInputShown=true" in sh("dumpsys input_method") and sh("input keyevent BACK"); time.sleep(1); gor("yeni"); x = sayfada("Saati seç"); time.sleep(1); gor("saat-secici"); u = ui(); d("saate dokununca seçici açıldı", x and ("radial" in u.lower() or "TimePicker" in u or "timePicker" in u or "time_header" in u or 'text="OK"' in u or 'text="TAMAM"' in u.upper()), re.findall(r'resource-id="([^"]+)"', u)[:12]); sh("input keyevent BACK"); time.sleep(1)
    # şarkı seçme
    yardimci(); adb("push", B + "/ses.ogg", "/sdcard/Download/Sabah-Sarkisi.ogg"); sh("content call --uri content://media --method scan_volume --arg external_primary"); time.sleep(2); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity --es ac alarm_ses" % PK); time.sleep(3); gor("ses-sayfasi"); udugme("Şarkı seç"); time.sleep(4); gor("dosya-secici")
    if not udugme("Sabah-Sarkisi"): udugme("Show roots"); udugme("Downloads"); udugme("Sabah-Sarkisi")
    time.sleep(3); gor("secildi"); u = ui(); d("şarkı seçildi", "Sabah-Sarkisi" in u, re.findall(r'text="([^"]{2,40})"', u)); udugme("Tamam"); yardimci(); ana(); sh("logcat -c"); soyle("KUCUK Bir dakika sonra alarm kur", 10); d("seçilen şarkıyla çaldı", bekle(caliyor, 90)); l = adb("logcat", "-d", "-s", "EgemenAlarm"); d("çalan seçilen şarkı", "kaynak=0" in l, l.splitlines()[-1:]); time.sleep(1); gor("sarki-caliyor"); d("alarm uygulama açıkken tam sayfa", "CalActivity" in onde(), onde())
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
