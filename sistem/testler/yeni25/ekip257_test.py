"""Ekip 2.5.7 (24.12.2026 gecesi, iş 58 ve 61): SVG ad alanı kaynak sanılmaz; kendi sayfasındaki «Kaydet» onay istemez ve onay yolu çökmez; ek denetçi yalnız hakem;
Excel denemesi yazım biçimine takılmaz; teslimde deneme kopyası yok."""
import os, sys, tempfile, types; T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from pathlib import Path
from bilgin_ekip import kontrol as K, tarayici as TB, bilgin_mcp as BM, denetci as D
from bilgin_ekip.uzman import excel as X
ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:600])
h = Path(T) / "uygulama.html"; h.write_text('<svg xmlns="http://www.w3.org/2000/svg"><use xmlns:x="http://www.w3.org/1999/xlink"/></svg><script>document.createElementNS("http://www.w3.org/2000/svg","rect")</script>', "utf-8")
d("SVG ad alanı kaynak sayılmaz (iş 61: 9 dakika boşa gitti)", all(x[1] for x in K.kaynaklar([str(h)], "Uygulama hazır.", set())), K.kaynaklar([str(h)], "", set()))
d("uydurma kaynak yine yakalanır", not K.kaynaklar([str(h)], "Kaynak: https://haber.com/olmayan-yazi", set())[0][1])
d("w3.org'daki sıradan sayfa muaf değil", not K.kaynaklar([], "Bak: https://www.w3.org/standards/abc", set())[0][1])
# tarayıcı: kendi sayfası / yabancı sayfa
s = Path(T) / "is"; s.mkdir(); (s / "a.html").write_text('<title>Fire</title><button onclick="document.title=\'Kaydedildi\'">Kaydet</button>', "utf-8")
class Depo:
    def __init__(s): s.l = []
    def onay_iste(s, i, soru, a): s.l.append("/api/ekip/isci/is/%d" % i); return 5
    def onay_durumu(s, o): return {"durum": "hayir"}
import bilgin_ekip.depo as DP; asil = DP.Depo; DP.Depo = Depo
b = BM.baglam("61", s); DP.Depo = asil
d("araç sürecinde iş numarası sayıdır", b.is_id == 61)
r = TB.calistir(b, "ac", "a.html"); r2 = TB.calistir(b, "tikla", hedef="Kaydet"); d("kendi sayfasındaki «Kaydet» onaysız denendi", "Kaydedildi" in r2 and not b.depo.l, (r2, b.depo.l))
import http.server, threading
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.send_header("Content-Type", "text/html"); s.end_headers(); s.wfile.write(b"<button>Kaydet</button>")
    def log_message(s, *a): pass
sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=sv.serve_forever, daemon=True).start()
sf = TB._sayfa(); sf.context.route("http://magaza.test/**", lambda y: y.fulfill(status=200, content_type="text/html", body="<button>Kaydet</button>"))
sf.goto("http://magaza.test/x")
try: TB.calistir(b, "tikla", hedef="Kaydet"); c = "onaysız bastı"
except Exception as e: c = type(e).__name__
d("yabancı sitede hâlâ onay ister, onay yolu çökmez", c == "Reddedildi" and b.depo.l == ["/api/ekip/isci/is/61"], (c, b.depo.l)); TB.kapat()
# ek denetçi yalnız hakem
Ç = []
def cagir(m, mesaj, aile, tohum, sure=900, butce=0):
    Ç.append((aile or "ana", len(mesaj[1]["content"]), sure)); e = [True, True] if aile else {101: [True, True], 102: [True, not FARK]}[tohum]
    return {"maddeler": [{"no": "M%d" % (i + 1), "karsilandi": v, "alinti": "Haftalık rapor hazır"} for i, v in enumerate(e)]}
