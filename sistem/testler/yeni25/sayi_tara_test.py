"""Depo 2.6.43: yazıyla söylenen bütün süre ve saatler tek tek taranır («on beş dakika» 5 sayılıyordu)."""
import os, sys
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../.."))
from datetime import datetime, timedelta
from depo import jarvis as J, anla
S = datetime(2026, 12, 25, 21, 5)
BIR = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]; ON = ["", "on", "yirmi", "otuz", "kırk", "elli"]
def yaz(n): return " ".join(x for x in (ON[n // 10], BIR[n % 10]) if x)
KI = {1: "birde", 2: "ikide", 3: "üçte", 4: "dörtte", 5: "beşte", 6: "altıda", 7: "yedide", 8: "sekizde", 9: "dokuzda", 10: "onda", 11: "on birde", 12: "on ikide"}
hatali = []
def bak(soz, bek):
    n = J.niyet(soz, S); z = n.get("zaman")
    emin = n["tur"] == "hatirlat" and z and not anla.supheli(n, soz)
    if emin and z != bek.strftime("%Y-%m-%d %H:%M"): hatali.append(("YANLIŞ KURAR", soz, z, bek.strftime("%d %H:%M")))
    elif not emin: hatali.append(("sorar", soz, z, bek.strftime("%d %H:%M")))
for n in range(1, 60):
    bak("%s dakika sonra çayı hatırlat" % yaz(n), S + timedelta(minutes=n)); bak("%d dakika sonra çayı hatırlat" % n, S + timedelta(minutes=n)); bak("çayı %s dakika sonra hatırlat" % yaz(n), S + timedelta(minutes=n))
for n in range(1, 24): bak("%s saat sonra ilacı hatırlat" % yaz(n), S + timedelta(hours=n))
Y = datetime(2026, 12, 26)
for h, s in KI.items():
    if h >= 5: bak("yarın sabah %s ilacı hatırlat" % s, Y.replace(hour=h if h < 12 else 12)) if h < 12 else None
    if h <= 11 and h >= 5: bak("yarın akşam %s ilacı hatırlat" % s, Y.replace(hour=h + 12))
for h in range(6, 12): bak("yarın sabah %s buçukta ilacı hatırlat" % yaz(h), Y.replace(hour=h, minute=30))
for h in range(5, 12): bak("yarın akşam %s buçukta ilacı hatırlat" % yaz(h), Y.replace(hour=h + 12, minute=30))
E_ = {5: "beşe", 6: "altıya", 7: "yediye", 8: "sekize", 9: "dokuza", 10: "ona", 11: "on bire"}; I_ = {5: "beşi", 6: "altıyı", 7: "yediyi", 8: "sekizi", 9: "dokuzu", 10: "onu", 11: "on biri"}
for h in range(6, 12):
    for d_ in (5, 10, 15, 20, 25):
        dk = "çeyrek" if d_ == 15 else yaz(d_)
        bak("yarın sabah %s %s kala ilacı hatırlat" % (E_[h], dk), Y.replace(hour=h) - timedelta(minutes=d_)); bak("yarın sabah %s %s geçe ilacı hatırlat" % (I_[h], dk), Y.replace(hour=h, minute=d_))
for h in range(6, 24):
    for d_, w in ((30, "otuzda"), (15, "on beşte"), (45, "kırk beşte"), (20, "yirmide")): bak("yarın %s %s ilacı hatırlat" % (yaz(h), w), Y.replace(hour=h, minute=d_)); bak("yarın saat %d:%02d'de ilacı hatırlat" % (h, d_), Y.replace(hour=h, minute=d_)); bak("yarın %d.%02d'de ilacı hatırlat" % (h, d_), Y.replace(hour=h, minute=d_))
for g, a, t in ((3, "ocakta", "2027-01-03"), (31, "aralıkta", "2026-12-31"), (15, "şubatta", "2027-02-15"), (23, "nisanda", "2027-04-23")): bak("%s %s kutlamayı hatırlat" % (yaz(g), a), datetime.strptime(t, "%Y-%m-%d").replace(hour=9)); bak("%d %s kutlamayı hatırlat" % (g, a), datetime.strptime(t, "%Y-%m-%d").replace(hour=9))
# 2.6.43'e kadar anlama sınavında «sormalı» sayılan dördü artık kesin bilinir (oradan buraya taşındı) + «yarın üçe çeyrek kala» gece sayılmaz
S7 = datetime(2026, 12, 25, 7, 10)
for soz, bek in (("8'e 5 kala çıkmayı hatırlat", "2026-12-25 07:55"), ("10'u 10 geçe otobüsü hatırlat", "2026-12-25 10:10"), ("saat 9'a çeyrek kala çıkmayı hatırlat", "2026-12-25 08:45"), ("9'u 20 geçe treni hatırlat", "2026-12-25 09:20"),
                 ("yarın üçe çeyrek kala randevuyu hatırlat", "2026-12-26 14:45"), ("cumartesi dördü on geçe maçı hatırlat", "2026-12-26 16:10"), ("yarın gece ikiye on kala fırını hatırlat", "2026-12-26 01:50"), ("yarın 03:30'da hatırlat ilacı", "2026-12-26 03:30"), ("Yarın sekizde değil dokuzda uyandır, sekiz erken.", "2026-12-26 09:00"), ("Yarın sabah altıya çeyrek kala kaldır beni, yola çıkacağım.", "2026-12-26 05:45"), ("Yarın üçte dişçim var, geç kalmayayım.", "2026-12-26 15:00"),
                 ("Salı sabahı yola çıkacağım, altıda ayakta olmam lazım.", "2026-12-29 06:00"), ("Yarın işe geç kalmayayım diye ne yapayım?", None), ("Kaçırmayayım diye notu aç", None)):
    z = J.niyet(soz, S7).get("zaman")
    if z != bek: hatali.append(("YANLIŞ KURAR", soz, z, bek))
y = [x for x in hatali if x[0] == "YANLIŞ KURAR"]; s = [x for x in hatali if x[0] == "sorar"]
print("yanlış kurar:", len(y)); [print("  ✘", *x[1:]) for x in y[:40]]; print("sorar (güvenli):", len(s)); [print("  ·", *x[1:]) for x in s[:25]]
print("SONUÇ", "HATASIZ" if not y else "HATA %d" % len(y)); sys.exit(bool(y))
