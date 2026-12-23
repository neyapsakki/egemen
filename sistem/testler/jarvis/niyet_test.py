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
for a_, b_, s_ in (("Bilmiyorum abi, kayıt yok.", "Bilmiyorum, kayıt yok.", ""), ("Abi, dosya hazır.", "Dosya hazır.", ""), ("Ahmet abi yarın gelecek.", "Ahmet abi yarın gelecek.", ""), ("Tamam Ahmet abi, ayırdım.", "Tamam Ahmet abi, ayırdım.", "Buna kısa bir cevap yaz"), ("Tamam abi.", "Tamam abi.", "abi bir bakar mısın"), ("Merhaba, hoş geldiniz.", "Merhaba, hoş geldiniz.", "")):
    print("OK" if J_.hitapsiz(a_, s_) == b_ else "HATA", "hitap", repr(J_.hitapsiz(a_, s_)))
