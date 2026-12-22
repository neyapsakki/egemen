"""2.4 — Yazıdaki «söz»leri (birinin yapacağı iş + günü) ve tarihleri KURALLA bulur; model kullanılmaz, yazı dışarı çıkmaz.
(Bu dosyanın AYNISI Bilgin Depo'da da vardır: depo/soztarih.py.)

  tarih_bul("Ahmet teklifi cumaya yollayacak", date(2026,12,22)) → (date(2026,12,25), "cumaya")
  sozler("…", gün) → [{"metin", "tarih", "ifade"}]   yalnız ileri tarihli ve gelecek zamanlı (yollayacak, getireceğim, söz verdi…) cümleler"""
import re
from datetime import date, timedelta

GUN = {"pazartesi": 0, "salı": 1, "çarşamba": 2, "perşembe": 3, "cuma": 4, "cumartesi": 5, "pazar": 6}
AY = {a: i + 1 for i, a in enumerate("ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split())}
SAYI = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "on beş": 15, "yirmi": 20}
_EK = r"(?:['’]?(?:y[aeıiuü]|[aeıiuü]|n[ıiuü]n|s[ıi]|s[ıi]na|s[ıi]ne|günü|günün?e|dan|den|a kadar|e kadar))?"
_GUN = re.compile(r"\b(haftaya|gelecek hafta|önümüzdeki hafta|önümüzdeki|bu)?\s*\b(pazartesi|salı|çarşamba|perşembe|cumartesi|cuma|pazar)" + _EK + r"\b(?!\s*yeri)")
_AYGUN = re.compile(r"(?<![\d.,])(\d{1,2})\s+(" + "|".join(AY) + r")(?:\w{0,4})?(?:\s+((?:19|20)\d{2}))?(?!\w)")
_NOKTA = re.compile(r"(?<![\d.,:])(\d{1,2})[./](\d{1,2})(?:[./]((?:20)?\d{2}))?(?![\d,:]|\.\d|\s*(?:tl|lira|₺|kg|kilo|adet|lt|litre|cm|mm|m\b|%))")
_AYIN = re.compile(r"\bay[ıi]n\s+(\d{1,2})['’]?\s*(?:[sşy]?[ıiuüae]\w*)?")
_SONRA = re.compile(r"\b(\d{1,3}|" + "|".join(sorted(SAYI, key=len, reverse=True)) + r")\s*(gün|hafta|ay)\s*(?:sonra\w*|içinde)")
GELECEK = re.compile(r"\w{2,}(?:[ae]ca[kğ]|[ae]ce[kğ])(?:ım|im|ız|iz|ız|lar|ler|sın|sin|sınız|siniz|mış|miş)?\b|\bsöz ver\w+|\bson gün\b|\bson ödeme\b|\bvadesi\b|\bteslim\b|\brandevu\w*|\btoplantı\w*\b|\bödenmesi\b|\bgetirsin\b|\byapılmalı\b|\bödenmeli\b|\bverilmeli\b")
OLMAZ = re.compile(r"\w+(?:may[ae]ca[kğ]|mey[ae]ce[kğ])\w*|\bdeğil\b|\bmi\b|\bmı\b|\bmu\b|\bmü\b|\?")
HATIRLAT = re.compile(r"\bhatırlat")      # Egemen zaten kurdu


def kucuk(t):
    return str(t or "").replace("I", "ı").replace("İ", "i").lower()


def _yil(g, a, y, gun):
    try:
        if y:
            y = int(y)
            return date(y + 2000 if y < 100 else y, a, g)
        d = date(gun.year, a, g)
        return d if d >= gun - timedelta(days=60) else date(gun.year + 1, a, g)      # aralıkta «5 ocak» gelecek yıldır
    except ValueError:
        return None


def tarih_bul(metin, gun):
    """(tarih, yazıdaki ifade) ya da (None, ""). gun: yazının yazıldığı gün."""
    t = kucuk(metin)
    for rx, f in ((_AYGUN, lambda m: _yil(int(m[1]), AY[m[2]], m[3], gun)), (_NOKTA, lambda m: _yil(int(m[1]), int(m[2]), m[3], gun) if 1 <= int(m[2]) <= 12 else None)):
        for m in rx.finditer(t):
            d = f(m)
            if d:
                return d, m.group(0).strip()
    m = _SONRA.search(t)
    if m:
        n = int(m[1]) if m[1].isdigit() else SAYI[m[1]]
        return gun + timedelta(days=n * {"gün": 1, "hafta": 7, "ay": 30}[m[2]]), m.group(0)
    m = re.search(r"\b(öbür gün|öbürgün|yarından sonra)\b", t)
    if m:
        return gun + timedelta(days=2), m.group(0)
    m = re.search(r"\byarın\w*\b", t)
    if m:
        return gun + timedelta(days=1), m.group(0)
    m = _GUN.search(t)
    if m:
        f = (GUN[m[2]] - gun.weekday()) % 7
        if m[1] in ("haftaya", "gelecek hafta", "önümüzdeki hafta"):
            f = 7 - gun.weekday() + GUN[m[2]]
        elif f == 0 and m[1] != "bu":
            f = 7
        return gun + timedelta(days=f), m.group(0).strip()
    m = _AYIN.search(t)
    if m and 1 <= int(m[1]) <= 31:
        for k in range(3):
            a = gun.month - 1 + k
            try:
                d = date(gun.year + a // 12, a % 12 + 1, int(m[1]))
            except ValueError:
                continue
            if d >= gun:
                return d, m.group(0).strip()
    m = re.search(r"\bay sonu\w*\b", t)
    if m:
        a = gun.month
        return date(gun.year + a // 12, a % 12 + 1, 1) - timedelta(days=1), m.group(0)
    m = re.search(r"\bhafta sonu\w*\b", t)
    if m:
        return gun + timedelta(days=(5 - gun.weekday()) % 7), m.group(0)
    m = re.search(r"\bbugün\b|\bbu akşam\b", t)
    if m:
        return gun, m.group(0)
    return None, ""


def cumleler(metin):
    m = re.sub(r"(?<=\d)\.(?=\d)", "\x01", str(metin or ""))
    m = re.sub(r"(\d)\.(?=\s+[a-zçğıöşü])", "\\1\x01", m)
    return [x.replace("\x01", ".").strip(" -•*\t") for x in re.split(r"(?<=[.!?;])\s+|\n+", m) if x.strip(" -•*\t")]


def sozler(metin, gun, en_cok=5):
    l = []
    for c in cumleler(metin):
        k = kucuk(c)
        if len(c) > 400 or len(c) < 8 or not GELECEK.search(k) or OLMAZ.search(k) or HATIRLAT.search(k):
            continue
        d, ifade = tarih_bul(c, gun)
        if d and d >= gun:
            l.append({"metin": c[:300], "tarih": d.isoformat(), "ifade": ifade})
        if len(l) >= en_cok:
            break
    return l
