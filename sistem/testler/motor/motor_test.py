"""Motor (2.0) birim testleri: sahte OpenCode + sahte model ile merdiven, frenler, kapı, kritik ikinci aday, altyapı tekrarı."""
import json, os, sys, tempfile, time, subprocess, threading
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="motor_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
SAHTE = "/home/claude/testler/motor/sahte_opencode.py"
(T / "ayar.json").write_text(json.dumps({"model": {"ad": "sahte", "adres": "http://127.0.0.1:8099", "baglam": 16384}, "kod": {"opencode": SAHTE}}))
sys.path.insert(0, "/home/claude/ekip/program"); sys.path.insert(0, "/home/claude/testler/ekip")
import sahte_model
from http.server import ThreadingHTTPServer
srv = ThreadingHTTPServer(("127.0.0.1", 8099), sahte_model.H); threading.Thread(target=srv.serve_forever, daemon=True).start()
from bilgin_ekip import ayar, araclar as A, motor as M, dis_akil
ayar.klasorleri_hazirla()
dis_akil.otomatik_danis = lambda *a, **k: None
M.FREN.update(hizli_sn=20, dusun_sn=20)
os.environ["SAHTE_KAYIT"] = str(T / "kayit.jsonl")
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:900])
def kos(sen, metin, **is_ek):
    os.environ["SAHTE_SENARYO"] = sen
    (T / "kayit.jsonl").write_text("")
    olaylar = []
    b = A.Baglam("t-" + sen, T / "isler" / sen, olay=lambda m, t="adim": olaylar.append(m) or False)
    for ad, ic in (is_ek.pop("_dosyalar", {}) or {}).items():
        (b.calisma / ad).write_text(ic)
    t = time.time()
    r = M.Motor(None, None).calistir(dict({"id": "t-" + sen, "metin": metin, "tur": "kod"}, **is_ek), b)
    cag = [json.loads(x) for x in (T / "kayit.jsonl").read_text().splitlines() if x.strip()]
    return r, cag, olaylar, b, time.time() - t

# 1) basit iş: kademe 1, kontrol turu aynı oturumda, inceleme geçer
r, cag, ol, b, s = kos("basit", "topla.py adında topla(a,b) fonksiyonu yaz ve çalıştır")
# 2.0.2: ajanın kendi yazdığı test «kesin kanıt» sayılmaz → «teslim»; «dogrulandi» yalnız kullanıcının / programın kesin testiyle. (24.12.2026: beklentiler buna göre düzeltildi)
d("basit: bitti, kesin testi olmadığı söyleniyor", r["durum"] == "teslim" and r["motor"]["test_sonucu"] == "gecti" and "kesin testi yok" in r["sonuc"], r)
d("basit: kademe 1", r["motor"]["kademe"] == 1, r["motor"])
d("basit: 2 çağrı (iş + kontrol), kontrol aynı oturumda", len(cag) == 2 and not cag[1]["yeni"] and cag[1]["session"] == cag[0]["session"], cag)
d("basit: MCP (bilgin araçları) verildi, dış klasör izni açık", cag[0]["mcp"] and cag[0]["disari"] == "allow", cag[0])
d("basit: dosya telefona gidecek listede", any(p.endswith("topla.py") for p in r["dosyalar"]), r["dosyalar"])
d("basit: KONTROL satırı cevaptan temizlendi", "KONTROL:" not in r["sonuc"], r["sonuc"])
d("basit: süre/kademe alt satırı", "kademe 1" in r["sonuc"] and "⏱" in r["sonuc"])
d("basit: kayit.json yazıldı", (b.calisma / "kayit.json").is_file())

# 2) proje testi kaldı → aynı oturumda düzeltme → geçti (kademe 2)
r, cag, ol, b, s = kos("duzeltme", "hesap.py'de kdv(x) %20 KDV eklesin, test yaz")
d("düzeltme: testler geçti", r["durum"] in ("dogrulandi", "teslim") and r["motor"]["test_sonucu"] == "gecti", (r["motor"], ol))
d("düzeltme: kademe 2", r["motor"]["kademe"] == 2, r["motor"])
d("düzeltme: düzeltme mesajı aynı oturumda ve test çıktısı içeriyor", any(not c["yeni"] and c["msg"].startswith("Kontrol şu sorunları") for c in cag), cag)
d("düzeltme: test kapısı olayı", any("Kesin kapı: 1/2" in x for x in ol) and any("✅ Kesin kapı" in x for x in ol), ol)

