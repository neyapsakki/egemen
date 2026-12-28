import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))      # 24.12.2026: eski bir kopyayı sınıyordu, düzeltildi
from datetime import datetime
from depo import jarvis as J
S = datetime(2026, 12, 21, 11, 40)   # pazartesi
D = [
 ("Yarın 7'de su faturasını hatırlat", "hatirlat", "2026-12-22 07:00", "Su faturasını"),
 ("yarın sabah yedide beni uyandır", "hatirlat", "2026-12-22 07:00", None),
 ("10 dakika sonra fırını kontrol etmeyi hatırlat", "hatirlat", "2026-12-21 11:50", "Fırını kontrol etmeyi"),
 ("akşam 8'de ilacımı hatırlat", "hatirlat", "2026-12-21 20:00", None),
 ("saat 15:30'da toplantı hatırlat", "hatirlat", "2026-12-21 15:30", None),
 ("Cuma 9'da bankayı aramayı hatırlat", "hatirlat", "2026-12-25 09:00", None),
 ("yarım saat sonra hatırlat çayı", "hatirlat", "2026-12-21 12:10", None),
 ("pazar öğlen annemi aramayı hatırlat", "hatirlat", "2026-12-27 12:00", None),
 ("bir saat sonra hatırlat", "hatirlat", "2026-12-21 12:40", None),
 ("hatırlat ekmek al", "hatirlat", None, None),
 ("Not al: un siparişi 40 çuval", "not", None, "un siparişi 40 çuval"),
 ("un siparişini perşembe ver diye not al", "not", None, None),
 ("bilgisayarı uyandır", "uyandir", None, None),
 ("bilgisayarımı aç", "uyandir", None, None),
 ("bilgisayarı uyut", "uyut", None, None),
 ("son hatırlatmayı sil", "hatirlatma_sil", None, None),
 ("son eklediğin notu sil", "not_sil", None, None),
 ("bilgisayara iş ver: indirilenler klasörünü düzenle", "is", None, "indirilenler klasörünü düzenle"),
 ("Bugün hava nasıl olacak?", "soru", None, None),
 ("Türkiye'nin başkenti neresi", "soru", None, None),
 ("Notlarımda un ile ilgili ne var?", "soru", None, None),
]
hata = 0
for m, tur, z, icerik in D:
    n = J.niyet(m, S)
    ok = n["tur"] == tur and (z is None or n.get("zaman") == z) and (icerik is None or n.get("metin") == icerik)
    if tur == "hatirlat" and z is None and m.startswith("hatırlat ekmek"):
        ok = ok and n.get("zaman") is None
    if not ok: hata += 1
    print("OK " if ok else "HATA", m, "→", n)
for m, b in [("IBANım TR12 0006 4000 0011 2345 6789 01", True), ("telefonum 0532 123 45 67", True), ("notlarımda ne var", True),
             ("Ankara'nın nüfusu kaç", False), ("şifrem nedir", True), ("dünyanın en uzun nehri", False)]:
    k = bool(J.kisisel_mi(m)); ok = k == b; hata += (not ok); print("OK " if ok else "HATA", "kişisel", m, k)
print("SONUC", len(D) + 6 - hata, "/", len(D) + 6)
for m_, a_, h_ in (("Şunun fiyatını takip et https://x.com/a-p-1", "https://x.com/a-p-1", None), ("https://x.com/b takibe al, 900 liranın altına düşünce haber ver", "https://x.com/b", "900"), ("https://x.com/c 1.250 TL'ye inince haber ver", "https://x.com/c", "1.250")):
    n_ = J.niyet(m_) if "J" in globals() else J.niyet(m_)
    print("OK" if n_["tur"] == "takip" and n_["adres"] == a_ and n_["hedef"] == h_ else "HATA", "takip niyeti", n_)
n_ = J.niyet("https://x.com/d sayfasını özetle"); print("OK" if n_["tur"] == "soru" else "HATA", "bağlantılı soru takip sanılmıyor", n_["tur"])
J_ = J
for a_, b_, s_ in (("Bilmiyorum abi, kayıt yok.", "Bilmiyorum, kayıt yok.", ""), ("Abi, dosya hazır.", "Dosya hazır.", ""), ("Ahmet abi yarın gelecek.", "Ahmet abi yarın gelecek.", ""), ("Tamam Ahmet abi, ayırdım.", "Tamam Ahmet abi, ayırdım.", "Buna kısa bir cevap yaz"), ("Tamam abi.", "Tamam.", "abi bir bakar mısın"), ("Merhaba, hoş geldiniz.", "Merhaba, hoş geldiniz.", "")):
    print("OK" if J_.hitapsiz(a_, s_) == b_ else "HATA", "hitap", repr(J_.hitapsiz(a_, s_)))
