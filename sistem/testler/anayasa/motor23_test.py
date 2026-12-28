"""2.3 — Çalışma motoru içinde: başarılı işten beceri → benzer işte kullanım → kalıcı olma; tekrar edince farklı yoldan sürdürme; kod haritasının verilmesi.
Ajan ve model taklittir; motor, kapı, beceri ve hafıza gerçektir."""
import json, os, sys, tempfile, shutil
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="m23_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"))
from bilgin_ekip import ayar, basari as B, motor as M, araclar as A, dis_akil
ayar.klasorleri_hazirla(); dis_akil.otomatik_danis = lambda *a, **k: None
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:1200])
class Mdl:
    def sohbet(s, ist, **k):
        j = {"ad": "Aylık ciro raporu", "ne_zaman": "Satış listesinden aylık ciro raporu istendiğinde", "adimlar": ["Listeyi tablo hesabıyla aylara böl", "Sağlama: ay toplamları genel toplama eşit"], "komutlar": ["python rapor.py <girdi>"], "dogrulama": "toplam karşılaştırıldı"} \
            if ist[0]["content"] == B.ISTEM else {}
        return type("C", (), {"icerik": json.dumps(j, ensure_ascii=False)})()
gelen = []
def ajan(b, mesaj, klasor, oturum=None, dusun=False, sure=900, sinav=False, adim=None, profil="genis", kilit_blok=""):
    gelen.append({"mesaj": mesaj, "blok": kilit_blok, "oturum": oturum, "profil": profil}); c = M.Calisma(); c.oturum = "s1"; c.sure = 1
    c.vekil = {"son_bitis": "stop"}
    if DAVRANIS and DAVRANIS[0] == "tekrar": DAVRANIS.pop(0); c.vekil.update(tekrar_kesildi=1, tekrar_parca="aynı cümle"); c.metin = ["aynı cümle " * 9]; return c
    kotu = bool(DAVRANIS) and DAVRANIS.pop(0) == "kotu"
    (Path(klasor) / "rapor.txt").write_text("yanlış" if kotu else "Toplam: 100", encoding="utf-8")
    c.metin = ["Rapor hazır, toplam 100 TL. Dosya: rapor.txt"]
    c.araclar = [{"arac": "write", "hedef": "rapor.py", "hata": False, "cikti": ""}, {"arac": "bash", "hedef": "python rapor.py satis.xlsx", "hata": False, "cikti": "Toplam: 100"}, {"arac": "bash", "hedef": "python kontrol.py", "hata": False, "cikti": "tamam"}]
    return c
M.opencode = ajan; DAVRANIS = []
def kos(iid, metin, dosya=None, tur="belge"):
    ol = []; b = A.Baglam(iid, T / "isler" / iid, olay=lambda m, t="adim": ol.append(m) or False); gelen.clear()
    for a, i in (dosya or {}).items(): (b.calisma / a).write_text(i, encoding="utf-8")
    is_ = {"id": iid, "metin": metin, "tur": tur, "_gizli_test": lambda kl, cv: ("100" in (Path(kl) / "rapor.txt").read_text(encoding="utf-8"), "toplam")}
    return M.Motor(None, Mdl()).calistir(is_, b), ol
r, ol = kos("1", "Kasım satış listesinden aylık ciro raporu hazırla")
d("1. iş geçti, beceri çıktı (aday)", r["motor"]["yeni_beceri"] == "Aylık ciro raporu" and B.liste()[0]["durum"] == "aday", (r["durum"], r["motor"], ol, B.liste()))
r, ol = kos("2", "Aralık satış listesinden aylık ciro raporu hazırla")
d("2. benzer işte yöntem modele verildi, kalıcı oldu", "DAHA ÖNCE BAŞARILAN YÖNTEM" in gelen[0]["blok"] and "python rapor.py" in gelen[0]["blok"] and B.liste()[0]["durum"] == "kalici" and any("kalıcı oldu" in x for x in ol), (gelen[0]["blok"][-600:], ol))
d("2. işte ikinci bir beceri açılmadı", len(B.liste()) == 1 and not r["motor"]["yeni_beceri"])
r, ol = kos("3", "Bahçe için sulama planı yaz"); d("ilgisiz işe yöntem verilmedi", "BAŞARILAN YÖNTEM" not in gelen[0]["blok"], gelen[0]["blok"][-300:])
DAVRANIS[:] = ["kotu"]; r, ol = kos("4", "Ocak satış listesinden aylık ciro raporu hazırla"); x = [z for z in B.liste() if z["ad"] == "basari-aylik-ciro-raporu"][0]
d("yöntem ilk kontrolde kalınca «yaramadı» sayıldı (iş sonradan düzelse de)", x["yaramadi"] == 1 and x["durum"] == "kalici" and r["durum"] != "danisma", (x, r["durum"]))
DAVRANIS[:] = ["tekrar"]; r, ol = kos("5", "Kısa bir özet yaz")
d("tekrara girince aynı oturumda «farklı yoldan bitir» denip sürdürüldü", len(gelen) >= 2 and gelen[1]["oturum"] == "s1" and "farklı bir yolla" in gelen[1]["mesaj"] and any("aynı şeyi tekrar" in o for o in ol) and r["durum"] != "basarisiz", (gelen, ol))
DAVRANIS[:] = ["tekrar"] * 9; r, ol = kos("6", "Kısa bir özet yaz"); d("sürekli tekrar ederse sonsuza kadar sürmez", len(gelen) < 40, len(gelen)); DAVRANIS[:] = []
r, ol = kos("7", "hesap.py'deki fonksiyonu düzelt", {"hesap.py": "def kdv(x):\n    return x\n", "kasa.py": "from hesap import kdv\nprint(kdv(1))\n", "ana.py": "import kasa\n"}, "kod")
d("kod işinde harita baştan verildi", "KOD HARİTASI" in gelen[0]["blok"] and "hesap.py (1)" in gelen[0]["blok"], gelen[0]["blok"][-500:])
shutil.rmtree(T, ignore_errors=True); print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
