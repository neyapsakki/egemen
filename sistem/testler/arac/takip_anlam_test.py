"""2.1 — takip.py + anlam.py birim testleri. DEPO_PG_AYAR verilirse PostgreSQL'de koşar."""
import os, sys, tempfile, time, threading, http.server, json
from pathlib import Path
V = Path(tempfile.mkdtemp(prefix="ta_"))
for a in ("Notlar", "Blog", "Dosyalar", "Ses", "KORGUN-YEDEK", ".sistem", ".cop"): (V / "BilginDepo" / a).mkdir(parents=True)
(V / "BilginDepo/.bilgin-depo").write_text('{"kimlik":"d"}')
os.environ.update(DEPO_KOK=str(V / "BilginDepo"), DEPO_DENEME="1", DEPO_GIZLI_DOSYA=str(V / "gizli.json"), DEPO_UYE_VT=str(V / "uyevt"))
sys.path.insert(0, "/home/claude/egemen-repo/sistem")
from depo import vt, takip as T, bildirim as BL, anlam as A, notlar as N, ayar
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:600], flush=True)
vt.ac(); print("veritabanı:", "PostgreSQL" if vt.pg() else "SQLite")
gon = []; BL.herkese = lambda y: gon.append(y) or (1, 0)
# --- sayı okuma
for m, b in {"1.299,90 TL": 1299.9, "1,299.90": 1299.9, "1299.9": 1299.9, "1.299": 1299, "12,5": 12.5, "₺ 45": 45, "1.234.567,89": 1234567.89, "": None, "abc": None, "0": None, "1\xa0299,90": 1299.9, "2.500 TL": 2500}.items():
    d("sayı %r → %s" % (m, b), T.sayi(m) == b, T.sayi(m))
d("makine biçimi 1299.900 → 1299.9", T._makine("1299.900") == 1299.9 and T._makine("1.299") == 1.3, (T._makine("1299.900"), T._makine("1.299")))
# --- sayfa biçimleri
S = "<html><head><title>Ürün</title>%s</head><body>%s</body></html>"
LD = '<script type="application/ld+json">%s</script>'
B = {
 "JSON-LD": (S % (LD % json.dumps({"@context": "https://schema.org", "@type": "Product", "name": "Mikser", "offers": {"@type": "Offer", "price": "1299.90", "priceCurrency": "TRY"}}), "Kargo 49,90 TL"), 1299.9, "urun"),
 "JSON-LD @graph + AggregateOffer": (S % (LD % json.dumps({"@graph": [{"@type": "WebPage"}, {"@type": ["Product"], "name": "x", "offers": {"@type": "AggregateOffer", "lowPrice": 250, "highPrice": 300, "priceCurrency": "EUR"}}]}), ""), 250, "urun"),
 "JSON-LD liste + priceSpecification": (S % (LD % json.dumps([{"@type": "Product", "offers": [{"priceSpecification": {"price": "99,90", "priceCurrency": "TRY"}}]}]), ""), 99.9, "urun"),
 "bozuk JSON-LD → meta": (S % (LD % "{bozuk," + '<meta property="product:price:amount" content="1.450,00"><meta property="product:price:currency" content="TRY">', ""), 1450, "etiket"),
 "mikroveri content": (S % ("", '<span itemprop="price" content="799.00">799 TL</span><meta itemprop="priceCurrency" content="TRY">'), 799, "etiket"),
 "mikroveri yazı": (S % ("", '<span itemprop="price">2.499,00</span>'), 2499, "etiket"),
 "yalnız yazı": (S % ("", "<h1>Un 50 kg</h1><div>1.150,00 TL</div>"), 1150, "yazi"),
}
for ad, (h, f, y) in B.items():
    s = T.ayikla(h); d("biçim: %s" % ad, s["fiyat"] == f and s["yontem"] == y, s)
d("betik içindeki sayı fiyat sanılmaz", T.ayikla(S % ("", "<script>var x='999 TL'</script><p>Fiyat yok</p>"))["fiyat"] is None)
try: T.ayikla("<html><head><title>Just a moment...</title></head><body>x</body></html>"); d("doğrulama sayfası", False)
except T.Izinsiz: d("doğrulama sayfası tanındı, dolanılmadı", True)
# --- SSRF
for u in ("http://127.0.0.1/", "http://localhost:5800/", "http://192.168.1.1/", "http://10.0.0.5/", "http://169.254.169.254/latest", "http://[::1]/", "http://[::ffff:127.0.0.1]/", "file:///etc/passwd", "http://0.0.0.0/", "http://2130706433/", "ftp://x.com", "https://a:b@x.com/", "http://x.com:22/"):
    try: T.getir(u); d("iç adres reddi %s" % u, False)
    except T.Hata as e: d("iç adres reddi %s" % u, not isinstance(e, T.Izinsiz) and "ulaşılamadı" not in str(e), e)
