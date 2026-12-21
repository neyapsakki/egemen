"""Bilgin Ekip işçisi + gerçek Depo (sandbox) + sahte model: uçtan uca akış testleri."""
import json, os, sys, threading, time, tempfile, httpx
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ekipkok_"))
os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""},
    "model": {"adres": "http://127.0.0.1:8099", "baslatma_sn": 5}, "izinli_klasorler": [str(KOK / "isler")], "adim_siniri": 12,
    "danisman": {"kip": "yerel"}}), encoding="utf-8")
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, depo as DP, isci as IS, llm, beceri
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = []
def ok(k, ad):
    print(("✔ " if k else "✘ ") + ad)
    if not k: hata.append(ad)
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
c.post("/api/ekip/onaysiz", json={"acik": False}, headers={"X-Depo": "1"})      # onaylı akış sınanıyor; onaysız kip: onaysiz_test.py
kod = c.post("/api/ekip/kod", headers=X).json()["kod"]
d = DP.Depo()
ok(d.eslestir(kod, {"mac": "aa:bb:cc:dd:ee:01", "ip": "192.168.1.60"}), "işçi Depo'ya eşleşti (anahtar gizli dosyada)")
ok(ayar.gizli_oku("isci.anahtar") and len(ayar.gizli_oku("isci.anahtar")) > 30, "anahtar okunuyor")
i = IS.Isci(depo=d, model_yonet=False)
ok(i.model_ac(), "sahte model hazır")
j = i.nabiz(); ok(j and j.get("ok"), "nabız")
def is_ekle(metin, tur="otomatik"):
    return c.post("/api/ekip/isler", json={"metin": metin, "tur": tur}, headers=X).json()["id"]
def calistir_bir():
    x = d.al(); assert x, "iş yok"; i.is_yap(x); return x["id"]
def is_al(iid): return c.get(f"/api/ekip/is/{iid}").json()["is"]
# 1) basit kod işi → doğrulandı
iid = is_ekle("merhaba.py yaz SENARYO:basit"); calistir_bir(); x = is_al(iid)
ok(x["durum"] == "dogrulandi", "basit iş doğrulandı (%s)" % x["durum"])
ok("merhaba.py" in x["sonuc"] and "⏱" in x["sonuc"], "sonuç özeti + süre")
ok("python3 merhaba.py" in (x["dogrulama"] or ""), "doğrulama kanıtı Depo'da")
ok((KOK / "isler" / str(iid) / "merhaba.py").read_text().startswith("print('MERHABA')"), "dosya gerçekten yazıldı")
ok(any("Plan" in o["metin"] for o in x["olaylar"]) and any("Denetçi doğruladı" in o["metin"] for o in x["olaylar"]), "adımlar Depo'da görünür")
ok(any("Danışman" in o["metin"] for o in x["olaylar"]), "kod işinde danışman plana baktı")
ok([d["ad"] for d in x.get("dosyalar", [])] == ["merhaba.py"], "işin ürettiği dosya Depo'ya geldi (%s)" % x.get("dosyalar"))
r = c.get(f"/api/ekip/is/{iid}/dosya/merhaba.py")
ok(r.status_code == 200 and r.text.startswith("print('MERHABA')") and "attachment" in r.headers.get("content-disposition", ""), "dosya telefondan indirilir")
# 1b) model aracı yazıya (Qwen XML biçimi) ya da düşünceye koysa da çalışır
for sn in ("xml", "dusunce"):
    iid = is_ekle("merhaba.py yaz SENARYO:" + sn); calistir_bir(); x = is_al(iid)
    ok(x["durum"] == "dogrulandi", "araç çağrısı %s içinde gelse de iş doğrulandı (%s)" % (sn, x["durum"]))
# 1c) bağlam sıkıştırma: eski büyük araç çıktıları kısalır, son 8 olduğu gibi kalır
from bilgin_ekip.ajan import Ekip
ms = [{"role": "system", "content": "s"}] + [{"role": "tool", "content": "x" * 50000} for _ in range(20)]
ayar.yaz({"model": {"baglam": 65536}}); Ekip(None)._sikistir(ms); ayar.yaz({"model": {"baglam": 131072}})
ok(all(len(x["content"]) < 1000 for x in ms[1:13]) and all(len(x["content"]) == 50000 for x in ms[-8:]), "bağlam dolunca eski çıktılar kısaldı, son 8 kaldı")
# 2) soru → cevap
iid = is_ekle("hayatın anlamı SENARYO:soru"); calistir_bir(); x = is_al(iid)
ok(x["durum"] == "cevap" and "42" in x["sonuc"], "soru → cevaplandı")
# 3) riskli komut → onay → reddet → yapılmadı
iid = is_ekle("temizle SENARYO:riskli")
def reddet():
    for _ in range(100):
        o = [q for q in is_al(iid)["onaylar"] if q["durum"] == "bekliyor"]
        if o:
            c.post(f"/api/ekip/onay/{o[0]['id']}", json={"evet": False}, headers=X); return
        time.sleep(0.2)
