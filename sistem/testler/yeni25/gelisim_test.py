"""2.7: boş zamanda kendini geliştirme — ne zaman başlar, hangi işe bakar, yeni iş gelince bırakır, sınırları, beceri yazısı öneriye gider; PDF denetçisi."""
import json, os, sys, tempfile, threading, time
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, gelisim as G, isci, iyilestir as Y, masa, uyku, uzman
ayar.kendi_kodu = lambda: True      # eski yol (ayarla açılır); varsayılanı bildir_test.py dener
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
def kayit(no, sn, gecti, adim=20, durum="teslim", gun=0):
    p = ayar.ISLER / str(no); p.mkdir(parents=True, exist_ok=True)
    (p / "kayit.json").write_text(json.dumps({"is": {"metin": "iş %s metni, parola: Gizli123" % no}, "durum": durum, "sure_sn": sn, "kapi": {"gecti": gecti, "eksikler": [] if gecti else ["M1 olmadı"]}, "motor": {"durma_nedeni": "bitti", "adimlar": [{"arac": "bash", "hedef": "python x.py", "hata": i % 2 == 0, "cikti": "ModuleNotFoundError: abc"} for i in range(adim)]}}), "utf-8")
    t = time.time() - gun * 86400; os.utime(p / "kayit.json", (t, t))
kayit(1, 100, True); kayit(2, 900, True); kayit(3, 300, False); kayit(4, 500, False); kayit(5, 2000, False, gun=9); kayit(6, 5000, False, durum="iptal"); kayit(7, 700, False, adim=2); kayit("t-x", 9000, False)
d("önce kalan, en uzun iş", G.aday()[0].name == "4", G.aday()[0]); m = G.is_yaz(*G.aday()); d("metin: neden, yinelenen adım, kayıt yeri", all(x in m for x in ("M1 olmadı", "bash ×20, 10 hata: python x.py", "ModuleNotFoundError", "kayit.json", "kontrolden geçemedi")), m); d("gizli bilgi süzülür", "Gizli123" not in m, m[:900])
ESKI = (uyku.moonlight, masa.bosta_sn); uyku.moonlight = lambda: False; masa.bosta_sn = lambda: 9999; T = time.time()
d("15 dakika dolmadan başlamaz", not G.uygun(T - 600)); d("boşsa başlar", G.uygun(T - 1000)); uyku.moonlight = lambda: True; d("Moonlight açıkken başlamaz", not G.uygun(T - 1000)); uyku.moonlight = lambda: False
W = ayar.WINDOWS; ayar.WINDOWS = True; masa.bosta_sn = lambda: 30; d("başında biri varken başlamaz", not G.uygun(T - 1000)); masa.bosta_sn = lambda: (_ for _ in ()).throw(OSError()); d("oturum kapalıysa başlar", G.uygun(T - 1000)); ayar.WINDOWS = W; masa.bosta_sn = lambda: 9999
ayar.yaz({"telefon": {"kendini_gelistir": False}}); d("telefondan kapatılabilir", not G.uygun(T - 1000)); ayar.yaz({"telefon": {"kendini_gelistir": True}})
GOR = []
class I:
    depo = None
    def model_ac(s): return True
    def _asil_is(s, is_, b): GOR.append((is_, b, os.environ.get("BILGIN_GECE"), os.environ.get("BILGIN_GELISIM"), G.suruyor())); return {"sonuc": "kitaplık adı yanlışmış; önerdim"}
d("çalışır", G.calistir(I()) and GOR[0][0]["id"] == "gelisim-4" and GOR[0][2:] == ("1", "1", True) and GOR[0][1].gece_denemesi and not G.suruyor() and "BILGIN_GELISIM" not in os.environ, GOR); d("günlüğe yazar", "önerdim" in (K / "iyilestirme/gunluk.txt").read_text("utf-8")); d("aynı işe bir daha bakmaz", G.aday()[0].name == "3"); G.calistir(I()); d("kalan yoksa uzun sürene bakar", G.aday()[0].name == "2"); G.calistir(I()); d("aday kalmayınca durur", G.aday() is None and not G.calistir(I()))
kayit(8, 900, False); d("günde en çok 3", not G.uygun(T - 1000) and G.uygun(T - 1000 + 86400 * 1, T + 86400 * 1 + 5) , G._defter())
class U(I):
    def _asil_is(s, is_, b):
        t = time.time()
        while not b.iptal and time.time() - t < 5: time.sleep(.02)
        GOR.append(time.time() - t); return {"sonuc": "x"}
