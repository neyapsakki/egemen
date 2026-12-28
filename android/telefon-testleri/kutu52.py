"""1.0.52: yazı kutusu kısa ve kayan (Gemini / Claude gibi) olunca uzun sözde yazının SONU görünüyor mu; düzelince de sonda mı. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web_test.py"); k_ = open(P, encoding="utf-8").read(); __file__ = P; k_ = k_[:k_.rindex("\ntry:\n")]
def deg(a, b):
    global k_; assert k_.count(a) == 1, a; k_ = k_.replace(a, b)
deg("min-height:60px;outline:0;", "min-height:60px;max-height:130px;overflow-y:auto;outline:0;"); deg(".map(x=>x.textContent)]);", ".map(x=>x.textContent),[k.scrollTop,k.clientHeight,k.scrollHeight]]);"); deg("j[0].strip(), j[1]; ", "j[0].strip(), j[1]; D['kay'] = j[2]; ")
exec(compile(k_, P, "exec"))
def alt(): s_, h_, t_ = D.get("kay") or (0, 0, 0); return round(t_ - h_ - s_)      # yazının altta kalan, görünmeyen kısmı
try:
    sh("settings put global window_animation_scale 0; settings put global hide_error_dialogs 1; settings put secure show_ime_with_hard_keyboard 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO" % PK); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3); servis(); d("yardımcı bağlandı", hazirla(True)); b = time.time()
    while time.time() - b < 280 and "tamam" not in sh("run-as %s ls files/ses-1" % PK): time.sleep(4)
    d("ses tanıma indi", "tamam" in sh("run-as %s ls files/ses-1" % PK))
    v = (open(BU + "/ses.pcm", "rb").read() + open(BU + "/ad.pcm", "rb").read()) * 2; open("/tmp/u.pcm", "wb").write(v); adb("push", "/tmp/u.pcm", "/data/local/tmp/ses.pcm"); sh("chmod 644 /data/local/tmp/ses.pcm; run-as %s sh -c 'mkdir -p files; cat /data/local/tmp/ses.pcm > files/mik.pcm'" % PK)
    for t, ph, ad in (("1", "Gemini'a sorun", "Gemini gibi"), ("3", "Mesaj yazın", "düz kutu")):
        m = ac(t, ph); d(ad + " · düğme", m, dokum())
        if not m: continue
        bas(m); b = time.time(); iz = []
        while time.time() - b < len(v) / 32000 + 2: time.sleep(1); iz.append(alt()); (len(iz) == 30) and gor(ad + "-surerken")
        print("SNC not:", ad, "altta kalan (piksel):", iz, "| kutu", D.get("kay"), flush=True); d(ad + " · konuşurken yazının sonu görünüyor", sorted(iz[-20:])[10] < 25, iz[-20:])
        x = bul("Bitir", 3); x and bas(x); time.sleep(6); gor(ad + "-bitti"); d(ad + " · bitince sonu görünüyor", alt() < 25, (alt(), D.get("kay"))); sh("input text %stamam"); time.sleep(1.5); gor(ad + "-elle"); d(ad + " · klavyeyle sona yazıldı", (kutu() or "").strip().endswith("tamam"), (kutu() or "")[-60:]); yolla(); time.sleep(1)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
