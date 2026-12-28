"""1.0.24 — telefondaki söz kuralları (android/egemen-ekran … com/bilgin/soz) Depo'dakiyle (jarvis.py, anla.py) aynı şeyi mi anlıyor.
yaz: denenecek sözleri ve Depo'nun cevabını yazar · bak: telefon tarafının cevabıyla karşılaştırır. Kullanım: soz_karsilastir.py yaz|bak <klasör>"""
import glob, os, random, re, sys
from datetime import datetime
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, "../.."))
import depo.anla as A, depo.jarvis as J
SIMDI = ["2026-12-24 21:20", "2026-12-26 12:04", "2026-12-28 07:10", "2027-01-31 15:45", "2028-02-28 23:40"]
SAY = "bir iki üç dört beş altı yedi sekiz dokuz on".split(); SAYDE = {"bir": "birde", "iki": "ikide", "üç": "üçte", "dört": "dörtte", "beş": "beşte", "altı": "altıda", "yedi": "yedide", "sekiz": "sekizde", "dokuz": "dokuzda", "on": "onda", "on bir": "on birde", "on iki": "on ikide"}
GUN = ["pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi", "pazar"]; AY = list(J.AYLAR)
ISLER = ["un siparişini", "Ahmet'i aramayı", "faturayı ödemeyi", "maya almayı", "dişçiye gitmeyi", "ekmekleri sormayı", "su içmeyi", "fırını kapatmayı", "arabanın muayenesini", "kirayı yatırmayı", "3 kasa ekmek göndermeyi", "çocukları okuldan almayı", "Mehmet Bey'e uğramayı", "ilacımı", "vergi dairesini", "150 ekmek ayırmayı"]
def saat(r):
    s = r.randint(1, 23); y = r.choice(list(SAYDE))
    return r.choice(["saat %d'de" % s, "%d'de" % s, "%d.30'da" % s, "%d:15'te" % s, "%d buçukta" % r.randint(1, 12), SAYDE[y], "saat " + SAYDE[y], y + " buçukta", "sabah %s" % SAYDE[y], "akşam %s" % SAYDE[y], "akşam %d'de" % r.randint(5, 11), "sabah %d gibi" % r.randint(5, 11), "gece %s" % SAYDE[y], "öğleden sonra %s" % SAYDE[y], "yediyi on geçe", "altıya çeyrek kala", "sekize beş kala", "on dokuz otuzda", "14.45'te", "öğlen", "sabah", "akşam", "saat %d" % s, "%d gibi, hatta %d'e" % (r.randint(5, 9), r.randint(6, 11))])
def gun(r):
    return r.choice(["yarın", "bugün", "öbür gün", "yarından sonra", r.choice(GUN), r.choice(GUN) + " günü", "ayın %d'inde" % r.randint(1, 31), "ayın on beşinde", "%d %s" % (r.randint(1, 31), r.choice(AY)), "%d %s'ta" % (r.randint(1, 31), r.choice(AY)), "otuz bir aralıkta", "%d'inde" % r.randint(1, 31), "hafta sonu", "bu ay sonunda", "haftaya bugün", "gelecek ayın %d'inde" % r.randint(1, 31), "", "", ""])
def tekrar(r):
    return r.choice(["her gün", "her sabah", "her akşam", "hafta içi", "hafta içi her gün", "hafta sonları", "her " + r.choice(GUN), "%s ve %s günleri" % tuple(r.sample(GUN, 2)), "her ayın %d'inde" % r.randint(1, 31), "her ayın beşinde", "her ay sonu", "her ay başı"])
def aralik(r):
    return r.choice(["saat başı", "saatte bir", "2 saatte bir", "yarım saatte bir", "20 dakikada bir", "bir saat arayla", "on beş dakikada bir", "her saat"]), r.choice(["", "8'den itibaren ", "8'den 18'e kadar ", "sabah 9'dan akşam 6'ya kadar ", "yarın ", "yarın 8'den akşama kadar ", "her gün 9 ile 17 arası ", "akşama kadar ", "her gün "])
def uret():
    r = random.Random(26); l = []
    for _ in range(5200):
        i = r.choice(ISLER); s = r.choice([" hatırlat", " bana hatırlat", " hatırlatır mısın", " hatırlat lütfen"])
        k = r.random()
        if k < .5: z = (gun(r) + " " + saat(r)).strip()
        elif k < .62: z = r.choice(["%d dakika sonra" % r.randint(1, 90), "yarım saat sonra", "bir saat sonra", "on beş dakika sonra", "2 gün sonra", "iki saat içinde", "yirmi beş dakikaya", "3 saate kadar", "bir hafta sonra"])
        elif k < .8: z = tekrar(r) + " " + saat(r)
        elif k < .9: a, b = aralik(r); z = b + a
        else:
            l.append(r.choice(["%s %s toplantı var unutturma", "%s %s dişçi var, geç kalmayayım", "beni %s %s uyandır", "%s %s için alarm kur", "%s %s kalkmam lazım", "%s %s randevu ekle"]) % (gun(r), saat(r))); continue
        x = r.choice([z + " " + i + s, i + " " + z + s, z + " " + i[:1].upper() + i[1:] + s + ".", "Egemen " + z + s + " " + i, z + " " + i + s + ", bir de " + gun(r) + " " + r.choice(ISLER) + s if r.random() < .3 else z + " " + i + s])
        l.append(" ".join(x.split()))
    for f in glob.glob(os.path.join(K, "../yeni25/*.py")):      # daha önce kullanılan bütün deneme sözleri
        for a, b in re.findall(r'"([^"\n]{6,200})"|\'([^\'\n]{6,200})\'', open(f, encoding="utf-8", errors="ignore").read()):
            x = a or b
            if J._HATIRLAT.search(J.kucuk(x)) and not re.search(r"[\\{}<>=\[\]_%]|https?:", x): l.append(" ".join(x.split()))
    return list(dict.fromkeys(l))
def depo(m, s):
    n = J.niyet(m, s)
    if n["tur"] == "hatirlat_coklu": return " & ".join("%s|%s|%s|" % (x["zaman"], "-", x["metin"]) for x in n["liste"])
    if n["tur"] != "hatirlat": return "yok:" + n["tur"]
    return "%s|%s|%s|%s" % (n["zaman"] or "-", n["tekrar"] or "-", n["metin"], A.supheli(n, m))
if __name__ == "__main__":
    kl = sys.argv[2]
    if sys.argv[1] == "yaz":
        l = uret(); r = random.Random(3)
        with open(kl + "/sozler.txt", "w", encoding="utf-8") as f, open(kl + "/depo.txt", "w", encoding="utf-8") as g:
            for m in l:
                s = r.choice(SIMDI); f.write(s + "\t" + m + "\n"); g.write(depo(m, datetime.strptime(s, "%Y-%m-%d %H:%M")) + "\n")
        print(len(l), "söz")
    else:
        a, b, c = (open(kl + "/" + x, encoding="utf-8").read().split("\n")[:-1] for x in ("sozler.txt", "depo.txt", "telefon.txt")); assert len(a) == len(b) == len(c), (len(a), len(b), len(c))
        f = [(x, y, z) for x, y, z in zip(a, b, c) if y != z and not (y.startswith("yok") and z == "yok")]
        for x in f[:int(sys.argv[3]) if len(sys.argv) > 3 else 25]: print("✘", x[0], "\n   Depo   ", x[1], "\n   telefon", x[2])
        print("aynı: %d / %d" % (len(a) - len(f), len(a))); sys.exit(bool(f))
