"""2.3 — Anayasal kabiliyet 4: çelişen notları yakalama («bir notta 12, ötekinde 14 yazıyor»).

Model kullanılmaz; kural kesindir, bu yüzden her zaman aynı sonucu verir ve yazılar dışarı çıkmaz. (Bu dosyanın AYNISI Bilgin Depo'da da vardır.)
Her cümleden «iddia» çıkarılır: NE hakkında (kökler) + DEĞER (sayı ve birimi, saat, tarih, telefon, var / yok, açık / kapalı). İki ayrı kayıtta konu
aynı, değer farklıysa çelişkidir.

Yanlış alarmı azaltan kurallar:
* Birimler aynı türden olmalı (12 TL ile 14 kg karşılaştırılmaz).
* İki cümlede ayırt edici farklı söz varsa (Migros / Bim, Ali / Veli, 1. fırın / 2. fırın) çelişki sayılmaz.
* İkisi de ayrı güne / aya aitse (12.01 satışı 500, 13.01 satışı 600) çelişki sayılmaz.
* Aynı kayıt içinde aynı konuda birden çok değer varsa (fiyat listesi, eski → yeni) kaydın SON değeri esas alınır."""
import re
from collections import defaultdict

DUR = set("""ve veya ile bir bu şu o da de için gibi çok daha en ne mi mı mu mü ki ise ama fakat oldu olur olarak olan olmuş olacak var yok artık şimdi yeni eski bugün
yarın dün sonra önce kadar her hep şu an tane adet tanesi olsun olmalı yapıldı yaptık yaptım ediyor eder verdi verdik aldım aldık alındı kaldı geldi gidecek toplam yaklaşık tam sadece yalnız
not notu bilgi güncel son ilk idi imiş değil diye göre üzere fiyatı fiyat ücreti ücret tutarı bedeli lira kuruş çıktı düştü arttı zam zamlı indirimli saat saati saatte tarih tarihi günü
bizim benim onun şey ya hem ait beri itibaren numarası numara telefonu telefon tel gsm cep""".split())
FIYAT = re.compile(r"\b(fiyat|ücret|tutar|bedel|kira|maaş|aylı|borç|ödeme|taksit|zam)")
BIRIM = {"tl": "para", "lira": "para", "₺": "para", "try": "para", "kuruş": "kurus", "usd": "usd", "$": "usd", "dolar": "usd", "euro": "eur", "€": "eur", "avro": "eur",
         "kg": "kg", "kilo": "kg", "gr": "gr", "gram": "gr", "g": "gr", "lt": "lt", "litre": "lt", "l": "lt", "ml": "ml", "adet": "adet", "tane": "adet", "çuval": "çuval", "koli": "koli",
         "paket": "paket", "%": "yuzde", "yüzde": "yuzde", "dk": "dk", "dakika": "dk", "saat": "sure", "gün": "gun", "hafta": "hafta", "ay": "ay", "yıl": "yil", "km": "km", "m": "m", "metre": "m", "cm": "cm",
         "mm": "mm", "m2": "m2", "kişi": "kisi", "gb": "gb", "mb": "mb", "tb": "tb", "watt": "w", "w": "w", "kw": "kw", "amper": "amp", "ah": "ah", "volt": "v", "v": "v", "derece": "derece", "°c": "derece"}
