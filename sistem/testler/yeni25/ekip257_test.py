"""Ekip 2.5.7 (24.12.2026 gecesi, iş 58 ve 61): SVG ad alanı kaynak sanılmaz; kendi sayfasındaki «Kaydet» onay istemez ve onay yolu çökmez; ek denetçi yalnız hakem;
Excel denemesi yazım biçimine takılmaz; teslimde deneme kopyası yok."""
import os, sys, tempfile, time, types; T = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = T; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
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
# kısa araç tarifleri: 49 bin harflik başlangıç yarıya indi
from bilgin_ekip import kodcu as KC, ayar as AY
U = "Executes a given PowerShell command.\n\nBe aware: OS: win32, Shell: powershell\n" + "x " * 3000
J = {"tools": [{"type": "function", "function": {"name": a_, "description": U, "parameters": {"type": "object", "properties": {"command": {"type": "string", "description": "uzun " * 60}}, "required": ["command"]}}} for a_ in ("bash", "masaustu_Click", "bilgin_denetle")]}
KC.arac_kisalt(J); F_ = [x["function"] for x in J["tools"]]
d("araç tarifi kısaldı; ad, parametre, zorunluluk aynı; bizim araç değişmedi", len(F_[0]["description"]) < 700 and "5.1" in F_[0]["description"] and len(F_[1]["description"]) <= 325 and F_[2]["description"] == U and all(f_["parameters"]["required"] == ["command"] and f_["parameters"]["properties"]["command"]["type"] == "string" for f_ in F_), F_[0])
F0 = F_[0]["description"]; KC.arac_kisalt(J); d("ikinci kez kısaltınca kabuk bilgisi kaybolmaz (önbellek de bozulmaz)", J["tools"][0]["function"]["description"] == F0, J["tools"][0]["function"]["description"][:120])
Y_ = KC.yapilandirma({"model": {"adres": "http://127.0.0.1:8090", "ad": "q", "baglam": 49152}}); d("OpenCode: kendi kısa talimatımız, gereksiz araçlar kapalı", "Türkçe" in Y_["agent"]["build"]["prompt"] and Y_["permission"]["task"] == "deny" and Y_["permission"]["bash"]["*"] == "allow")
# uzun dosyayı baştan yazma döngüsü (iş 66)
from bilgin_ekip import motor as MO; import json as js, io
OL = []; MO.isnesnesi.oldur = lambda p: OL.append("öldür")
class Pr:
    def __init__(s, l): s.stdout, s.stderr, s.returncode = iter([js.dumps(x).encode() for x in l]), io.BytesIO(b""), 0
    def poll(s): return 0
    def wait(s): pass
