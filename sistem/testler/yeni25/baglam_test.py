"""Ekip 2.5.8: iş başlamadan bağlamı dolduran fazla araçlar (iş 95: 9 oturumun 8'i «bağlam doldu» ile bitti, 25 dk)."""
import os, sys, tempfile
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import motor as M, bilgin_mcp as B, ayar, araclar as A, kabul
from bilgin_ekip.mcp_kopru import Kopru
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900])
ayar.yaz({"mcp": {"sunucular": {a: {"etkin": True, "komut": [sys.executable, "-m", a]} for a in ("git", "getir", "context7", "masaustu")}}}); Kopru._komut = lambda s, t: t["komut"]
def S(m, p=None):
    p = p or M.profil_sec({"metin": m}); return p, set(M.mcp_tarifi("1", T, p, None, None, m)) - {"bilgin"}
KASA = "Telefondan kullanacağım bir gün sonu sayfası yap, kasa.html: sabahki para, nakit satış, kart, gider. İnternetsiz çalışsın."
d("sayfa işi: kod araçları, fazladan sunucu yok", S(KASA) == ("kod", set()), S(KASA))
d("araştırma işi: masaüstü araçları yüklenmez", S("Ekmek fırınında enerji tasarrufu için neler yapılabilir, internetten araştır") == ("arastirma", set()))
for m in ("Bilgisayarda tarayıcıyı aç, YouTube'a gir", "Not Defteri'ni aç, bir şey yaz", "Ekranda ne var", "Hesap makinesini aç", "BİLGİSAYARIMDA açık pencereleri kapat"): d("masaüstü işi: " + m[:30], "masaustu" in S(m, "genis")[1], S(m, "genis"))
d("git işi", "git" in S("GitHub'daki depomu indir, main.py dosyasını düzelt")[1]); d("kitaplık işi", "context7" in S("React ile küçük bir uygulama.js yaz")[1], S("React ile küçük bir uygulama.js yaz"))
d("ajan isterse hepsi açılır (yetenek kapanmadı)", S(KASA, "hepsi")[1] == {"git", "getir", "context7", "masaustu"}); d("metin verilmezse eskisi gibi", set(M.mcp_tarifi("1", T, "genis")) - {"bilgin"} == {"git", "getir", "context7", "masaustu"})
mo = M.Motor(None, None); b = A.Baglam("7", T / "isler" / "7", olay=lambda *a, **k: False); k = kabul.kilit_klasoru(b); k.mkdir(parents=True, exist_ok=True)
def iste(p, g): (k / "arac_istegi.json").write_text('{"grup": "%s"}' % g); return mo._profil_genislet(b, p, {})
d("«hepsi» isteği", iste("genis", "medya") == "hepsi" and iste("kod", "genis") == "genis" and iste("kod", "hepsi") == "hepsi" and mo._profil_genislet(b, "genis", {}) == "genis")
d("«hepsi» profili bütün Bilgin araçlarını verir", set(B.profil_araclari("hepsi")) == set(B.profil_araclari("genis")))
Q = lambda m: M.profil_sec({"metin": m}); d("profil seçimi", [Q("index.html yap, logo da çiz"), Q("Bir afiş resmi hazırla"), Q("İnternette html sayfa örneklerini araştır, ozet.html yaz"), Q("rapor.docx hazırla")] == ["kod", "medya", "arastirma", "belge"], [Q("index.html yap, logo da çiz"), Q("Bir afiş resmi hazırla"), Q("İnternette html sayfa örneklerini araştır, ozet.html yaz")])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
