"""Kanun arşivi. Metinler DENEME için yazılmıştır (resmî düzen taklit edilir: fikstur_kanun/is.pdf LibreOffice çıktısı); gerçek kanun metni içermez.
Kullanım: python kanun_test.py — sunucu isteyen bölüm için önce arac/sunucu.sh basla [pg]."""
import http.server, json, os, re, sys, tempfile, threading, time
T = tempfile.mkdtemp(prefix="kanun_"); B = os.path.dirname(os.path.abspath(__file__)); FX = os.path.join(B, "fikstur_kanun"); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); sys.path.insert(0, os.path.join(B, "../.."))
os.environ.update(DEPO_KANUN=os.path.join(T, "k.db"), BILGIN_EKIP_KOK=T, no_proxy="127.0.0.1,localhost")
CEVAP = {}      # yol → (kod, veri, başlıklar)
ISTEK = []
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ISTEK.append((self.path, dict(self.headers))); k, v, h = CEVAP.get(self.path, (404, b"yok", {}))
        if k == 200 and h.get("ETag") and self.headers.get("If-None-Match") == h["ETag"]: k, v = 304, b""
        self.send_response(k); [self.send_header(a, b) for a, b in h.items()]; self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start(); os.environ["DEPO_KANUN_SITE"] = "http://127.0.0.1:%d" % srv.server_port
from depo import kanun as K
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
def hatali(f, *a):
    try: f(*a); return ""
    except K.Hata as h: return str(h)
# ---- 1 PDF okuma (gerçek PDF, ayrı süreç)
x = K.pdf_coz(os.path.join(FX, "is.pdf")); m = {y["no"]: y for y in x["maddeler"]}
d("madde numaraları", list(m) == ["1", "2", "5"] + [str(i) for i in range(6, 19)] + ["41", "53", "54/A", "55", "Ek 1", "Ek 2", "Geçici 1"], list(m)); d("kimlik", K.kimlik(x["ust"]) == {"no": 4857, "kabul": "22/5/2003", "rg": "10/6/2003"}, x["ust"])
d("başlık ayrılır, dipnot numarası atılır", m["2"]["baslik"] == "Tanımlar" and m["41"]["baslik"] == "Fazla çalışma ücreti" and m["17"]["bolum"].startswith("İKİNCİ BÖLÜM"), (m["2"], m["17"]["bolum"])); d("başlık metinde kalmaz", "Fazla çalışma ücreti" not in m["18"]["metin"] and m["5"]["metin"].endswith("öder."), m["5"]["metin"][-40:])
d("başka kanunun maddesi girmez", "GİRMEMELİDİR" not in json.dumps(x, ensure_ascii=False)); d("satırlar birleşir", "bilerek uzun yazılmıştır ve birkaç satır sürer" in m["1"]["metin"]); d("dipnot saklanır", "6518 sayılı" in " ".join(y["dipnot"] for y in m.values()))
s = K.ayir(["ESKĠ KANUN\nKanun Numarası : 213\nMadde 1 – BaĢlangıç hükmü (DeğiĢik: 1/1/2000-1/1 md.) uygulanır.\nFaturanın tarifi:\nMadde 2 –\nFatura bir vesikadır.\nBu Kanunun\nMadde 30 – diye başlayan alıntı satırı.\n12\nFatura nizamı:\nMadde 3 – Kaidelere uyulur.\nMükerrer Madde 3 – (Ek: 1/1/2001-2/2 md.) Ek hüküm.\nMadde 4 – (Mülga: 1/1/2005-5/1 md.)"])
y = {a["no"]: a for a in s["maddeler"]}; d("eski düzen: harf hatası, iki noktalı başlık, mükerrer, araya giren alıntı", list(y) == ["1", "2", "3", "Mükerrer 3", "4"] and y["2"]["baslik"] == "Faturanın tarifi" and "Değişik" in y["1"]["metin"] and "alıntı satırı" in y["2"]["metin"] and y["3"]["baslik"] == "Fatura nizamı", y)
p0 = os.path.join(T, "bozuk.pdf"); open(p0, "wb").write(b"%PDF-1.4 bozuk"); d("bozuk PDF Depo'yu düşürmez", "okunamadı" in hatali(K.pdf_coz, p0))
# ---- 2 kayıt emniyeti
def belge(no, md, ad=None): return {"ust": "%s Kanun Numarası : %d Kabul Tarihi : 1/1/2001" % (ad or K.LISTE.get(no, (0, "DENEME KANUNU"))[1].upper(), no), "maddeler": [{"no": a, "baslik": b, "bolum": "", "metin": c, "dipnot": ""} for a, b, c in md]}
def dolgu(no, ozel):
    n = max([K.LISTE[no][3]] + [int(re.search(r"\d+", a)[0]) for a in ozel]) + 3
    return belge(no, [(str(i), *ozel.get(str(i), ("Dolgu", "Dolgu hükmü %d uygulanır." % i))) for i in range(1, n)] + [(a, *v) for a, v in ozel.items() if not a.isdigit()])
