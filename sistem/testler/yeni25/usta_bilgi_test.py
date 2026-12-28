"""Depo 2.6.27: teknik konuda doğrulanmış bilgi verilir, ters söylenen bağlantı düzeltilir."""
import os, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../..")); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program"))
os.environ.setdefault("BILGIN_EKIP_KOK", tempfile.mkdtemp())
from depo import usta_bilgi as U
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:500])
S = "Ya bu motor niye ısınıyor, üç faz geliyor ama homurdanıyor"
for m in (S, "asenkron motor nasıl bağlanır", "380 volt motor yıldız mı üçgen mi bağlanır"): d("kart çıkar: " + m[:40], U.istem(m))
for m in ("arabanın motoru ne kadar", "yarın hava nasıl", "jilet atma makinesi çiz", "motosiklet almak istiyorum"): d("kart çıkmaz: " + m, not U.istem(m), U.istem(m)[:80])
G = "Önce fazları ölçün. İkincisi bağlama: 380/220 motoru 380 hatlarda üçgen, 220'de yıldız bağlanmalı; yanlış bağda ya tork yetmez ya akım aşar. Üçüncüsü mekanik."
c = U.denetle(G, S); d("gerçek yanlış cevap düzelir", "hatlarda üçgen" not in c and "220/380 yazan motor YILDIZ" in c and "Üçüncüsü mekanik" in c, c)
for G in ("220/380 etiketli motor 380 voltta yıldız bağlanır.", "220/380 motor 380 V'ta üçgen bağlanırsa yanar.", "380/660 motor 380 voltta üçgen bağlanır.", "Etiketi 380/660 olan motoru 380'de yıldız bağlama, zorlanır."): d("doğru cümleye dokunmaz: " + G[:40], U.denetle(G, S) == G, U.denetle(G, S))
d("380/660 yanlış yakalanır", "YILDIZ, 380/660" in U.denetle("380/660 motor 380 voltta yıldız bağlanır.", S), U.denetle("380/660 motor 380 voltta yıldız bağlanır.", S))
for m, b in (("Trifaze motor aldım üstünde 380/660 yazıyor, bizim elektrik 380. Nasıl bağlayacağım ben bunu?", "Üçgen"), ("220/380 motoru 380 volta nasıl bağlarım", "Yıldız"), ("motorda 230/400 yazıyor yıldız mı üçgen mi", "Yıldız"), ("400/690 motor nasıl bağlanır, şebeke 400", "Üçgen"), ("220/380 motoru 220 volt sürücüye nasıl bağlarım", "Üçgen")):
    c = U.baglanti(m) or ""; d("hesapla bağlantı: " + m[:44], c.startswith(b), c)
for m in ("motor niye ısınıyor", "380 volt motor nasıl bağlanır", "380/660 kablo ne demek", "motor 100/900 nasıl bağlanır"): d("belirsizse karışmaz: " + m, U.baglanti(m) is None, U.baglanti(m))
d("pano kartı", "ELEKTRİK" in U.istem("Bir pano yapacağım evdeki atölyeye, içine ne koymam lazım?")); d("mantar panoda çıkmaz", not U.istem("mantar pano alacağım, fotoğraf asacağım"))
d("kazan kartı", "SIYIRICI" in U.istem("Kazanın dibi yanıyor hep, karıştırıcı var ama dibi sıyırmıyor. Ne yapsam?")); d("kalorifer kazanında çıkmaz", not U.istem("kalorifer kazanı su kaçırıyor"))
d("kontaktör kartı", "gölge halkası" in U.istem("Kontaktör cızırdıyor sürekli, çekiyor ama ses yapıyor"))
from bilgin_ekip import hafiza as H
H.kaydet({"id": 1, "metin": "Linux içine komut koy linux2 klasöründe", "kim": ""}, "is", "dogrulandi", "firin 4 yazınca"); H.kaydet({"id": 2, "metin": "Linux komut listesi hazırla", "kim": "Gece denemesi 3"}, "is", "dogrulandi", "liste"); H.kaydet({"id": 3, "metin": "Linux kitabı bul", "kim": "furkan"}, "is", "dogrulandi", "bulundu")
s = [m for _, m in H.bul("linux", 3, deneme=False)]; d("sohbette yalnız kullanıcının işi", len(s) == 1 and "kitabı" in s[0], s); s = [m for _, m in H.bul("linux", 3)]; d("işte deneme de görülür, kaldırılan görülmez", len(s) == 2 and not any("linux2" in x for x in s), s)
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