_B = "|".join(sorted((re.escape(x) for x in BIRIM), key=len, reverse=True))
SAYI = r"(?:\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)"
AY = {a: i + 1 for i, a in enumerate("ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split())}
RX_TEL = re.compile(r"(?<!\d)(?:\+?90[\s-]?|0)?\(?5\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)")
RX_TARIH = re.compile(r"(?<![\d.])(\d{1,2})[./](\d{1,2})(?:[./](\d{4}|\d{2}))?(?![\d.]|\s*(?:%s)\b)|(?<!\d)(\d{1,2})\s+(%s)\w*(?:\s+(\d{4}))?" % (_B, "|".join(AY)))
RX_SAAT = re.compile(r"(?<![\d.,])([01]?\d|2[0-3])[:.]([0-5]\d)(?![\d.,]|\s*(?:%s)(?:\W|$))|\bsaat\s+([01]?\d|2[0-3])(?=['’\s.,;]|$)" % _B)
RX_DEGER = re.compile(r"(?:([%%₺$€])\s?)?(?<![\w.,])(%s)(?:\s?(%s)(?![a-zçğıöşü0-9]))?" % (SAYI, _B))
DEGISTI = re.compile(r"→|->|eski|yerine|oldu|çıktı|düştü")
RX_KOD = re.compile(r"(?<![\w])(?=[a-zçğıöşü]*\d)(?=\d*[a-zçğıöşü])[\wçğıöşü]+(?:-\w+)?")
BUYUK = {"tl": "TL", "w": "W", "kw": "kW", "v": "V", "ah": "Ah", "gb": "GB", "mb": "MB", "tb": "TB", "usd": "USD"}
ZIT = [("acik", ("açık", "açıl"), ("kapalı", "kapan", "kapat")), ("var", ("var", "mevcut"), ("yok", "bitti", "tükendi", "kalmadı")), ("odendi", ("ödendi", "ödedi", "ödedik"), ("ödenmedi", "ödemedi", "ödenecek")),
       ("geldi", ("geldi", "gelecek", "gelir"), ("gelmedi", "gelmeyecek", "gelmez")), ("izin", ("serbest", "izinli", "olur"), ("yasak", "olmaz", "izinsiz"))]


def kucuk(m):
    return (m or "").replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")


def kok(w):
    """Kaba Türkçe kök: ekler atılır (ekmeğin / ekmekler → ekme)."""
    w = re.sub(r"['’].*$", "", w)
    w = re.sub(r"(lerin|ların|leri|ları|ler|lar|nın|nin|nun|nün|ının|inin|unun|ünün|dan|den|tan|ten|da|de|ta|te|ın|in|un|ün|sı|si|su|sü|yı|yi|yu|yü|ya|ye|ı|i|u|ü|a|e)$", "", w) if len(w) > 4 else w
    w = w[:-1] + {"ğ": "k", "b": "p", "c": "ç", "d": "t"}.get(w[-1], w[-1]) if len(w) > 3 else w
    return w[:7]


def sayi(s):
    s = s.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s) else s
    return round(float(s.replace(",", ".")), 6)


def _tarih(m):
    if m.group(4):
        g, a, y = int(m.group(4)), AY[m.group(5)], m.group(6)
    else:
        g, a, y = int(m.group(1)), int(m.group(2)), m.group(3)
    if not (1 <= g <= 31 and 1 <= a <= 12):
        return None
    return (g, a, (int(y) + 2000 if int(y) < 100 else int(y)) if y else None)


def cumleler(metin):
    for s in re.split(r"\n+|(?<=[a-zçğıöşü\)%₺])[.!?;](?=\s|$)", metin or ""):
        s = " ".join(s.split()).strip(" -•*#>|")
        if 6 <= len(s) <= 400:
            yield s


def iddialar(cumle, baslik=""):
    """[(tür, değer, köklerin kümesi, tarihler, gösterilecek değer)]"""
    c, l = kucuk(cumle), []
    tel = [re.sub(r"\D", "", m.group(0))[-10:] for m in RX_TEL.finditer(c)]
    c2 = RX_TEL.sub(" ", c)
    tarihler = [t for t in (_tarih(m) for m in RX_TARIH.finditer(c2)) if t]
    c3 = RX_TARIH.sub(lambda m: " " if _tarih(m) else m.group(0), c2)      # 15.30 tarih değil, saattir
    saat = [(int(m.group(1) or m.group(3)), int(m.group(2) or 0)) for m in RX_SAAT.finditer(c3)]
    c4 = RX_SAAT.sub(" ", c3)
    tire = {re.sub(r"\s", "", x) for x in re.findall(r"(?<!\w)[a-zçğıöşü]+-\d+(?!\w)", c4)}      # «Raf-3»
    c4 = re.sub(r"(?<!\w)([a-zçğıöşü]+)-\d+(?!\w)", r"\1", c4)
    deg = []
    birimli = any(m.group(1) or m.group(3) for m in RX_DEGER.finditer(c4))
    for m in RX_DEGER.finditer(c4):
        b = BIRIM.get(m.group(1) or m.group(3) or "")
        sonra = c4[m.end(): m.end() + 2]
        if not b and re.match(r"\.\s|\.$|['’]", sonra):
            continue      # «2. fırın», «3'üncü»: sıra sayısı; ayırt edici söz sayılır
        b = b or ("para" if FIYAT.search(c4) and not birimli else "sayi")
        deg.append((b, sayi(m.group(2)), re.sub(r"[a-z]+$", lambda x: BUYUK.get(x.group(0), x.group(0)), m.group(0).strip())))
    if len({b for b, _, _ in deg}) > 1 and any(b == "sayi" for b, _, _ in deg) and not DEGISTI.search(c):      # «Raf 3 un 850 TL»: birimsiz sayı ayırt eder
        tire |= {"%g" % v for b, v, _ in deg if b == "sayi"}
        deg = [x for x in deg if x[0] != "sayi"]
    sira = set(re.findall(r"(?<![\d.,])(\d+)(?=\.\s|['’])", c4))
    c5 = RX_DEGER.sub(" ", c4)
    kod = set(RX_KOD.findall(c5))      # «M8», «A101», «10b»: ayırt edici kod
    k = {kok(w) for w in re.findall(r"[a-zçğıöşü]{2,}", RX_KOD.sub(" ", c5)) if w not in DUR and w not in BIRIM and w not in AY} | {"#" + x for x in sira | kod | tire}
    bas = {kok(w) for w in re.findall(r"[a-zçğıöşü]{3,}", kucuk(baslik)) if w not in DUR and w not in AY}
    bt = [t for t in (_tarih(m) for m in RX_TARIH.finditer(kucuk(baslik))) if t]
    aylar = [(0, AY[a], None) for a in AY if re.search(r"\b%s\w*" % a, c3 + " " + RX_TARIH.sub(" ", kucuk(baslik)))]      # «Ocak kirası»
    zaman = tarihler + bt + aylar
    if len(deg) == 1:
        l.append((deg[0][0], deg[0][1], k, zaman, deg[0][2]))
    elif len(deg) > 1:      # «eski 12, yeni 14» → sonuncu; ayrı birimler ayrı iddia
        son = {}
        for b, v, y in deg:
            son[b] = (v, y)
        l += [(b, v, k, zaman, y) for b, (v, y) in son.items()] if len({b for b, _, _ in deg}) == len(deg) or DEGISTI.search(c) else []
    if len(saat) == 1:
        l.append(("saat", saat[0], k, zaman, "%02d:%02d" % saat[0]))
    if len(tel) == 1:
        l.append(("tel", tel[0], k, [], "0" + tel[0]))
    if len(tarihler) == 1 and not deg and not saat and not tel:
        l.append(("tarih", tarihler[0], k, bt, "%d.%02d%s" % (tarihler[0][0], tarihler[0][1], ".%d" % tarihler[0][2] if tarihler[0][2] else "")))
    if not deg and not saat and not tel:
        w = re.findall(r"[a-zçğıöşü]+", c)
        for ad, ev, ha in ZIT:
            e = any(x == y or (len(y) > 4 and x.startswith(y)) for x in w for y in ev)
            h = any(x == y or (len(y) > 4 and x.startswith(y)) for x in w for y in ha)
            if e != h:
                g = {kok(x) for x in ev + ha}
                l.append((ad, e, {x for x in k if x not in g}, zaman, (ev if e else ha)[0]))
                break
    return [(t, v, kk, z, y, bas) for t, v, kk, z, y in l]


def _tarih_ayri(a, b):
    """İki iddia ayrı günlere mi ait?"""
    if not a or not b:
        return False
    return not any(x[1] == y[1] and (x[0] == y[0] or 0 in (x[0], y[0])) and (x[2] == y[2] or None in (x[2], y[2])) for x in a for y in b)


def _ayni_deger(t, a, b):
    if t == "tarih":
        return a[:2] == b[:2] and (a[2] == b[2] or None in (a[2], b[2]))
    if isinstance(a, float):
        return abs(a - b) < 1e-9
    return a == b


def konu_ayni(a, b, abas, bbas):
    """Kök kümeleri aynı konuyu mu anlatıyor? Ortak en az bir ayırt edici kök; fark kökleri ya başlıkta geçmeli ya hiç olmamalı."""
    A, B = a | abas, b | bbas
    ort = a & b
    if not ort:
        ort = (a & B) | (b & A)
        if not ort:
            return 0.0
    fa, fb = a - B, b - A      # yalnız birinde geçen sözler
    if any(x.startswith("#") for x in (a ^ b)):
        return 0.0
    if fa and fb:
        return 0.0             # iki yanda da ayrı söz var: Migros / Bim
    f = len(fa) + len(fb)
    return len(ort) / (len(ort) + f)


def bul(kayitlar, esik=0.6, en_cok=200):
    """kayitlar: [{"id", "baslik", "tarih" (sıralanabilir), "metin" ya da "satirlar": [(satır no, metin)]}].
    Döner: [{"tur", "eski": {...}, "yeni": {...}}] — eski / yeni kaydın tarihine göre; her biri id, baslik, tarih, satir, cumle, deger."""
    dizin = defaultdict(list)
    hepsi = []
    for r in kayitlar:
        son = {}
        for no, m in r.get("satirlar") or [(None, r.get("metin") or "")]:
            for c in cumleler(m):
                for t, v, k, z, y, bas in iddialar(c, r.get("baslik")):
                    if not k and not bas:
                        continue
                    son[(t, frozenset(k), tuple(z))] = {"id": r["id"], "baslik": r.get("baslik") or "", "tarih": r.get("tarih") or "", "satir": no, "cumle": c, "deger": y, "_t": t, "_v": v, "_k": k, "_z": z, "_b": bas}
        for x in son.values():      # aynı kayıtta aynı konu: son yazılan geçerli
            i = len(hepsi)
            hepsi.append(x)
            for w in x["_k"] or x["_b"]:
                dizin[(x["_t"], w)].append(i)
            if x["_k"]:      # söz çok yaygınsa bile konusu TAM aynı olanlar kaçmasın
                dizin[(x["_t"], frozenset(x["_k"]))].append(i)
    cift, gor = [], set()
    for (t, w), l in dizin.items():
        if len(l) < 2 or (len(l) > 400 and isinstance(w, str)):      # çok yaygın söz tek başına ayırt etmez
            continue
        l = l[-400:]
        for a in range(len(l)):
            for b in range(a + 1, len(l)):
                i, j = l[a], l[b]
                if (i, j) in gor:
                    continue
                gor.add((i, j))
                x, y = hepsi[i], hepsi[j]
                if x["id"] == y["id"] or _ayni_deger(t, x["_v"], y["_v"]) or _tarih_ayri(x["_z"], y["_z"]):
                    continue
                p = konu_ayni(x["_k"], y["_k"], x["_b"], y["_b"])
                if t == "sayi" and p < 0.99:      # birimi yazılmamış sayı: konu tam aynı olmalı
                    continue
                if p >= esik:
                    e, n = sorted((x, y), key=lambda z: str(z["tarih"]))
                    cift.append((p, e, n))
    cift.sort(key=lambda z: (-z[0], str(z[2]["tarih"])), reverse=False)
    sade = lambda z: {k: v for k, v in z.items() if not k.startswith("_")}      # noqa: E731
    return [{"tur": e["_t"], "puan": round(p, 2), "eski": sade(e), "yeni": sade(n)} for p, e, n in cift[:en_cok]]


def yazi(l):
    return "\n".join("%d. «%s» ↔ «%s»\n   eski: %s — %s%s\n   yeni: %s — %s%s" % (
        i + 1, x["eski"]["deger"], x["yeni"]["deger"], x["eski"]["cumle"][:200], x["eski"]["baslik"], " (%s)" % str(x["eski"]["tarih"])[:10] if x["eski"]["tarih"] else "",
        x["yeni"]["cumle"][:200], x["yeni"]["baslik"], " (%s)" % str(x["yeni"]["tarih"])[:10] if x["yeni"]["tarih"] else "") for i, x in enumerate(l))
