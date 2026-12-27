"""İnternetsiz sohbet beyni: iner, internetsizken sorulara cevap verir, konuşmayı hatırlar, hazır işler eskisi gibi çalışır, süreç düşerse uygulama etkilenmez. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
def sor(m, s=240):
    n = len(cev()); yay("--es soz " + base64.b64encode(("KUCUK " + m).encode()).decode()); b = time.time(); bekle(lambda: len(cev()) > n, s); ilk = time.time() - b; son = None
    while time.time() - b < s:
        x = (cev() or [""])[-1][7:]
        if x == son: break
        son = x; time.sleep(4)
    print("SNC not: S: %s\nSNC not: C: %s (ilk %.0f sn)" % (m, (son or "").replace("\n", " "), ilk), flush=True); return son or ""
try:
    kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false"); print("SNC not:", sh("cat /proc/meminfo | head -2"), sh("df -h /data | tail -1"), flush=True); ayar(); x = ayarda("Küçük sohbet beyni"); gor("indir"); d("bellek az: küçüğü öneriyor", x and any("Bu telefona uygun" in y or "Küçük" in y for y in yz()), yz()[-12:]); t = insin("Hazır işlere uymayan", 1500); d("indi ve denetlendi", t, durum()); print("SNC not: %.0f sn" % (t or 0), flush=True); gor("hazir")
    sh("svc wifi disable; svc data disable"); time.sleep(4); ana(); sh("logcat -c"); c = sor("Gökyüzü neden mavi görünür?", 420); gor("sohbet"); d("internetsiz cevap verdi", len(c) > 40 and "yapamıyorum" not in c, c); print("SNC not:", log("EgemenSohbet"), flush=True)
    c = sor("Bunu bir çocuğa anlatır gibi söyle"); d("önceki sözü hatırladı", len(c) > 30 and any(w in c.lower() for w in ("ışık", "mavi", "gökyüzü", "güneş")), c); c = sor("Yarın sekizde un almayı hatırlat", 30); d("hazır iş yine hazır işle yapıldı", c.startswith("Hatırlatma kuruldu"), c)
    # dağınık söz: beyin açık hâle getirir, iş hazır kuralla yapılır; değiştiren işte önce sorar
    sh("logcat -c"); c = sor("ya şey vardı hani yarın sabah dokuz gibi sütçü gelecek ya işte onu sen bana unutturma olur mu", 120); gor("yorum1"); print("SNC not: yorum", log("EgemenYorum"), flush=True); d("dağınık hatırlatmayı uydurmadı", "15" not in c, c)
    sh("logcat -c"); c = sor("Trendyol'da şey işte hani telefon kılıfı falan ara en ucuzundan sen bana", 120); gor("yorum2"); print("SNC not: yorum", log("EgemenYorum"), mt()[-6:], flush=True); sh("input keyevent HOME"); time.sleep(1)
    c = sor("Komşuma gürültü için kısa bir özür mesajı yazar mısın"); gor("mesaj"); print("SNC not: süreçler", sh("ps -A -o NAME,RSS | grep bilgin"), log("EgemenSohbet")[-6:], flush=True)
    p = sh("pidof %s:sohbet" % PK).strip(); d("ayrı süreçte", p, sh("ps -A | grep bilgin")); sh("run-as %s kill -9 %s" % (PK, p)); time.sleep(3); d("ana uygulama ayakta", sh("pidof %s" % PK).strip() and "EgemenMik" in "".join(pencere()), pencere()); c = sor("Su kaç derecede kaynar?", 420); d("süreç düştükten sonra yine cevap verdi", len(c) > 5 and "yapamıyorum" not in c, c); gor("sonra")
    bas2("Asistanı kapat"); yay("--es ayar sohbetbeyni --ez v false"); c = sor("Dağlar neden soğuk olur?", 40); d("kapalıyken eskisi gibi", "yapamıyorum" in c, c)
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
sh("svc wifi enable; svc data enable"); bitir_()
