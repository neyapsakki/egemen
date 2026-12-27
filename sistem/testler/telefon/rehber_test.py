"""1.0.36 — rehber 1. paket: fiyat kartı, araştırma, açıklamalı haber, yapay zekâda model seçme, Durdur, «Egemen'e söyle» düğmesi. /tmp/deneme.apk /tmp/ornekc.apk"""
import os
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(__file__, encoding="utf-8").read(); exec(compile(k[:k.index("# ---- Depo\n")], __file__, "exec"))
import http.server, threading
def ui(): sh("uiautomator dump /sdcard/u.xml"); return sh("cat /sdcard/u.xml")
hepsi = lambda: [x["t"] or x["m"] for x in dokum()]
pencere = lambda: [x for x in re.findall(r"Window #\d+ Window\{\w+ u\d+ ([^}]*)\}", sh("dumpsys window windows | grep 'Window #'")) if "gemen" in x and "/" not in x]
def dugme(m):
    for _ in range(6):      # uzun kartta düğme aşağıda kalır: yazı kaydırılır
        x = next((q for q in dokum()[::-1] if m in (q["m"], q["t"]) or m in q["m"]), None); s = next((q for q in dokum() if q["m"] in ("Soru kutusu", "Asistanı kapat")), None)
        if not x or not s or x["y"] < s["y"] - 330 or s["m"] == "Asistanı kapat": break
        sh("input swipe 540 %d 540 %d 300" % (s["y"] - 450, s["y"] - 900)); time.sleep(.7)
    x = next((q for q in dokum()[::-1] if m in (q["m"], q["t"]) or m in q["m"]), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(1.8); return x
URUN = [("Anker 10000 mAh Taşınabilir Powerbank Siyah", "899,90 TL", "749,50 TL"), ("Baseus 20000 mAh Hızlı Şarj Powerbank", None, "1.249 TL"), ("Powerbank Kılıfı Silikon Koruyucu", None, "99,99 TL"), ("Ttec 10000 mAh Mini Powerbank Beyaz", None, "459 TL"), ("Telefon Tutucu Araç İçi Mıknatıslı", None, "49 TL"), ("Xiaomi 10000 mAh Powerbank Gümüş", "799 TL", "649 TL"), ("Samsung 25W Hızlı Şarj Aleti", None, "389 TL"), ("Spigen 10000 mAh Powerbank Metal", None, "1.100 TL")]
SAYFA = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Mağaza</title><style>body{font:16px sans-serif;margin:8px}a{display:block;border:1px solid #ccc;border-radius:12px;margin:10px 0;padding:12px;color:#222;text-decoration:none}i{height:170px;display:block;background:#eee}s{color:#999}b{color:#d60}</style><h3>10000 mah powerbank için 8 sonuç</h3>" + "".join("<a href='/urun/%d'><i></i><div>%s</div><div>4,5 (120 Değerlendirme)</div>%s<div><b>%s</b></div><div>300 TL üzeri kargo bedava</div></a>" % (i, a, "<div><s>%s</s></div>" % e if e else "", f) for i, (a, e, f) in enumerate(URUN)); GEL = []
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(self): GEL.append(self.path); b = (SAYFA if self.path.startswith("/ara") else "<!doctype html><meta charset=utf-8><p>Robot olmadığınızı doğrulayın" if "engel" in self.path else "<!doctype html><meta charset=utf-8><h1>Ürün sayfası</h1><p>Fiyat yok burada").encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 8099), S).serve_forever, daemon=True).start()
try:
    sh("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put global hide_error_dialogs 1; input keyevent 82; wm dismiss-keyguard; echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); adb("install", "-r", "/tmp/grok.apk"); adb("install", "-r", "/tmp/deneme.apk"); sh("pm grant %s android.permission.RECORD_AUDIO; pm grant %s android.permission.POST_NOTIFICATIONS" % (PK, PK)); sh("am start -W -n %s/com.bilgin.egemen.ekran.EvActivity" % PK); time.sleep(3)
    yay("--es ayar sesli --ez v false"); yardimci(); ana(); sh("am start -a android.intent.action.VIEW -d http://10.0.2.2:8099/bos com.android.chrome"); time.sleep(8); gor("chrome"); ana()
    # fiyat kartı (yerel sayfa; gerçek mağaza değil)
    c = soyle("FIYAT http://10.0.2.2:8099/ara 10000 mah powerbank", 30); gor("fiyat"); h = hepsi(); d("en ucuzu söyledi", "459 TL" in c and "Ttec" in c, c); d("sıralı kart", [x.split("\n")[0] for x in h if "\n" in x and "TL" in x][:4] == ["459 TL", "649 TL", "749,50 TL", "1.100 TL"], h[-12:]); d("kılıf ve tutucu yok", not any("Kılıf" in x or "Tutucu" in x for x in h), h[-8:])
    x = next((q for q in dokum() if "649 TL" in (q["t"] or q["m"])), None); x and sh("input tap %d %d" % (x["x"], x["y"])); time.sleep(5); gor("urun"); d("dokununca ürün sayfası açıldı", "/urun/5" in GEL, GEL[-4:]); ana()
    c = soyle("FIYAT http://10.0.2.2:8099/engel powerbank", 25); d("insan sorusu gelince söyledi", "insan" in c, c); gor("engel"); ana()
    # gerçek mağaza: yalnız bakılır, sonuç nota yazılır (bu sunucuyu engelleyebilir)
    c = soyle("En ucuz 10000 mah powerbank bul.", 30); time.sleep(1); gor("gercek"); print("SNC not: gerçek sayfa", c, hepsi()[-7:], flush=True); ana()
    # araştırma
    c = soyle("Lifepo4 batarya ömrü kaç yıl araştır.", 30); gor("arastir"); d("araştırdı, kaynak yazdı", c.count("•") >= 1 and "Kaynak:" in c, c); d("bulduğu konuyla ilgili", all(any(w in x.lower() for w in ("batarya", "lifepo", "pil", "ömr", "ömür", "yıl")) for x in c.splitlines() if x.startswith("•")), c); print("SNC not: araştırma", c.replace("\n", " / "), flush=True); n0 = len(defter()); dugme("Nota kaydet"); n = defter(); time.sleep(1); n = defter(); d("nota kaydedildi", len(n) > n0 and any("ifepo4" in x["baslik"] for x in n), [x["baslik"] for x in n][:2]); ana()
    c = soyle("Asenkron motor devri nasıl ayarlanır araştır.", 30); print("SNC not: araştırma2", c.replace("\n", " / "), flush=True); gor("arastir2"); dugme("A4 çıktı"); time.sleep(4); gor("a4"); u = ui(); d("A4 sayfası açıldı", "Yazdır" in u, re.findall(r'text="([^"]{2,40})"', u)[:15]); ana()
    # haber
    c = soyle("Bugünkü haberler neler?", 16); time.sleep(1); gor("haber"); h = [x for x in hepsi() if x.count("\n") == 2]; d("açıklamalı haber geldi", len(h) >= 3, h[:3]); ana()
    # yapay zekâ: model seçme
    c = soyle("Grok'u aç, yüksek modelde şunu sor: ekmek neden bayatlar", 25); time.sleep(2); gor("model"); u = ui(); d("yüksek modeli seçti", "MODEL: 4 Uzman" in u, re.findall(r'text="([^"]{2,60})"', u)); d("soruyu yazdı", "kmek neden bayatlar" in u, c); print("SNC not: model", c, hepsi()[-6:], flush=True); ana()
    sh("am force-stop com.bilgin.egemen.grok"); c = soyle("Grok'a hızlı modelde ekmek neden bayatlar diye sor", 25); time.sleep(2); u = ui(); gor("model2"); d("zaten seçili olana dokunmadı", "MODEL: 4 Hızlı" in u, c); ana()
    # küçük kipte Durdur
    yay("--es soz " + base64.b64encode("KUCUK FIYAT http://10.0.2.2:8099/bos zurtlapan aleti".encode()).decode()); time.sleep(3.5); gor("durdur"); h = hepsi(); d("çalışırken ekranda Durdur var", "Durdur" in h, h); d("başka düğme yok", not any(q in ("Gönder", "Not al") for q in h), h); dugme("Durdur"); time.sleep(1); gor("durduruldu"); d("durdu", any("Durdurdum" in x for x in hepsi()), hepsi()); ana()
    # internetsiz: fiyat sorusu kuyruğa
    sh("svc wifi disable; svc data disable"); time.sleep(6); c = soyle("Trendyol'da en ucuz powerbank ne kadar?", 12); gor("netsiz-fiyat"); d("internet yok dedi", "İnternet yok" in c, c); d("sonra haber vermeyi önerdi", dugme("İnternet gelince haber ver")); sh("svc wifi enable; svc data enable"); ok = ""
    for i in range(30):
        time.sleep(4); ok = sh("dumpsys notification --noredact | grep -i 'powerbank'")
        if ok: break
    d("internet gelince bildirim", "powerbank" in ok, "%d sn · %s" % (i * 4 + 4, ok[:200])); ana()
    # hızlı düğme
    sh("cmd statusbar add-tile %s/com.bilgin.egemen.ekran.HizliSoyle" % PK); time.sleep(2); sh("cmd statusbar expand-settings"); time.sleep(3); gor("hizli"); sh("cmd statusbar collapse"); time.sleep(1); sh("cmd statusbar click-tile %s/com.bilgin.egemen.ekran.HizliSoyle" % PK); time.sleep(2.5); gor("hizli-dinliyor"); d("hızlı düğmeyle dinliyor", any(x in ("Asistan açık, durdur", "Konuş") for x in [q["m"] for q in dokum()]), [q["m"] for q in dokum()])
except Exception: d("beklenmedik", False, traceback.format_exc()[-900:])
co = adb("logcat", "-d", "-b", "crash"); d("uygulama çökmedi", "com.bilgin" not in co, co[-1500:]); open(O + "/logcat.txt", "w").write(adb("logcat", "-d")[-300000:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
