"""2.9: geçene kadar — doğrudan geçme, dersle geçme (ders kanıtlanır), işe yaramayan ders silinir, kod düzeltmesi, bırakılınca sayılmaz, zor, gerçek işin listeye girmesi."""
import re, json, os, shutil, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
KP = Path(tempfile.mkdtemp()); shutil.copytree(Path(__file__).resolve().parents[2] / "bilgin-ekip/program/bilgin_ekip", KP / "bilgin_ekip", ignore=shutil.ignore_patterns("__pycache__")); sys.path.insert(0, str(KP))
from bilgin_ekip import ayar, dersler as D, gelisim as G, hedef as H, iyilestir as Y, uyku
ayar.kendi_kodu = lambda: True      # eski yol (ayarla açılır); varsayılanı bildir_test.py dener
ayar.klasorleri_hazirla(); uyku.moonlight = lambda *a: False; hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
MET = "Biyel kolu tasarla ve 5000 newton yükte dayanımını hesapla. Bitince ustaya anlatır gibi söyle"
SIN = [{"tur": "cevapta", "ara": "MPa", "ne": "gerilme (MPa)"}]
def kur(sina=SIN, **e):
    H.yaz({"isler": [dict({"ad": "M3", "metin": MET, "tur": "otomatik", "sina": sina, "kimlik": "hedef-001", "durum": "bekliyor", "deneme": 0, "sonuclar": [], "agiz": 1}, **e)]})
KURAL = "Dayanım hesabı istenen işte bulunan gerilmeyi MPa olarak ve güvenlik katsayısını cevapta sayıyla yaz; yalnız dayanır deme."
class I:
    def __init__(s, *cevap, gecti=True): s.c, s.n, s.g, s.kes = list(cevap), 0, gecti, False; s.model = N(sohbet=lambda *a, **k: N(icerik=KURAL)); s.ders = []
    def model_ac(s): return True
    def _asil_is(s, is_, b):
        s.ders.append([m for _, m in D.bul(is_["metin"])]); p = Path(b.calisma); p.mkdir(parents=True, exist_ok=True); c = s.c[min(s.n, len(s.c) - 1)]; s.n += 1
        if s.kes: G._D["b"].iptal = True; b.iptal = True; time.sleep(.1)
        (p / "kayit.json").write_text(json.dumps({"durum": "teslim", "cevap": c, "kapi": {"gecti": s.g, "eksikler": []}, "sure_sn": 5}), "utf-8"); return {}
H_onay = H.onayli; H.onayli = lambda: ("M3", "iş", "F", "A", "E", "S", "Y", "L", "O")
G_d = G.duzelt; G.duzelt = lambda *a, **k: (False, "olmadı")
son = lambda: H.oku()["isler"][0]
kur(); i = I("dayanır: 80 MPa"); d("doğrudan geçer", H.sira(i) and son()["durum"] == "gecti" and i.n == 1 and son()["sonuclar"][0]["yol"] == "doğrudan", son()); d("geçen iş yeniden yapılmaz", not H.sira(i) and i.n == 1)
kur(); i = I("rahat dayanır", "gerilme 80 MPa"); H.sira(i); l = D.liste()
d("dersle geçer; ders kanıtlanır ve ikinci yapışta verilir", son()["durum"] == "gecti" and "dersle" in son()["sonuclar"][0]["yol"] and len(l) == 1 and l[0]["yaradi"] == 1 and i.ders == [[], [KURAL]], (son(), l, i.ders))
d("kanıtlı ders benzer işte bulunur", D.bul("Krank mili tasarla, yükte dayanım hesapla")[0][1] == KURAL, D.bul("Krank mili tasarla, yükte dayanım hesapla"))
D.sil(l[0]["id"]); kur(); i = I("rahat dayanır"); H.sira(i); d("işe yaramayan ders silinir, iş listede kalır, nedeni yazılır", not D.liste() and son()["durum"] == "bekliyor" and son()["deneme"] == 1 and "gerilme (MPa)" in son()["sonuclar"][0]["neden"] and son()["yaramayan"] == [KURAL], (son(), D.liste()))
H.sira(i); n = i.n
d("iki elde geçmeyen: örnek bekler, öneri yazılır, üçüncü kez denenmez", son()["durum"] == "usta" and son()["deneme"] == 2 and any(Y.kl("oneri").glob("*/oneri.md")) and not H.sira(i) and i.n == n, son())
H.SURUM = "9.9"; H.ayikla(); d("yalnız yeni sürüm yetmez", not H.sira(i) and i.n == n)
H.HAZIR_ORNEK[son()["ad"]] = "9.9"; H.ayikla(); d("hazır örnek gelince baştan iki hakkı olur", son()["deneme"] == 0 and H.sira(i) and i.n > n, son()); H.ayikla(); d("aynı örnek hakkı yinelemez", son()["deneme"] == 1, son()); H.HAZIR_ORNEK.clear()
z = H.oku(); z["isler"][-1]["durum"] = "zor"; H.yaz(z); H.ayikla(); d("eski «zor» işler örnek bekler, liste yazılır", son()["durum"] == "usta" and "örnek bekliyor" in H.yazi())
def duz(isci, no, sik, b=None, soyle=None):
    d("kod düzeltmeye neden ve taze klasör gider", no == "tekrar-hedef-001" and "gerilme (MPa)" in sik, (no, sik)); p = ayar.ISLER / "tekrar-tekrar-hedef-001"; p.mkdir(parents=True, exist_ok=True); (p / "kayit.json").write_text(json.dumps({"durum": "teslim", "cevap": "80 MPa", "kapi": {"gecti": True}})); return True, "düzeldi"
