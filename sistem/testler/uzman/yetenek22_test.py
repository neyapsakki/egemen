"""2.2 — Uzmanlık seçimi ve uzman denetçileri. Çalıştırma: PYTHONPATH=program python yetenek22_test.py"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="yt22_")); os.environ["BILGIN_EKIP_KOK"] = str(T); os.environ["USERPROFILE"] = str(T)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, beceri, uzman, dersler, kontrol
ayar.klasorleri_hazirla()
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:700], flush=True)
k = beceri.katalog()
BEK = {"excel-usta", "excel-program", "tarayici-programi", "tarayicida-isletim-sistemi", "linux-usta", "sanal-bilgisayar", "uc-boyut", "olculu-parca", "derin-arastirma"}
d("dokuz uzmanlık yüklendi", BEK <= set(k), set(k))
for ad in BEK:
    g = beceri.ac(ad)
    d("«%s» sınırı aşmıyor (≤ 9000 harf)" % ad, len(g) <= 9000, len(g))
S = [("Şu Excel üzerinden stok programı yap, düğmeye basınca kaydetsin", "excel-program"), ("Aylık gelir gider Excel tablosu hazırla", "excel-usta"), ("ekteki satislar.xlsx dosyasındaki formül hatalarını düzelt", "excel-usta"),
     ("Müşteri takibi için HTML program yap", "tarayici-programi"), ("Tarayıcıdan Linux çalıştırayım", "tarayicida-isletim-sistemi"), ("html koduyla ya da tarayıcıdan linux yap", "tarayicida-isletim-sistemi"),
     ("Linux'ta bir servis nasıl yazılır", "linux-usta"), ("Ubuntu sunucuda disk doldu ne yapayım", "linux-usta"), ("VirtualBox'a Debian kur", "sanal-bilgisayar"), ("Hyper-V ile Linux makinesi aç", "sanal-bilgisayar"),
     ("WSL kurmak istiyorum", "sanal-bilgisayar"), ("Bu fotoğraftan 3 boyutlu model yap", "uc-boyut"), ("70x45x30 mm kapaklı kutu tasarla, 3d yazıcıda basacağım", "olculu-parca"), ("M4 vida delikli 80 mm plaka", "olculu-parca"),
     ("Fırın hamur makinesi için derin araştırma yap", "derin-arastirma"), ("çekirdek derleme nasıl yapılır", "linux-usta"), ("Kali Linux iso indir", "sanal-bilgisayar")]
for m, b in S:
    s = beceri.sec(m); d("seçim: %s → %s" % (m[:45], b), s and s[0] == b, s)
for m in ("Bugün hava nasıl", "Ayşe'ye doğum günü mesajı yaz", "Bu metni düzelt: merhaba nasılsın", "Yarın saat 9'da hatırlat", "sözleşmeyi özetle"):
    d("ilgisiz işte uzmanlık yok: %s" % m, beceri.sec(m) == [], beceri.sec(m))
d("Kod içindeki «xlsx» becerisi yerine bizimki", "xlsx" not in beceri.sec("excel tablosu yap"))
kod = Path(beceri.YETENEK)
for p in kod.rglob("*.py"):
    compile(p.read_text(encoding="utf-8"), str(p), "exec")
ref = [x for s in k.values() if s["klasor"] and kod in s["klasor"].parents for x in __import__("re").findall(r"`((?:references|scripts)/[\w.\-]+)`", s["yol"].read_text(encoding="utf-8")) if not (s["klasor"] / x).is_file()]
d("becerilerin andığı bütün ek dosyalar var", not ref, ref)
# örnekler gerçekten çalışıyor ve denetimden geçiyor
def py(*a): return subprocess.run([sys.executable, "-W", "ignore", *map(str, a)], capture_output=True, text=True, cwd=T, env=dict(os.environ, PYTHONPATH="/home/claude/ekip/program"))
for bec, bet, c in (("excel-usta", "ornek.py", "ornek.xlsx"), ("excel-program", "ornek_program.py", "ornek.xlsm")):
    r = py(kod / bec / "scripts" / bet, T / c); x = uzman.denetle(T / c); d("örnek geçiyor: %s" % bet, x[0] is True, (r.stderr[-300:], x))
r = py(kod / "tarayici-programi/scripts/birlestir.py", kod / "tarayici-programi/scripts/iskelet.html", T / "p.html"); x = uzman.denetle(T / "p.html"); d("örnek geçiyor: iskelet.html", x[0] is True, (r.stderr, x))
for p in (kod / "sanal-bilgisayar/scripts").iterdir():
    x = uzman.denetle(p); d("betik sözdizimi: %s" % p.name, x[0] is not False, x)
# üç boyut örneği (uc-boyut B) ve plaka örneği (olculu-parca) becerideki hâliyle
import re
for bec, c in (("uc-boyut", "masa.glb"), ("olculu-parca", "plaka.stl")):
    b = re.search(r"```python\n(.*?)```", (kod / bec / "SKILL.md").read_text(encoding="utf-8"), re.S).group(1); (T / "o.py").write_text(b, encoding="utf-8")
    r = py(T / "o.py"); x = uzman.denetle(T / c) if (T / c).exists() else r.stderr[-400:]; d("becerideki örnek kod çalışıyor: %s" % bec, x[0] is True, x)
# hatalı dosyalar yakalanıyor (motorun kapısından)
import openpyxl
w = openpyxl.Workbook(); w.active["A1"] = 5; w.active["A2"] = "=A1/0"; w.save(T / "kotu.xlsx")
(T / "kotu.html").write_text("<!doctype html><html><body><button onclick='olmayan()'>x</button></body></html>")
(T / "kotu.json").write_text("{a:1}")
l = {a: o for a, o, _ in [(x["ad"], x["ok"], 0) if isinstance(x, dict) else (x[0], x[1], 0) for x in kontrol.hepsi([str(T / f) for f in ("kotu.xlsx", "kotu.html", "kotu.json")], "tamam, dosyalar hazır", "", "", "stop", None)]}
d("kapı: hatalı Excel / HTML / JSON üçü de KALDI", sum(1 for a, o in l.items() if "kotu" in a and not o) >= 3, l)
# alıntı denetimi (sahte sayfayla)
from bilgin_ekip.uzman import alinti
(T / "kanit.json").write_text(json.dumps([{"iddia": "a", "adres": "https://x.com/1", "alinti": "ekmek üretimi 2025 yılında yüzde 12 arttı"}, {"iddia": "b", "adres": "https://x.com/1", "alinti": "ekmek üretimi 2025 yılında yüzde 21 arttı"}]), encoding="utf-8")
x = alinti.denetle(T / "kanit.json", lambda u: "Rapora göre ekmek üretimi 2025 yılında yüzde 12 arttı ve…")
d("uydurma alıntı yakalandı, doğrusu geçti", x[0] is False and len(x[1]) == 1 and x[1][0].startswith("2."), x)
# ders defteri
if hasattr(dersler, "ekle"):
    i = dersler.ekle("Excel formülü yazarken ayırıcı olarak virgül kullan, çünkü dosyanın içi İngilizcedir", "belge", "i1")
    d("kanıtsız ders benzer işe verilmez", not dersler.bul("excel formülü yaz", "belge"), dersler.liste())
    i = dersler.ekle("Tablo yaparken toplam satırını formülle yaz, çünkü elle yazılan sayı satır eklenince yanlış kalır", "belge", "i2", konu="haftalık un takibi tablosu yap toplam olsun")
    d("şu an denenen ders kendi işine verilir", any("toplam satırını" in m for _, m in dersler.bul("haftalık un takibi tablosu yap toplam olsun")), dersler.liste())
    dersler.dene_bitti(i, True); d("kanıtlanan ders benzer işe verilir, ilgisize verilmez", dersler.bul("aylık un takibi tablosu yap, toplam görünsün") and not dersler.bul("kasa programı yap") and not dersler.bul("bana bir tablo çiz"))
    n = len(dersler.liste()); dersler.ekle("Excel formülü yazarken ayırıcı olarak virgül kullan çünkü dosya içi İngilizcedir", "belge", "i2"); d("benzer ders çoğalmadı", len(dersler.liste()) == n, dersler.liste())
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
