"""Ekip 2.9.38 — gözcü: yanlış yol iş sürerken görülür, durdurulur, sohbetten uyarılır, ikinci kez iş bırakılır (sahte model)."""
import os, sys, tempfile, json, types
K = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = os.path.join(K, "BilginEkip"); os.makedirs(os.path.join(os.environ["BILGIN_EKIP_KOK"], "gunluk"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import gozcu as G, motor
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:600])
class M:
    def __init__(s, *l): s.l, s.g = list(l), []
    def sohbet(s, m, **k): s.g.append(m[-1]["content"]); return types.SimpleNamespace(icerik=json.dumps(s.l.pop(0) if s.l else {}, ensure_ascii=False))
SOZ = "Telefondan tek dokunuşla gerçek Linux masaüstüne girebileyim, içinde Python olsun"
BK = {"maddeler": [{"soz": "gerçek Linux masaüstüne", "gorecek": "pencereli simgeli bir masaüstü görür", "sayilmaz": "siyah yazı ekranı", "oz": True}, {"soz": "içinde Python olsun", "gorecek": "Python programı çalıştırır", "sayilmaz": "", "oz": False}]}
CK = {"secti": True, "yol": "Sayfanın içinde çalışan küçük bir Linux koyuyor", "gorunen": "Siyah bir yazı ekranı", "olmayan": "masaüstü"}
HY = {"maddeler": [{"no": 1, "karar": "hayir", "neden": "Masaüstü açılmaz, yalnız siyah yazı ekranı gelir"}, {"no": 2, "karar": "evet"}]}; EV = {"maddeler": [{"no": 1, "karar": "evet"}, {"no": 2, "karar": "hayir", "neden": "x"}]}
SB = {"karar": "yanlis_yol", "yerine": "siyah yazı ekranı", "neden": "Masaüstü açılmaz, yalnız siyah yazı ekranı gelir"}
L = [(i, "bash a%d" % i, False) for i in range(8)]
m = M(BK, CK, HY, HY, SB); r = G.yon(m, SOZ, L); d("iki karşılaştırma da özde «hayır» derse yanlış", r["durum"] == "yanlis" and r["istenen"] == "gerçek Linux masaüstüne", r); d("beklenen yazılırken adımlar, çıkacak yazılırken söz GÖSTERİLMEZ", "bash a1" not in m.g[0] and "Linux masaüstüne" not in m.g[1] and "bash a1" in m.g[1], m.g[1]); d("iki karşılaştırmanın sırası ters", m.g[2].startswith("BEKLENEN") and m.g[3].startswith("ÇIKACAK"))
d("biri «evet» derse durdurmaz", G.yon(M(BK, CK, HY, EV), SOZ, L)["durum"] == "suphe"); d("özde olmayan madde için durdurmaz", G.yon(M(BK, CK, EV, EV), SOZ, L)["durum"] == "dogru"); d("yol seçilmediyse karar yok", G.yon(M(BK, dict(CK, secti=False), {}, {}), SOZ, L)["durum"] == "secmedi")
d("sözde olmayan beklenti uydurulamaz", G.yon(M({"maddeler": [{"soz": "mavi düğme koy", "gorecek": "mavi büyük bir düğme", "oz": True}]}), SOZ, L)["durum"] == "suphe"); d("bozuk cevap durdurmaz", G.yon(M({}), SOZ, L)["durum"] == "suphe" and G.yon(M(BK, CK, {}, {}), SOZ, L)["durum"] == "suphe")
m = M(BK, CK, HY, HY, SB); G.yon(m, SOZ, L + [(9, "bash python -m bilgin_ekip.uzman.tarayici_linux x", False)]); d("aracın gerçek sınırı söylenir", "Masaüstü, pencere" in m.g[1] and "Kesin sınır" in m.g[2], m.g[1][:400]); d("ilgisiz işe sınır eklenmez", not G.sinirlar(L))
kl = os.path.join(K, "BilginEkip", "isler", "9.kilit"); os.makedirs(kl); A = os.path.join(kl, "adimlar.txt")
class B: iptal = False; is_id = 9; l = []
def olay(m): B.l.append(m)
b = B(); b.olay = olay; T = [1000.0]
def yaz(n, bas):
    with open(A, "a", encoding="utf-8") as f:
        for i in range(n): s = bas + i * 5; f.write("10:%02d:%02d bash adım %d%s\n" % (s // 60, s % 60, i, " ✗ hata" if i == 2 else ""))
m = M(BK, dict(CK, secti=False, yol="bakıyor"), CK, HY, HY, SB, CK, HY, HY, SB); g = G.Gozcu(b, {"id": 9, "metin": SOZ}, [{"metin": "Python açılır"}], m, A, an=lambda: T[0])
yaz(3, 0); T[0] += 80; g.bak(); d("az adımda sormaz", not m.g); yaz(5, 20); g.bak(); d("ilk bakış ~75. saniyede", len(m.g) == 2 and b.yon_dur is None); c = json.load(open(os.path.join(os.environ["BILGIN_EKIP_KOK"], "gunluk", "canli.json"), encoding="utf-8")); d("canlı kayıt: adım, süre, hata", c["is"] == 9 and c["adim_say"] == 8 and c["hatali"] == 2 and "adim_sn" in c, c)
T[0] += 60; yaz(6, 60); g.bak(); d("iki dakikadan sık sormaz", len(m.g) == 2); T[0] += 70; g.bak(); d("yanlış yol durdurulur, telefona yazılır", b.yon_dur and b.yon_dur["durum"] == "yanlis" and any("Yanlış yoldayım" in x for x in B.l), B.l)
mt = motor.Motor.__new__(motor.Motor); mt.sunucu, mt._an, mt._adimlar = None, lambda: T[0], []; mt._degisiklik_kaydet = lambda *a: None; msj = []
def oc(b_, mesaj, *a, **k):
    msj.append((mesaj, a[1]))
    if len(msj) == 2: yaz(8, 200); T[0] += 130; g.bak()
    return types.SimpleNamespace(durma="yanlis_yol" if b_.yon_dur else "", oturum="o1", sure=1, araclar=[], cikis=0, vekil={}, tikanma=[], gezilen=set(), metin=[], hatalar=[], son_hatalar=[], stderr="")
motor.opencode = oc; b.calisma = K; ky = {"kademe": 1, "denemeler": [], "vekil": {}, "tikanma": [], "dis_etki": []}
try: mt._calistir_guvenli(b, "yap", None, "ajan", T[0] + 5000, ky, {"metin": SOZ}); bitti = False
except motor.YanlisYol: bitti = True
d("aynı sohbete kullanıcı gibi yazılır", len(msj) == 2 and msj[1][1] == "o1" and "Buralarda hata yapıyorsun" in msj[1][0] and "sen ne anladın, ne yaptın, nerede yanıldın" in msj[1][0] and SOZ in msj[1][0], msj); d("ikinci kez yanlışsa iş bırakılır", bitti and len(ky["yanlis_yol"]) == 2, ky)
g.bitir(); o = open(os.path.join(kl, "gozcu.md"), encoding="utf-8").read(); d("baştan sona döküm", "yanlış yol: 2 kez" in o and "Hatalı adımlar" in o and "iş bırakıldı" in o, o); print(o[:900])
# Teftiş gözcüyü yoklar
import time
os.makedirs(os.path.join(K, "BilginEkip", "isler", "10.kilit")); yz = []; b2 = B(); b2.olay = olay
d("iş yokken", G.yokla(yz.append, []) == "açık, iş yok"); g2 = G.basla(b2, {"id": 10, "metin": SOZ}, [], None, os.path.join(K, "BilginEkip", "isler", "10.kilit", "adimlar.txt")); time.sleep(1.3)
d("iş sürerken açık", G.yokla(yz.append, [10]).startswith("açık · iş 10") and not yz, yz); n1 = g2.nabiz; time.sleep(1.2); d("her saniye bakıyor", g2.nabiz > n1)
def cok(): raise SystemExit
eski, g2.bak = g2.bak, cok; time.sleep(1.5); d("gözcü çöktü (deneme)", not g2.is_parcasi.is_alive()); g2.bak = eski; r = G.yokla(yz.append, [10]); time.sleep(.3); d("Teftiş yeniden başlatır ve yazar", g2.is_parcasi.is_alive() and len(yz) == 1 and "yeniden başlatıldı" in yz[0] and "1 kez" in r, (yz, r))
g2.nabiz -= 60; p1 = g2.is_parcasi; g2.bak = lambda: time.sleep(3); time.sleep(1.2); g2.nabiz = time.time() - 60; g2.bak = eski; G.yokla(yz.append, [10]); time.sleep(3.5); d("donan gözcü de değiştirilir, çift çalışmaz", len(yz) == 2 and g2.is_parcasi is not p1 and not p1.is_alive() and g2.is_parcasi.is_alive(), yz)
d("biten işin gözcüsü kapanır", G.yokla(yz.append, []) == "açık, iş yok" and g2.bitti)
m = M({}, BK, {}, CK, {}, HY, HY, SB); d("boş cevapta yeniden sorar", G.yon(m, SOZ, L)["durum"] == "yanlis" and len(m.g) == 8, len(m.g))
d("bitmemiş iş yanlış yol sayılmaz", G.yon(M(BK, CK, HY, HY, dict(SB, karar="bitmemis")), SOZ, L)["durum"] == "dogru"); d("yerine ne geldiğini söyleyemezse durdurmaz", G.yon(M(BK, CK, HY, HY, dict(SB, yerine="")), SOZ, L)["durum"] == "suphe")
O = os.path.join(K, "EgemenAI-kaynak", "ham-soz"); os.makedirs(O); json.dump({"ad": "a", "metinler": {"CIKACAK": "YENİ SORU"}, "l": [{"is": 9, "sn": 900, "metin": SOZ, "beklenen": "yanlis"}]}, open(os.path.join(O, "gozcu-olc.json"), "w"))
class M2(M):
    def sohbet(s, m, **k): s.si = getattr(s, "si", []) + [m[0]["content"]]; return M.sohbet(s, m, **k)
i_ = types.SimpleNamespace(model=M2(BK, CK, HY, HY, SB), model_ac=lambda: True); d("eski işle ölçer", G.olc(i_) and not G.olc(i_)); from bilgin_ekip import iyilestir as IY; q = json.load(open(IY.kl("GOZCU-OLCUM.json"), encoding="utf-8"))["l"]; d("denenen soru yalnız ölçümde", q[0]["durum"] == "yanlis" and "YENİ SORU" in i_.model.si and G._DENEME.m is None, (q, i_.model.si[1][:40]))
from bilgin_ekip import ham as HM
json.dump([{"ad": "g", "surum": "1", "sozler": ["x"], "dur": True}], open(os.path.join(O, "sozler.json"), "w")); IY._yaz(HM._yer(), {"sonuclar": [{"ad": "g", "surum": "1", "durum": "suruyor"}]})
for kim, bek in (("Gece denemesi · Egemen", True), ("Egemen · furkan", False)): b3 = B(); b3.olay = olay; b3.iptal = False; G.Gozcu(b3, {"id": 11, "metin": SOZ, "kim": kim}, [], None, A).bak(); d("«dur» yalnız denemeyi durdurur: " + kim, b3.iptal is bek)
# 2.9.49: iz, plan bakışı, kanıt, tıkanma (kullanıcının gönderdiği araştırmadan)
A_ = lambda *l: [(i, x, " ✗ " in x) for i, x in enumerate(l)]
t = G.taahhut(A_(r"write E:\i\1\program\Hesap.cs", *["bash bak %d" % i for i in range(60)], "bash pip install flask", "bash curl http://127.0.0.1:8080", "bash derle ✗ CS1002 eksik")); d("iz: tür, dosya, parça, kapı, hata", "Windows programı" in t["yazi"] and "Hesap.cs" in t["yazi"] and "flask" in t["yazi"] and "8080" in t["yazi"] and "CS1002" in t["yazi"], t)
d("iz: telefon uygulaması ayrılır", G.taahhut(A_(r"write E:\s\app\src\main\java\Ana.kt"))["tur"] == ["Android telefon uygulaması"]); d("iz: python.exe program sayılmaz", G.taahhut(A_("bash python.exe a", r"write E:\i\1\python.exe"))["tur"] == [], G.taahhut(A_(r"write E:\i\1\python.exe")))
KL = os.path.join(K, "BilginEkip", "isler", "20"); os.makedirs(os.path.join(KL, "obj")); open(os.path.join(KL, "Program.cs"), "w").write("using System;\nclass P{static void Main(){Console.WriteLine(1);}}"); open(os.path.join(KL, "obj", "x.exe"), "w").write("a"); open(os.path.join(KL, "kayit.json"), "w").write("{}")
t = G.taahhut([], KL); d("iz: siyah ekran programı", any("penceresiz" in x for x in t["tur"]) and "obj" not in t["yazi"] and "kayit" not in t["yazi"], t); d("kanıt dosyanın içini verir", "Console.WriteLine" in G.kanit(t)); open(os.path.join(KL, "Form.cs"), "w").write("using System.Windows.Forms;"); d("iz: pencereli program", any("pencereli" in x for x in G.taahhut([], KL)["tur"]))
bk_ = os.path.join(K, 'baska'); os.makedirs(bk_); open(os.path.join(bk_, 'Kdv.cs'), 'w').write('class P{static void Main(){System.Console.WriteLine(1);}}'); d('iz: başka klasördeki dosya da okunur', any('penceresiz' in x for x in G.taahhut(A_('write ' + os.path.join(bk_, 'Kdv.cs')))['tur']))
open(os.path.join(bk_, 'ucret.py'), 'w').write('import xlsxwriter\nk=xlsxwriter.Workbook("satis.xlsm")'); t9 = G.taahhut(A_('write ' + os.path.join(bk_, 'ucret.py')))['tur']; d('iz: betiğin ürettiği Excel görülür', t9 and t9[0].startswith('Excel tablosu') and len(t9) == 1, t9)
m = M(CK, EV, EV); G.yon(m, SOZ, A_(*["bash ORTA%d" % i for i in range(60)]), BK["maddeler"], iz=t); d("kesin bilgi hem «ne çıkacak»a hem karşılaştırmaya girer", "KESİN BİLGİ" in m.g[0] and "Program.cs" in m.g[0] and "kesin türü" in m.g[1] and len(m.g[0]) < 3000, m.g[0][:900])
kp = os.path.join(K, "BilginEkip", "isler", "20.kilit"); os.makedirs(kp); A2 = os.path.join(kp, "adimlar.txt"); open(os.path.join(kp, "anladim.md"), "w", encoding="utf-8").write("Söylediğin:\nx\n\nAnladığım:\ny\nYapacağım:\n- Sayfanın içinde çalışan küçük bir Linux koyacağım, siyah yazı ekranı olacak\n- Python ekleyeceğim, sonra telefona koyup deneyeceğim\nYapmayacağım:\n- z\n")
B.l = []; b5 = B(); b5.olay = olay; b5.iptal = False; T[0] = 5000.0; m = M(BK, CK, HY, HY, SB); g5 = G.Gozcu(b5, {"id": 20, "metin": SOZ}, [], m, A2, an=lambda: T[0]); T[0] += 1; g5.bak()
d("plan daha başlamadan görülür", b5.yon_dur and b5.yon_dur["durum"] == "yanlis" and "PLANI" in m.g[1] and "siyah yazı ekranı" in m.g[1] and "KULLANICI" not in m.g[1], (B.l, m.g[1:2])); d("plandaki yanlış hak yemez", g5.hak == 0 and any("başlamadan durduruldum" in x for x in B.l), B.l); r_, bir = g5.al(); d("iş bırakılmaz, düzelttirilir", not bir)
A = A2; m.l[:] = [CK, HY, EV]; yaz(6, 0); T[0] += 140; g5.bak(); d("birinci «emin değilim»de susar", g5.supheli == 1 and not b5.yon_dur, g5.olaylar[-1]); m.l[:] = [CK, HY, EV, CK, HY, HY, SB]; yaz(6, 60); T[0] += 140; g5.bak(); d("ikincide dosyanın içine bakıp karar verir", b5.yon_dur and b5.yon_dur.get("kanit") and "DOSYANIN İÇİ" in m.g[-4] and "Console.WriteLine" in m.g[-4], (g5.olaylar[-1], m.g[-4][:300]))
B.l = []; b6 = B(); b6.olay = olay; b6.iptal = False; T[0] = time.time(); g6 = G.Gozcu(b6, {"id": 21, "metin": SOZ}, [], None, os.path.join(K, "BilginEkip", "isler", "21.kilit", "adimlar.txt"), an=lambda: T[0]); g6.bak(); T[0] += 300; g6.bak(); d("5 dakikada tıkanma demez", not B.l); T[0] += 150; g6.bak(); g6.bak(); d("7 dakikada bir kez söyler, işi kesmez", len(B.l) == 1 and "yerimde sayıyorum" in B.l[0] and not b6.iptal, B.l)
yk = os.path.join(K, "BilginEkip", "isler", "21"); os.makedirs(yk); open(os.path.join(yk, "inen.bin"), "wb").write(b"1"); os.utime(os.path.join(yk, "inen.bin"), (T[0] + 400, T[0] + 400)); T[0] += 440; g6.bak(); d("dosya büyüyorsa tıkanma değildir", len(B.l) == 1, B.l)
m, m2 = M(CK, HY), M(HY, SB); r = G.yon(m, SOZ, L, BK["maddeler"], ikinci=m2); d("iki ayrı yapay zekâ «hayır» derse durdurur", r["durum"] == "yanlis" and r["ikinci"] and len(m2.g) == 2, r)
d("ikincisi «evet» derse durdurmaz", G.yon(M(CK, HY), SOZ, L, BK["maddeler"], ikinci=M(EV))["durum"] == "suphe"); d("ikincisi yanlışı görürse «doğru» denmez", G.yon(M(CK, EV), SOZ, L, BK["maddeler"], ikinci=M(HY))["durum"] == "suphe"); d("ikincisi cevap vermezse tek gözle sürer", G.yon(M(CK, HY, HY, SB), SOZ, L, BK["maddeler"], ikinci=M())["durum"] == "yanlis")
for ist, var, bk in (("telefon uygulaması", ["Android telefon uygulaması"], True), ("telefon uygulaması", ["Windows programı (.exe; yalnız bilgisayarda açılır)", "pencereli, düğmeli"], False), ("pencereli program", ["Windows programı (.exe; yalnız bilgisayarda açılır)"], True), ("pencereli program", ["Windows programı (.exe; yalnız bilgisayarda açılır)", "penceresiz; yalnız siyah yazı ekranı"], False),
    ("yazı ekranlı program", ["Windows programı (.exe; yalnız bilgisayarda açılır)", "penceresiz; yalnız siyah yazı ekranı"], True), ("video", ["resim"], None), ("excel", ["Python betiği (asıl dosyayı üreten ara araç da olabilir)"], None), ("pdf", ["Excel tablosu (yazdığı betik üretiyor)"], False), ("başka", ["Excel tablosu"], None), ("pencereli program", ["web sayfası (tarayıcıda açılır)"], False), ("web sayfası", ["web sayfası (tarayıcıda açılır)", "Android telefon uygulaması"], True)):
    d("tür kapısı: %s ↔ %s" % (ist, var[0][:20]), G.tur_uyumu([{"tur": ist}], {"tur": var, "yazdi": 2}) is bk, G.tur_uyumu([{"tur": ist}], {"tur": var, "yazdi": 2}))
bt = [dict(x, tur="telefon uygulaması") for x in BK["maddeler"]]; iA, iW = {"tur": ["Android telefon uygulaması"], "yazi": "- x", "yazdi": 3, "var": []}, {"tur": ["Windows programı (.exe)"], "yazi": "- x", "yazdi": 3, "var": []}
d("tür tutuyorsa «yanlış yol» denip durdurulmaz", G.yon(M(CK, HY, HY, SB), SOZ, L, bt, iz=iA)["durum"] == "suphe"); d("başka tür çıkıyorsa şüphe yanlışa döner", G.yon(M(CK, HY, EV), SOZ, L, bt, iz=iW)["durum"] == "yanlis"); d("başka tür çıkarken «doğru» denmez", G.yon(M(CK, EV, EV), SOZ, L, bt, iz=iW)["durum"] == "suphe")
d("aracın gerçek sınırı varsa tür tutsa da durdurur", G.yon(M(CK, HY, HY, SB), SOZ, L + [(9, "bash tarayici_linux", False)], bt, iz=iA)["durum"] == "yanlis")
t = G.taahhut(A_(r"write E:\i\243\platformio.ini", r"write E:\i\243\src\main.cpp")); d("kart yazılımı bilgisayar programı sanılmaz", t["tur"][0].startswith("kart yazılımı") and not any("Windows" in x for x in t["tur"]) and G.tur_uyumu([{"tur": "web sayfası"}], t) is None and G.tur_uyumu([{"tur": "kart yazılımı"}], t) is True, t["tur"])
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