G.duzelt = duz; kur(); H.sira(I("rahat dayanır")); d("kod düzeltmesiyle geçer", son()["durum"] == "gecti" and "kodunu" in son()["sonuclar"][0]["yol"], son())
G.duzelt = lambda *a, **k: (False, "x"); kur(); i = I("rahat dayanır"); i.kes = True; H.sira(i); d("sahibinin işi gelince bırakılır, el sayılmaz", son()["deneme"] == 0 and son()["durum"] == "bekliyor" and not G.suruyor(), son())
kur(gerek="video"); d("parçası inmemiş iş bekler", not H.sira(I("x")))
kur([{"tur": "dosya", "dosya": "*.mp4"}, {"tur": "cevapta_yok", "ara": "## "}]); H.sira(I("## başlık")); d("dosya ve cevap sınamaları", "istenen dosya yok: *.mp4" in son()["sonuclar"][0]["neden"] and "olmaması" in son()["sonuclar"][0]["neden"], son())
i = I("80 MPa", gecti=False); kur(); H.sira(i); d("iç kontrolden kalan geçti sayılmaz", son()["durum"] == "bekliyor", son())
k = {"is": {"metin": "Un fişi hazırla, tablo olsun", "tur": "otomatik"}, "metin": "Un fişi hazırla, tablo olsun", "durum": "danisma", "kapi": {"gecti": False}}; d("kalan gerçek iş listeye bir kez girer", H.ekle(k, 5) and not H.ekle(k, 6) and len(H.oku()["isler"]) == 2); d("okunur özet", "Geçene kadar: 2 işin 0 tanesi" in Y.kl("HEDEF.md").read_text("utf-8"))
Y.kl("hedef.json").unlink(); n = H.tohum(); d("sınav listesi bir kez eklenir (%d)" % n, n >= 30 and H.tohum() == 0 and all(x["kimlik"] for x in H.oku()["isler"])); G.duzelt = G_d
i = D.ekle("Tablo istenen işte toplam satırını formülle yaz; elle sayı yazma.", konu="tablo"); D.sonuc([i], False); D.sonuc([i], False); D.sonuc([i], True); D.sonuc([i], True); d("yarısında yaramayan kanıtsız ders verilmez", not D.bul("tablo toplam satırı yaz")); D.dene_bitti(i, True); d("kanıtlanınca verilir", D.bul("tablo toplam satırı yaz"))
Y.kl("hedef.json").unlink(); kk = lambda m: {"is": {"metin": m, "tur": "otomatik"}, "metin": m, "durum": "danisma", "kapi": {"gecti": False}}; H.ekle(kk("Android uygulaması yap, mikrofon düğmesi olsun"), 199); H.ekle(kk("Un tablosu hazırla ve grafik çiz"), 150)
d("devam işi listeye girmez, eskisi düşer", not H.ekle(kk("199 numaralı işte yaptığın uygulama yanlış çalışıyor, düzelt"), 201) and [x["ad"][:6] for x in H.oku()["isler"]] == ["iş 150"], H.oku())
z = H.oku(); z["isler"] += [dict(z["isler"][0], ad="iş 199: Android", metin="Android uygulaması yap"), dict(z["isler"][0], ad="iş 201: 199", metin="199 numaralı işte yaptığın uygulama yanlış"), dict(z["isler"][0], ad="iş 202: 201", metin="201 numaralı işte düzelttiğin; E:\\\\BilginEkip\\\\isler\\\\201 klasörü")]; H.yaz(z); d("eski listedeki devam işleri ayıklanır", H.ayikla() == 3 and len(H.oku()["isler"]) == 1 and H.ayikla() == 0, H.oku())
# 2.9.30: yalnız günlük konuşma diliyle yazılmış iş denenir; gerçek söz öne geçer
Y.kl("hedef.json").unlink(); H.tohum(); l = H.oku()["isler"]; a = [x for x in l if x.get("agiz")]; d("kalan teknik işler konuşma diline çevrildi", len(a) >= 7 and not any(re.search(r"DS18B20|termistör|555|kicad|\.py|\.html|ustaya anlatır", x["metin"]) for x in a), [x["metin"] for x in a])
d("çevrilmeyen teknik iş sıraya girmez", (H.siradaki() or {}).get("agiz") == 1 and H.siradaki({"isler": [dict(l[0], agiz=0, durum="bekliyor")]}) is None)
H.onayli = H_onay; d("sahibi seçmeden kendi listesinden iş çalışmaz", H.siradaki() is None); H.onayli = lambda: ("M3",)
from bilgin_ekip import ham as HM; HM.bekleyen = lambda: True; kur(); i = I("80 MPa"); d("denenmemiş gerçek söz varken kendi denemesi başlamaz", not H.sira(i) and i.n == 0)
p = ayar.ISLER / "coklu"; p.mkdir(parents=True, exist_ok=True); (p / "uygulama.html").write_text("x" * 50); (p / "src").mkdir(exist_ok=True); (p / "src/main.cpp").write_text("WebServer s;"); d("bütün dosyalara bakılır", H._sina({"tur": "icinde", "dosya": "*.*", "ara": "webserver"}, p, "") == "" and "yok" in H._sina({"tur": "icinde", "dosya": "*.*", "ara": "olmaz"}, p, ""))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
