"""Döviz kuru: soru anlama, hesap, tarih, internet kopması, bozuk liste."""
import os, sys, tempfile
os.environ.setdefault("DEPO_KOK", tempfile.mkdtemp()); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from depo import kur as K
from depo.jarvis import duz
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:300])
def x(kod, b, a, s): return '<Currency CrossOrder="0" Kod="%s" CurrencyCode="%s"><Unit>%d</Unit><Isim>X</Isim><ForexBuying>%s</ForexBuying><ForexSelling>%s</ForexSelling><CrossRateUSD/></Currency>' % (kod, kod, b, a, s)
X = ('<?xml version="1.0" encoding="UTF-8"?><Tarih_Date Tarih="23.12.2026" Date="12/23/2026" Bulten_No="2026/1">' + x("USD", 1, "50.0000", "50.1000") + x("EUR", 1, "54.0000", "54.2000") + x("GBP", 1, "66.0", "66.4") + x("JPY", 100, "31.0", "32.0") + x("XDR", 1, "70", "") + "</Tarih_Date>").encode()
sayac = [0]
def ver(): sayac[0] += 1; return X
K._indir = ver; c = lambda m: K.cevapla(duz(m))
for m, ara in (("dolar ne kadar", "alış 50,00, satış 50,10"), ("Dolar kaç lira?", "satış 50,10"), ("euro kaç tl", "54,20"), ("bugün avro kuru", "54,20"), ("sterlin ne kadar oldu bugün", "66,40"), ("100 dolar kaç lira eder", "5.000,00 lira"), ("5 bin lira kaç dolar", "99,80 dolar"), ("1.250,50 euro kaç lira", "67.527,00"),
               ("10000 TL kaç euro eder?", "184,50 euro"), ("japon yeni ne kadar", "0,3200"), ("döviz kurları", "sterlin: 66,40"), ("2 milyon lira kaç dolar", "39.920,16")):
    r = c(m); d(m, r and ara in r and "23.12.2026" in r, r)
for m in ("altın kaç lira", "gram altın ne kadar", "dolar neden yükseldi", "dolar ne olur", "dün dolar ne kadardı", "dolar alayım mı ne kadar", "ekmek kaç lira", "dolar ve euro karşılaştırması yap excel", "yarın 7'de dolar kuruna bakmayı hatırlat", "kaç dolar maaş alıyor", "dolarla ilgili bir masal anlat", "kur bakalım saati kaça", "sarı un kaç lira"):
    d("karışmaz: " + m, c(m) is None, c(m))
d("liste bir kez iner", sayac[0] == 1, sayac)
def kopuk(): raise OSError("ağ yok")
K._indir = kopuk; K._SON["t"] = 0; r = c("dolar ne kadar"); d("internet yokken son bilinen, tarihiyle", r and "23.12.2026" in r, r); K._SON.update(v=None, t=0); d("hiç liste yoksa uydurmaz", c("dolar ne kadar") is None)
for ad, b in (("boş", b""), ("html", b"<html>bakim</html>"), ("dtd", b'<!DOCTYPE a [<!ENTITY x "y">]>' + X), ("dolarsız", X.replace(b"USD", b"ZZZ")), ("tarihsiz", X.replace(b"23.12.2026", b""))):
    K._indir = lambda b=b: b; K._SON.update(v=None, t=0); d("bozuk liste: " + ad, c("dolar ne kadar") is None)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
