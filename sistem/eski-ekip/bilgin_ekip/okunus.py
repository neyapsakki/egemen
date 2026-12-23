"""2.4 — Seslendirmeden önce rakam, para, tarih, saat, telefon, yüzde ve birimleri Türkçe OKUNUŞUNA çevirir.

Ses motoru «1.250,50 TL»yi «bir nokta iki yüz elli…» diye okuyabiliyor; burada yazı önce «bin iki yüz elli lira elli kuruş» olur.
Kural tabanlıdır (yapay zekâ yok), sonuç her zaman aynıdır. Aynı kurallar telefonda depo/statik/okunus.js içindedir; ikisi aynı sınamadan geçer."""
import re

_B = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
_O = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
_G = ["", "bin", "milyon", "milyar", "trilyon"]
AY = ["", "ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık"]
BIRIM = {"km/sa": "kilometre saat", "km/h": "kilometre saat", "km": "kilometre", "cm": "santimetre", "mm": "milimetre", "m²": "metrekare", "m2": "metrekare", "m³": "metreküp", "m3": "metreküp",
         "kg": "kilogram", "gr": "gram", "mg": "miligram", "lt": "litre", "ml": "mililitre", "GB": "gigabayt", "MB": "megabayt", "KB": "kilobayt", "TB": "terabayt",
         "kWh": "kilovat saat", "kW": "kilovat", "dk": "dakika", "sn": "saniye", "°C": "derece", "°": "derece"}
PARA = {"TL": ("lira", "kuruş"), "₺": ("lira", "kuruş"), "TRY": ("lira", "kuruş"), "lira": ("lira", "kuruş"), "$": ("dolar", "sent"), "USD": ("dolar", "sent"), "€": ("avro", "sent"), "EUR": ("avro", "sent")}
KISA = {"vb.": "ve benzeri", "vs.": "vesaire", "örn.": "örneğin", "Örn.": "Örneğin", "bkz.": "bakınız", "Dr.": "Doktor", "Av.": "Avukat", "Sn.": "Sayın", "No.": "numara", "Tel.": "telefon",
        "A.Ş.": "anonim şirketi", "Ltd.": "limited", "Şti.": "şirketi", "KDV": "ka de ve", "TC": "te ce", "SGK": "se ge ka", "PDF": "pe de fe"}


