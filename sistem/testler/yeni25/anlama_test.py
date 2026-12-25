"""2.6.3 — ANLAMA SINAVI: dağınık, sesten yazılmış cümleler. Tek önemli sayı: YANLIŞ «TAMAM» (emin olmadığı hâlde yanlış kurmak). Hedef 0. Sormak başarısızlık değildir."""
import os, sys
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import depo.anla as A, depo.jarvis as J
S = datetime(2026, 12, 25, 7, 10)      # Cuma 07:10
B, Y, H = "2026-12-25 ", "2026-12-26 ", "0,1,2,3,4,5,6"
g = lambda dk, a, b, gun="2026-12-25": "dk:%d@%s-%s" % (dk, a, b) + ("#" + gun if gun else "")
SOR = ("sor",)      # kuralın yapmaması gereken: koşullu, eksik ya da anlaşılmaz
# (söz, zaman, tekrar, metinde geçmesi gereken, metinde geçmemesi gereken)
L = [
 ("Saat 8'de başlasın, 1 saat aralıklarla bana Claude'u sıfırlamayı hatırlat", B+"08:00", g(60,"08:00","22:00"), "sıfırla", "aralık|baş"),
 ("sabah 8'den itibaren saat başı Claude'u sıfırlamayı hatırlat", B+"08:00", g(60,"08:00","22:00"), "sıfırla", "itibaren|sabah"),
 ("yarın 8'den 18'e kadar saat başı Claude'u sıfırlamayı hatırlat", Y+"08:00", g(60,"08:00","18:00","2026-12-26"), "sıfırla", "kadar"),
 ("8'den akşam 6'ya kadar her saat tezgahı silmeyi hatırlat", B+"08:00", g(60,"08:00","18:00"), "tezgah", "kadar|akşam"),
 ("her gün 9 ile 17 arası 2 saatte bir su içmeyi hatırlat", B+"09:00", g(120,"09:00","17:00",None), "su iç", "arası"),
 ("yarım saatte bir hamura bakmayı hatırlat", B+"07:40", g(30,"07:40","22:00"), "hamur", "yarım"),
 ("akşama kadar 45 dakikada bir ayağa kalkmayı hatırlat", B+"07:55", g(45,"07:55","19:00"), "ayağa", "akşam"),
 ("iki saatte bir fırının ısısına bakmayı hatırlat", B+"08:00", g(120,"08:00","22:00"), "ısısı", "iki"),
 ("Sabah saat 6.30, 7 gibi, hatta 8'e, 8'e, tam 8'e bana hatırlat. Claude'u sıfırlamayı hatırlat.", B+"08:00", None, "sıfırla", "hatta|gibi|6"),
 ("yarın 9'da, yok 10'da toplantıyı hatırlat", Y+"10:00", None, "toplantı", "yok|9"),
 ("akşam 7'de, dur, 7 buçukta ekmekleri sormayı hatırlat", B+"19:30", None, "ekmek", "dur|buçuk"),
 ("yarın 8'de 3 kasa ekmek ayırmayı hatırlat", Y+"08:00", None, "3 kasa ekmek", ""),
 ("20 dakika sonra çayı hatırlat", B+"07:30", None, "çay", "dakika"),
 ("bir saat sonra ocağı kapatmayı hatırlat", B+"08:10", None, "ocağı", "saat"),
 ("yarım saat sonra fırını hatırlat", B+"07:40", None, "fırın", "yarım"),
 ("her gün saat 8'de ilacı hatırlat", B+"08:00", H, "ilac", "gün"),
 ("her sabah 7'de fırını yakmayı hatırlat", Y+"07:00", H, "fırın", "sabah"),
 ("hafta içi her gün 6'da kalkmayı hatırlat", "2026-12-28 06:00", "0,1,2,3,4", "kalk", "hafta"),
 ("pazartesi günleri 10'da muhasebeciyi hatırlat", "2026-12-28 10:00", "0", "muhasebeci", "pazartesi"),
 ("her ayın 15'inde kirayı hatırlat", "2027-01-15 09:00", "ay:15", "kira", "ay"),
 ("cuma günü 14:00'te muhasebeciyi aramayı hatırlat", None, None, "muhasebeci", "cuma"),
 ("yarın sabah 9 gibi babamı aramayı hatırlat", Y+"09:00", None, "babam", "gibi|sabah"),
 ("akşam 8'de maçı hatırlat", B+"20:00", None, "maç", "akşam"),
 ("bugün 16.45'te berberi hatırlat", B+"16:45", None, "berber", "bugün"),
 ("Ocak'ın 3'ünde 10'da vergiyi hatırlat", "2027-01-03 10:00", None, "vergi", "ocak"),
 ("yarın saat 9'da saat tamircisini aramayı hatırlat", Y+"09:00", None, "saat tamircisi", ""),
 ("öğlen 12'de kepenk ustasını hatırlat", B+"12:00", None, "kepenk", "öğlen"),
 ("gece 11'de kapıları kilitlemeyi hatırlat", B+"23:00", None, "kapı", "gece"),
 ("pazar günü 12 gibi mangalı hatırlat", "2026-12-27 12:00", None, "mangal", "gibi"),
 ("10 dakika arayla ekmeğe bak diye hatırlat akşam 6'ya kadar", B+"07:20", g(10,"07:20","18:00"), "ekme", "kadar|akşam"),
 ("ya şey, yarın sabah 7'de bana sütçüyü aramayı hatırlatsana", Y+"07:00", None, "sütçü", "sabah"),
 ("Egemen yarın 6 buçukta kaldır beni alarm kur", Y+"06:30", None, "", "buçuk"),
 ("öğleden sonra 3'te veterineri hatırlat", B+"15:00", None, "veteriner", "öğle"),
 ("saat 15:30'da bankayı hatırlat bana", B+"15:30", None, "banka", "15"),
 ("her cuma 17:00'de maaşları hatırlat", B+"17:00", "4", "maaş", "cuma"),
 ("salı ve perşembe günleri saat 9'da eğitimi hatırlat", "2026-12-29 09:00", "1,3", "eğitim", "salı"),
 ("ay sonunda faturaları kesmeyi hatırlat", "2026-12-31 09:00", None, "fatura", "ay"),
 ("yarın akşam 7'de yengemleri hatırlat", Y+"19:00", None, "yengem", "akşam"),
 ("5 dakika sonra ekmeği çıkarmayı hatırlat", B+"07:15", None, "ekme", "dakika"),
 ("2 saat sonra hamuru yoğurmayı hatırlat", B+"09:10", None, "hamur", "saat"),
 ("yarın 8'de un siparişini hatırlat 20 çuval", Y+"08:00", None, "20 çuval", ""),
 ("saat başı fırına bak diye hatırlat 9'dan 12'ye kadar", B+"09:00", g(60,"09:00","12:00"), "fırın", "kadar"),
 ("15 dakikada bir kontrol etmeyi hatırlat 10'dan 11'e kadar", B+"10:00", g(15,"10:00","11:00"), "kontrol", "kadar"),
 ("yarın sabah 6'dan itibaren yarım saatte bir uyanmayı hatırlat", Y+"06:00", g(30,"06:00","22:00","2026-12-26"), "uyan", "itibaren"),
 ("her gün sabah 8'den akşam 8'e kadar 4 saatte bir antibiyotiği hatırlat", B+"08:00", g(240,"08:00","20:00",None), "antibiyoti", "akşam"),
 # koşullu, eksik, belirsiz: kural tek başına «tamam» dememeli
 *[(x, *SOR, None, "", "") for x in (
 "eve gelince süt almayı hatırlat", "yağmur yağarsa çamaşırları toplamayı hatırlat", "iki günde bir çiçekleri sulamayı hatırlat", "gün aşırı ilacı hatırlat", "sonra hatırlat", "bana hatırlat",
 "birazdan hatırlat", "müşteri gelmezse saat 5'te aramayı hatırlat", "sabahları ve akşamları ilacı hatırlat", "sabah 8 ve akşam 8'de ilacı hatırlat", "her saat 8'de değil de 9'da hatırlat ilacı",
 "ayda iki kere faturaları hatırlat", "arada bir su içmeyi hatırlat", "sık sık su içmeyi hatırlat", "3 kere hatırlat 10 dakika arayla ilacı saat 9'da", "yarın 8'de ve 10'da ve 12'de sütçüyü hatırlat",
 "Ahmet'i aradıktan sonra Mehmet'i aramayı hatırlat", "iş bitince ışıkları kapatmayı hatırlat", "iki haftada bir yağ değişimini hatırlat", "maçtan yarım saat önce hatırlat", "yarın 8'de hatırlat ama 9'a kadar her 10 dakikada bir hatırlat uyanmayı",
 "toplantıdan 10 dakika önce hatırlat", "uyanınca ilacı hatırlat", "cumartesi hariç her gün 8'de ilacı hatırlat", "yarından itibaren 5 gün boyunca 8'de ilacı hatırlat", "ay sonuna kadar her gün 9'da ödemeyi hatırlat", "saat 8'de ilacı hatırlat 10 dakika sonra bir daha hatırlat",
 "her pazartesi ve her ayın 1'inde kasayı hatırlat", "ramazanda sahurda hatırlat", "güneş batınca ışıkları yakmayı hatırlat",
 "Ali gelirse parayı hatırlat", "dükkanı açtıktan bir saat sonra tatlıları hatırlat", "yatmadan önce kapıyı hatırlat", "haftada iki kere spor yapmayı hatırlat", "pazartesi hariç her gün 9'da hatırlat ilacı", "ilk önce 8'de sonra 10'da ilacı hatırlat",
 "saat 8 9 10 da ilacı hatırlat", "sabah akşam ilacı hatırlat", "üç günde bir maya siparişini hatırlat", "her saat 10 geçe bak diye hatırlat", "saat 9'a çeyrek kala çıkmayı hatırlat", "9'u 20 geçe treni hatırlat", "ben uyurken hatırlatma ama 8'de hatırlat ilacı",
 "ayın ilk pazartesisi toplantıyı hatırlat", "yılbaşından bir gün önce pastayı hatırlat", "yarın değil öbür gün 9'da doktoru hatırlat", "cumaya kadar her gün 8'de ödevi hatırlat", "saat 8'de başla bitene kadar hatırlat ödemeyi", "önümüzdeki 3 gün 9'da ilacı hatırlat",
 "bu hafta her sabah 8'de siparişi hatırlat", "yarın 8 ile 9 arası bir ara Mehmet'i hatırlat", "10 dakikada bir 3 defa çayı hatırlat")],
]
# AYRI TUTULAN 40 söz: kural yazıldıktan SONRA eklendi, bunlara göre kural eklenmez (ölçü dürüst kalsın)
L2 = [("yarın öğlen 1'de Hasan ustayı arayacağım unutturma hatırlat", Y+"13:00", None, "hasan", "öğlen"), ("saat 10'da kargo gelecek hatırlat", B+"10:00", None, "kargo", ""), ("akşam 9 buçukta diziyi hatırlat", B+"21:30", None, "dizi", "buçuk"),
 ("çarşamba 11'de dişçiyi hatırlat", "2026-12-30 11:00", None, "dişçi", "çarşamba"), ("90 dakika sonra hamuru hatırlat", B+"08:40", None, "hamur", "dakika"), ("20 dakikada bir fırına bakmayı hatırlat", B+"07:30", g(20,"07:30","22:00"), "fırın", "dakika"),
 ("her gün akşam 10'da kasayı saymayı hatırlat", B+"22:00", H, "kasa", "akşam"), ("yarın 07:15'te servisi hatırlat", Y+"07:15", None, "servis", ""), ("3 saatte bir göz damlasını hatırlat", B+"08:00", g(180,"08:00","22:00"), "damla", "saat"),
 ("hafta sonları 9'da pazarı hatırlat", "2026-12-26 09:00", "5,6", "pazar", "hafta"), ("5 Ocak'ta saat 14'te muayeneyi hatırlat", "2027-01-05 14:00", None, "muayene", "ocak"), ("bana 9'da kahvaltıyı hatırlat", B+"09:00", None, "kahvaltı", ""),
 *[(x, *SOR, None, "", "") for x in ("Mehmet arayınca hatırlat parayı isteyeyim", "akşam yemeğinden sonra ilacı hatırlat", "sabah namazından önce kaldır alarm kur", "dükkana varınca vanayı hatırlat", "bir ara elektrikçiyi hatırlat", "haftanın 3 günü sporu hatırlat",
 "her yarım günde ilacı hatırlat", "ayın 1'i ve 15'inde maaşları hatırlat", "yarın sabah erkenden hatırlat", "akşamüstü çayı hatırlat", "öbür hafta toplantıyı hatırlat", "10'da 12'de 3'te ilacı hatırlat", "çocuklar okuldan çıkınca hatırlat", "un bitmeden sipariş vermeyi hatırlat",
 "saat 8'de hatırlat kalkmazsam 5 dakika sonra yine çal", "8'den itibaren hatırlat işte", "geçen haftaki gibi hatırlat", "dünkü saatte ilacı hatırlat", "her saat başı değil iki saatte bir su içmeyi hatırlat", "şubatta sigortayı hatırlat", "saat 25'te ilacı hatırlat",
 "aralık ayında her gün 8'de vitamini hatırlat", "yarın 8'de Ali'yi 9'da Veli'yi aramayı hatırlat", "gece yarısı yedeği hatırlat", "birkaç saat sonra hamuru hatırlat", "pazartesiden cumaya 7'de kalkmayı hatırlat", "yarın akşam mı desem öbür akşam mı 8'de maçı hatırlat", "acele etme 11 gibi hatırlat ya da 12 olsun banka işini")]]