class H(http.server.BaseHTTPRequestHandler):      # genel adres gibi davranan sunucu iç adrese yönlendiriyor
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(302); self.send_header("Location", "http://127.0.0.1:%d/gizli" % s.server_port); self.end_headers()
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
asil = T._coz; ilk = [1]; T._adres_asil = T._adres_denetle
T._coz = lambda h, k: "127.0.0.1" if h == "genel.example" else asil(h, k)
T._adres_denetle = lambda u: (T.urllib.parse.urlsplit(u), T.urllib.parse.urlsplit(u).port or 80)
try: T.getir("http://genel.example:%d/" % s.server_port); d("yönlendirmeyle iç adrese sızma", False)
except T.Hata as e: d("yönlendirmeyle iç adrese sızma reddedildi", "iç adres" in str(e), e)
T._coz, T._adres_denetle = asil, T._adres_asil
# --- TLS: denetlenen IP'ye bağlanıp sertifikayı ASIL ada göre doğruluyor
import subprocess, ssl, httpx
subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-keyout", str(V / "a.pem"), "-out", str(V / "s.pem"), "-subj", "/CN=genel.example", "-addext", "subjectAltName=DNS:genel.example"], capture_output=True)
gorulen = []
class H2(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): gorulen.append((self.headers["Host"], self.path)); v = "<title>çğş</title>".encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
s2 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H2); cx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); cx.load_cert_chain(V / "s.pem", V / "a.pem"); s2.socket = cx.wrap_socket(s2.socket, server_side=True); threading.Thread(target=s2.serve_forever, daemon=True).start()
T._coz = lambda h, k: "127.0.0.1"; T._adres_denetle = lambda u: (T.urllib.parse.urlsplit(u), T.urllib.parse.urlsplit(u).port or 443)
def ist(): return httpx.Client(verify=ssl.create_default_context(cafile=str(V / "s.pem")), trust_env=False)
r = T.getir("https://genel.example:%d/urun?x=1" % s2.server_port, ist()); d("HTTPS: doğru sunucu adıyla ve sertifika denetimiyle açıldı", "çğş" in r[1] and gorulen and gorulen[0][0].startswith("genel.example") and gorulen[0][1] == "/urun?x=1", (r, gorulen))
try: T.getir("https://baska.example:%d/" % s2.server_port, ist()); d("HTTPS: başka adın sertifikası reddedilmeli", False)
except T.Hata as e: d("HTTPS: başka adın sertifikası reddedildi", "ulaşılamadı" in str(e), e)
T._coz, T._adres_denetle = asil, T._adres_asil
# --- akış
F = {"f": 1000.0, "h": None}
def g(u):
    if F["h"]: raise F["h"]
    return u, S % (LD % json.dumps({"@type": "Product", "name": "Mikser", "offers": {"price": F["f"], "priceCurrency": "TRY"}}), F.get("m", ""))