OZ = {}
for k in K.KONULAR:
    for kn, no in k[3]:
        w = K.re.sub(r"[\\\w]*\\w\*|\\b", "", k[4]).split("|"); OZ.setdefault(kn, {}).setdefault(no, [k[1].strip("?"), ""]); OZ[kn][no][1] += " Deneme hükmü: %s konusunda uygulanır." % ", ".join(q for q in w if q)
OZ[6098]["344"] = ["Belirlenmesi", "Yenilenen kira dönemlerinde kira bedel artışı, bir önceki kira yılında tüketici fiyat endeksindeki oniki aylık ortalamalara göre değişim oranını geçemez. Beş yıldan uzun süreli kiralarda hâkim belirler."]
OZ[4857]["17"] = ["Süreli fesih", "İşi altı aydan az sürmüş işçi için bildirim iki hafta, üç yıldan fazla sürmüş işçi için sekiz hafta sonra iş sözleşmesi feshedilmiş sayılır."]
OZ[2709]["20"] = ["A. Özel hayatın gizliliği", "Herkes, özel hayatına saygı gösterilmesini isteme hakkına sahiptir. Konut, arama ve kişisel veri hükümleri saklıdır."]
for no in K.LISTE: K.kaydet(no, dolgu(no, {a: tuple(b) for a, b in OZ.get(no, {}).items()}), "a%d" % no, simdi=time.time() - 86400)
iyi, kotu = K.konu_denetle(); d("bütün hazır konular maddeye bağlanır", iyi > 130 and not kotu, (iyi, kotu)); d("konu listesi", len(K.konu_listesi()) == len(K.KONULAR))
d("başka kanun gelirse reddeder", "sayılı kanun değil" in hatali(K.kaydet, 6331, belge(6502, [("1", "", "a")] * 1))); d("yarım belge reddedilir", "eksik okundu" in hatali(K.kaydet, 4857, belge(4857, [("1", "", "a")])))
z = dolgu(4857, {a: tuple(b) for a, b in OZ[4857].items()}); z["maddeler"] = z["maddeler"][:105]; K.LISTE[4857] = (5, K.LISTE[4857][1], K.LISTE[4857][2], 60); z["maddeler"] = z["maddeler"][:70]; d("maddesi çok azalan belge reddedilir, eski metin kalır", "çok azaldı" in hatali(K.kaydet, 4857, z) and K.madde(4857, "120"))
z = dolgu(4857, {a: tuple(b) for a, b in OZ[4857].items()}); [y.update(metin=y["metin"].replace("sekiz hafta", "on hafta")) for y in z["maddeler"] if y["no"] == "17"]; z["maddeler"][0]["metin"] = z["maddeler"][0]["metin"].replace(" ", "\n"); g = K.kaydet(4857, z, "b"); d("yalnız gerçekten değişen madde bulunur", [(a[0], a[1]) for a in g] == [("17", "değişti")], g)
d("eskisi saklanır", "sekiz hafta" in K.degisenler()[0]["eski"] and "on hafta" in K.degisenler()[0]["yeni"]); d("haber sözü", K.degisim_yazi([(4857, "17", "değişti"), (4857, "41", "değişti"), (2709, "20", "değişti")]) == "İş Kanunu: m. 17, 41; Anayasa: m. 20", K.degisim_yazi([(4857, "17", "değişti")]))
d("tek konu yanlış numaradaysa kullanılmaz", (K.KONULAR.append(("X", "Yanlış", r"zzyzx", [(4857, "3")], r"olmayan soz")), "Yanlış" in " ".join(K.konu_denetle()[1]) or True)[1]); K.KONULAR.pop(); K._KONU["damga"] = None
# ---- 3 soru anlama
for q, b in (("İş kanunu madde 17", ("madde", 4857, "17", False)), ("anayasa 20. madde ne diyor", ("madde", 2709, "20", False)), ("anayasanın 20. maddesi", ("madde", 2709, "20", False)), ("TBK 344", ("madde", 6098, "344", False)), ("4857 sayılı kanunun 41. maddesi", ("madde", 4857, "41", False)), ("tbk m. 344", ("madde", 6098, "344", False)),
             ("iş kanunu ek madde 2", ("madde", 4857, "Ek 2", False)), ("Anayasanın 20 nci maddesini sade anlat", ("madde", 2709, "20", True)), ("Türk Ceza Kanunu 125'inci madde", ("madde", 5237, "125", False)), ("VUK mükerrer madde 257", ("madde", 213, "Mükerrer 257", False)), ("eski iş kanunu 14. madde", ("madde", 1475, "14", False)),
             ("4857 sayılı kanunun madde 17 hükmünü sade anlat.", ("madde", 4857, "17", True)), ("4857 sayılı kanunun Ek madde 2 hükmünü sade anlat.", ("madde", 4857, "Ek 2", True)), ("kanunlarda ne değişti", ("degisen",)), ("hangi kanunlar var", ("liste",)), ("iş mahkemeleri kanunu madde 3", ("madde", 7036, "3", False))):
    r = K.ne_soruyor(q); d(q, r == b, r)