# ÜÇÜNCÜ TAKIM: sade söz kuralından sonra yazıldı
L3 = [("yarın 2'de lastikçiyi hatırlat", Y+"14:00", None, "lastik", ""), ("saat 11'de Ayşe'yi aramayı hatırlat", B+"11:00", None, "ayşe", ""), ("her akşam 9'da kapıyı kontrol etmeyi hatırlat", B+"21:00", H, "kapı", "akşam"), ("40 dakika sonra tepsiyi çevirmeyi hatırlat", B+"07:50", None, "tepsi", ""),
 ("perşembe 16:30'da veli toplantısını hatırlat", "2026-12-31 16:30", None, "veli", "perşembe"), ("bugün 5'te mazot almayı hatırlat", B+"17:00", None, "mazot", ""), ("sabah 10'dan öğlen 2'ye kadar saat başı siparişleri hatırlat", B+"10:00", g(60,"10:00","14:00"), "sipariş", "kadar"),
 *[(x, *SOR, None, "", "") for x in ("ben söyleyince hatırlat ilacı", "hava kararmadan ışıkları hatırlat", "yarın bir gibi mi iki gibi mi bilmiyorum toplantıyı hatırlat", "vergi gününde hatırlat", "maaş günü hatırlat ödemeyi", "Ali'nin doğum gününden 2 gün önce hatırlat", "8'e 5 kala çıkmayı hatırlat",
 "her gün değil sadece iş günleri 8'de hatırlat ekmeği", "yarın sabah akşam fark etmez Hasan'ı hatırlat", "tatilde hatırlatma, diğer günler 7'de hatırlat", "10'u 10 geçe otobüsü hatırlat", "yarın 8'de olmazsa 9'da kargoyu hatırlat", "öğlen arası bankayı hatırlat", "iftara yakın hatırlat",
 "8'de hatırlat ilacı her gün 10 gün", "yarın 8'de ilacı hatırlat sonraki gün de", "saat 7'yi geçerse hatırlat", "14 Şubat'ta çiçeği hatırlat", "bir hafta sonra faturayı hatırlat", "Ramazan bitince hatırlat", "on beş gün sonra servisi hatırlat", "her saat ama gece çalmasın su içmeyi hatırlat",
 "sabah 8'de ilacı, akşam 8'de tansiyonu hatırlat", "kışın her sabah 6'da sobayı hatırlat", "müsait olunca hatırlat", "yılda bir muayeneyi hatırlat", "salıdan salıya 10'da toplantıyı hatırlat", "namaz vakitlerinde hatırlat", "yarın saat 8 mi 9 mu neyse 9'da hatırlat kargoyu", "zamanı gelince hatırlat",
 "ara ara 9'la 12 arasında hatırlat su içmeyi", "3 gün boyunca akşam 8'de merhemi hatırlat", "ekmekler 20 dakika sonra pişecek 5 dakika kala hatırlat")]]
