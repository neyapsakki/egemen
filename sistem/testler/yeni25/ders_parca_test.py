"""2.9.32: dersler yalnız kendi türünde, kesin iziyle, aynı modelde; büyük iş parça parça, temiz sayfada."""
import json, os, sys, tempfile, types; os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import ayar, dersler as D, motor, parca as P
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:600])
class Md:
    def __init__(s, *c): s.c = list(c); s.ist = []
    def sohbet(s, m, **k): s.ist.append(m); return types.SimpleNamespace(icerik=s.c.pop(0))
# --- dersler
Z = "Excel'de toplam satırını yazarken aralığı ilk satırdan başlat, çünkü kayan aralık yanlış toplar."
a = D.ekle(Z, profil="belge", iz="kalan 3. haftadan sonra yanlış", disla="oyun")
C = "un.xlsx: Kalan 3. haftadan   sonra yanlış (beklenen 40)"
d("aynı hata çıkınca ders gelir", D.izle(C, "un takibi yap", "belge") == [(a, Z)], D.izle(C, "un takibi yap", "belge"))
d("hata çıkmadıysa gelmez", not D.izle("toplam yanlış", "un takibi yap", "belge")); d("başka tür işte gelmez", not D.izle(C, "un takibi yap", "kod")); d("«uymaz» denen işte gelmez", not D.izle(C, "oyun için puan tablosu", "belge"))
d("işin başında kelime benzerliğiyle gelmez", not D.bul("Excel toplam satırı hazırla", profil="belge"))
g = D.model_adi; D.model_adi = lambda: "yeni-model"; d("model değişince eski ders susar", not D.izle(C, "un takibi yap", "belge")); D.model_adi = g
for _ in range(3): D.sonuc([a], False)
d("yaramayan ders emekli olur", not D.izle(C, "un takibi yap", "belge"))
K = {"gecti": False, "eksikler": ["rapor.html: grafik çizilmedi, canvas boş"]}
m = Md(json.dumps({"dersler": [{"kural": "Grafik çizerken önce tuvalin boyutunu ver, çünkü boyutsuz tuval boş kalır.", "iz": "canvas boş", "degil": "video"}, {"kural": "Tabloyu yazarken başlığı kalın yap, çünkü okunması kolaylaşır.", "iz": "böyle bir yazı yok"}]}))
y = D.cikar({"metin": "satış grafiği"}, m, K, {"kanit": []}, True, profil="belge"); d("izi çıktıda olmayan ders yazılmaz", len(y) == 1 and "tuval" in y[0], y)
# --- parçalama
M_ = [{"no": "M%d" % i, "metin": "madde %d" % i} for i in range(1, 8)]
d("çok maddeli uygulama büyüktür", P.buyuk({"metin": "Telefon için stok uygulaması yap"}, M_, None, "kod")); d("küçük iş bölünmez", not P.buyuk({"metin": "Un takibi Excel'i"}, M_[:3], {"yapacagim": ["a"] * 3}, "belge") and not P.buyuk({"metin": "küçük program yaz"}, M_[:3], None, "kod") and not P.buyuk({"metin": "uygulama", "_sinav": True}, M_, None, "kod"))
pl = P.duzenle([{"ne": "Boş ekranı aç", "maddeler": ["M1", "M9"], "deneme": "açılır"}, {"ne": "Kaydı ekle", "maddeler": ["M1", "M2"]}, {"ne": "kısa"}], [x["no"] for x in M_])
d("açıkta madde kalmaz, uydurma madde girmez", len(pl) == 2 and pl[0]["maddeler"] == ["M1"] and pl[1]["maddeler"] == ["M2", "M3", "M4", "M5", "M6", "M7"], pl); d("bozuk bölme tek parça bırakır", P.duzenle("x", ["M1"]) == [] and P.duzenle([{"ne": "tek parça bu"}], ["M1"]) == [])
p9 = P.duzenle([{"ne": "parça numara %d" % i, "maddeler": ["M%d" % i]} for i in range(1, 8)] + [{"ne": "hepsini birlikte dene"}, {"ne": "son bir kez aç kapat"}], [x["no"] for x in M_]); d("çok parça atılmaz, birleştirilir", len(p9) == 6 and sorted(n for x in p9 for n in x["maddeler"]) == ["M%d" % i for i in range(1, 8)], p9)
d("model hatasında iş yine sürer", P.bol({"metin": "x"}, M_, Md()) == [])
t = P.mesaj("TALİMAT", "İSTEK", M_, pl, 1, [("Boş ekranı aç", "ekran açıldı")], ["a.py"], ["a.py: satır 3: hata"], "/k"); d("parça kısa özetle başlar, bozuk olan önce söylenir", "2. PARÇASINI" in t and "ekran açıldı" in t and "ÖNCE ŞUNU DÜZELT" in t and "madde 2" in t and "madde 1\n" not in t, t)
d("özet kısa, kodsuz", len(P.ozet("a " * 400)) <= 262 and "print" not in P.ozet("tamam ```print(1)``` oldu"))
Mo = motor.Motor(None, None); cag = []; kl = tempfile.mkdtemp(); ol = []
Mo._calistir_guvenli = lambda b, m, ot, ad, bi, ka, is_, pr="", kb="", durum=None: cag.append((m, ot, durum["istek"])) or types.SimpleNamespace(oturum="o%d" % len(cag), durma="bitti", yazi=lambda n=len(cag): "parça %d tamam. SONUÇ: OLDU — ekran gerçekten açıldı" % n)
Mo._degisenler = lambda o: [os.path.join(kl, "a.py")]; Mo._sozdizimi = lambda o: [(os.path.join(kl, "a.py"), "satır 1: hata")] if len(cag) == 1 else []; ka = {}
c = Mo._parcali({"metin": "x"}, types.SimpleNamespace(olay=ol.append, calisma=kl), pl, "T", "İ", M_, {"_kok": kl}, Mo._an() + 2000, ka, "kod", "", {"istek": "eski"})
d("her parça temiz oturumda", len(cag) == 2 and all(x[1] is None for x in cag) and c.oturum == "o2" and "parça 1 tamam" in cag[1][0] and "satır 1: hata" in cag[1][0] and cag[1][2] == cag[1][0], cag); d("kayıtta parçalar görünür", len(ka["parcalar"]) == 2 and any("2 parçada" in x for x in ol), (ka, ol))
d("yapılamayan parça tanınır", P.sonuc("denedim\n**SONUÇ: OLMADI — kurulum yok**")[0] is False and P.sonuc("Baktım, okudum.", ["YOL.md"])[0] is False and P.sonuc("yazdım", ["a.py"])[0] and P.sonuc("SONUÇ: OLDU — komut 3 döndü, gördüm", [])[0], P.sonuc("x", ["YOL.md"]))
cg = []; Mo._calistir_guvenli = lambda b, m, ot, ad, bi, ka, is_, pr="", kb="", durum=None: cg.append(m) or types.SimpleNamespace(oturum="o", durma="bitti", yazi=lambda: "SONUÇ: OLMADI — sanal makine kurulamadı")
kb_ = {}
try: Mo._parcali({"metin": "x"}, types.SimpleNamespace(olay=ol.append, calisma=kl), pl, "T", "İ", M_, {"_kok": kl}, Mo._an() + 2000, kb_, "kod", "", {}); r_ = "sürdü"
except motor.YanlisYol: r_ = "durdu"
d("iş 511: ilk parça iki kez olmazsa üstüne bina kurulmaz", r_ == "durdu" and len(cg) == 2 and "AZ ÖNCE DENEDİN" in cg[1] and "sanal makine" in kb_["yanlis_yol"][0]["neden"], (r_, len(cg)))
mb = Md('{"parcalar": []}'); P.bol({"metin": "Linux"}, M_, mb, {"yollar": [{"ad": "A yolu", "nasil": "n"}, {"ad": "B yolu", "nasil": "böyle"}], "secilen": 1, "ilk_deneme": "aç"}); d("parçalar seçilen yolla yazılır", "SEÇİLEN YOL: B yolu" in mb.ist[0][1]["content"] and P.yol_yazi(None) == "")
import shutil, subprocess
if shutil.which("git"):
    g = subprocess.run(["git", "-C", kl, "log", "--oneline"], capture_output=True, text=True).stdout if os.path.isdir(kl + "/.git") else ""; open(os.path.join(kl, "b.txt"), "w").write("x"); d("biten parça git ile kilitlenir", P.kilitle(kl, "parça") and "parça" in subprocess.run(["git", "-C", kl, "log", "--oneline"], capture_output=True, text=True).stdout, g)