# ---- 2.4.8: bilgisayarın ne yaptığı, ekranı, küçük komutlar (24.12.2026 gecesi; Türkçe harfsiz yazım dahil)
from depo import jarvis as _J
_B = [("Peki asıl bilgisayar benim bilgisayarımda şu an ne yapıyor? Yani neler yapıyor? Kısa ve öz olarak söyler misin?", "pc_durum"), ("Resim olarak gönderir misin? Yani ekranın resmini gönderir misin? Bilgisayarımdaki ekranın resmini.", "pc_ekran"), ("bilgisayarın ne yaptığı konusunda bilgi ver", "pc_durum"), ("ne yapıyorsun", "pc_durum"), ("işler ne durumda", "pc_durum"), ("işim bitti mi", "pc_durum"), ("sırada ne var", "pc_durum"),
      ("bilgisayarımın ekranını göster", "pc_ekran"), ("ekran görüntüsü gönder", "pc_ekran"), ("bana ekranın fotoğrafını at", "pc_ekran"), ("bilgisayarımda hangi pencereler açık", "pc_durum"), ("bilgisayarımda ne açık", "pc_durum"), ("bilgisayar su an ne yapiyor", "pc_durum"), ("bilgisayarin ekran resmini gonder", "pc_ekran"), ("bilgisayarin sesini kis", "pc_hizli"),
      ("ekranın resmini nota ekle", "not"), ("bu ekranda ne yazıyor", "soru"), ("telefonun ekran görüntüsü nasıl alınır", "soru"), ("ekrandaki resimde ne var", "soru"), ("bilgisayardaki müziği durdur", "pc_hizli"), ("bilgisayarımda Not Defteri'ni aç", "pc_hizli"), ("bilgisayarımda not defterini aç ve merhaba yaz", "pc_is"), ("sesi kıs", "soru"), ("bilgisayarı uyandır", "uyandir"), ("bilgisayarı kapat", "uyut"),
      ("yarın dokuzda ekranı kontrol etmeyi hatırlat", "hatirlat"), ("bu uygulama ne yapıyor", "soru"), ("Ahmet ne yapıyor", "soru"), ("bilgisayarımda ekran resmi alan program yap", "pc_is"), ("ekip ne yapıyor", "pc_durum"), ("bana resmi gönder", "soru"), ("yarın ne yapıyoruz", "soru"), ("annem ne yapıyor", "soru"), ("bilgisayarımın markası ne", "soru"), ("bilgisayar almak istiyorum hangisi iyi", "soru")]
for _m, _b in _B:
    _t = _J.niyet(_m)["tur"]; print("OK" if _t == _b else "HATA", "bilgisayar niyeti", _m[:60], "→", _t)
# ---- 2.4.9: telefonla konuşma işi; Depo ile Ekip aynı kuralı kullanır
import sys as _s, os as _o
_s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"))
from bilgin_ekip import gorusme as _g
for _m, _b in (("0532 111 22 33 numarasını ara, yarın gelemeyeceğimi söyle", 1), ("Berberi ara 0376 213 12 12 cumartesi için randevu al", 1), ("Ahmet Yılmaz, +90 532 111 22 33 numarasını ara, yarın 9'da geleceğimi haber ver", 1),
               ("Ayşe Hanım, 0(532) 111-22-33 numarasını ara, siparişi sor", 1), ("Ahmet Yilmaz, 05321112233 numarasını ara, yarin gelemeyecegimi soyle", 1), ("0532 111 22 33 numarasını rehbere kaydet", 0), ("yarın 9'da 0532 111 22 33'ü aramamı hatırlat", 0), ("Ali'yi ara", 0), ("112'yi ara yangın var de", 0),
               ("0532 111 22 33 ve 0533 111 22 33 numaralarını ara, sor", 0), ("Fatura no 5321112233 olan kaydı ara", 0), ("https://x.com/a sayfasında 0532 111 22 33 ara", 0)):
    _t = _J.niyet(_m)["tur"]; print("OK" if (_t == "telefon") == bool(_b) and bool(_g.is_mi(_m)) == bool(_b) else "HATA", "telefon görüşmesi", _m[:60], "→", _t, _g.is_mi(_m))
for _m, _b in (("Bilgisayarım yavaş gibi", "saglik"), ("bilgisayar neden yavaş", "saglik"), ("bilgisayarımda ne kadar yer kaldı", "saglik"), ("bilgisayarın belleği dolu mu", "saglik"), ("bilgisayarim kac derece", "saglik"), ("bilgisayarımın diskleri ne durumda", "saglik"),
               ("bilgisayarımın E diskinde en çok yer kaplayan klasörler hangisi", None), ("bilgisayara ram alsam mı", None), ("bilgisayarımdaki gereksiz dosyaları temizle", None), ("telefonum yavaş", None), ("bilgisayarın sesini kıs", "ses_kis"), ("bilgisayar disk takibi programı yap", None)):
    _n = _J.niyet(_m); print("OK" if (_n.get("ne") if _n["tur"] == "pc_hizli" else None) == _b else "HATA", "bilgisayar sağlığı", _m, "→", _n["tur"], _n.get("ne"))