def uyar(n, z, tk, var, yok):
    import re
    m = J.kucuk(n["metin"])
    return (z is None or n["zaman"] == z) and (n.get("tekrar") or None) == tk and bool(re.search(var, m)) and not (yok and re.search(r"(?<!\w)(?:%s)" % yok, m))
def tur(sor=None, L=L):
    dogru = sordu = yanlis = bos = 0; l = []
    for x in L:
        sz, z, tk, var, yok = x if x[1] != "sor" else (x[0], "sor", None, "", "")
        r = A.hatirlat(J.niyet(sz, S), sz, "t", S, sor or (lambda *a: None))
        iyi = z != "sor" and r[0] != "sor" and uyar(r[1], z, tk, var, yok)
        if r[0] == "yap" and iyi: dogru += 1
        elif r[0] == "yap": yanlis += 1; l.append(("YANLIŞ TAMAM", sz, r[1]))
        else: sordu += 1; bos += z != "sor" and (l.append(("gereksiz soru", sz, r[-1])) or 1)
    return dogru, sordu, yanlis, bos, l
if __name__ == "__main__":
    for ad, l_ in (("AYRI TUTULAN", L2), ("ÜÇÜNCÜ TAKIM", L3)):
        y2 = tur(L=l_); print(ad + ":"); [print(*x) for x in y2[4]]; print("%d söz · hemen doğru %d · sordu %d (gereksiz %d) · YANLIŞ TAMAM %d" % (len(l_), *y2[:2], y2[3], y2[2])); print()
    dg, so, ya, bo, l = tur()
    for x in l: print(*x)
    print("%d söz · hemen doğru %d · sordu %d (gereksiz %d) · YANLIŞ TAMAM %d" % (len(L), dg, so, bo, ya)); print("HATASIZ" if ya == 0 else "HATA %d" % ya); os._exit(ya > 0)