# --- ham: soru sorunca sıradaki söz cevap yerine geçmez
from bilgin_ekip import ham as H, iyilestir
class Dp:
    def __init__(s): s.g = []; s.m = []
    def istek(s, y, yol, g=None, sure=0):
        if y == "POST": s.g.append(g["metin"]); return {"ok": True}
        return {"mesajlar": s.m}
I = types.SimpleNamespace(depo=Dp()); iyilestir._yaz = lambda *a: None; Q = [{"ad": "G1", "sozler": ["yap", "değiştir"], "surum": "v", "sinir_dk": 200}]; H.sozler = lambda: Q
x = {"ad": "G1", "surum": "v", "sozler": ["yap", "değiştir"], "oturum": "deneme-1", "sira": 1, "konusma": [], "basla": 1000, "durum": "suruyor"}; sn_ = {"sonuclar": [x]}; ms = lambda b, t="soru?": [{"rol": "jarvis", "metin": t, "beyin": b, "zaman": "2026-12-25 12:00:00"}]
I.depo.m = ms("niyet"); H._surdur(I, sn_, x, 1100); d("soru varken değişiklik sözü gitmez, soru yazılır", not I.depo.g and x["soru"] == "soru?", (I.depo.g, x)); Q[0]["cevaplar"] = ["bilgisayarda olsun"]; H._surdur(I, sn_, x, 1200); d("cevap yazılınca gider", I.depo.g == ["bilgisayarda olsun"] and "soru" not in x, I.depo.g)
I.depo.m = ms("bekliyor"); d("uzun görev 40 dakikada kesilmez", H._surdur(I, sn_, x, 1000 + 3600 * 2) and x["durum"] == "suruyor"); I.depo.m = ms("pc", "bitti"); H._surdur(I, sn_, x, 9000); d("iş bitince değişiklik sözü gider", I.depo.g[-1] == "değiştir" and x["sira"] == 2, I.depo.g)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