T.getir = g
i = T.ekle("ben", "https://m.com/a"); x = lambda i: vt.tek("SELECT * FROM takip WHERE id = ?", i)
d("takip eklendi, adı sayfadan geldi", x(i)["ad"] == "Mikser" and x(i)["deger"] == 1000)
try: T.ekle("ben", "https://m.com/a"); d("aynı sayfa ikinci kez", False)
except T.Hata: d("aynı sayfa ikinci kez eklenmedi", True)
d("aynı fiyat: bildirim yok", T.isle(x(i)) == "ayni" and not gon)
F["f"] = 900.0; d("ilk farklı değer: yalnız aday, bildirim yok", T.isle(x(i)) == "aday" and not gon and x(i)["deger"] == 1000)
d("ikinci bakış aynı: kaydedildi + bildirildi", T.isle(x(i)) == "degisti" and len(gon) == 1 and "900,00 ₺" in gon[0]["metin"] and "düştü" in gon[0]["metin"], gon)
F["f"] = 1.0; T.isle(x(i)); F["f"] = 900.0; d("bir anlık yanlış değer alarm vermedi", T.isle(x(i)) == "ayni" and len(gon) == 1 and x(i)["aday"] is None)
T.degistir(i, "ben", {"hedef": "800"}); F["f"] = 850.0; T.isle(x(i)); T.isle(x(i)); d("hedefin üstünde: sessiz", len(gon) == 1 and x(i)["deger"] == 850)
F["f"] = 790.0; T.isle(x(i)); T.isle(x(i)); d("hedefe inince bildirdi", len(gon) == 2 and "Hedefe indi" in gon[1]["metin"], gon)
F["h"] = T.Izinsiz("Site izin vermiyor (403)."); [T.isle(x(i)) for _ in range(3)]
d("site izin vermeyince 3 denemede durdu ve söyledi", x(i)["durum"] == "durdu" and "durdu" in gon[-1]["metin"], x(i)); F["h"] = None
T.degistir(i, "ben", {"durum": "acik"}); d("yeniden açılınca hata silindi", x(i)["hata"] is None and x(i)["durum"] == "acik")
F["m"] = "Ürün tükendi"; j = T.ekle("ben", "https://m.com/b", tur="yazi", aranan="STOKTA"); F["m"] = "Ürün Stokta var"; T.isle(x(j)); T.isle(x(j))
d("yazı takibi: «STOKTA» görününce bildirdi", x(j)["var_mi"] == 1 and "göründü" in gon[-1]["metin"], gon[-1])
d("geçmiş tutuluyor", len(T.gecmis(i)) == 4, T.gecmis(i))
T.degistir(j, "ben", {"islem": "sil"}); d("silindi", x(j) is None and len(T.liste()) == 1)
with vt.Islem() as c: c.execute("UPDATE takip SET sonraki = 0")
d("zamanlayıcı turu sırası geleni işledi", T.bir_tur() == 1 and T.bir_tur() == 0)
# --- anlam
A.klasor = lambda: "/tmp/e5"
n = {}
for b, l in {"Fiyat kararı": ["Ocak başında ekmeğe zam yaptık, 12 liradan 15 liraya çıktı"], "Araba": ["Kamyonetin fren balataları değişti, 40 bin km'de yine bakılacak"], "Fırın bakımı": ["Hamur makinesinin kayışı koptu, usta yarın gelecek"],
             "Güneş paneli": ["İnverter 24V, bataryalar LiFePO4 314Ah"], "Doktor": ["Tansiyon ilacı sabah aç karnına"], "Çocuk okulu": ["Veli toplantısı perşembe 18:00"], "Tatil": ["Antalya'da otel baktık, temmuz pahalı"]}.items():
    n[b] = N.not_olustur(b, "ben"); [N.satir_ekle(n[b], "ben", "yazi", m) for m in l]
t = time.time(); d("notlar işlendi", A.guncelle() == 0 and vt.deger("SELECT COUNT(*) FROM anlam_not_") == 7); print("  7 not %.1f sn" % (time.time() - t))
S_ = [("ekmek ücretini ne zaman artırmıştık", "Fiyat kararı"), ("aracın bakımı", "Araba"), ("arızalı makine", "Fırın bakımı"), ("elektrik üretimi pil", "Güneş paneli"), ("hangi hapı ne zaman içeceğim", "Doktor"), ("okuldaki görüşme saat kaçta", "Çocuk okulu"), ("deniz kenarı konaklama", "Tatil")]
isabet = 0
for q, b in S_:
    r = A.ara(q, esik=0); isabet += bool(r and r[0][0] == n[b]); print("  %-38s → %s" % (q, [(next(k for k, v in n.items() if v == a), p) for a, p, _ in r[:3]]))
d("anlam araması: 7 sorudan en az 6'sında ilk sırada doğru not", isabet >= 6, isabet)
d("kelime araması bunları bulamıyordu", not N.not_listesi("ekmek ücretini ne zaman artırmıştık"))
N.satir_ekle(n["Tatil"], "ben", "yazi", "Uçak bileti alındı"); d("değişmeyen notlar yeniden işlenmedi", A.guncelle(0) == 1); A.guncelle()
with vt.Islem() as c: c.execute("UPDATE not_ SET silindi = ? WHERE id = ?", (vt.simdi(), n["Doktor"]))
d("silinen not aramada çıkmıyor", all(a != n["Doktor"] for a, _, _ in A.ara("ilaç", esik=0))); A.guncelle(); d("silinen notun parçaları temizlendi", vt.deger("SELECT COUNT(*) FROM anlam WHERE not_id = ?", n["Doktor"]) == 0)
d("birleştirme: kelimeyle bulunan üstte", A.birlestir([5, 6], [(9, .9, ""), (6, .8, "")]) == [6, 5, 9] or A.birlestir([5, 6], [(9, .9, ""), (6, .8, "")])[:2] in ([5, 6], [6, 5]))
y = V / "yedek.sqlite"; vt.yedekle(str(y)); import sqlite3
d("yedekte yeni tablolar da var", {"takip", "takip_olcum"} <= {r[0] for r in sqlite3.connect(y).execute("SELECT name FROM sqlite_master WHERE type='table'")} and sqlite3.connect(y).execute("SELECT COUNT(*) FROM takip").fetchone()[0] == 1)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