threading.Timer(.4, G.birak).start(); G.calistir(U()); d("yeni iş gelince bırakır (%.1f sn)" % GOR[-1], GOR[-1] < 1.5 and "yarıda bırakıldı" in (K / "iyilestirme/gunluk.txt").read_text("utf-8")); G.birak()
kayit(9, 900, False)
class S(I):
    def _asil_is(s, is_, b): raise RuntimeError("model düştü")
d("hata işçiyi düşürmez", G.calistir(S()) and not G.suruyor())
# nabız: bekleyen iş → bırak
x = isci.Isci.__new__(isci.Isci); x.depo = N(nabiz=lambda b: {"bekleyen": 1}); x.bilgi = lambda: {}; G._D["b"] = N(iptal=False); x.nabiz(); d("nabızda bekleyen iş görülünce bırakır", G._D["b"].iptal); G._D["b"] = None
from bilgin_ekip import guncelle as GU; GU_i = GU.iste; GU.iste = lambda *a: True; x.depo = N(nabiz=lambda b: {"guncelle": {"surum": "9.9.9"}}); x.sohbette = None
isci.GUNCELLEME_BEKLER = .3; GU_s = GU.suruyor; GU.suruyor = lambda: True; x.calisan = 5; x._deneme = N(iptal=False); x.nabiz(); ilk_ = x._deneme.iptal; time.sleep(.8); d("güncelleme gelince deneme işine süre tanınır, sonra bırakılır", not ilk_ and x._deneme.iptal); from bilgin_ekip import ham as HM_; HM_s = HM_.suruyor; HM_.suruyor = lambda: True; x._deneme = N(iptal=False); x.nabiz(); time.sleep(.8); _k1 = x._deneme.iptal; HM_.suruyor = lambda: False; time.sleep(.6); d("gerçek sözle yapılan iş güncelleme için kesilmez, söz bitince bırakılır", not _k1 and x._deneme.iptal); HM_.suruyor = HM_s; GU.suruyor = GU_s; x._deneme = None; x.nabiz(); d("kullanıcının işine dokunulmaz", x._deneme is None); GU.iste = GU_i
# beceri yazısı öneriye
kl = K / "isler/gelisim-4"; os.chdir(kl); Y.al("yetenekler/evrak/SKILL.md"); h = kl / "iyilestirme/yetenekler/evrak/SKILL.md"; h.write_text(h.read_text("utf-8") + "\n- Yeni kural.\n", "utf-8"); os.environ["BILGIN_GELISIM"] = "1"; ok, s = Y.dene("yetenekler/evrak/SKILL.md", "yeni bir kural eklendi buraya"); os.environ.pop("BILGIN_GELISIM"); d("beceri yazısı kendiliğinden değişmez, öneri olur", ok and not Y.bekleyen_var() and list((K / "iyilestirme/oneri").glob("*/SKILL.md")), s)
# PDF
from reportlab.pdfgen import canvas
c = canvas.Canvas("iyi.pdf"); c.drawString(100, 700, "Merhaba"); c.save(); c = canvas.Canvas("bos.pdf"); c.showPage(); c.save(); Path("bozuk.pdf").write_bytes(b"%PDF-1.4 bozuk")
d("PDF denetçisi", uzman.denetle("iyi.pdf")[0] is True and uzman.denetle("bos.pdf")[0] is False and uzman.denetle("bozuk.pdf")[0] is False, [uzman.denetle(x) for x in ("iyi.pdf", "bos.pdf", "bozuk.pdf")]); d("teslimde iki kez yazılmaz", uzman.kontroller([str(kl / "iyi.pdf")]) == [])
if ayar.WINDOWS: d("Windows son dokunuş süresi: %.0f sn" % ESKI[1](), 0 <= ESKI[1]() < 1e7)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
