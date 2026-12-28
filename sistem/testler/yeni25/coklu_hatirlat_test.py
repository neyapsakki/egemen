"""Depo 2.6.26: bir cümlede iki günün hatırlatması, «unutturma», saat söylenmemişse bildirme. Önce: arac/sunucu.sh basla."""
import sys, os, httpx
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../.."))
from datetime import datetime
from depo import jarvis as J
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:600], flush=True)
S = datetime(2026, 12, 25, 18, 0)      # cuma
def n(m): return J.niyet(m, S)
def z(m): x = n(m); return [(y["zaman"], y["metin"]) for y in x["liste"]] if x["tur"] == "hatirlat_coklu" else x["tur"]
for m, b in (("Salı öğleden sonra dörtte dişçi var unutturma, bir de perşembe arabayı yıkatacağım.", [("2026-12-29 16:00", "Dişçi var"), ("2026-12-31 09:00", "Arabayı yıkatacağım")]),
             ("Yarın 8'de ilaç içeceğim, pazartesi 21'de de anneme telefon edeceğim, unutturma", [("2026-12-26 08:00", "İlaç içeceğim"), ("2026-12-28 21:00", "Anneme telefon edeceğim")]),
             ("Bir de pazar 10'da kahvaltı var, cumartesi 15'te maç var bana hatırlat", None),
             ("Pazartesi ve salı günleri 9'da ilaç hatırlat", "hatirlat"), ("Yarın 7'de su faturasını hatırlat", "hatirlat"), ("Bunu unutturma", "soru"), ("bana dün söylediğim sözü unutma", "soru"),
             ("yarın 8'de hatırlat yok yok cuma 9'da hatırlat", "hatirlat"), ("Yarın 8'de pazar alışverişini hatırlat", "hatirlat"), ("cuma günü Salih'e uğrayacağım, bugün hava nasıl", "soru")):
    s = z(m); d(m, s == b if b is not None else isinstance(s, list) and len(s) == 2, s)
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); c.get("/api/ekip/isler", headers=X)
s = c.post("/api/jarvis/sor", json={"metin": "Salı öğleden sonra dörtte dişçi var unutturma, bir de perşembe arabayı yıkatacağım.", "oturum": "h1"}, headers=X).json()["cevap"]
d("sohbette ikisi de kurulur, saat seçildiği söylenir", "2 hatırlatma" in s and "16:00" in s and "09:00 seçtim" in s, s)
l = c.get("/api/hatirlatma").json()["hatirlatmalar"]; d("listede iki kayıt", len(l) == 2 and {x["zaman"][11:16] for x in l} == {"16:00", "09:00"}, l)
for m, b in (("Masaüstündeki dosyaları düzenle, bir de yarın 9'da ilacı hatırlat", ("İlacı", "Masaüstündeki dosyaları düzenle")), ("Birincisi şu ekranı biraz büyüt, ikincisi yarın onda beni ara.", ("Beni ara demiştiniz", "şu ekranı biraz büyüt")), ("Bana robot kol çiz, yarın sabah 8'de de anneme uğramayı hatırlat", ("Anneme uğramayı", "Bana robot kol çiz")),
             ("Yarın sabah altı buçukta kalkmam lazım, bir de kahvaltıda ne yesem onu söyle.", ("Uyanma vakti", "kahvaltıda ne yesem onu söyle")), ("Yarın doktora gideceğim, saat 9'da hatırlat", None), ("Yarın 10'da hatırlat: teklifi yaz, Ahmet'e gönder", None), ("Bana yarın 9'da hatırlat, faturayı yazıp göndereceğim", None), ("Sunumu hazırla, bitince haber ver", None), ("her sabah 6'da beni uyandır", None), ("Yarın 9'da toplantıyı hatırlat, unutma sakın", None)):
    x = J.iki_istek(m); d("iki istek: " + m[:50], (x and (x[0]["metin"], x[1])) == b, x)
for m_, z_ in (("On beş dakika sonra ocağı kapatmayı hatırlat", "2026-12-25 18:15"), ("Ocakta yemek var, on beş dakikaya ses ver bana.", "2026-12-25 18:15"), ("Yirmi beş dakika sonra beni uyandır", "2026-12-25 18:25"), ("on dakika sonra çayı hatırlat", "2026-12-25 18:10"), ("Yarım saate kadar ütüyü kapatacağım, haber et", "2026-12-25 18:30"),
               ("Çarşamba günü üç buçukta toplantı koy.", "2026-12-30 15:30"), ("Haftaya bugün kira var, unutturma.", "2027-01-01 09:00"), ("Beni yirmi dakika sonra uyandır", "2026-12-25 18:20"), ("Yarın öğlen arabanın muayenesi var haberin olsun", "2026-12-26 12:00")): n_ = J.niyet(m_, S); d(m_, n_["tur"] == "hatirlat" and n_["zaman"] == z_, n_)
d("«haberin olsun» tek başına hatırlatma değil", J.niyet("ben çıkıyorum haberin olsun", S)["tur"] == "soru")
d("bilgisayarı uyandır hatırlatma değil", J.niyet("saat 9'da bilgisayarı uyandır", S)["tur"] == "uyandir")
n_ = J.niyet("Yarın altıda kalkmam lazım", S); d("kalkmam lazım = uyandır", n_["tur"] == "hatirlat" and n_["zaman"].endswith("06:00"), n_); d("saatsiz kalkma hatırlatma değil", J.niyet("Artık koltuktan kalkmam lazım", S)["tur"] == "soru")
r = c.post("/api/jarvis/sor", json={"metin": "hatırlatmalarım neler söyle, bir de yarın 9'da ilacı hatırlat", "oturum": "h2"}, headers=X).json()["cevap"]; d("ikisi de cevaplanır", "09:00" in r and "İlacı" in r and "\n\n" in r, r)
l = c.get("/api/hatirlatma").json()["hatirlatmalar"]; d("yalnız bir yeni kayıt", len(l) == 3, [x["metin"] for x in l])
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
