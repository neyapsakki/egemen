"""Depo 2.6.32: «Ahmet'e yaz …» sohbet ekranında gönderilmiş gibi anlatılmaz; panelde eski yolunda kalır."""
import os, re, sys
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../.."))
from depo import jarvis as J
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:300])
for m, b in (("Ahmet'e yaz geç kalacağım.", ("Ahmet", "geç kalacağım")), ("anneme yaz akşam geleceğim", ("annem", "akşam geleceğim")), ("Mehmet Usta'ya mesaj at: yarın gelsin", ("Mehmet Usta", "yarın gelsin"))): d(m, J.mesaj_mi(m) == b, J.mesaj_mi(m))
for m in ("Word'e yaz bunu güzelce", "Bana yaz şunu bir güzel", "Nota yaz süt alınacak", "Excel'e yaz günlük giderleri", "Ali'yi ara yarın gelmesin", "Bana bir hikâye yaz uzun olsun"): d("mesaj değil: " + m, J.niyet(m)["tur"] != "mesaj")
c = J.mesaj_cevabi(J.niyet("Ahmet'e yaz geç kalacağım.")); d("gönderdim demez", "daha göndermedim" in c.lower() and "Ahmet" in c and "geç kalacağım" in c, c)
d("panelde kendine yönlendirmez", '"mesaj"' in re.search(r'niyet\(soru\)\["tur"\] not in \([^)]*\)', open(os.path.join(B, "../../depo/ekran.py"), encoding="utf-8").read())[0])
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
