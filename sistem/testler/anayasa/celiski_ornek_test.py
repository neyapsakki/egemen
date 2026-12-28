import sys; pass
from bilgin_ekip import celiski as C
def n(i,b,m,t=None): return {"id":i,"baslik":b,"metin":m,"tarih":t or "2026-0%d-01"%i}
OLUMLU=[("Ekmek fiyatı 12 TL","Ekmeğin fiyatı 14 TL oldu"),("Un çuvalı 850 lira","un çuvalı 920 TL"),("Toplantı saat 14:00","Toplantı 15.30'da"),("Ahmet usta 0532 111 22 33","Ahmet usta tel: 0532 444 55 66"),
("Kira 25.000 TL","kira 27.500 TL"),("Dükkân pazar günü açık","Dükkân pazar kapalı"),("Vergi son ödeme 26 Ocak","Vergi son ödeme 28.01"),("Panel 620W","panel 550 watt"),("Hasan'ın borcu ödendi","Hasan borcu ödenmedi"),("Fırın 230 derece","fırın 250 derece"),("Günlük 40 çuval un","Günlük un 45 çuval"),("M8 cıvata 12 TL","M8 cıvata 15 TL"),("Kat 2 kirası 5000 TL","Kat 2 kirası 6000 TL"),("Ekmek 10 TL","Ekmek 12 TL idi 14 TL oldu"),("Elektrik faturası 3.400,50 TL","elektrik faturası 3.450,50 TL")]
OLUMSUZ=[("Migros ekmek 12 TL","Bim ekmek 14 TL"),("Ali 500 TL borç","Veli 700 TL borç"),("12.01 satış 500 TL","13.01 satış 600 TL"),("1. fırın 230 derece","2. fırın 250 derece"),("Ekmek 12 TL","Ekmek 250 gram"),("Ekmek 12 TL","ekmek 12,00 TL"),
("Un 850 TL aldık","Şeker 900 TL aldık"),("Toplantı saat 14:00","Maç saat 15:00"),("Kira 25.000 TL","kira 25000 lira"),("Yarın Hasan gelecek","Yarın Mehmet gelmeyecek"),("Ocak kirası 25.000 TL","Şubat kirası 27.000 TL"),("Simit 10 TL","Ekmek 12 TL"),("Büyük ekmek 14 TL","Küçük ekmek 10 TL"),("Market var","Kasap yok"),("M8 cıvata 12 TL","M10 cıvata 15 TL"),("A101 ekmek 12 TL","Ekmek 14 TL"),("Malzeme5a koli 100 TL","Malzeme5b koli 108 TL"),("Raf 3 un 850 TL","Raf 4 un 900 TL"),("Kat 2 kirası 5000 TL","Kat 3 kirası 6000 TL"),("Raf-3 un 850 TL","Raf-4 un 900 TL"),("34 ABC 123 muayene 5 Mart","34 DEF 456 muayene 9 Mart")]
h=0
for i,(a,b) in enumerate(OLUMLU):
    r=C.bul([n(1,"Not",a),n(2,"Defter",b)]); 
    if not r: h+=1; print("KAÇTI",a,"|",b, C.iddialar(a),C.iddialar(b))
for a,b in OLUMSUZ:
    r=C.bul([n(1,"Not",a),n(2,"Defter",b)])
    if r: h+=1; print("YANLIŞ",a,"|",b,r[0]["tur"])
print(C.yazi(C.bul([n(1,"Fırın","Ekmek 12 TL"),n(2,"Zam","Ekmek fiyatı 14 TL oldu")]))); print("hata",h)

sys.exit(bool(h))