def sayi(n):
    n = int(n)
    if n == 0:
        return "sıfır"
    if n < 0:
        return "eksi " + sayi(-n)
    if n >= 10 ** 15:
        return " ".join(sayi(int(c)) for c in str(n))
    l, g = [], 0
    while n:
        n, u = divmod(n, 1000)
        if u:
            y, k = divmod(u, 100)
            p = ([_B[y]] if y > 1 else []) + (["yüz"] if y else []) + [x for x in (_O[k // 10], _B[k % 10]) if x]
            if g == 1 and u == 1:
                p = []      # «bir bin» denmez
            l.insert(0, " ".join(p + ([_G[g]] if g else [])))
        g += 1
    return " ".join(l)


def _oku(t):
    """«1.250,50» / «1250.5» / «1.250» → (tam, kesir yazısı)."""
    t = t.strip()
    if "," in t:
        a, _, k = t.partition(",")
        return int(a.replace(".", "") or 0), k
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        return int(t.replace(".", "")), ""
    if "." in t:
        a, _, k = t.partition(".")
        return int(a), k
    return int(t), ""


def ondalik(t):
    a, k = _oku(t)
    if not k or not k.strip("0"):
        return sayi(a)
    s = len(k) - len(k.lstrip("0"))
    return sayi(a) + " virgül " + " ".join(["sıfır"] * s + [sayi(int(k))])


def _para(t, b):
    a, k = _oku(t)
    lira, kurus = PARA[b]
    if k and len(k) > 2:
        return ondalik(t) + " " + lira
    n = int((k + "0")[:2]) if k else 0
    return " ".join(([sayi(a) + " " + lira] if a or not n else []) + ([sayi(n) + " " + kurus] if n else []))


def _basamak(r):
    """Telefon / IBAN gibi: tek tek değil, kulağa alışık öbeklerle; baştaki sıfırlar okunur."""
    return " ".join(["sıfır"] * (len(r) - len(r.lstrip("0"))) + ([sayi(int(r))] if r.strip("0") else []))


_SAYI = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?"
_EK = r"(?:['’][a-zçğıöşü]+)?"


def _ek(m, g):
    return (m.group(g) or "").replace("’", "").replace("'", "")


def cevir(m):
    """Okunacak düz yazı. Madde işareti, yıldız, bağlantı ve tablo çizgileri de ayıklanır."""
    m = str(m or "").replace("\r", "")
    m = re.sub(r"```.*?```", " ", m, flags=re.S)
    m = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", m)
    m = re.sub(r"https?://\S+", " bağlantı ", m)
    m = re.sub(r"(?m)^\s*\|?[\s:|-]{3,}\|?\s*$", "", m)
    m = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", m)
    m = re.sub(r"(?m)^\s*[-*•·]\s+", "", m)
    m = re.sub(r"[*_`]{1,3}(?=\S)|(?<=\S)[*_`]{1,3}", "", m)
    m = re.sub(r"(?m)^[ \t]*\|[ \t]*|[ \t]*\|[ \t]*$", "", m)
    m = re.sub(r"[ \t]*\|[ \t]*", ", ", m)
    m = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", m)
    for a, b in KISA.items():
        m = re.sub(r"(?<![\w])" + re.escape(a) + (r"(?![\wçğıöşüÇĞİÖŞÜ])" if a[-1] != "." else ""), b, m)
    m = re.sub(r"(?<![\d.,])\d{1,3}(?:[ \u00a0]\d{3})+(?=\s?(?:TL|₺|lira|adet|kg)\b|\s?₺)", lambda x: re.sub(r"\s", "", x.group(0)), m)
    # telefon: +90 532 123 45 67 / 0532 123 45 67 / 0(264) 123 45 67
    m = re.sub(r"(?<![\d.,])(\+90|0)[\s(-]*([2-58]\d{2})[\s)-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})(['’][a-zçğıöşü]+)?(?!\d)",
               lambda x: ("artı doksan" if x.group(1) == "+90" else "sıfır") + " " + ", ".join(_basamak(x.group(i)) for i in range(2, 6)) + _ek(x, 6), m)
    m = re.sub(r"\bTR\s?(\d{2}(?:\s?\d{4}){5}\s?\d{2})(?!\d)", lambda x: "te re " + ", ".join(_basamak(y) for y in re.findall(r"\d{2}", x.group(1))), m)
    m = re.sub(r"\s?×\s?|(?<=\d)\s?x\s?(?=\d)", " çarpı ", m)
    m = re.sub(r"(?<![\w.,)])[-−](?=\d)", "eksi ", m)
    # tarih
    def tarih(x):
        g, a, y = int(x.group(1)), int(x.group(2)), x.group(3)
        if not (1 <= g <= 31 and 1 <= a <= 12):
            return x.group(0)
        return "%s %s %s" % (sayi(g), AY[a], sayi(int(y))) + _ek(x, 4)
    m = re.sub(r"(?<![\d.,])(\d{1,2})[./-](\d{1,2})[./-]((?:19|20)\d{2})(['’][a-zçğıöşü]+)?(?![\d])", tarih, m)
    m = re.sub(r"(?<!\d)((?:19|20)\d{2})-(\d{2})-(\d{2})(?!\d)", lambda x: "%s %s %s" % (sayi(int(x.group(3))), AY[int(x.group(2))], sayi(int(x.group(1)))) if 1 <= int(x.group(2)) <= 12 else x.group(0), m)
    # saat aralığı ve saat
    def saat(x):
        s, d = int(x.group(1)), int(x.group(2))
        if s > 23 or d > 59:
            return x.group(0)
        return sayi(s) + ((" " + ("sıfır " if 0 < d < 10 else "") + sayi(d)) if d else " sıfır sıfır" if s == 0 else "") + _ek(x, 3)
    m = re.sub(r"(?<![\d.,:])(\d{1,2}:\d{2})\s?[–-]\s?(\d{1,2}:\d{2})(?![\d:])", r"\1 ile \2 arası", m)
    m = re.sub(r"(?<![\d.,:])(\d{1,2}):(\d{2})(['’][a-zçğıöşü]+)?(?![\d:])", saat, m)
    m = re.sub(r"(?i)(?<=saat )(\d{1,2})\.(\d{2})(['’][a-zçğıöşü]+)?(?![\d.])", saat, m)
    # yüzde
    m = re.sub(r"%\s?(" + _SAYI + ")(['’][a-zçğıöşü]+)?", lambda x: "yüzde " + ondalik(x.group(1)) + _ek(x, 2), m)
    m = re.sub(r"(?<![\w.,])(" + _SAYI + r")\s?%", lambda x: "yüzde " + ondalik(x.group(1)), m)
    # para
    p = "|".join(re.escape(x) for x in sorted(PARA, key=len, reverse=True))
    m = re.sub(r"(?<![\w.,])(" + _SAYI + r")\s?(" + p + r")(?![\wçğıöşüÇĞİÖŞÜ])(['’][a-zçğıöşü]+)?", lambda x: _para(x.group(1), x.group(2)) + _ek(x, 3), m)
    m = re.sub(r"([$€₺])\s?(" + _SAYI + r")(?![\d])", lambda x: _para(x.group(2), x.group(1)), m)
    # birim
    b = "|".join(re.escape(x) for x in sorted(BIRIM, key=len, reverse=True))
    m = re.sub(r"(?<![\w.,])(" + _SAYI + r")\s?(" + b + r")(?![\wçğıöşüÇĞİÖŞÜ])(['’][a-zçğıöşü]+)?", lambda x: ondalik(x.group(1)) + " " + BIRIM[x.group(2)] + _ek(x, 3), m)
    # aralık, sıra sayısı
    m = re.sub(r"(?<![\d.,-])(\d{1,4})\s?[–-]\s?(\d{1,4})(?![\d.,-]\d|\d)", lambda x: sayi(x.group(1)) + " ile " + sayi(x.group(2)) + " arası" if int(x.group(1)) < int(x.group(2)) else x.group(0), m)
    m = re.sub(r"(?<![\d.,/])(\d{1,4})/(\d{1,4})(?![\d/])", r"\1 bölü \2", m)
    m = re.sub(r"(?<=[A-Za-zÇĞİÖŞÜçğıöşü])(?=\d)|(?<=\d)(?=[A-Za-zÇĞİÖŞÜçğıöşü])", " ", m)
    m = re.sub(r"(?m)(?<![\w.,])(\d{1,2})\.(?=\s+[a-zçğıöşü])", lambda x: sira(int(x.group(1))), m)
    # uzun rakam dizisi (hesap, TC, barkod): üçerli
    def uzun(x):
        r = x.group(0)
        return ", ".join(_basamak(r[i:i + 3]) for i in range(0, len(r), 3))
    m = re.sub(r"(?<![\d.,])(?:\d{10,}|0\d{3,})(?![\d.,]\d|\d)", uzun, m)
    m = re.sub(r"(" + _SAYI + r")(['’][a-zçğıöşü]+)?", lambda x: ondalik(x.group(1)) + _ek(x, 2), m)
    m = re.sub(r"[ \t]+([,.;:!?])", r"\1", re.sub(r"[ \t]{2,}", " ", m))
    m = re.sub(r"(?m)^[, \t]+|[, \t]+$", "", m)
    return re.sub(r"\n{2,}", "\n", m).strip()


def sira(n):
    s = sayi(n)
    son = {"bir": "birinci", "iki": "ikinci", "üç": "üçüncü", "dört": "dördüncü", "beş": "beşinci", "altı": "altıncı", "yedi": "yedinci", "sekiz": "sekizinci", "dokuz": "dokuzuncu", "on": "onuncu",
           "yirmi": "yirminci", "otuz": "otuzuncu", "kırk": "kırkıncı", "elli": "ellinci", "altmış": "altmışıncı", "yetmiş": "yetmişinci", "seksen": "sekseninci", "doksan": "doksanıncı", "sıfır": "sıfırıncı"}
    a = s.split()
    return " ".join(a[:-1] + [son[a[-1]]])
