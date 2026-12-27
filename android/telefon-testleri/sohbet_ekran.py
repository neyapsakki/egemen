"""1.0.41: ekrandaki yazıyı telefondaki beyne özetletme, soru sorma, cevap yazdırma; not özeti. Küçük beyin iner. /tmp/deneme.apk /tmp/ornekc.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
import http.server, threading
SAYFA = {"/haber": ("Tren hattında bakım", "<nav>Menü Gündem Ekonomi Spor</nav><h1>Tren hattında bakım: seferler üç gün yapılmayacak</h1><p>Demiryolları, Doğukapı ile Yenişehir arasındaki hatta 4 Ocak Pazartesi günü bakım başlayacağını duyurdu. Çalışma üç gün sürecek ve bu sürede tren seferleri yapılmayacak.</p><p>Yolcular için otobüs konulacak. Otobüsler istasyon önünden saat başı kalkacak ve tren biletiyle binilebilecek.</p>" + "".join("<p>%s istasyonunda uzun yıllardır yenilenmeyen raylar elden geçirilecek, bekleme salonu boyanacak ve aydınlatma değiştirilecek.</p>" % q for q in ("Doğukapı", "Çamlıdere", "Taşköprü", "Yeşilova", "Pınarbaşı", "Kuzey", "Ortaköy", "Yenişehir")) + "<p>Bilet iadesi isteyenler 10 Ocak tarihine kadar başvurabilecek. İade ücretsiz olacak.</p>"),
 "/fatura": ("Elektrik faturası", "<h2>Elektrik Faturası</h2><table><tr><td>Dönem</td><td>Aralık 2026</td></tr><tr><td>Tüketim</td><td>214 kWh</td></tr><tr><td>Geçen ay tüketim</td><td>189 kWh</td></tr><tr><td>Ödenecek tutar</td><td>732,00 TL</td></tr><tr><td>Son ödeme tarihi</td><td>08.01.2027</td></tr></table>")}
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(self): b, g = SAYFA.get(self.path, ("yok", "yok")); y = ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>%s</title><body style='font-size:18px'>%s" % (b, g)).encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(y)
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0", 8123), S).serve_forever, daemon=True).start()
yazi_ = lambda: [q["t"] or q["m"] for q in agac_()]
kendi = lambda: [q["t"] or q["m"] for q in dokum()]
def ac(y): sh("am start -a android.intent.action.VIEW -d http://10.0.2.2:8123/%s -p com.android.chrome" % y); time.sleep(6)
def sor(m, sn=150):
    n = len(cev()); b = time.time(); yay("--es soz " + base64.b64encode(("KUCUK " + m).encode()).decode()); bekle(lambda: len(cev()) > n, sn); son = ""
    time.sleep(1.5); bekle(lambda: "Durdur" not in kendi(), sn); son = (cev() or [""])[-1]
    print("SNC not: %s → %s (%.0f sn)" % (m, son[:500].replace("\n", " / "), time.time() - b), flush=True); return son
try:
    sh("echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false")
    ac("haber"); c = sor("bu sayfayı özetle", 15); d("beyin yokken nereden ineceğini söyledi", "Ayarlar" in c, c); bas2("✕"); ayar(); ayarda("Küçük sohbet beyni"); t = insin("Hazır işlere uymayan", 1500); d("beyin indi", t, durum())
    ac("haber"); c = sor("Bu sayfayı özetle"); gor("haber"); d("haber özeti doğru", "4 Ocak" in c and ("üç" in c.lower() or "3" in c), c); c = sor("bu haberde bilet iadesi ne zamana kadar"); d("ekranda görünmeyen yerdeki soruyu bildi", "10 Ocak" in c, c); bas2("✕")
    ac("fatura"); c = sor("bu faturada son ödeme günü ne zaman"); gor("fatura"); d("faturadaki soru", "08.01" in c or "8 Ocak" in c, c); c = sor("bu faturada garanti kaç yıl"); d("olmayanı uydurmadı", "yok" in c.lower() or "bilgi" in c.lower(), c); bas2("✕")
    adb("install", "-r", "/tmp/ornekc.apk"); sh("am start -W -n com.bilgin.egemen.ornekc/com.bilgin.egemen.ornekc.SohbetActivity"); time.sleep(3); print("SNC not: ekran", yazi_()[:12], flush=True); c = sor("buna cevap yaz"); d("ne diyeceğini sordu", "Ne diyeyim" in c, c); c = sor("kırk tane lazım"); gor("cevap"); d("cevabı yazdı", "40" in c or "kırk" in c.lower(), c); y = kendi(); d("kutuya yaz düğmesi", any("Kutuya yaz" in x for x in y), y[-6:]); bas2("Kutuya yaz"); time.sleep(3); gor("kutuda"); y = yazi_(); d("kutuya geçti, gönderilmedi", any(x.strip() == c[7:].strip() or ("kırk" in x.lower() or "40" in x) and x != c for x in y), y[:14]); bas2("✕")
    ana(); sor("not al, salı günü onda Selim ile buluşma, bütçe 5000 lira, sunumu ben hazırlayacağım", 15); n = [x["baslik"] for x in json.loads(base64.b64decode(yay("--es defter x")))]; print("SNC not: notlar", n, flush=True); c = sor(" ".join(n[0].split()[:3]) + " notumu özetle"); gor("not"); d("not özeti", "5000" in c or "5.000" in c or "Selim" in c, c)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
