"""1.0.50: internetsiz daha doğru yazma: ayardan iner, internet kapalıyken yazı hemen çıkar, bitince büyük tanıma düzeltir; kapatınca ve kaldırınca eskisi yazar. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
var = lambda y: "tamam" in sh("run-as %s ls files/%s" % (PK, y))
AD = "İnternetsiz daha doğru yazma"
def bekle(f, s, ara=1.0):
    b = time.time()
    while time.time() - b < s:
        x = f()
        if x: return x
        time.sleep(ara)
def bellek(): m = re.search(r"TOTAL PSS:\s*(\d+)", sh("dumpsys meminfo %s" % PK)); return m and int(m[1]) // 1024
def yazdir(ad, soz, sn, son=14):
    m = ac("1", "Gemini'a sorun"); d(ad + " · mikrofon var", m, dokum())
    if not m: return "", ""
    sh("logcat -c"); bas(m); b = time.time(); ilk = bekle(kutu, 20, .1); t = time.time() - b; bekle(lambda: soz in (kutu() or "").lower(), sn, .3); kaba = kutu() or ""; x = bul("Bitir", 3); x and bas(x); b = time.time(); y = bekle(lambda: log("EgemenBuyuk") and "→" in log("EgemenBuyuk")[-1], son, .2); time.sleep(1.5); gor(ad); s = kutu() or ""
    print("SNC not:", ad, "| ilk yazı %.1f sn | kaba:" % t, kaba, "| son:", s, "| bellek MB", bellek(), "|", log("EgemenBuyuk"), flush=True); return kaba, s
try:
    sh("settings put global window_animation_scale 0; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); kurulum()
    if not bekle(lambda: var("ses-1"), 300, 4): d("ses tanıma inmedi (ortam), deneme yapılamadı", False); bitir_()
    bekle(lambda: var("ses-2"), 300, 4); print("SNC not: bellek", sh("grep MemTotal /proc/meminfo").strip(), flush=True)
    ayar(); x = ayarda(AD); gor("satir"); d("ayarda satırı var", x, yz()[:20]); time.sleep(2); u = yz(); x = next((q for q in u if "Mobil veriyle" in q), None); print("SNC not: dokununca", [q for q in u if "iniyor" in q or "Mobil" in q or "yüzde" in q], flush=True)
    if x: ayarda("Mobil veriyle")
    b = time.time(); d("indi", bekle(lambda: var("ses-3"), 900, 5), (sh("run-as %s ls -l files/ses-3" % PK), yz()[:12])); print("SNC not: inme süresi %.0f sn" % (time.time() - b), flush=True); ayar(); ayarda(AD, dokun=False); gor("indi"); d("kaldırma düğmesi var", ayarda(AD + "yı kaldır", dokun=False), yz()[:20])
    # Chrome sayfası bilgisayardan geldiği için internet kesilmez, yalnız dışarıya çıkış ad çözme bozularak kapatılır
    sh("settings put global private_dns_mode hostname; settings put global private_dns_specifier yok.invalid"); time.sleep(3); d("dışarıya çıkış yok", "bytes from" not in sh("ping -c 1 -W 2 huggingface.co 2>&1"))
    konus("ad.pcm"); k, s = yazdir("kisa", "geldi", 25); d("yazı konuşurken çıktı", "geldi" in k.lower(), k); d("bitince büyük tanıma yazdı", log("EgemenBuyuk") and "→" in log("EgemenBuyuk")[-1], log("EgemenBuyuk")); d("yabancı ad korundu", "Ugreen" in s, s); d("yazı düzgün", "geldi" in s.lower() and s[:1].isupper() and s.lower().count("geldi") == 1, s)
    konus("ses.pcm"); k, s = yazdir("uzun", "düşünüyorum", 30, 25); d("uzun söz tamam", "mantıklı" in s.lower() and "düşünüyorum" in s.lower(), s); k, s = yazdir("ikinci kez", "düşünüyorum", 30, 25); d("yeniden de çalıştı", "düşünüyorum" in s.lower(), s)
    # paylaşılan sesli mesaj da onunla düzelir
    adb("push", BU + "/ses.m4a", "/sdcard/Music/ses.m4a"); sh("content call --uri content://media --method scan_volume --arg external_primary"); time.sleep(3); r = re.findall(r"_id=(\d+)", sh("content query --uri content://media/external/audio/media --projection _id:_display_name --where \"_display_name='ses.m4a'\"")); u = "content://media/external/audio/media/" + (r[-1] if r else "0"); sh("logcat -c; am start -a android.intent.action.SEND -d %s -t audio/mp4 --eu android.intent.extra.STREAM %s --grant-read-uri-permission -n %s/com.bilgin.egemen.ekran.SesliMesajActivity" % (u, u, PK))
    y = bekle(lambda: next((yz() for _ in (1,) if any("hiçbir yere" in q or "dökülemedi" in q for q in yz())), None), 60) or yz(); gor("sesli-mesaj"); print("SNC not: sesli mesaj", y, log("EgemenBuyuk"), flush=True); d("sesli mesajı da büyük tanıma yazdı", any("→" in q for q in log("EgemenBuyuk")) and "mantıklı" in " ".join(y).lower(), y); sh("input keyevent BACK"); time.sleep(1)
    ayar(); ayarda(AD, tam=True); time.sleep(1); konus("ad.pcm"); k, s = yazdir("kapalı", "geldi", 25, 5); d("kapatınca büyüğü çalışmadı", not [q for q in log("EgemenBuyuk") if "→" in q], log("EgemenBuyuk")); d("kapalıyken de yazdı", "geldi" in s.lower(), s)
    ayar(); ayarda(AD + "yı kaldır"); time.sleep(1.5); gor("emin"); y = next((q for q in agac_() if "Emin misiniz" in q["m"] or "Emin misiniz" in q["t"]), None); d("kaldırmadan önce sordu", y, yz()[:20]); y and sh("input tap %d %d" % (y["x"], y["y"])); time.sleep(3); d("kaldırdı", not var("ses-3") and "model" not in sh("run-as %s ls files/ses-3" % PK), sh("run-as %s ls files/ses-3" % PK)); k, s = yazdir("kaldırılınca", "geldi", 25, 5); d("eskisi yazdı", "geldi" in s.lower(), s)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
