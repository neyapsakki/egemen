"""2.5.0 — Döviz kuru: Türkiye Cumhuriyet Merkez Bankası'nın günlük listesi (anahtarsız, resmî). «Dolar ne kadar», «100 euro kaç lira», «5000 lira kaç dolar».
Sayıyı yapay zekâ değil bu dosya söyler; her cevapta kurun TARİHİ yazar. Altın / borsa bu listede yoktur: o sorular buraya takılmaz, internetten aranır."""
import re
import threading
import time
import urllib.request

ADRES = "https://www.tcmb.gov.tr/kurlar/today.xml"
BIRIM = {"USD": (r"(?:amerikan )?dolar\w*|usd|\$", "dolar"), "EUR": (r"euro\w*|avro\w*|eur|€", "euro"), "GBP": (r"sterlin\w*|gbp|£", "sterlin"), "CHF": (r"isvicre frang\w*|chf", "İsviçre frangı"),
         "SAR": (r"(?:suudi )?riyal\w*|sar", "riyal"), "JPY": (r"japon yen\w*|jpy", "Japon yeni"), "RUB": (r"ruble\w*|rub", "ruble"), "AZN": (r"manat\w*|azn", "manat"), "KWD": (r"kuveyt dinar\w*|kwd", "Kuveyt dinarı"),
         "CAD": (r"kanada dolar\w*|cad", "Kanada doları"), "AUD": (r"avustralya dolar\w*|aud", "Avustralya doları")}
_SON = {"t": 0.0, "v": None}
_KILIT = threading.Lock()


def _indir():
    with urllib.request.urlopen(urllib.request.Request(ADRES, headers={"User-Agent": "Mozilla/5.0 BilginDepo"}), timeout=8) as y:
        return y.read(400_000)


def coz(ham):
    """XML → {"tarih": "23.12.2026", "USD": (alış, satış) …}, 1 birim için. Dış varlık (DTD) içeren dosya okunmaz."""
    if b"<!DOCTYPE" in ham or b"<!ENTITY" in ham:
        raise ValueError("beklenmeyen dosya")
    from xml.etree import ElementTree as E
    k = E.fromstring(ham)
    v = {"tarih": k.get("Tarih") or ""}
    for c in k.findall("Currency"):
        try:
            b, a, s = float(c.findtext("Unit") or 1), float(c.findtext("ForexBuying") or 0), float(c.findtext("ForexSelling") or 0)
        except ValueError:
            continue
        if a > 0 and s > 0 and b > 0:
            v[c.get("Kod") or c.get("CurrencyCode")] = (a / b, s / b)
    if not re.fullmatch(r"\d\d\.\d\d\.\d{4}", v["tarih"]) or "USD" not in v:
        raise ValueError("kur listesi eksik")
    return v


def al(simdi=None):
    """Liste (en çok 20 dakika bellekte). İnternet yoksa son bilinen; o da yoksa None."""
    simdi = simdi or time.time()
    with _KILIT:
        if _SON["v"] and simdi - _SON["t"] < 1200:
            return _SON["v"]
        try:
            _SON.update(v=coz(_indir()), t=simdi)
        except Exception:      # noqa: BLE001 — ağ, biçim: eldeki eski liste tarihiyle söylenir
            _SON["t"] = simdi - 1080 if _SON["v"] else 0.0      # iki dakika sonra yeniden dene
        return _SON["v"]


def _tr(x, h=2):
    return "{:,.{}f}".format(x, h).translate(str.maketrans(",.", ".,"))


def _sayi(s):
    s = s.replace(" ", "")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "")
    return float(s.replace(",", "."))


_CARPAN = {"bin": 1e3, "milyon": 1e6}


def ne_soruyor(t):
    """Harfsiz (duz) cümle → (birim, miktar ya da None, «tl» ise liradan çevir) ya da None. Kısa ve açık kur sorusu değilse None."""
    t = re.sub(r"\s+", " ", re.sub(r"[?!.]+$|['’]", " ", t)).strip()
    if len(t.split()) > 9 or re.search(r"\b(neden|niye|nicin|olur|olacak|cikar|duser|tahmin|yorum|gecen|dun|once|eski|ne zaman|nota?|yaz|kaydet|grafi\w*|hatirlat|altin|gram|borsa|yatir\w*|alayim|satayim|almali\w*|maas\w*)\b", t):
        return None
    bul = [k for k, (rx, _) in BIRIM.items() if re.search(r"(?<!\w)(?:%s)(?!\w)" % rx, t)]
    if len(bul) > 1 and "USD" in bul:
        bul.remove("USD") if any(k in bul for k in ("CAD", "AUD")) else None
    if len(bul) != 1:
        return "hepsi" if re.search(r"\bdoviz (?:kur\w*|fiyat\w*)\b|^kurlar\w*( ne\w*| kac| nasil)?$", t) and not bul else None
    rx = BIRIM[bul[0]][0]
    if not re.search(r"\b(ne kadar|kac|kur\w*|nedir|ne oldu|bugun)\b", t):
        return None
    n = r"(\d[\d.,]*)\s*(bin|milyon)?\s*"
    m = re.search(n + r"(?:tl|lira|turk lirasi)\w*\b.*\bkac\b.*(?:%s)" % rx, t)
    if m:
        return bul[0], _sayi(m[1].rstrip(".,")) * _CARPAN.get(m[2], 1), True
    m = re.search(n + r"(?:%s)" % rx, t)
    return bul[0], _sayi(m[1].rstrip(".,")) * _CARPAN.get(m[2], 1) if m else None, False


def cevapla(duz_metin):
    """Kur sorusuysa hazır cevap; değilse ya da liste alınamadıysa None (o zaman internetten aranır)."""
    s = ne_soruyor(duz_metin)
    v = al() if s else None
    if not v:
        return None
    son = " (Merkez Bankası, %s. Bankaların ve dövizcilerin fiyatı biraz farklıdır.)" % v["tarih"]
    if s == "hepsi":
        return "\n".join("• 1 %s: %s lira" % (BIRIM[k][1], _tr(v[k][1])) for k in ("USD", "EUR", "GBP") if k in v) + "\n" + son.strip()
    k, n, liradan = s
    if k not in v:
        return None
    a, sa = v[k]
    if n is None:
        return "1 %s: alış %s, satış %s lira.%s" % (BIRIM[k][1], _tr(a, 4 if sa < 1 else 2), _tr(sa, 4 if sa < 1 else 2), son)
    if liradan:
        return "%s lira, satış kurundan yaklaşık %s %s eder.%s" % (_tr(n, 0 if n == int(n) else 2), _tr(n / sa), BIRIM[k][1], son)
    return "%s %s, alış kurundan yaklaşık %s lira eder.%s" % (_tr(n, 0 if n == int(n) else 2), BIRIM[k][1], _tr(n * a), son)