# 3) proje testi hiç geçmiyor → 3 düzeltme → düşünme kipi temiz oturumda → geçti (kademe 3)
r, cag, ol, b, s = kos("dusunme", "hesap.py'de kdv(x) %20 KDV eklesin")
d("düşünme: sonunda geçti", r["motor"]["test_sonucu"] == "gecti", (r["motor"], ol[-6:]))
d("düşünme: kademe 3", r["motor"]["kademe"] == 3, r["motor"])
yeni = [c for c in cag if c["yeni"]]
d("düşünme: temiz (yeni) oturum açıldı, devir notu var", len(yeni) == 2 and yeni[1]["devir"] and yeni[1]["session"] != yeni[0]["session"], [c["msg"][:80] for c in cag])
d("düşünme: hiçbir şeyi değiştirmeyen düzeltme yinelenmez", sum(1 for c in cag if c["msg"].startswith("Kontrol şu sorunları")) == 1 and any("hiçbir şeyi değiştirmedi" in x for x in ol), (len(cag), ol))

# 4) döngü freni: aynı komut 6 kez → 4'te durdurulur
r, cag, ol, b, s = kos("dongu", "sonuc.txt'ye tamam yaz")
d("döngü: tekrar freni çalıştı", any("aynen tekrarlandı" in x for x in ol), ol)
d("döngü: çözülemeyince «oldu» denmez", r["durum"] == "danisma" and r["motor"]["test_sonucu"] == "kaldi" and "geçemedi" in r["sonuc"], (r["motor"], ol))

# 5) aynı hata freni
r, cag, ol, b, s = kos("ayni_hata", "x.py çalıştır")
d("aynı hata: fren çalıştı", any("Aynı hata 3 kez" in x for x in ol), ol)
d("aynı hata: danışma durumu (yalan 'bitti' yok)", r["durum"] == "danisma" and not r["dogrulama_gecti"] and r["danisma"], r["durum"])
d("aynı hata: süre sınırını aşmadı", s < 400, s)

# 5b) bozuk kod «bitti» sayılmaz → sözdizimi kontrolü yakalar → düzeltme
r, cag, ol, b, s = kos("bozuk", "topla.py yaz")
d("bozuk kod: sözdizimi yakalandı ve düzeltildi", r["motor"]["test_sonucu"] == "gecti" and r["motor"]["kademe"] == 2 and any("❗ Kesin kapı" in x for x in ol), (r["motor"], ol))

# 6) istenen dosya oluşmadı → kapı kalır (inceleme değil kesin kontrol)
r, cag, ol, b, s = kos("eksik_dosya", "rapor.csv dosyasını oluştur")
d("eksik dosya: kesin kontrol yakaladı", r["durum"] == "danisma" and "rapor.csv" in r["dogrulama"], r["dogrulama"][:400])

# 7) doğrulama komutu (talimattaki ## Doğrulama)
r, cag, ol, b, s = kos("basit", "topla.py yaz", talimat="## Doğrulama\n```\npython3 topla.py | grep -q 5\n```")
d("doğrulama komutu: geçti ve kanıtta", r["dogrulama_gecti"] and "doğrulama komutu" in r["dogrulama"], r["dogrulama"][:300])

# 8) kritik iş: birinci aday kalır, ikinci aday (boş kopyada) geçer → ikinci kullanılır
M.FREN.update(duzeltme=1, dusunme_deneme=1)
test = "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 120.0\n"
r, cag, ol, b, s = kos("kritik", "hesap.py'de kdv(x) %20", kritik=True, _dosyalar={"test_hesap.py": test})
d("kritik: ikinci aday denendi", any("ikinci aday" in x.lower() for x in ol), ol)
d("kritik: ikinci aday seçildi ve asıl klasöre kondu", "1.20" in (b.calisma / "hesap.py").read_text() and r["motor"]["test_sonucu"] == "gecti", (ol, r["motor"]))
d("kritik: aday klasörü temizlendi", not (b.calisma.parent / (b.calisma.name + "-aday2")).exists())
d("kritik: kademe 4", r["motor"]["kademe"] == 4, r["motor"])
M.FREN.update(duzeltme=3, dusunme_deneme=2)

# 9) altyapı hatası: bir kez tekrar, deneme sayılmaz
r, cag, ol, b, s = kos("altyapi", "topla.py yaz")
d("altyapı: tekrar denendi ve geçti", r["motor"]["test_sonucu"] == "gecti" and any("sayılmaz" in x for x in ol), ol)

# 10) iptal
os.environ["SAHTE_SENARYO"] = "sure"; (T / "kayit.jsonl").write_text("")
b = A.Baglam("t-iptal", T / "isler" / "iptal", olay=lambda m, t="adim": False)
threading.Timer(3, lambda: setattr(b, "iptal", True)).start()
t = time.time(); r = M.Motor(None, None).calistir({"id": "t-iptal", "metin": "uzun iş", "tur": "kod"}, b)
d("iptal: iş durdu", r["durum"] == "iptal" and time.time() - t < 30, (r["durum"], time.time() - t))

# 11) süre freni: ajan 30 sn uyuyor, sınır 20 → kesilir
M.FREN.update(is_sn=70)
r, cag, ol, b, s = kos("sure", "bekle")
d("süre freni: iş toplam sınırda bitti", s < 140 and r["durum"] == "danisma", (s, r["motor"]))
srv.shutdown()
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