kl = Path(T) / "kasa"; kl.mkdir(); (kl / "kasa.html").write_text("x" * 25000)
def yz(n, st="completed", boy=25000, ad="kasa.html"): return {"sessionID": "s1", "part": {"id": "p%d" % n, "type": "tool", "tool": "write", "state": {"status": st, "input": {"filePath": str(kl / ad), "content": "x" * boy + str(n)}, "output": "Wrote file successfully." if st == "completed" else "Error: You must read file before overwriting it"}}}
def izle(l): c_ = MO.Calisma(); MO._izle(types.SimpleNamespace(iptal=False, calisma=kl, olay=lambda m, t="": OL.append(m) and False), Pr(l), c_, 60); return c_
c_ = izle([yz(1), yz(2), yz(3), yz(4)]); d("üçüncü kez baştan yazınca durdurulur", c_.durma == "buyuk_yazim" and c_.buyuk_ad == "kasa.html" and len(c_.araclar) == 3, (c_.durma, len(c_.araclar)))
c_ = izle([yz(1), yz(2, "error"), yz(3)]); d("«önce oku» hatası alan uzun yazış hemen durdurulur", c_.durma == "buyuk_yazim" and len(c_.araclar) == 2, (c_.durma, len(c_.araclar)))
c_ = izle([yz(1), yz(2), yz(3, boy=900), yz(4, boy=900), yz(5, boy=900)]); d("kısa dosya ve bir kez baştan yazış serbest", c_.durma == "", c_.durma)
ok_ = lambda n, boy, arac="read": {"sessionID": "s1", "part": {"id": "o%d" % n, "type": "tool", "tool": arac, "state": {"status": "completed", "input": {"filePath": str(kl / "kasa.html"), "bas": n}, "output": "y" * boy}}}
c_ = izle([ok_(i_, 26000, ("read", "bilgin_satir_oku", "bilgin_dosya_oku")[i_ % 3]) for i_ in range(8)]); d("değişmeyen dosyayı dördüncü kez baştan okuyunca durdurulur", c_.durma == "tekrar_okuma" and len(c_.araclar) == 4, (c_.durma, len(c_.araclar)))
c_ = izle([ok_(1, 26000), ok_(2, 26000), yz(3, boy=900), ok_(4, 26000), ok_(5, 26000)] + [ok_(i_, 3000) for i_ in range(6, 11)]); d("değiştirip okuma ve parça parça okuma serbest", c_.durma == "", (c_.durma, len(c_.araclar)))
hy_ = lambda n, h=True: {"sessionID": "s1", "part": {"id": "h%d" % n, "type": "tool", "tool": "bash", "state": {"status": "completed", "input": {"command": "komut %d" % n}, "output": ("Traceback: farklı hata %s" % ("abcdefghijklmnop"[n % 16] * 9)) if h else "tamam %d" % n}}}
_es = MO.FREN["zorlanma_sn"]; MO.FREN["zorlanma_sn"] = -1
def izle2(l, b_=None): b_ = b_ or types.SimpleNamespace(iptal=False, calisma=kl, olay=lambda m, t="": OL.append(m) and False); c_ = MO.Calisma(); MO._izle(b_, Pr(l), c_, 60); return c_, b_
c_, b_ = izle2([hy_(i_, i_ % 3 != 0) for i_ in range(14)]); d("birbirinden farklı hatalarla uğraşırken yol değiştirilir", c_.durma == "zorlanma" and len(c_.araclar) == 8 and len(c_.son_hatalar) == 3, (c_.durma, len(c_.araclar), c_.son_hatalar))
c_, _ = izle2([hy_(i_, i_ % 3 != 0) for i_ in range(14)], b_); d("aynı işte ikinci kez kesilmez", c_.durma == "", c_.durma)
c_, _ = izle2([hy_(i_, i_ % 4 == 0) for i_ in range(16)]); d("olağan dene-düzelt serbest", c_.durma == "", c_.durma)
MO.FREN["zorlanma_sn"] = _es
c_, _ = izle2([hy_(i_) for i_ in range(14)]); d("ilk beş dakikada kesilmez", c_.durma == "", c_.durma)
G = lambda **k: dict({"gecti": False, "test_var": True, "gecen": 2, "toplam": 2, "maddeler": [{"durum": "denetci_kaldi"}, {"durum": "kesin_gecti"}]}, **k)
d("yalnız denetçi görüşü kaldıysa ayırt edilir", MO.Motor._yalniz_gorus(G()) and not MO.Motor._yalniz_gorus(G(gecen=1)) and not MO.Motor._yalniz_gorus(G(maddeler=[{"durum": "kesin_kaldi"}, {"durum": "denetci_kaldi"}])) and MO.Motor._yalniz_gorus(G(test_var=False)) and not MO.Motor._yalniz_gorus(G(test_var=False, maddeler=[{"durum": "denetci_kaldi"}, {"durum": "belirsiz"}, {"durum": "denetci_gecti"}])))
_c = "## Cevap\n\n**Ayda 7.776 lira** tutar.\n\n### Hesap\n- Toplam güç: 3 × 4,5 = 13,5 kW\n- C# ile #1 numara"
d("başlık işaretleri atılır, yazı kalır", MO.duz_yazi(_c) == "**Ayda 7.776 lira** tutar.\n\nHesap:\n- Toplam güç: 3 × 4,5 = 13,5 kW\n- C# ile #1 numara", MO.duz_yazi(_c))
d("kod ve başlıksız yazı değişmez", all(MO.duz_yazi(x) == x for x in ("```\n# yorum\n```", "Düz cevap.", "", None)))
_y, _k = Path(T) / "dis.py", Path(T) / "dis_yedek.py"; _y.write_text("a=1"); _k.write_text("a=1"); _x = {"vardi": True, "yol": str(_y), "yedek": str(_k)}
d("yalnız çalıştırılan dış dosya «dokunuldu» sayılmaz", MO.Motor._aynen_duruyor(_x)); _y.write_text("a=2"); d("aynı boyda değişen dosya uyarılır", not MO.Motor._aynen_duruyor(_x)); _y.unlink(); d("silinen dosya uyarılır", not MO.Motor._aynen_duruyor(_x))
d("yedeği olmayan dış dosya uyarılır", not MO.Motor._aynen_duruyor({"vardi": True, "yol": str(_k), "yedek": None}))
for _s, _b in (("Kontrol ettiği sorunlar önceki yanıtımdaki metin hataları", 1), ("**Tüm maddeler doğrulandı.** x", 1), ('{"kanitlar":[', 1), ("Doğrulama scripti: E:/x", 1), ("Etiket sayfası hazır.", 0), ("Sözleşmenin tüm maddeleri kısaca şöyle: kira 3 yıl.", 0), ("Bütün ekmekler sayıldı, geçen yıla göre artış var.", 0)):
    d("iç konuşma süzgeci: " + _s[:30], bool(MO._DENETCIYE.search(_s)) == bool(_b))