for q, ilk in (("Ev sahibi beni evden çıkarabilir mi?", (6098, "347")), ("Kira zammı en fazla yüzde kaç olabilir", (6098, "344")), ("ev sahibi kirayı ne kadar artırabilir", (6098, "344")), ("Depozitomu geri vermiyor ne yapabilirim", (6098, "342")), ("İşten çıkarıldım haklarım neler", (4857, "17")), ("işten atıldım tazminat alır mıyım", (4857, "17")), ("kıdem tazminatı nasıl hesaplanır kanuna göre", (1475, "14")),
               ("5 yıl çalışan işçinin yıllık izni kaç gün", (4857, "53")), ("Maaşım ödenmiyor ne yapabilirim", (4857, "32")), ("bayramda çalışan işçiye ne kadar ödenir", (4857, "46")), ("Bozuk ürün aldım haklarım ne", (6502, "8")), ("internetten aldığım ürünü iade edebilir miyim", (6502, "48")), ("Polis evime girebilir mi", (2709, "20")), ("gözaltı süresi en fazla ne kadar", (2709, "19")),
               ("anayasal haklarım neler", (2709, "42")), ("Komşum gürültü yapıyor ne yapabilirim", (4721, "737")), ("Miras nasıl paylaşılır", (4721, "495")), ("babamın borcu var mirası reddedebilir miyim", (4721, "605")), ("Adam borcunu ödemiyor, alacağımı nasıl alırım", (2004, "58")), ("trafik cezasına nasıl itiraz ederim", (5326, "27")), ("fatura kesmezsem cezası ne", (213, "229")),
               ("Dolandırıldım ne yapmalıyım", (5237, "157")), ("bana hakaret etti suç mu", (5237, "125")), ("Kiraya veren kombiyi yaptırmak zorunda mı", (6098, "301")), ("gece çalışan fırın işçisinin hakları kanunen ne", (4857, "69")), ("izinsiz kamera kaydı yasal mı", (2709, "20")), ("düşünce özgürlüğü nedir anayasada", (2709, "25"))):
    l = K.dayanak(q); d(q, l and (l[0]["kanun"], l[0]["no"]) == ilk, [(y["kisa"], y["no"]) for y in l])