D._cagir, D._ek_kurulu, D._ek_denetci = cagir, lambda: True, lambda: "gemma"; M = [{"no": "M1", "metin": "a"}, {"no": "M2", "metin": "b"}]; C = "Haftalık rapor hazır " * 900
FARK = False; r = D.incele("i", M, C, C, None); d("iki örnek anlaşınca ek denetçi çağrılmaz", [x[0] for x in Ç] == ["ana", "ana"] and r["ek_denetci"] == "gerekmedi" and r["maddeler"]["M2"]["karar"] == "karsilandi", Ç)
Ç.clear(); FARK = True; r = D.incele("i", M, C, C, None); d("anlaşamazlarsa hakem: yalnız o madde, kısa metin, 100 sn", [x[0] for x in Ç] == ["ana", "ana", "gemma"] and Ç[2][1] < 7500 and Ç[2][2] == 100 and r["maddeler"]["M2"]["karar"] == "karsilandi" and len(r["maddeler"]["M1"]["oylar"]) == 2, (Ç, r["maddeler"]))
Ç.clear(); r = D.incele("i", M, C, C, None, tam=True); d("kritik işte üçü birden bakar", len(Ç) == 3 and r["ek_denetci"] == "var")
Ç.clear(); r = D.incele("i", M, C, C, None, ornek=1); d("yalnız bilgi işinde tek bakış", len(Ç) == 1 and r["maddeler"]["M1"]["karar"] == "karsilandi", Ç)
# bilgisayarın durumu
from bilgin_ekip import masa as MS
Z = {"bellek": {"toplam_mb": 65536, "bos_mb": 3000}, "kart": {"toplam_mb": 24564, "bos_mb": 1700, "sicaklik": 61}, "disk": [("C", 930, 120), ("E", 1860, 40)], "yonetici": False, "acik_saat": 300,
     "surec": [("Egemen'in beyni", 21000, 6), ("Chrome", 9000, 30), ("Windows hizmetleri", 1200, 1)]}
r = MS.saglik_sozu(Z); d("durum: sorunlar başta, kendi beynini tanır", r.startswith("Göze çarpan: bellek dolmak üzere; Chrome kapatılırsa rahatlar; E: diski dolmak üzere; bilgisayar 12 gündür") and "Egemen'in beyni 21 GB" in r and "61 derece" in r, r)
d("durum: sorun yoksa söyler", MS.saglik_sozu(dict(Z, bellek={"toplam_mb": 65536, "bos_mb": 40000}, disk=[("C", 930, 400)], acik_saat=5)).startswith("Yavaşlatan belirgin bir şey görünmüyor."))
b_ = Path(T) / "b"; (b_ / "x/y").mkdir(parents=True); (b_ / "z").mkdir(); (b_ / "x/y/1").write_bytes(b"0" * 5000000); (b_ / "z/2").write_bytes(b"0" * 1000000); os.symlink(b_ / "x", b_ / "z/bag")
r = MS.buyukler(b_); d("büyük klasörler: sıra doğru, bağ iki kez sayılmaz", [x[0] for x in r] == ["x", "z"] and abs(r[1][1] * 1024 ** 3 - 1000000) < 10, r)
# işletme kuralları becerisi
from bilgin_ekip import beceri as BC
for m_, b_s in (("Telefondan kullanacağım bir gün sonu sayfası yap, kasa.html: sabahki para, nakit satış, kart", {"telefon-uygulamasi", "tarayici-programi", "isletme-hesabi"}), ("Haftalık un takibi için Excel hazırla", {"excel-usta", "isletme-hesabi"}), ("Windows için pencereli stok uygulaması yap", {"windows-programi", "isletme-hesabi"}),
                ("Müşteri kartı uygulaması yap", {"telefon-uygulamasi"}), ("İzmir'de kasaba gezisi yaz", set()), ("Firefox'u anlat, zamanım az", set()), ("Vardiyalı ekip programı yap", {"planlama", "isletme-hesabi"})):
    s_ = set(BC.is_istemi(m_)[1]); d("beceri seçimi: " + m_[:45], s_ == b_s, s_)
# Excel
import xlsxwriter
p = str(Path(T) / "un.xlsx"); k = xlsxwriter.Workbook(p); w = k.add_worksheet("Un"); w.write("C1", 10); k.define_name("Baslangic", "=Un!$C$1")
for i in range(5, 9): w.write_formula("D%d" % i, '=IF(AND(B%d="",C%d=""),"",Baslangic+SUM(B$5:B%d)-SUM(C$5:C%d))' % (i, i, i, i))
k.close(); r = X.dene(p, "Un!B5=50; Un!C5=20", "--bekle", "Un!D5=40")
if r[0] is not None:
    d("dene: noktalı virgülle de olur, devir formülü doğru", r[0], r); d("dene: sözlükle eski biçim", X.dene(p, {"Un!B5": 50, "Un!B6": 5}, {"Un!D6": 65})[0])
    r = X.dene(p, "Un!B5=50", "--bekle", "Un!D4=50"); d("dene: boş hücrede formülün yeri söylenir", not r[0] and "D5" in r[1][0], r)
d("dene: beklenen yoksa nasıl yazılacağı söylenir", "--bekle" in X.dene(p, "Un!B5=5")[1][0])
print("SONUÇ", ok, "geçti", hata, "kaldı"); sys.exit(bool(hata))
