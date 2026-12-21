"""Onaysız çalışma (21.12.2026) + «ne yaptım / faydası» raporu — gerçek Depo (sandbox)."""
import os, sys, tempfile, json
from pathlib import Path
import httpx
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, depo as D, araclar as A, ajan
ayar.klasorleri_hazirla(); ayar.yaz({"depo": {"internet": U, "yerel": ""}, "danisman": {"kip": "kapali"}})
c = httpx.Client(base_url=U); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
hata = []
def ok(k, ad, e=""): print(("✔ " if k else "✘ ") + ad, "" if k else str(e)[:300]); k or hata.append(ad)
dp = D.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:00:11:99"})
ok(c.post("/api/ekip/onaysiz", json={"acik": True}, headers=X).json()["onaysiz"] is True and c.get("/api/ekip/durum").json()["onaysiz"] is True, "Ayarlar anahtarı açıldı")
iid = c.post("/api/ekip/isler", json={"metin": "deneme", "tur": "bilgisayar"}, headers=X).json()["id"]
j = dp.al()
while j and j["id"] != iid: dp.bitir(j["id"], "basarisiz", "x"); j = dp.al()
b = A.Baglam(iid, K / "isler" / str(iid), depo=dp, olay=lambda m, t="adim": False) if "depo" in A.Baglam.__init__.__code__.co_varnames else None
if b is None:
    b = A.Baglam(iid, K / "isler" / str(iid), olay=lambda m, t="adim": False); b.depo = dp
r = b.onay("Komut çalıştırılacak (kayıt defteri)", "reg add …")
ok(r and "Komut çalıştırılacak (kayıt defteri)" in b.yapilanlar, "riskli adım onay sorulmadan geçti ve listelendi")
olaylar = [o["metin"] for o in c.get("/api/ekip/is/%d" % iid).json()["is"]["olaylar"]]
ok(any("Yapıldı (onaysız" in o for o in olaylar) and not any("Onay istendi" in o for o in olaylar), "iş geçmişinde «yapıldı» yazıyor", olaylar[-3:])
import threading, time
sonuc = {}
threading.Thread(target=lambda: sonuc.update(r=b.onay("Tarayıcıda «Satın al» düğmesine basılacak", "Sayfa: ornek"))).start()
time.sleep(3)
d = c.get("/api/ekip/is/%d" % iid).json()["is"]
bekleyen = [o for o in d.get("onaylar", []) if o["durum"] == "bekliyor"]
ok(bekleyen and "Satın al" in bekleyen[0]["soru"], "para / satın alma YİNE soruldu", d.get("onaylar"))
if bekleyen: c.post("/api/ekip/onay/%d" % bekleyen[0]["id"], json={"evet": False}, headers=X)
time.sleep(4)
ok(sonuc.get("r") is None, "«hayır» denince yapılmadı")
ok(c.post("/api/ekip/onaysiz", json={"acik": False}, headers=X).json()["onaysiz"] is False, "anahtar kapatıldı")
threading.Thread(target=lambda: sonuc.update(r2=b.onay("Dosya silinecek", "x"))).start(); time.sleep(3)
d = c.get("/api/ekip/is/%d" % iid).json()["is"]
ok(any(o["durum"] == "bekliyor" and "silinecek" in o["soru"] for o in d.get("onaylar", [])), "kapalıyken yine soruyor")
for o in d.get("onaylar", []):
    if o["durum"] == "bekliyor": c.post("/api/ekip/onay/%d" % o["id"], json={"evet": True}, headers=X)
time.sleep(4); ok(sonuc.get("r2"), "kapalıyken «evet» → yapıldı")
c.post("/api/ekip/onaysiz", json={"acik": True}, headers=X)
# «ne yaptım / faydası»
class M: toplam = {"istek": 0, "girdi": 0, "cikti": 0}
e = ajan.Ekip(M(), None, mcp_ac=False)
e.planla = lambda *a, **k: {"tur": "bilgisayar", "ozet": "x", "adimlar": [], "basari_olcutleri": [], "riskli": False, "degisiklik_yapar": True}
def dongu(bb, *a, **k):
    bb.degisiklik += ["taşındı: a.pdf → 2026-10/a.pdf", "komut: dir"]; bb.yapilanlar.append("Komut çalıştırılacak (kayıt defteri)")
    return {"ozet": "PDF'ler düzenlendi.", "yapilanlar": ["12 PDF'i aylara göre 3 klasöre taşıdım"], "fayda": "Elle 20 dk sürecek işi 1 dk'da yaptı."}
e._dongu = dongu; e.denetle = lambda *a, **k: {"gecti": True, "kanit": "baktım", "eksikler": []}
bb = A.Baglam("r", K / "isler" / "r", olay=lambda m, t="adim": False)
r = e.calistir({"id": 77, "metin": "PDF'leri düzenle", "tur": "bilgisayar"}, bb)
s_ = r["sonuc"]; print(s_)
ok("**Ne yaptım:**" in s_ and "12 PDF" in s_ and "**Size faydası:** Elle 20 dk" in s_, "sonuçta «Ne yaptım» ve «Size faydası» var")
ok("taşındı: a.pdf" in s_ and "komut çalıştırıldı: dir" in s_ and "onay sorulmadan yapıldı" in s_, "programın kaydettiği gerçek işlemler listelendi")
print("SONUÇ:", "HATASIZ" if not hata else hata)
