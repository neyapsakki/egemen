"""Depo 2.6.28: kendi parçalarının bilgisi yalnız konu oysa verilir; iki istek ayrılır; telefondan konuşulan da «ne konuştuk»a girer."""
import os, sys
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../.."))
from depo import jarvis as J
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:500])
g = lambda s: {a for a in J._OZ_KONU if J._oz_gerek(a, s)}
d("kontaktör sorusunda hiçbiri", not g("Kontaktör cızırdıyor sürekli, çekiyor ama ses yapıyor. Ne ola ki?"), g("Kontaktör cızırdıyor sürekli, çekiyor ama ses yapıyor. Ne ola ki?"))
for s, a in (("Bağlanıyorum konuşun yazıyor, o ne demek?", "surum"), ("Linusun içine bir program kuracaktım", "linux"), ("Ahmet'e yaz geç kalacağım", "mesaj"), ("Ahmet'i arar mısın", "arama"), ("Canlı gibi olsun insanlar, kukla gibi durmasın", "video"), ("sen güncellendin mi", "surum")): d(s, a in g(s), g(s))
d("soru verilmezse hepsi", all(J._oz_gerek(a, None) for a in J._OZ_KONU))
s = J.sirali_istek("İki şey diyecem. Birincisi şu ekranı biraz büyüt, ikincisi yarın onda beni ara."); d("iki istek ayrılır", "1. şu ekranı biraz büyüt" in s and "2. yarın onda beni ara" in s, s)
d("sırasız söz aynen", J.sirali_istek("birinci sınıf bir masa yap") == "")
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