_ca = []
def _opc(b, mesaj, *a, **k): c = MO.Calisma(); c.vekil = {"tekrar_kesildi": 1, "tekrar_parca": "aynı şey aynı şey"}; c.oturum = "o"; c.araclar = [{"arac": "bash", "hata": False, "hedef": "x", "cikti": ""}]; _ca.append(mesaj); return c
_eo, MO.opencode = MO.opencode, _opc; _mo = MO.Motor.__new__(MO.Motor); _mo.sunucu = types.SimpleNamespace(durdur=lambda: 0, baslat=lambda *a: 1, hangisi="ana"); _mo._kesim = _mo._tazeleme = 0
_kt = {"kademe": 1, "denemeler": [], "devir": 0, "dis_etki": [], "tikanma": [], "vekil": {}}; _bb = types.SimpleNamespace(iptal=False, degisiklik=[], kanitlar=[], calisma=Path(T), olay=lambda m, t="": OL.append(m) and False)
try:
    for _ in range(6):
        if _mo._sure_bitti(time.time() + 9e5): break
        _cc = _mo._calistir_guvenli(_bb, "iş", "o", "duzeltme", time.time() + 9e5, _kt, {"metin": "x"}, "medya")
    d("kendini tekrarlayan model beşinci kesilmede bırakılır", len(_ca) == 5 and _cc.durma == "model_tekrar" and any("boşa uğraşılmıyor" in x for x in OL), (len(_ca), _cc.durma, _kt["denemeler"]))
    d("önce model tazelenir", _mo._tazeleme >= 1, _mo._tazeleme)
finally: MO.opencode = _eo
import bilgin_ekip.bilgin_mcp as BM
_l = BM.kisa_liste("medya", "Siparişin telefonla alınmasından teslimata kadar olan adımları gösteren sade bir akış şeması çiz, resim olarak ver."); d("resim olarak istenen şemada şema aracı görünür", "sema_ciz" in _l and len(_l) <= 12, _l)
_l = BM.kisa_liste("medya", "Tezgâhtaki ekmeklerin gerçekçi resmini yap"); d("resim işinde şema aracı kalabalık etmez", "sema_ciz" not in _l and "resim_uret" in _l, _l)
from bilgin_ekip.uzman import sema as SM; _sb = types.SimpleNamespace(calisma=Path(tempfile.mkdtemp()), degisiklik=[], kanitlar=[], olay=lambda *a, **k: 0)
SM.arac(_sb, [{"id": "a", "ad": "Bir", "tur": "basla"}, {"id": "b", "ad": "İki", "tur": "bitir"}], [["a", "b"]], "Deneme", "asagi", "akis.png"); d("şema adı çift uzantılı olmaz", (_sb.calisma / "akis.svg").exists() and not list(_sb.calisma.glob("*-png*")), list(_sb.calisma.iterdir()))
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