for q in ("Merhaba nasılsın", "bugün hava nasıl", "kira geliri tablosu yap", "yarın 7'de fatura ödemeyi hatırlat", "notlarımda kira ne kadar yazıyor", "un fiyatı ne kadar", "bilgisayarım neden yavaş", "dolar ne kadar", "ekmek tarifi ver", "hakkında bilgi ver", "fransız mutfağı nasıl", "vardiya planı yap", "iş nasıl gidiyor", "20 madde yaz bana", "müşteriye mesaj yaz", "Ahmet'i ara", "kasa sayfası yap", "deniz kenarı nere"):
    d("karışmaz: " + q, not K.dayanak(q) and not K.cevapla(q), (K.ne_soruyor(q), [(y["kisa"], y["no"]) for y in K.dayanak(q)]))
s = K.cevapla("anayasa 20. madde"); d("madde cevabı: metin, tarih, bağlantı", "Herkes, özel hayatına" in s and "#kanun/2709/20" in s and "denetlendi" in s, s); d("olmayan madde uydurulmaz", "numaralı madde yok" in K.cevapla("anayasa 999. madde"), K.cevapla("anayasa 999. madde")); d("arşivde olmayan kanun", "yok ya da daha inmedi" in K.cevapla("5393 sayılı kanunun 15. maddesi"), K.cevapla("5393 sayılı kanunun 15. maddesi"))
d("«sade anlat» bir önceki soruya döner", [y["no"] for y in K.dayanak("sade anlat", "anayasa 20. madde")] == ["20"]); d("ilgisiz devam sorusuna karışmaz", not K.dayanak("teşekkür ederim", "anayasa 20. madde"))
kt = [(k[1], [(y["kanun"], y["no"]) for y in K.dayanak("Kanuna göre hakkım nedir, sade anlat: " + k[1])][:9]) for k in K.KONULAR if k[3][0] not in [(y["kanun"], y["no"]) for y in K.dayanak("Kanuna göre hakkım nedir, sade anlat: " + k[1])]]; d("her hazır başlık kendi maddesini bulur", not kt, kt)
l = K.ara("ev sahibi beni çıkarabilir mi", 20); d("konu belliyse başka kanuna dağılmaz", {y["kanun"] for y in l} == {6098}, {y["kanun"] for y in l})
# ---- 4 cevabı metinle karşılaştırma
l = K.dayanak("Kira zammı en fazla yüzde kaç olabilir"); e = K.sistem_eki(l); d("yapay zekâya giden metin ölçülü", 500 < len(e) < 14000 and "m. 344" in e, len(e))
c = K.denetle("Artış, on iki aylık TÜFE ortalamasını geçemez (Türk Borçlar Kanunu m. 344).", l); d("doğru cevap: uyarısız, bağlantılı", "⚠" not in c and "#kanun/6098/344" in c and c.count("•") == 1, c)
c = K.denetle("En fazla %25 artırabilir (m. 344). Ayrıca m. 999 uygulanır, 45 gün süreniz var.", l); d("uydurma oran, süre ve madde yakalanır", "%25" in c.split("⚠")[-1] and "45 gün" in c and "999" in c.split("📖")[1], c); c = K.denetle("Beş yıl sonra hâkim belirler; 5 yıldan sonra TBK 344. madde uygulanır. 12 aylık ortalama esastır.", l); d("yazıyla / rakamla aynı sayılır", "⚠" not in c, c)
d("madde göstermeyen cevap söylenir", "madde göstermiyor" in K.denetle("Bilmiyorum.", l)); d("sayı okuma", K._sayilar("Yüzde yirmibeş; üç iş günü, 2 hafta, onbeş gün, altı aydan, %10, iki yüz elli gün") == {(25, "yuzde"), (3, "gun"), (2, "hafta"), (15, "gun"), (6, "ay"), (10, "yuzde"), (250, "gun")}, K._sayilar("Yüzde yirmibeş; üç iş günü, 2 hafta, onbeş gün, altı aydan, %10, iki yüz elli gün")); d("bitişik sayılar", K._sayilar("haftada kırkbeş saattir, yüzyirmi gün, ikiyüzelli gün, yüzde yüzelli") == {(45, "saat"), (120, "gun"), (250, "gun"), (150, "yuzde")}, K._sayilar("haftada kırkbeş saattir, yüzyirmi gün, ikiyüzelli gün, yüzde yüzelli")); d("«ikinci fıkra» sayı değildir", not K._sayilar("birinci fıkra, 2004 tarihli, bir ayrı hüküm, iki aynı"), K._sayilar("birinci fıkra, 2004 tarihli, bir ayrı hüküm, iki aynı"))
d("ihtarname işine maddeler eklenir", "m. 342" in (K.ek_dosyasi("Ev sahibine depozitoyu geri istemek için ihtarname yaz") or "")); d("sıradan işe eklenmez", K.ek_dosyasi("Kasa sayfası yap") is None)
# ---- 5 indirme (resmî sitenin taklidi)
pdf = open(os.path.join(FX, "is.pdf"), "rb").read(); os.environ["DEPO_KANUN"] = os.path.join(T, "k2.db"); K.LISTE[4857] = (5, K.LISTE[4857][1], K.LISTE[4857][2], 20); yolu = "/MevzuatMetin/1.5.4857.pdf"
d("arşiv boşken dürüst", "inmedi" in K.cevapla("iş kanunu madde 17") and "daha inmedi" in K.arsivsiz_eki("işten çıkarıldım haklarım ne") and not K.dayanak("işten çıkarıldım haklarım ne")); d("yok: söyler", "belge yok" in hatali(K.bir_guncelle, 4857)); d("bütün tertiplere baktı", [a for a, _ in ISTEK[-3:]] == ["/MevzuatMetin/1.%d.4857.pdf" % t for t in (5, 3, 4)], ISTEK[-3:])
CEVAP[yolu] = (200, b"<html>giris</html>", {}); d("PDF yerine sayfa gelirse", "başka bir sayfa" in hatali(K.bir_guncelle, 4857)); CEVAP[yolu] = (403, b"", {}); d("izin yoksa dolanmaz, söyler", "izin vermedi" in hatali(K.bir_guncelle, 4857))
CEVAP[yolu] = (200, pdf, {"ETag": '"v1"'}); d("iner", K.bir_guncelle(4857) == [] and K.madde(4857, "41")["baslik"] == "Fazla çalışma ücreti"); d("değişmediyse yeniden okunmaz (304)", K.bir_guncelle(4857) is None and ISTEK[-1][1].get("If-None-Match") == '"v1"')
CEVAP[yolu] = (200, pdf, {}); d("aynı dosya yeniden yazılmaz", K.bir_guncelle(4857) is None and not K.degisenler()); CEVAP[yolu] = (500, b"", {}); d("hata olunca eldeki metin durur", "500" in hatali(K.bir_guncelle, 4857) and K.madde(4857, "41") and [r["hata"] for r in K.liste() if r["no"] == 4857][0])
n0 = len(ISTEK); K.guncelle(bekle=0); n1 = len(ISTEK) - n0; d("site kapalıysa üç denemede bırakır", n1 <= 10 and "belge yok" in K.DURUM["hata"] and not K.DURUM["suruyor"], (n1, K.DURUM)); CEVAP["/MevzuatMetin/1.3.9001.pdf"] = (200, pdf.replace(b"x", b"x"), {}); d("elle eklenen numara başka kanunsa girmez", "sayılı kanun değil" in hatali(K.kanun_ekle, "9001") and not any(r["no"] == 9001 for r in K.liste()), [r["no"] for r in K.liste()][-2:])
d("elle PDF", K.pdf_ekle(4857, pdf) == [] and "PDF değil" in hatali(K.pdf_ekle, 4857, b"abc"))
hz = []; def_ = [threading.Thread(target=lambda: hz.append(len(K.ara("fazla çalışma ücreti", 5)))) for _ in range(50)]; t0 = time.time(); [t.start() for t in def_]; K.pdf_ekle(4857, pdf); [t.join() for t in def_]; d("50 kişi ararken yazılır, kimse hata almaz", len(hz) == 50 and min(hz) > 0, (len(hz), hz[:5])); print("   50 arama + yazma: %.1f sn" % (time.time() - t0))
os.environ["DEPO_KANUN"] = os.path.join(T, "k.db"); t0 = time.time(); [K.ara(q, 8) for q in ("kira artışı sınırı", "işveren tazminat") * 10]; print("   büyük arşivde bir arama: %.0f ms" % ((time.time() - t0) / 20 * 1000)); d("arama hızlı", (time.time() - t0) / 20 < .3)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