t = threading.Thread(target=reddet); t.start(); calistir_bir(); t.join()
x = is_al(iid)
ok(any("YAPILMADI" in o["metin"] for o in x["olaylar"]), "reddedilen komut çalıştırılmadı")
ok(x["onaylar"] and x["onaylar"][0]["durum"] == "hayir", "onay kaydı «hayır»")
# 4) hep kalan iş → danışma dosyası
iid = is_ekle("zor iş SENARYO:hep_kal"); calistir_bir(); x = is_al(iid)
ok(x["durum"] == "danisma", "doğrulanamayan iş → danışma (%s)" % x["durum"])
md = c.get(f"/api/ekip/is/{iid}/danisma.md").text
ok(md.startswith("# Danışma") and "Cevap biçimi" in md and "SENARYO:hep_kal" in md, "danışma dosyası indirilebilir")
ok("Denetçinin bulduğu eksikler" in md, "danışmada denetçi eksikleri var")
# 5) talimat → yeniden → doğrulandı → beceri
c.post(f"/api/ekip/is/{iid}", json={"islem": "talimat", "talimat": "# Talimat\n1. merhaba.py içine print('MERHABA') yaz. TALİMAT SENARYO:basit"}, headers=X)
calistir_bir(); x = is_al(iid)
ok(x["durum"] == "dogrulandi", "talimatla yeniden denenen iş doğrulandı (%s)" % x["durum"])
ok(len(beceri.hepsi()) == 1, "talimat beceri olarak saklandı")
ok(beceri.bul("zor iş merhaba yaz"), "beceri benzer işte bulunur")
# 6) iptal: uzun iş sırasında durdur
iid = is_ekle("uzun SENARYO:uzun")
def durdur():
    time.sleep(2.5); c.post(f"/api/ekip/is/{iid}", json={"islem": "iptal"}, headers=X)
t = threading.Thread(target=durdur); t.start(); calistir_bir(); t.join(); x = is_al(iid)
ok(x["durum"] == "iptal", "çalışan iş durduruldu (%s)" % x["durum"])
# 7) nota ekle (onaylı)
iid = is_ekle("not yaz SENARYO:not")
def onayla():
    for _ in range(100):
        o = [q for q in is_al(iid)["onaylar"] if q["durum"] == "bekliyor"]
        if o:
            c.post(f"/api/ekip/onay/{o[0]['id']}", json={"evet": True}, headers=X); return
        time.sleep(0.2)
t = threading.Thread(target=onayla); t.start(); calistir_bir(); t.join()
notlar = [n["baslik"] for n in c.get("/api/notlar").json()["notlar"]]
ok("ÖRNEK Asistan notu" in notlar, "onaylı not Depo'ya yazıldı")
# 8) Depo'dan komut: model_bosalt → nabızla gelir
i.nabiz()      # test nabız iş parçacığı çalıştırmıyor: komuttan önce «çevrimiçi» olsun (90 sn kuralı)
isci_id = max([x for x in c.get("/api/ekip/durum").json()["isciler"] if x["mac"] == "AA:BB:CC:DD:EE:01"], key=lambda x: x["son"] or 0)["id"]      # önceki koşulardan kalanlar değil, bu koşudaki
r = c.post(f"/api/ekip/isci/{isci_id}/komut", json={"komut": "model_bosalt"}, headers=X).json()
ok(r.get("ok"), "komut verildi") or print("   yanıt:", r)
gelen = []; eski = i.komut_isle; i.komut_isle = lambda k: gelen.append(k)
i.nabiz(); i.nabiz(); i.komut_isle = eski
ok(gelen == ["model_bosalt"], "komut bir kez işçiye ulaştı (%s)" % gelen)
# 9) sonuç gönderilemezse diske yazılır, sonra gider
iid = is_ekle("merhaba SENARYO:basit"); x = d.al()
gercek = d.bitir
def bozuk(*a, **k): raise DP.DepoHata("bağlantı yok", ag=True)
d.bitir = bozuk; i.is_yap(x); d.bitir = gercek
ok((KOK / "isler" / str(iid) / "bekleyen-sonuc.json").exists(), "gönderilemeyen sonuç diske yazıldı")
i.bekleyen_sonuclari_gonder()
ok(is_al(iid)["durum"] == "dogrulandi" and not (KOK / "isler" / str(iid) / "bekleyen-sonuc.json").exists(), "bağlantı gelince gönderildi")
# 10) gizli bilgi temizliği
from bilgin_ekip import guvenlik
t = guvenlik.gizli_temizle("parola: Gizli123! token=abcdefghijkl ghp_abcdefghijklmnopqrstuvwxyz12 mail ornek@site.com TR33 0006 1005 1978 6457 8413 26 12345678901")
ok(all(x not in t for x in ["Gizli123", "abcdefghijkl", "ghp_", "ornek@site.com", "8413", "12345678901"]), "gizli bilgiler danışmadan çıkarılır: " + t[:120])
ok(guvenlik.komut_riski("Remove-Item x -Recurse") and guvenlik.komut_riski("pip install x") and not guvenlik.komut_riski("python test.py") and not guvenlik.komut_riski("dotnet build"), "riskli komut sınıflandırma")
print("\nSONUÇ:", "HATASIZ" if not hata else "%d HATA: %s" % (len(hata), hata)); sys.exit(1 if hata else 0)
