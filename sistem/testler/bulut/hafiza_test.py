import os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, hafiza, araclar as A, ajan
ayar.klasorleri_hazirla()
hata = []
def ok(c, ad, e=""): print(("✔ " if c else "✘ ") + ad, "" if c else str(e)[:300]); c or hata.append(ad)
hafiza.kaydet({"id": 1, "metin": "Aralık un siparişi raporunu hazırla"}, "belge", "dogrulandi", "Rapor hazır: 50 çuval un, ÖRNEK Un A.Ş., toplam 41.120 TL. parola: gizli99\n— ⏱ 1 dk", ["rapor.docx"])
hafiza.kaydet({"id": 2, "metin": "Fırın sıcaklık kayıtlarını grafik yap"}, "kod", "dogrulandi", "grafik.png üretildi")
hafiza.kaydet({"id": 3, "metin": "iptal edilen iş"}, "kod", "iptal", "yarıda")
ok(hafiza.sayi() == 2, "iptal edilen iş hafızaya girmez")
r = hafiza.bul("geçen ay un siparişi raporunda ne demiştik")
ok(r and "41.120" in r[0][1] and "rapor.docx" in r[0][1], "ilgili not bulundu (Türkçe ekler, şapkasız arama)", r)
ok("gizli99" not in r[0][1] and "⏱" not in r[0][1], "parola ve süre satırı saklanmadı", r)
ok(not hafiza.bul("zzzz qqqq"), "ilgisiz sorgu boş")
b = A.Baglam("h", K / "isler" / "h", olay=lambda m, t="adim": False, onay_islevi=lambda s, a="": "evet")
ok("41.120" in A.cagir(b, A.tanimlar(["hafizada_ara"])[0], {"ne": "un siparişi"}), "hafizada_ara aracı")
ok("1 not silindi" in A.cagir(b, A.tanimlar(["hafizadan_sil"])[0], {"ne": "sıcaklık grafik"}) and hafiza.sayi() == 1, "unut (onaylı)")
b2 = A.Baglam("h2", K / "isler" / "h2", olay=lambda m, t="adim": False, onay_islevi=lambda s, a="": None)
ok("YAPILMADI" in A.cagir(b2, A.tanimlar(["hafizadan_sil"])[0], {"ne": "un"}) and hafiza.sayi() == 1, "onaysız silmez")
# ekip içinde: yeni işte hafıza bağlama girer, bitince yeni not yazılır
class M: toplam = {}
gor = {}
e = ajan.Ekip(M(), None, mcp_ac=False)
def planla(is_, b, ek, *a, **k):
    gor["ek"] = ek; return {"tur": "belge", "ozet": "x", "adimlar": [], "basari_olcutleri": [], "riskli": False, "degisiklik_yapar": False}
e.planla = planla; e._dongu = lambda *a, **k: {"ozet": "Yeni sipariş özeti hazır."}; e.denetle = lambda *a, **k: {"gecti": True, "kanit": "", "eksikler": []}
ayar.yaz({"danisman": {"kip": "kapali"}})
r = e.calistir({"id": 9, "metin": "Un siparişi için yeni özet çıkar", "tur": "belge"}, A.Baglam("j", K / "isler" / "j", olay=lambda m, t="adim": False))
ok("Geçmiş işlerden notlar" in gor["ek"] and "41.120" in gor["ek"], "yeni işte geçmiş not yöneticiye verildi")
ok(hafiza.sayi() == 2, "biten iş hafızaya yazıldı")
print("SONUÇ:", "HATASIZ" if not hata else hata)
