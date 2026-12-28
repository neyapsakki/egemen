"""2.6.12 / 2.9.33 (iş 272): yapılacak iş, içinde «dosyalarım» geçti diye not araması sayılmaz; uzun istekte hiçbir cümle atlanmaz."""
import json, os, sys, tempfile; os.environ["DEPO_KOK"] = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); sys.path[:0] = [K, K + "/bilgin-ekip/program"]
from depo.jarvis import not_isi_mi as f
from bilgin_ekip import kabul, motor, parca
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:500])
L = "Uygulamanın içine eksiksiz bir pano kur. Telefondan açınca tek dokunuşla girebileyim. İçinde takvim, saat ve çizim alanı hazır olsun. Klavye bağladığımda kısayollar gerçek bilgisayar gibi çalışsın. Kapatıp açınca dosyalarım ve açık programlarım silinmesin."
for m in (L, "Bana dosyalarımı düzenleyen bir program yap", "Telefona notlarımı gösteren küçük bir ekran ekle"): d("iş: " + m[:40], not f(m))
for m in ("notlarımda un fiyatı kaçtı", "dosyalarımda kira sözleşmesini bul", "belgelerim arasında sigorta poliçesi var mı", "notlarımı özetle", "notlarımda ne yazıyor buna göre liste yap, önce oku", "dosyalarım"): d("not araması: " + m[:40], f(m))
M = [{"metin": x, "kaynak": "model"} for x in ("Uygulamanın içinde pano bulunuyor.", "Telefondan tek dokunuşla girilebiliyor.", "Takvim, saat ve çizim alanı hazır.", "Klavye bağlanınca kısayollar çalışıyor.")]
a = kabul.atlanan_cumle(L, M); d("atlanan cümle bulunur, öbürleri yinelenmez", len(a) == 1 and "silinmesin" in a[0], a); d("kısa istekte ek madde yok", not kabul.atlanan_cumle("Un takibi Excel'i yap, sade olsun", M[:1])); d("hepsi varsa ek yok", not kabul.atlanan_cumle(L, M + [{"metin": "Kapatıp açınca dosyalar ve programlar silinmiyor.", "kaynak": "model"}]))
d("uygulama işi kod sayılır ve bölünür", motor.profil_sec({"metin": L, "tur": "otomatik"}) in ("kod", "genis") and parca.buyuk({"metin": L}, [0] * 8, None, motor.profil_sec({"metin": L, "tur": "otomatik"})), motor.profil_sec({"metin": L, "tur": "otomatik"}))
S = L + "\n\nBaşlamadan önce bana sorduğun: Dosyalar nerede? Telefonunun modeli nedir?\nCevabım: Bilgisayarda işte, oradan bak. Hepsini içinden çalıştırayım, anladın mı?"; k = kabul.kesin_maddeler({"metin": S}, []); d("Egemen'in kendi sorusu madde olmaz", not k and not any("bilgisayarda" in x.lower() for x in kabul.atlanan_cumle(S, M)), (k, kabul.atlanan_cumle(S, M)))
d("gerçek soru madde olur, laf olmaz", len(kabul.kesin_maddeler({"metin": "Bu motor kaç amper çeker? Ona göre kablo seç, anladın mı?"}, [])) == 1, kabul.kesin_maddeler({"metin": "Bu motor kaç amper çeker? Ona göre kablo seç, anladın mı?"}, []))
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
