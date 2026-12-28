"""Dış akıl (Claude Code / Gemini CLI) — sahte komut satırı programlarıyla; gerçek hesaba bağlanmaz."""
import json, os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
os.environ["PATH"] = "/home/claude/testler/dis_akil/bin:" + os.environ["PATH"]
KAYIT = K / "kayit.json"; os.environ["KAYIT"] = str(KAYIT)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, dis_akil as D, araclar as A, ajan
ayar.klasorleri_hazirla()
hata = []
def ok(c, ad, e=""): print(("✔ " if c else "✘ ") + ad, "" if c else str(e)[:400]); c or hata.append(ad)
b = A.Baglam("d1", K / "isler" / "d1", olay=lambda m, t="adim": False)
(b.calisma / "fatura.pdf").write_bytes(b"%PDF ornek")
ok(D.hazir_mi("claude") and D.hazir_mi("gemini"), "iki servis bulundu")
r = D.sor(b, "claude", "Bu faturayı özetle. parola: gizli123 IBAN TR120006200119000006672315", ["fatura.pdf"])
k = json.loads(KAYIT.read_text())
ok(r.startswith("Claude'un cevabı:"), "cevap alındı", r)
ok("plan" in k["arg"] and "Bash" in k["arg"] and "--no-session-persistence" in k["arg"], "oku kipi: plan, komut yasak, oturum kaydı yok", k["arg"])
ok(k["dosyalar"] == ["fatura.pdf"] and k["cwd"] != str(b.calisma), "yalnız dosyanın kopyası, ayrı geçici klasörde", k)
ok("faturayı özetle" in k["soru"] and "gizli123" not in k["soru"] and "6672315" not in k["soru"], "soru stdin ile gitti; parola / IBAN gönderilmedi", k["soru"])
ok(not Path(k["cwd"]).exists(), "geçici klasör silindi")
r = D.sor(b, "claude", "Rapor yaz", [], "yaz")
ok("rapor.md" in r and (b.calisma / "claude-cikti" / "rapor.md").read_text().startswith("# Rapor"), "yaz kipi: üretilen dosya işin klasörüne geldi", r)
ok("acceptEdits" in json.loads(KAYIT.read_text())["arg"], "yaz kipi: acceptEdits")
r = D.sor(b, "claude", "HATA ver")
ok("hata verdi" in r and "CLAUDE-GEMINI-BAGLA" in r, "giriş hatası → bağlama ipucu", r)
r = D.sor(b, "gemini", "nasıl?")
ok(r.startswith("Gemini'nin cevabı:") and "cevap.txt" in r and "_istek.md" not in r, "Gemini (Antigravity agy): istek dosyayla gitti, istek dosyası çıktı sayılmadı", r)
r = D.sor(b, "gemini", "KOTA bitti mi")
ok("hata verdi" in r and "quota" in r, "Gemini haftalık kota doldu → açık hata", r)
ayar.yaz({"dis_akil": {"gunluk_sinir": {"claude": 3, "gemini": 40}}})
r = D.sor(b, "claude", "dördüncü")
ok("sınırı doldu" in r, "günlük sınır (3) doldu", r)
ok(D.durum()["claude"]["bugun"] == 3, "sayaç", D.durum())
ayar.yaz({"dis_akil": {"etkin": False}})
ok("kapalı" in D.sor(b, "gemini", "x") and not D.hazir_mi("gemini"), "ayardan kapatılır")
ayar.yaz({"dis_akil": {"etkin": True}})
# araç tanımı + ekip içinde: «Claude'a sor» geçen işte araç verilir; takılınca otomatik danışma (Gemini) → talimatla yeniden dene
ok("claude_sor" in A.ARACLAR and "gemini_sor" in A.ARACLAR, "araçlar tanımlı")
class M:
    toplam = {}
    def sohbet(self, *a, **k): raise AssertionError
gorulen = {}
def kos(metin, denetim):
    e = ajan.Ekip(M(), None, mcp_ac=False)
    e.planla = lambda *a, **k: {"tur": "belge", "ozet": "x", "adimlar": [], "basari_olcutleri": [], "riskli": False, "degisiklik_yapar": False}
    def dongu(b_, mesajlar, tanim, *a, **k):
        gorulen.setdefault("araclar", set()).update(t["ad"] for t in tanim)
        gorulen["mesaj"] = json.dumps(mesajlar, ensure_ascii=False)
        return {"ozet": "tamam"}
    e._dongu = dongu
    say = {"n": 0}
    def den(is_, *a, **k):
        say["n"] += 1; return {"gecti": denetim(is_, say["n"]), "kanit": "", "eksikler": ["eksik"]}
    e.denetle = den
    kl = K / "isler" / ("j%d" % len(gorulen)); kl.mkdir(parents=True, exist_ok=True)
    olay = []
    bb = A.Baglam("j", kl, olay=lambda m, t="adim": olay.append(m) or False)
    return e.calistir({"id": "j", "metin": metin, "tur": "belge"}, bb), olay
ayar.yaz({"danisman": {"kip": "kapali"}, "denetim_turu": 1})
r, o = kos("Bu işi Claude'a sor ve sonucu yaz", lambda is_, n: True)
ok("claude_sor" in gorulen["araclar"] and "gemini_sor" not in gorulen["araclar"], "«Claude'a sor» → yalnız claude_sor aracı", gorulen["araclar"])
gorulen.clear()
r, o = kos("Raporu hazırla", lambda is_, n: bool(is_.get("talimat")))
ok(r["durum"] == "dogrulandi" and any("Gemini'den talimat geldi" in x for x in o), "takıldı → Gemini'ye danıştı → talimatla doğrulandı", (r["durum"], o[-6:]))
ok("Gemini'den gelen talimat" in gorulen["mesaj"], "talimat uzmana iletildi")
gorulen.clear()
r, o = kos("Raporu hazırla", lambda is_, n: False)
ok(r["durum"] == "danisma" and sum("talimat geldi" in x for x in o) == 1, "talimatla da olmazsa bir kez danışır, sonra danışma dosyası", (r["durum"], o[-4:]))
print("SONUÇ:", "HATASIZ" if not hata else hata)
