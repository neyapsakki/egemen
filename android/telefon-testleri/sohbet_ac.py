"""Sohbet beyni açılıyor mu: iner, bir soru sorulur, süreç ve kayıtlar yazılır. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
try:
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); ayar(); ayarda("Küçük sohbet beyni"); t = insin("Hazır işlere uymayan", 1500); d("indi", t, durum()); sh("logcat -G 16M; logcat -c"); ana()
    for i, m in enumerate(("Gökyüzü neden mavi görünür?", "Su kaç derecede kaynar?", "Kedi mi daha uysaldır köpek mi, sence?", "ya şey vardı hani orhan ustayı bi arasana")):
        n = len(cev()); yay("--es soz " + base64.b64encode(("KUCUK " + m).encode()).decode()); b = time.time(); bekle(lambda: len(cev()) > n, 150); time.sleep(15); print("SNC not: %s → %s (%.0f sn)" % (m, (cev() or [""])[-1][:400], time.time() - b), log("EgemenSohbet"), log("EgemenYorum"), flush=True); gor("cevap%d" % i)
        print("SNC not: süreç", sh("ps -A -o PID,RSS,NAME | grep bilgin").replace("\n", " / "), "|", sh("grep MemAvailable /proc/meminfo").strip(), flush=True)
    # cevap yazılırken yeni soru: eskisi bırakılır, yenisi cevaplanır
    yay("--es soz " + base64.b64encode("KUCUK Bana uzun uzun denizleri anlat".encode()).decode()); n = len(cev()); bekle(lambda: len(cev()) > n, 150); yay("--es soz " + base64.b64encode("KUCUK Fransa'nın başkenti neresi?".encode()).decode()); v = bekle(lambda: any("Paris" in x for x in cev()), 150); d("cevap sürerken yeni soru cevaplandı", v, cev()[-2:]); gor("araya")
    d("cevap verdi", len(cev()) >= 2 and all("yapamıyorum" not in x for x in cev()[:2]), cev()); open(O + "/tam.txt", "w").write(adb("logcat", "-d")); k = [x for x in adb("logcat", "-d").splitlines() if re.search(r"DEBUG|FATAL|libc |lmkd|am_kill|has died|litert|tflite|Scheduling restart", x)]; print("SNC not: kayıt", " / ".join(x[31:200] for x in k[:25]), flush=True); print("SNC not: çıkış", sh("dumpsys activity exit-info %s | grep -m12 -E 'reason|description|process='" % PK).replace("\n", " / "), flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-400:])
bitir_()
