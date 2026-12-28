"""1.0.41: ekrandaki tarihten hatırlatma («bunu hatırlat»), beyin olmadan. Seçenek sorulur, basınca kurulur. /tmp/deneme.apk"""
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
import datetime
G = datetime.date.today() + datetime.timedelta(days=9); AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split(); T = "%d %s" % (G.day, AY[G.month - 1])
SAYFA["/fatura"] = ("Elektrik faturası", SAYFA["/fatura"][1].replace("08.01.2027", G.strftime("%d.%m.%Y"))); SAYFA["/randevu"] = ("Randevu", "<h3>Servis</h3><p>Merhaba, klimanızın bakımı için %s günü saat 14.00 ile 16.00 arasında gelebiliriz. Bakım ücreti 850 liradır.</p>" % T)
SAYFA["/bos"] = ("Yazı", "<p>Bu yazıda hiçbir tarih yok, yalnız uzun uzun anlatılan bir öykü var ve sonu da belli değil.</p>")
def kurulu(): return soyle("KUCUK hatırlatmalarım neler", 10)
try:
    sh("echo 'chrome --disable-fre --no-first-run --no-default-browser-check' > /data/local/tmp/chrome-command-line; am set-debug-app --persistent com.android.chrome; pm grant com.android.chrome android.permission.POST_NOTIFICATIONS"); kurulum(); yay("--es ayar sesli --ez v false"); yay("--es ayar beyin --ez v false")
    ac("fatura"); c = soyle("KUCUK bu faturayı hatırlat", 12); time.sleep(1.5); y = kendi(); gor("fatura"); d("fatura: tarihi buldu, sordu", "Ne zaman" in c and any("09:00" in x for x in y), [c, y[-8:]]); d("1 gün önce seçeneği", any("1 gün önce" in x for x in y), y[-8:]); d("sormadan kurmadı", "yok" in kurulu().lower())
    ac("fatura"); soyle("KUCUK son ödeme gününü hatırlat", 12); time.sleep(1); y = kendi(); x = next((q for q in y if "09:00" in q and "önce" not in q), ""); bas2(x); time.sleep(2); gor("kuruldu"); c = kurulu(); d("fatura kuruldu", "09:00" in c and "ödeme" in c.lower(), c); bas2("✕")
    ac("randevu"); soyle("KUCUK bu randevuyu takvime ekle", 12); time.sleep(1); y = kendi(); gor("randevu"); x = next((q for q in y if "1 saat önce" in q), ""); d("randevu saati bulundu", "13:00" in x and any("14:00" in q for q in y), y[-8:]); bas2(x); time.sleep(2); c = kurulu(); d("bir saat öncesine kuruldu", "13:00" in c, c); bas2("✕")
    ac("bos"); c = soyle("KUCUK bunu hatırlat", 12); gor("bos"); d("tarih yoksa zamanı sordu", "zaman" in c.lower() or "ne" in c.lower(), c); bas2("✕"); ana(); c = soyle("KUCUK yarın sekizde çöpü çıkarmayı hatırlat", 10); d("olağan söz bozulmadı", "yarın" in c.lower() and "08:00" in c, c)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
bitir_()
