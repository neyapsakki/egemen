"""2.0 — Egemen (JARVIS tarzı): konuşarak / yazarak kullanılan kişisel asistan ekranının Depo tarafı
(işletme sahibi 21.12.2026: «konuşunca ekranda yazılar gelsin, cevap versin, yazılı da versin; görüntüsü güzel olsun»).

Akış:
  1) Söylenen ya da yazılan cümle önce KURALLA çözülür (yapay zekâya sorulmadan, hatasız): hatırlat / not al / bilgisayarı uyandır /
     uyut / son hatırlatmayı sil / son notu sil / Asıl bilgisayara iş ver.
  2) Silen ya da değiştiren komut hemen yapılmaz: telefona iki dokunuşlu onay kartı gider (işletme sahibi 21.12.2026 11:30).
  3) Komut değilse soru: «beyin» seçilir —
       * kişisel bilgi (IBAN, TC, telefon, e-posta, parola, kart) ya da notlardan / dosyalardan parça → yalnız Asıl bilgisayar (yerel model);
       * genel soru → ücretsiz bulut (FreeLLMAPI, Sunucu'da), hata / kota olursa Asıl bilgisayar;
       * Asıl bilgisayar kapalıysa soru sırada bekler, «Uyandır» önerilir.
  4) Her etkileşim «olay_defteri»ne yazılır (ne söylendi, ne anlaşıldı, hangi beyin, ne kadar sürdü, hata) — sorun bulmak için.
Depo'da yapay zekâ çalışmaz (Korgun yavaşlamasın): bulut yalnız bir istek aktarır, ağır iş Asıl bilgisayarda."""
import json
import os
import re
import secrets
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta

from . import gizli, ayar, vt

SEMA = """
CREATE TABLE IF NOT EXISTS jarvis_mesaj (id INTEGER PRIMARY KEY, oturum TEXT NOT NULL, zaman TEXT NOT NULL, rol TEXT NOT NULL,
  metin TEXT NOT NULL, beyin TEXT, is_id INTEGER, sesli INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS jarvis_mesaj_oturum ON jarvis_mesaj(oturum, id);
CREATE TABLE IF NOT EXISTS jarvis_onay (id INTEGER PRIMARY KEY, belirtec TEXT NOT NULL, olusturma REAL NOT NULL, niyet TEXT NOT NULL,
  durum TEXT NOT NULL DEFAULT 'bekliyor', oturum TEXT);
CREATE TABLE IF NOT EXISTS olay_defteri (id INTEGER PRIMARY KEY, zaman TEXT NOT NULL, kaynak TEXT NOT NULL, tur TEXT NOT NULL,
  ozet TEXT NOT NULL, veri TEXT, sure_ms INTEGER, hata TEXT);
CREATE INDEX IF NOT EXISTS olay_defteri_zaman ON olay_defteri(zaman);
"""
NOT_BASLIGI = "Egemen notları"
ONAY_SURE = 120
_TABLO = set()


class Hata(Exception):
    pass


def tablolar():
    with vt.ana():
        p = vt.dosya()
        if p not in _TABLO:
            vt.ac_kilitsiz().executescript(SEMA)
            _TABLO.add(p)


def _ana(f):
    def s_(*a, **k):
        tablolar()
        with vt.ana():
            return f(*a, **k)
    s_.__name__ = f.__name__
    return s_


# ------------------------------------------------------------------ olay defteri
@_ana
def defter(kaynak, tur, ozet, veri=None, sure_ms=None, hata=None):
    try:
        with vt.Islem() as c:
            c.execute("INSERT INTO olay_defteri (zaman, kaynak, tur, ozet, veri, sure_ms, hata) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (vt.simdi(), str(kaynak)[:40], str(tur)[:40], str(ozet)[:500],
                       json.dumps(veri, ensure_ascii=False)[:8000] if veri is not None else None, sure_ms, (str(hata)[:1000] if hata else None)))
            # en çok 50.000 kayıt; eskiler silinir (defter şişmesin)
            c.execute("DELETE FROM olay_defteri WHERE id <= (SELECT MAX(id) FROM olay_defteri) - 50000")
    except Exception:      # noqa: BLE001  defter yazılamazsa asıl iş durmaz
        pass


@_ana
def defter_oku(sinir=200, tur=None):
    if tur:
        return vt.oku("SELECT * FROM olay_defteri WHERE tur = ? ORDER BY id DESC LIMIT ?", tur, int(sinir))
    return vt.oku("SELECT * FROM olay_defteri ORDER BY id DESC LIMIT ?", int(sinir))


# ------------------------------------------------------------------ gizlilik (esnek: yalnız açık kişisel bilgi yerelde kalır)
_KISISEL = [
    (re.compile(r"\bTR\d{2}[\s]?(\d{4}[\s]?){5}\d{2}\b", re.I), "IBAN"),
    (re.compile(r"(?<!\d)[1-9]\d{10}(?!\d)"), "kimlik numarası"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "e-posta adresi"),
    (re.compile(r"(?<!\d)(\+?90[\s-]?)?0?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)"), "telefon numarası"),
    (re.compile(r"(?i)(parola|şifre|sifre|password|token|api[_ -]?key|anahtar[ıi]m)"), "parola / anahtar"),
    (re.compile(r"(?i)\b(kart no|kredi kart|cvv)|\b(?:\d[ -]?){15,16}\b"), "kart numarası"),
    (re.compile(r"(?i)\b(notlar[ıi]m|notum|notumda|notlar[ıi]mda|dosyam|dosyalar[ıi]m|belgem|belgelerim|depomda|depodaki)\b"), "notlarınız / dosyalarınız"),
]


def kisisel_mi(metin):
    m = str(metin or "")
    for d, ad in _KISISEL:
        if d.search(m):
            return ad
    return None


# ------------------------------------------------------------------ Türkçe zaman çözme («yarın 7'de», «10 dakika sonra», «akşam 8:30'da»)
SAYI = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "on bir": 11, "on iki": 12,
        "yirmi": 20, "otuz": 30, "kırk": 40, "kırk beş": 45, "elli": 50}
SAYI_EK = {"birde": 1, "ikide": 2, "üçte": 3, "dörtte": 4, "beşte": 5, "altıda": 6, "yedide": 7, "sekizde": 8, "dokuzda": 9, "onda": 10,
           "on birde": 11, "on ikide": 12}
GUNLER = {"pazartesi": 0, "salı": 1, "çarşamba": 2, "perşembe": 3, "cuma": 4, "cumartesi": 5, "pazar": 6}


def kucuk(t):
    return str(t or "").replace("I", "ı").replace("İ", "i").lower()


_ONLAR = {"on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50}
_BIRLER = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9}


def _sayi_degistir(t):
    # 2.6.42: «on beş dakika sonra» 5 dakika sayılıyordu («on» atılıyordu). Önce iki sözlü sayılar.
    t = re.sub(r"\b(on|yirmi|otuz|kırk|elli)\s+(bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz)\b(?= (?:dakika|dk|saat|gün|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık))", lambda m: str(_ONLAR[m[1]] + _BIRLER[m[2]]), t)
    for k in sorted(SAYI_EK, key=len, reverse=True):
        t = re.sub(r"\b%s\b" % k, "%d'de" % SAYI_EK[k], t)
    for k in sorted(SAYI, key=len, reverse=True):
        t = re.sub(r"\b%s\b(?= (dakika|dk|saat|gün|buçuk|yarım))" % k, str(SAYI[k]), t)
    return t


def zaman_coz(metin, simdi=None, gunsuz=False):
    """Döner: (datetime ya da None, metnin zaman ifadesi çıkarılmış hâli)."""
    simdi = simdi or datetime.now()
    t = _sayi_degistir(kucuk(metin))
    kalan = t
    m = re.search(r"(\d+)\s*(dakika|dk|saat|gün)\s*(sonra|içinde)", t)
    if m:
        n = int(m.group(1))
        d = {"dakika": timedelta(minutes=n), "dk": timedelta(minutes=n), "saat": timedelta(hours=n), "gün": timedelta(days=n)}[m.group(2)]
        return (simdi + d).replace(second=0, microsecond=0), t.replace(m.group(0), " ")
    m = re.search(r"yarım saat (sonra|içinde)", t)
    if m:
        return (simdi + timedelta(minutes=30)).replace(second=0, microsecond=0), t.replace(m.group(0), " ")
    gun = simdi.date()
    gun_ifade = None
    if re.search(r"\b(yarından sonra|öbür gün|öbürgün)\b", t):
        gun = gun + timedelta(days=2)
        gun_ifade = re.search(r"\b(yarından sonra|öbür gün|öbürgün)\b", t).group(0)
    elif re.search(r"\byarın\b", t):
        gun = gun + timedelta(days=1)
        gun_ifade = "yarın"
    elif re.search(r"\bbugün\b", t):
        gun_ifade = "bugün"
    elif not gunsuz:
        for ad, no in GUNLER.items():
            mm = re.search(r"\b%s((?:\s+günü)?|ya|ye|a|e|ı|i)?\b" % ad, t)
            if mm and not (ad == "pazar" and re.search(r"\bpazartesi\b", t)):
                fark = (no - simdi.weekday()) % 7 or 7
                gun = gun + timedelta(days=fark)
                gun_ifade = mm.group(0)
                break
    if gun_ifade:
        kalan = kalan.replace(gun_ifade, " ", 1)
    dilim = None
    md = re.search(r"\b(sabah|öğlen|öğleden sonra|akşam|gece)\b", t)
    if md:
        dilim = md.group(1)
        kalan = kalan.replace(md.group(0), " ", 1)
    saat = dakika = None
    m = re.search(r"(?:saat\s*)?\b(\d{1,2})[:.](\d{2})\b(?:'?(?:de|da|te|ta))?", t)
    if m:
        saat, dakika = int(m.group(1)), int(m.group(2))
    else:
        m = re.search(r"(?:saat\s*)?\b(\d{1,2})\s*(buçu[kğ]a?|yarım)?\s*(?:'?(?:de|da|te|ta|ye|ya|ğa|ga)|'e|'a)\b", t) or re.search(r"\bsaat\s*(\d{1,2})\s*(buçu[kğ]a?|yarım)?\b", t) or re.search(r"\b(\d{1,2})\s*(buçu[kğ]a?|yarım)\b", t) or re.search(r"\b(\d{1,2})\s*(buçu[kğ]a?|yarım)?\s*gibi\b", t)      # «10 gibi» da saat sözüdür
        if m:
            saat, dakika = int(m.group(1)), (30 if m.group(2) else 0)
    if m:
        kalan = kalan.replace(m.group(0), " ", 1)
    if saat is None:
        if gun_ifade or dilim:
            saat, dakika = {"sabah": 9, "öğlen": 12, "öğleden sonra": 15, "akşam": 19, "gece": 22}.get(dilim, 9), 0
        else:
            return None, t
    if saat > 23 or (dakika or 0) > 59:
        return None, t
    if dilim in ("akşam", "öğleden sonra") and saat < 12:
        saat += 12
    if dilim is None and 1 <= saat <= 4 and (gun_ifade or gunsuz) and not re.search(r"uyandır|\d[:.]\d\d", t):      # «cumartesi üçte berber» öğleden sonradır
        saat += 12
    if dilim == "gece" and 6 <= saat < 12:
        saat += 12
    if dilim == "öğlen" and saat < 6:
        saat += 12
    z = datetime(gun.year, gun.month, gun.day, saat, dakika or 0)
    if z <= simdi and gun_ifade == "bugün" and dilim is None and saat < 12 and z + timedelta(hours=12) > simdi:      # 2.6.3: «bugün 5'te» sabah 7'de söylenince geçmişe (05:00) kuruluyordu, hiç çalmıyordu
        z += timedelta(hours=12)
    if z <= simdi and not gun_ifade:
        if dilim is None and saat < 12 and z + timedelta(hours=12) > simdi:      # «7'de» denince sabah 7 geçtiyse akşam 7
            z = z + timedelta(hours=12)
        else:
            z = z + timedelta(days=1)
    return z, kalan


_BIR = {"bir": 1, "iki": 2, "üç": 3, "dörd": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9}
AYLAR = ("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık")


def _gun_sayisi(t):
    """«ayın on beşinde», «her ay yirmisinde» → «ayın 15inde» (yalnız «ay» sözünden sonra; saat sözüne dokunmaz)."""
    def cevir(m):
        o, b, son = m.group(2), m.group(3), m.group(4)
        n = {"on": 10, "yirmi": 20, "otuz": 30}.get(o, 0) + _BIR.get(b, 0)
        return "%s%dinde" % (m.group(1), n) if n and (son or b) else m.group(0)
    return re.sub(r"(\bay(?:ın)?\s+)(?:(on|yirmi|otuz)\s*)?(?:(bir|iki|üç|dörd|beş|altı|yedi|sekiz|dokuz))?((?:s?[iıuü]n)d[ea]|s?[iıuü])\b", cevir, t)


_EK_GUN = r"(\d{1,2})\W{0,2}(?:s?[iıuü])?(?:nd[ea])?(?:\s+günü)?"


def tekrar_coz(t):
    """«her sabah», «hafta içi», «pazartesi ve perşembe günleri», «her ayın 5'inde» → ([haftanın günleri], «ay:5» ya da None, tekrar sözü çıkarılmış metin)."""
    u = _gun_sayisi(re.sub(r"\bay başı(?:nda)?\b", "her ayın 1inde", re.sub(r"\bher ay (?=sonu)|(?<!bu )\bay (?=sonu)", "her ayın ", re.sub(r"\bher ay başı(?:nda)?\b", "her ayın 1inde", t))))
    a = re.search(r"\bher ay(?:ın)?\s+(?:(son(?:u|unda)?)(?:\s+günü(?:nde)?)?|" + _EK_GUN + r")(?!\w)", u)
    if a and (a.group(1) or 1 <= int(a.group(2)) <= 31):
        return "ay:%d" % (31 if a.group(1) else int(a.group(2))), u.replace(a.group(0), " ")
    hi, hs = re.search(r"\bhafta içi(?:leri)?\b\s*(?:her ?gün|her)?", t), re.search(r"\bhafta son(?:u\w*|ları\w*)\b\s*(?:her ?gün|her)?", t)
    if hi or (hs and re.search(r"\bher\b|sonları", t)):      # «hafta sonu» tek başına bir kezdir
        x = hi or hs
        return ([0, 1, 2, 3, 4] if hi else [5, 6]), re.sub(r"\bher\b", " ", t.replace(x.group(0), " "))
    ad = "|".join(sorted(GUNLER, key=len, reverse=True))
    g = re.search(r"\bher (?:(?:%s)\b[\s,]*(?:ve |ile )?)+(?:günü|gün)?|\b(?:(?:%s)\b[\s,]*(?:ve |ile )?)+günleri|\b(?:%s)l[ea]r[iı]\b" % (ad, ad, ad), t)
    if g:
        return sorted({GUNLER[x] for x in re.findall(ad, g.group(0))}), t.replace(g.group(0), " ")
    m = re.search(r"\b(?:her ?gün\b|her (?=sabah|akşam|gece|öğlen))\s*", t)
    if m:
        return [0, 1, 2, 3, 4, 5, 6], t.replace(m.group(0), " ", 1)
    return None, t


# 2.6.3 (25.12.2026: «saat 8'de başlayacaktı, 1 saat aralıklarla hatırlatma yapacaktı, yapmadı»): saat başı / N dakikada bir hatırlatma
_ADET = r"(yarım|bir buçuk|\d+|%s)" % "|".join(sorted(SAYI, key=len, reverse=True))
_ARALIK = re.compile(r"\b(?:her saat(?:\s+baş(?:ı|ında))?(?!\s*\d)|saat baş(?:ı|ında|ları|larında)(?:\s+bir)?|saatte bir|(?:her\s+)?" + _ADET + r"\s*(saat|dakika|dk)(?:'?[td][ae]\s+bir(?:\s+(?:kere|kez|defa))?|\s+(?:ara|arayla|aralıkla|aralıklarla|aralıklı|arada bir)))\b")
_SAATLI = r"(?:(sabah|öğlen|öğleden sonra|akşam|gece)\s+)?(?:saat\s+)?(\d{1,2})(?:[:.](\d{2})|\s*(buçu[kğ]))?\s*"
_BASTAN = re.compile(r"\b" + _SAATLI + r"'?(?:(?:[dt][ae]n)(?:\s+(?:itibaren|sonra|başla\w*))?|(?:[dt][ae])\s+başla\w*|(?:ile|-)(?=\s*(?:sabah|akşam|gece|öğlen|saat)?\s*\d))(?!\w)")
_KADAR = re.compile(r"\b" + _SAATLI + r"'?(?:[yğ]?[ae])?\s*(?:kadar|arası(?:nda)?)\b")
_DILIM_SON = re.compile(r"\b(öğlene|öğleye|akşama|geceye|gece yarısına|yatana|gün boyu)(?:\s+kadar)?\b")
ARALIK_SON = "22:00"


def _saat_dk(m, en_az=None):
    dilim, s, d = m.group(1), int(m.group(2)), int(m.group(3) or (30 if m.group(4) else 0))
    if s > 24 or d > 59:
        return None
    s = 0 if s == 24 else s
    if s < 12 and (dilim in ("akşam", "öğleden sonra") or dilim == "gece" and s >= 6 or dilim == "öğlen" and s < 6):
        s += 12
    if en_az is not None and dilim is None and s < 12 and s * 60 + d <= en_az:      # «8'den 6'ya kadar» akşam altıdır
        s += 12
    return s * 60 + d


def aralik_coz(t, simdi):
    """«8'den itibaren saat başı», «2 saatte bir», «9 ile 18 arası yarım saatte bir» → (tekrar, ilk zaman, aralık sözü çıkarılmış metin, bitiş söylendi mi) ya da None.
    tekrar: «dk:60@08:00-22:00» (her gün) ya da «dk:60@08:00-22:00#2026-12-25» (yalnız o gün)."""
    t = _sayi_degistir(t)
    m = _ARALIK.search(t)
    if not m:
        return None
    a, birim = m.group(1), m.group(2)
    n = 60 if not a and not birim else {"yarım": 30, "bir buçuk": 90}[a] if birim == "saat" and a in ("yarım", "bir buçuk") else (int(a) if a.isdigit() else SAYI.get(a, 0)) * (60 if birim == "saat" else 1)
    if not 5 <= n <= 12 * 60:
        return None
    k = t.replace(m.group(0), " ", 1)
    gun = [0, 1, 2, 3, 4, 5, 6] if re.search(r"\b(?:her ?gün|her (?=sabah|akşam))", k) else None
    k = re.sub(r"\bher ?gün\b|\bher (?=sabah|akşam)", " ", k)
    yarin = re.search(r"\byarın(?:dan)?\b", k)
    k = re.sub(r"\b(?:yarın(?:dan)?|bugün)\b", " ", k)
    b = _BASTAN.search(k)
    bas = _saat_dk(b) if b else None
    if b:
        k = k.replace(b.group(0), " ", 1)
    s, ds = _KADAR.search(k), _DILIM_SON.search(k)
    son = _saat_dk(s, bas if bas is not None else (None if yarin or gun else simdi.hour * 60 + simdi.minute)) if s else {"ö": 12 * 60, "a": 19 * 60}.get(ds.group(1)[0], 22 * 60 if ds.group(1) != "gece yarısına" else 23 * 60 + 59) if ds else None
    for x in (s, ds if not s else None):
        k = k.replace(x.group(0), " ", 1) if x else k
    if bas is None:
        z, kalan = zaman_coz(k, simdi.replace(hour=0, minute=0), True)
        if z and re.search(r"\d", k):
            bas, k = z.hour * 60 + z.minute, kalan
    if bas is None and (yarin or gun):
        bas = 9 * 60
    simdi_dk = simdi.hour * 60 + simdi.minute
    if bas is None:      # başlangıç söylenmedi: saatlikse sıradaki saat başı, değilse şimdiden sayılır
        bas = (simdi_dk // 60 + 1) * 60 if n % 60 == 0 else simdi_dk + n
        if bas >= 24 * 60:
            bas, yarin = bas % (24 * 60), True
    soylendi = son is not None
    if son is None:
        son = 22 * 60 if bas < 21 * 60 else 23 * 60 + 59
    if son < bas:
        son = 23 * 60 + 59
    g = simdi.date() + timedelta(days=1 if yarin else 0)
    if not gun and not yarin and son <= simdi_dk:      # bugünkü aralık geçmiş
        g += timedelta(days=1)
    from . import bildirim
    tk = "dk:%d@%02d:%02d-%02d:%02d" % (n, bas // 60, bas % 60, son // 60, son % 60) + ("" if gun else "#%s" % g.isoformat())
    ilk = bildirim.sonraki((datetime(g.year, g.month, g.day, bas // 60, bas % 60) - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M"), tk, max(simdi, datetime(g.year, g.month, g.day) - timedelta(minutes=1)))
    return (tk, ilk, re.sub(r"\b(?:başla\w*|itibaren|boyunca|aralık\w*|sabah|akşam)\b", " ", k), soylendi) if ilk else None


def tarih_coz(t, simdi):
    """«ayın 30'unda», «5 ocakta», «ay sonunda (bu)», «hafta sonu» → (gün, tarih sözü çıkarılmış metin) ya da (None, metin)."""
    import calendar
    m = re.search(r"\b(?:haftaya bugün|bir hafta sonra(?: bugün)?|haftaya bu gün)\b", t)
    if m:      # 2.6.41: «haftaya bugün kira var» bugüne kuruluyordu
        return (simdi + timedelta(days=7)).date(), t.replace(m.group(0), " ")
    u = _gun_sayisi(t)
    m = re.search(r"\b(\d{1,2})\s+(%s)\w*(?:\W?(?:ta|te|da|de))?\b" % "|".join(AYLAR), u)
    if m:
        a, y = AYLAR.index(m.group(2)) + 1, simdi.year
        for y in (simdi.year, simdi.year + 1):
            if 1 <= int(m.group(1)) <= calendar.monthrange(y, a)[1] and datetime(y, a, int(m.group(1))).date() >= simdi.date():
                return datetime(y, a, int(m.group(1))).date(), u.replace(m.group(0), " ")
        return None, t
    m = re.search(r"\bbu ay(?:ın)? son\w*(?:\s+günü(?:nde)?)?", u)
    if m:
        return simdi.replace(day=calendar.monthrange(simdi.year, simdi.month)[1]).date(), u.replace(m.group(0), " ")
    m = re.search(r"\b(bu |gelecek |önümüzdeki )?ayın\s+" + _EK_GUN + r"(?!\w)", u)
    if m and 1 <= int(m.group(2)) <= 31:
        y, a, g = simdi.year, simdi.month, int(m.group(2))
        if (m.group(1) or "").strip() in ("gelecek", "önümüzdeki") or g < simdi.day:
            y, a = (y + 1, 1) if a == 12 else (y, a + 1)
        return datetime(y, a, min(g, calendar.monthrange(y, a)[1])).date(), u.replace(m.group(0), " ")
    m = re.search(r"\b(" + "|".join(AYLAR) + r")'?(?:ın|in)?\s+(\d{1,2})'?(?:s?[iıuü])?n[dd]e\b", u)      # «ocak'ın 3'ünde»
    if m and 1 <= int(m.group(2)) <= 31:
        a = AYLAR.index(m.group(1)) + 1
        for y in (simdi.year, simdi.year + 1):
            if datetime(y, a, int(m.group(2))).date() >= simdi.date():
                return datetime(y, a, int(m.group(2))).date(), u.replace(m.group(0), " ")
        return None, t
    m = re.search(r"\b(\d{1,2})'?(?:s?[iıuü])?n[dd]e\b", u)      # «14'ünde» (ayı söylenmemiş: bugün geçtiyse aySonu olmasa da gelecek ay)
    if m and 1 <= int(m.group(1)) <= 31:
        g, y, a = int(m.group(1)), simdi.year, simdi.month
        if g < simdi.day:
            y, a = (y + 1, 1) if a == 12 else (y, a + 1)
        return datetime(y, a, min(g, calendar.monthrange(y, a)[1])).date(), u.replace(m.group(0), " ")
    m = re.search(r"\bhafta sonu\w*\b", t)
    if m:
        return (simdi + timedelta(days=(5 - simdi.weekday()) % 7)).date(), t.replace(m.group(0), " ")
    return None, t


# ------------------------------------------------------------------ niyet (kural; yapay zekâ yok)
_HATIRLAT = re.compile(r"(hatırlat|hatırla|alarm|beni uyandır|\bbeni\b.{1,30}\buyandır|haber ver|\bher .{0,30}\buyandır)")
_NOT = re.compile(r"^(?:lütfen\s+)?(?:bunu\s+)?(not al|not et|nota ekle|notlarıma ekle|notuma ekle|not düş|kaydet|yaz)\b[:,]?\s*(.*)$", re.S)
_NOT2 = re.compile(r"^(.*?)\s*(?:diye\s+)?(not al|not et|notlarıma ekle|notuma ekle|nota ekle|kaydet)\.?$", re.S)
# 2.4.6: «aç» yalnız cümlenin TAMAMI buysa uyandırmadır (24.12.2026: «bağlı olduğun bilgisayarda aç, YouTube yaz» uyandırma sanılmıştı)
_UYANDIR = re.compile(r"(bilgisayar\w*|pc\w*)\s+uyandır|^uyandır\w*\s+(asıl\s+)?(bilgisayar\w*|pc\w*)|^(?:lütfen\s+|şu\s+|benim\s+|evdeki\s+)*(?:asıl\s+)?(?:bilgisayar|pc)[a-zıüçşğö'’]*\s+aç(?:ar mısın|ıver|sana)?(?:\s+lütfen)?$|^aç\s+(?:asıl\s+)?(?:bilgisayar|pc)[a-zıüçşğö'’]*$")
_PC_DE = re.compile(r"\b(?:(?:asıl|benim|senin|kendi|şu an|şu|o)\s+)*(?:bağlı\s+(?:olduğun|bulunduğun)\s+)?(?:asıl\s+)?(?:bilgisayar|pc|laptop|masaüstü)(?:ım|ımız|ın|um|n)?\s?['’]?(?:n?da|n?dan|n?de|n?den|ta|tan)(?:ki)?\b")
_PC_SORU = re.compile(r"\b(nasıl|neden|niye|nedir|ne zaman|kaç|hangi|ne kadar)\b|\b(açık|kapalı|bağlı|çalışıyor|hazır|var|yok) m[ıiuü]\b")
# 2.4.8 (24.12.2026 02:14): «bilgisayarım şu an ne yapıyor», «bilgisayarımdaki ekranın resmini gönder», «bilgisayarın sesini kıs» — yapay zekâsız, sıraya girmeden
_NE_YAPIYOR = re.compile(r"^(?:asil )?(?:bilgisayar|pc)\w* (?:su an(?:da)? )?(?:acik|bagli|kapali|musait|bos|calisiyor) m[iu]\w*$|\b(?:sen )?(?:su an(?:da)? )?(?:ne|hangi) is(?:i|ler)? yapiyorsun\b|"
                         r"\b(?:bilgisayar|asil|ekip|pc)\w*\b.{0,70}?\b(?:ne(?:ler)?\s+(?:yapiyor|yapmakta|yaptigi|durumda|is yapiyor)|neyle\s+ugrasiyor|hangi\s+(?:is|gorev)|mesgul m[uu])\w*"
                         r"|\bne(?:ler)?\s+yapiyor\w*\b.{0,30}\b(?:bilgisayar|asil)|\b(?:is|gorev)(?:ler|im|lerim|ler?in)?\s+(?:ne durumda|nasil gidiyor|ne oldu|bitti mi|ne alemde|ne alemde)"
                         r"|\bsirada\s+(?:ne|hangi|kac)\b|\b(?:bilgisayar|asil|pc)\w*\b.{0,30}\b(?:ne(?:ler)?\s+acik|hangi\s+(?:pencere|program|uygulama|sayfa)\w*\s+acik)|\bhangi\s+(?:is|gorev)\w*\s+yapiyor|^(?:sen\s+)?(?:su an(?:da)?\s+|simdi\s+)?ne(?:ler)?\s+yapiyorsun(?:\s+(?:su an(?:da)?|simdi))?$")
_EKRAN_R = re.compile(r"\b(?:ekran|masaustu|monitor)\w*\b.*\b(?:resm|resim|goruntu|foto|goster|goreyim)\w*|\b(?:resm|resim|goruntu|foto)\w*\b.*\b(?:ekran|masaustu|monitor)\w*")
_EKRAN_PC = re.compile(r"\b(?:bilgisayar|asil|pc|masaustu|monitor)\w*|\b(?:gonder|yolla|at|goster|getir|goreyim|iste)(?:ir|er|ar|ir)?\b")
_EKRAN_DEGIL = re.compile(r"\bnot(?:a|lar|um)\w*\b|\btelefon\w*|\bnasil\b|\bbu ekran\w*\b.*\b(?:ne|kim)\b|\b(?:uygulama|program|sayfa)\w*\b.*\b(?:yap|hazirla)\b")
_HIZLI = [(re.compile(r"\bses\w*\s+(?:biraz\s+|iyice\s+)?(?:kis|azalt|dusur)\w*"), "ses_kis", "Ses kısıldı."), (re.compile(r"\bses\w*\s+(?:biraz\s+|iyice\s+)?(?:ac|yukselt|artir|arttir)\w*"), "ses_ac", "Ses açıldı."),
          (re.compile(r"\bses\w*\s+(?:kapat|sustur|kes)\w*|\bsessize al\w*"), "ses_kapat", "Ses kapatıldı (yeniden söyleyince açılır)."), (re.compile(r"\b(?:sonraki|oteki|diger)\s+(?:sarki|parca|video)\w*|\b(?:sarki|parca)\w*\s+gec"), "sonraki", "Sonrakine geçildi."),
          (re.compile(r"\b(?:muzig|muzik|video|sarki|film)\w*\s+(?:durdur|duraklat|devam|oynat|baslat)\w*"), "oynat", "Oynat / duraklat tuşuna basıldı."), (re.compile(r"\bmasaustunu\s+goster\w*|\bpencereleri\s+(?:kucult|indir)\w*"), "masaustu", "Masaüstü gösterildi."),
          (re.compile(r"\bnot defteri\w*['’]?\w*\s+ac\w*"), "ac:notepad", "Not Defteri açıldı."), (re.compile(r"\bhesap makinesi\w*\s+ac\w*"), "ac:calc", "Hesap Makinesi açıldı."), (re.compile(r"\b(?:dosya gezgini|dosyalar|bilgisayarim simgesi)\w*\s+ac\w*"), "ac:explorer", "Dosyalar açıldı.")]


# 2.5.1: «Claude'u aç», «bilgisayarımda Steam'i aç» → program 1-3 saniyede açılır, süren işi beklemez (Ekip 2.5.9). Ses tanıma «Claude»u çoğu zaman «cloud / klod» yazıyor.
_PROG_AC = re.compile(r"^(?:(?:asıl |benim )?bilgisayar\w*\s+)?(?:claude|cloud|klod|kloud|claud|clod|klot|excel|word|powerpoint|steam|moonlight|discord|spotify|paint|autocad|photoshop|obs|visual studio code|chrome|edge|firefox)\s?['’]?[a-zıüöğşç]{0,3}(?:\s+(?:programını|programı|uygulamasını|uygulaması))?\s+(?:aç|açar mısın|açsana|açıver|başlat)(?:[,.]? (?:ve )?açık kalsın)?[.! ]*$")
_AC_KISA = re.compile(r"^[^,.:;!?\\/]{2,60}\s+(?:aç|açar mısın|açsana|açıver|başlat|başlatır mısın)(?: lütfen)?(?:[,.]? (?:ve )?açık kalsın)?[.! ]*$")


def duz(t):
    """Türkçe harfsiz yazılsa da anlaşılsın («ne yapiyor» = «ne yapıyor»)."""
    return kucuk(t).translate(str.maketrans("çğıöşüâî", "cgiosuai"))


_SAGLIK = re.compile(r"\b(?:yavas\w*|kasiyor|kasma\w*|donuyor|agirlas\w*|bellek|belleg\w*|ram(?:i|in|de)?|islemci\w*|disk\w*|isin\w*|sicak\w*|kac derece|yer(?:i)? (?:kald|var)\w*|bos yer\w*|dolu mu|saglig\w*)\b")


_KLASOR = [(re.compile(r"\bindir(?:ilenler|diklerim|ilen(?:ler)? klasor)\w*"), "indirilenler"), (re.compile(r"\bmasaustu(?:nde|ndeki|m|mde|mdeki|nun)?\b"), "masaüstü"), (re.compile(r"\bbelgeler(?:im|imde|de|in)?\b(?! (?:sayfa|bolum))"), "belgeler"), (re.compile(r"\bresimler klasor\w*"), "resimler")]
_KLASOR_NE = re.compile(r"\b(?:ne(?:ler)? var|kac (?:tane )?dosya|en buyuk\w*|ne kadar yer|ozetle|ozet\w* (?:ver|cikar)|dolu mu)\b")


def _hizli_mi(t):
    if len(t.split()) <= 14 and _KLASOR_NE.search(t) and not re.search(r"\b(?:depo\w*|telefon\w*|not\w*|sunucu\w*|ekran\w*|yaz|sil|tasi|duzenle|temizle|excel\w*|yedek\w*)\b", t):
        k_ = next((a for rx, a in _KLASOR if rx.search(t)), None)
        if k_:
            return "klasor:" + k_, ""      # «indirilenler klasörümde ne var» (2.5.0)
    if re.search(r"\b(?:bilgisayar|asil|pc)\w*", t) and len(t.split()) <= 12 and _SAGLIK.search(t) and not re.search(r"\b(?:yaz|hazirla|yap|temizle|sil|kapat|yer kapla\w*|klasor\w*|dosya\w*|al(?:sam|ayim|mali\w*)?|tak\w*|sonra|nasil)\b", t):
        return "saglik", ""      # «bilgisayarım neden yavaş», «bilgisayarda ne kadar yer var»: ölçüp söyler (2.4.9)
    if not re.search(r"\b(?:bilgisayar|asil|pc)\w*", t) or len(t.split()) > 12 or re.search(r"\b(?:yaz|hazirla|nasil|neden|sonra)\b", t):
        return None
    return next(((k, m) for rx, k, m in _HIZLI if rx.search(t)), None)


_UYUT = re.compile(r"(bilgisayar\w*|pc\w*|asıl bilgisayar\w*)\s+(uyut|kapat|uykuya al)\b")
_HSIL = re.compile(r"(son\s+)?hatırlatma\w*\s+(sil|iptal|kaldır)")
_NSIL = re.compile(r"(son\s+)?(eklediğin|yazdığın|aldığın)?\s*not\w*\s+(sil|kaldır|geri al)")
_IS = re.compile(r"^(?:asıl\s+)?bilgisayar(?:a|ım)?\s+(?:iş ver|şunu yapsın|yapsın)[:,]?\s*(.+)$|^(?:iş ver|görev ver)[:,]?\s*(.+)$", re.S)


def _temiz_metin(t):
    t = re.sub(r"\b(bana|beni|lütfen|için|diye|bir|kur|kurar mısın|hatırlat\w*|alarm\w*|haber ver\w*|saat(?=\s*(?:$|\d))|haftaya)\b", " ", t)
    t = re.sub(r"[\s,.;:!?]+", " ", t).strip(" -'")
    return t


# 2.5.2 (25.12.2026: «7 gibi, hatta 8'e, tam 8'e» denince son sözülen saat alınır; «7'de kalkıp 8'de» iki ayrı saatir)
_VAZGEC = r"(?:hatta|yok|dur|daha\s+doğrusu|doğrusu|tam|en\s+iyisi|olmaz|hayır|yanlış|değil|gibi|doğru|civarı|falan|filan|yaklaşık|yahut|veya)"
_SUF_T = r"(?:'?(?:de|da|te|ta|ye|ya|ğa|ga)|'e|'a)"
_SUF = _SUF_T + "?" + r"\b"      # «6 değil» denince «de» değil «değil» sözüdür; ek yalnız sözcük sınırına kadar
_BELIRSIZ = r"(?:gibi|doğru|civarı|yaklaşık|falan|filan)"      # çıplak sayı yalnız ek ya da bunlarla saat adayı olur («7 gibi», «8'e»; «3 kasa» değil)
_Saat_R = re.compile(
    r"(?:\bsaat\s+)?"
    r"(?:\d{1,2}\s*(?:buçu[kğ]a?|yarım)\s*" + _SUF + r"|"                                   # «7 buçukta», «5 buçuğa» (buçuk + ek: k düşer)
    r"\d{1,2}[:.]\d{2}" + _SUF + r"|"                                                  # «6.30», «14:00'te»
    r"\d{1,2}(?!\d)(?!'?(?:s?[iıuü])?nd[ea])(?=\s*(?:" + _BELIRSIZ + "|" + _SUF_T + r"))\s*" + _SUF + r")"     # «8'de», «8'e», «7 gibi» (tarih «14'ünde», miktar «3 kasa» değil)
)
_ARA_R = re.compile(r"(?:[\s,;:!?…–—\.]|%s|\s+(?:ve|ile)\s+)*" % _VAZGEC)


def _saat_kume_temizle(t):
    """Vazgeçme sözü (hatta, yok, dur, daha doğrusu, tam, en iyisi, olmaz) ya da yalnız «gibi, doğru, civarı» ve
    noktalama ile bağlı ardışık saatleri TEK KÜME say: kümenin sonuncusunu bırak, diğerlerini (bağlaçlarıyla) çıkar.
    Araya başka söz girmişse («7'de kalkıp 8'de») ayrı saatir; ilki kalır, ikincisi metinde."""
    m = list(_Saat_R.finditer(t))
    if len(m) < 2:
        return t
    parca, i = [], 0
    while i < len(m):
        j = i
        while j + 1 < len(m) and _ARA_R.fullmatch(t[m[j].end():m[j + 1].start()]):
            j += 1
        if j > i:                                    # çok saatli küme: sonuncusunu bırak, tamamını tek ifadeye indir
            parca.append((m[i].start(), m[j].end(), m[j].group(0)))
        i = j + 1
    for a, b, yeni in reversed(parca):
        t = t[:a] + " " + yeni + " " + t[b:]
    return re.sub(r" {2,}", " ", t)


# 2.4.7 (24.12.2026: «kendi konuştuklarımızı notlara eklemiyor»)
KONUSMA_BASLIGI = "Egemen konuşmaları"
_K_NOT = re.compile(r"\b(not al|not et|kayde[td]\w*|not(?:a|lar|lara|uma|larıma|larımıza|umuza)?\s+(?:ekle|kayde[td]|yaz|at|gönder|aktar|geçir)\w*|not olarak (?:ekle|kaydet)\w*)\b")
_K_NE = re.compile(r"\b(konuştu[kğ]\w*|konuşma\w*|sohbet\w*|yazıştı[kğ]\w*|yazışma\w*|(?:sana\s+)?söyledi[kğ]\w*|dedi[kğ]lerim\w*)\b")
_K_SON = re.compile(r"\b(cevab\w*|cevap\w*|son söylediğin\w*|söylediğin\w*|yazdığın\w*|dediğin\w*)\b")


# 2.4.7 (24.12.2026: «uygulama yap diyorum, bana kod veriyor»): bitmiş bir şey istenince anlatmak yok, iş ekibe verilir
_YAPIM = re.compile(r"\b(uygulama|program|yazılım|(?:web |internet )?sitesi?|web sayfası|internet sayfası|oyun|bot|excel|hesap tablosu|sunum|slayt|pdf|word|devre|kicad|şema|rapor|afiş|logo|broşür|hesap makinesi|takip çizelgesi|3 boyutlu)\w*\b.{0,160}?\b(yap|hazırla|oluştur|tasarla|geliştir|çiz|üret|kodla)(?:sana|ıver|iver|ar mısın|r mısın|er misin|ır mısın|ur musun|ir misin|manı istiyorum|mak istiyorum|tırmak istiyorum)?\b"
                    r"|\b(uygulama|program|yazılım|rapor|dilekçe|mektup)\w*\s+(?:\w+\s+){0,3}(yaz)(?:sana|ar mısın|manı istiyorum)?\b")
_KOD_ISTER = re.compile(r"\bkod\w*\s+(göster|ver|örneği|parçası|yapıştır)|\bkodunu\b|\bnasıl\b|\bnedir\b|\bne demek\b|\bneden\b|\bniye\b|\bhangi\b|\bvar m[ıi]\b")


def konusma_istegi(metin):
    """«konuştuklarımızı nota ekle» → «hepsi»; «son cevabı nota ekle» → «son»; değilse None."""
    t = kucuk(metin).strip(" .!?")
    if len(t) > 160 or not _K_NOT.search(t) or re.match(r"^(not al|not et|nota ekle|nota yaz)\s*[:,]", t):
        return None
    if re.search(r"\b(?:söylediğimi|dediğimi)\b", t) and not re.search(r"\bkonuş|sohbet", t):
        return None      # 2.6.4: tek söz → _not_kapisi (bütün konuşma değil)
    if _K_SON.search(t) and not re.search(r"\bkonuş|sohbet", t):
        return "son"
    return "hepsi" if _K_NE.search(t) else None


def konusma_yaz(gecmis, kapsam, kim):
    """Konuşmayı «Egemen konuşmaları» notuna ekler. Döner: (söylenecek söz, satır no ya da None)."""
    from . import notlar as N
    l = [m for m in gecmis if (m.get("content") or "").strip() and m.get("role") in ("user", "assistant")]
    if kapsam == "son":
        l = [m for m in l if m["role"] == "assistant"][-1:]
    if not l:
        return "Henüz nota yazılacak bir konuşmamız yok.", None
    y = "\n".join("%s: %s" % ("Ben" if m["role"] == "user" else "Egemen", m["content"].strip()) for m in l)[-18000:]
    with vt.ana():
        n = vt.tek("SELECT id FROM not_ WHERE baslik = ? AND silindi IS NULL ORDER BY id LIMIT 1", KONUSMA_BASLIGI)
        sid = N.satir_ekle(n["id"] if n else N.not_olustur(KONUSMA_BASLIGI, kim), kim, "yazi", time.strftime("%d.%m.%Y %H:%M") + "\n" + y)
    return ("Son cevabım" if kapsam == "son" else "Konuşmamız (%d söz)" % len(l)) + " «%s» notuna eklendi." % KONUSMA_BASLIGI, sid


def konusma_kendiliginden(soru, cevap, kim):
    """Ayarlar → Egemen özellikleri → «Konuşmaları nota yaz» açıksa her soru-cevap eklenir. Hata olursa sohbet bozulmaz."""
    from . import dugme
    try:
        if soru and cevap and dugme.acik("konusma"):
            konusma_yaz([{"role": "user", "content": soru}, {"role": "assistant", "content": cevap}], "hepsi", kim)
    except Exception as h:      # noqa: BLE001
        defter("jarvis", "konusma_not_hata", str(h)[:200])


# 2.4.9: «0532 … numarasını ara, yarın gelemeyeceğimi söyle» → görüşmeyi Asıl'daki ekip yapar (köprü kartıyla). Kural gorusme.is_mi ile aynıdır.
_NUMARA = re.compile(r"(?<![\d.,])(?:\+?90|0)?[\s(]*[2-5]\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}(?![\d])")
_TEL_ARA = re.compile(r"\b(ara|arayip|arayarak|arar misin|arasin|arayiver|telefon et|telefon edip|konus)\b")
_TEL_KONUS = re.compile(r"\b(soyle\w*|sor\w*|konus\w*|iste|teyit\w*|ogren\w*|randevu\w*|siparis\w*|bildir\w*|haber ver\w*|ilet\w*|de\b|rica\w*|hatirlat\w*|davet\w*|iptal\w*|onayla\w*)")


_MESAJ = re.compile(r"^(?:egemen,?\s+)?(?:(?:whatsapp|sms|mesaj)(?:['’]?(?:tan|ten|dan|den|la|le))?\s+)?([A-ZÇĞİÖŞÜ][a-zçğıöşü]+(?:\s+(?:abi|abla|amca|teyze|usta|bey|hanım|[A-ZÇĞİÖŞÜ][a-zçğıöşü]+))?|[Aa]nnem|[Bb]abam|[Kk]ardeşim|[Aa]bim|[Aa]blam|[Ee]şim|[Oo]ğlum|[Kk]ızım)['’]?[yn]?[ea]\s+(?:bir\s+)?(?:mesaj\s+)?(?:yaz|at|gönder|yolla)(?:ıver|ar mısın|sana)?\s*[:,]?\s*(.{4,300})$")
_MESAJ_DEGIL = re.compile(r"(?i)^(?:ban$|san$|on$|biz|siz|word|excel|not|defter|dosya|google|youtube|chrome|claude|telegram|masa|depo|egemen|ekran|bilgisayar|telefon|bu|şu|ora|bura|liste|tablo|sayfa|kağıt|grub)")


def mesaj_mi(m):
    """«Ahmet'e yaz geç kalacağım» → (kime, ne) ya da None. 2.6.32 (söz A25): yapay zekâ «söyledim» diyordu; bu ekran mesaj gönderemez."""
    x = _MESAJ.match(" ".join(str(m or "").split()))
    return None if not x or _MESAJ_DEGIL.match(x.group(1)) else (x.group(1), x.group(2).strip(" .\"«»"))


def telefon_isi_mi(m):
    no = {re.sub(r"[^\d+]", "", x) for x in _NUMARA.findall(m or "")}
    if len(no) != 1 or len(m) > 1500:
        return ""
    k = duz(_NUMARA.sub(" ", m))
    a = _TEL_ARA.search(k)
    return no.pop() if a and _TEL_KONUS.search(k[:a.start()] + " " + (a.group(0) if a.group(0) == "konus" else "") + " " + k[a.end():]) else ""


# 2.5.1 (24.12.2026 09:50): «Bilgisayarımın ekranını aç, … PIN kodu» bilgisayara iş olarak gitti, 1 dakikada bitmeyecek bir uğraş başladı ve PIN iş kaydına yazıldı.
# Windows kilit ekranına hiçbir program yazamaz (güvenli masaüstü); hemen söylenir, PIN hiçbir yere yazılmaz.
KILIT_CEVABI = ("Bilgisayarın kilidini ben açamam: Windows, kilit ekranında hiçbir programın yazmasına izin vermez. Moonlight ile bağlanıp PIN'inizi kendiniz girin. "
                "Bilgisayar kilitliyken de dosya, hesap, araştırma gibi işleri yaparım; yalnız ekranda pencere açamam. PIN'inizi bana yazmayın; bunu saklamadım.")
_SIR = r"(?:p[iı]n|şifre|parola)\w*"      # kucuk(): PIN → pın


def kilit_istegi(metin):
    t = kucuk(metin)
    if re.search(r"\b(telefon|tablet|dosya|pdf|excel|word|zip|site|hesab|wi-?fi|modem|nasıl|neden|hatırlat|kapı|program|uygulama)", t) or not re.search(r"\b(bilgisayar|pc\b|ekran|oturum|windows)", t):
        return False
    return bool(re.search(r"\bkili[dt]\w*\b.{0,25}\b(aç|kaldır|çöz)", t) or re.search(_SIR, t) and re.search(r"\b(aç|gir|yaz)(?!ık)", t))


def sir_gizle(metin):
    """PIN / şifre isteyen cümlede sayıyı ve «şifrem …» sözcüğünü örter."""
    m = re.sub(r"\d{4,}", "••••", metin)
    return re.sub(r"(?i)(%s(?:\s+kodu\w*)?\s*[:=]\s*)\S+" % _SIR, r"\1••••", m)


_UNUTTURMA = re.compile(r"\b(?:sakın\s+)?(?:bana\s+)?(?:unutturma(?:yın|yasın)?|unutmayayım|unutmayalım|unutmıyım|aklıma getir|aklımda olsun|haber et|haberin olsun|(?:beni )?dürt(?: beni)?|ses ver|seslen|unutup duruyorum|hep unutuyorum|kaçırmayayım|kaçırmayalım|geç kalmayayım|geç kalmayalım|uyandır|(?:toplantı|randevu)(?:yı|yu|m)? (?:koy|ekle|yaz|ayarla))\b")
_KALKMA = re.compile(r"\b(?:kalkmam|uyanmam|ayakta olmam) (?:lazım|gerek\w*|şart)\b|\b(?:kalkmalıyım|uyanmalıyım|beni kaldır(?:ır mısın)?|kaldır(?:ır mısın)? beni)\b")
_ZAMANLI = re.compile(r"\b(?:pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar|yarın|bugün|akşam|sabah|öğlen|öğleden|gece|öbür gün|haftaya|saat\w*|dakika\w*|ayın|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık|\d{1,2})\b")
_GUN_SOZ = re.compile(r"\b(?:pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar|yarın|bugün|öbür gün|haftaya)\b(?:\s+günü)?")
_AYIR = re.compile(r"\s*(?:[,;.]\s*(?:bir\s+de|bi\s+de|ayrıca|sonra|ve)?|\s(?:bir\s+de|bi\s+de|ayrıca|ve))\s+(?=(?:%s))" % _GUN_SOZ.pattern)


_SB = r"(?:on bir|on iki|bir|iki|üç|dörd|beş|altı|yedi|sekiz|dokuz|on)"
_DKS = r"(?:(?:on|yirmi|otuz|kırk|elli)(?: (?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|çeyrek|\d{1,2})"
_KALA = re.compile(r"\b(%s|\d{1,2})['’]?(?:[yn]?[ea])\s+(%s)\s+(?:dakika\s+)?(?:kala|var)\b" % (_SB, _DKS))
_GECE = re.compile(r"\b(%s|\d{1,2})['’]?(?:[yn]?[ıiuü])\s+(%s)\s+(?:dakika\s+)?geçe\b" % (_SB, _DKS))
_SAAT_DK = re.compile(r"\b((?:on|yirmi)(?: (?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|\d{1,2})\s+(otuz(?: beş)?|kırk(?: beş)?|elli(?: beş)?|yirmi(?: beş)?|on(?: beş)?)(?:['’]?(?:da|de|ta|te))\b(?!\s+(?:dakika|saat|gün))")


_AY_GUN = re.compile(r"\b((?:on|yirmi|otuz)(?: (?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz) (?=(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık))")
_GUNLU = r"\b(?:pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar|yarın|bugün|öbür gün|haftaya)\b"


_DEGIL = re.compile(r"\b(?:saat )?(?:%s|dört|\d{1,2}(?:[:.]\d\d)?)(?: buçuk)?['’]?(?:da|de|ta|te) değil,? (?=(?:saat )?(?:%s|dört|\d{1,2}))" % (_SB, _SB))      # «sekizde değil dokuzda»


def _sozsayi(x):
    x = x.strip().replace("dörd", "dört")
    if x == "çeyrek":
        return 15
    return int(x) if x.isdigit() else sum(_ONLAR.get(w, _BIRLER.get(w, 0)) for w in x.split())


def saat_sozu(t):
    """«altıya çeyrek kala», «yediyi on geçe», «on dokuz otuzda» → «5:45'te», «7:10'da», «19:30'da» (2.6.43; önce hepsi yapay zekâya kalıyor, 09:00 sanılıyordu)."""
    def kala(m):
        s, d = _sozsayi(m[1]), _sozsayi(m[2])
        return "%d:%02d'de" % ((s - 1) or 12, 60 - d) if 1 <= s <= 24 and 0 < d < 60 else m[0]
    def gece(m):
        s, d = _sozsayi(m[1]), _sozsayi(m[2])
        return "%d:%02d'de" % (s, d) if 1 <= s <= 24 and 0 < d < 60 else m[0]
    def saatdk(m):
        s, d = _sozsayi(m[1]), _sozsayi(m[2])
        return "%d:%02d'de" % (s, d) if s <= 23 and d < 60 else m[0]
    t = _AY_GUN.sub(lambda m: "%d " % _sozsayi(m[1]), t)      # «otuz bir aralıkta»
    y = _SAAT_DK.sub(saatdk, _GECE.sub(gece, _KALA.sub(kala, t)))
    if y != t and re.search(_GUNLU, t) and not re.search(r"\b(?:sabah\w*|gece\w*|akşam|öğle\w*|uyandır\w*)\b", t):      # «yarın üçe çeyrek kala» gece 02:45 değil, 14:45
        y = re.sub(r"\b([1-4]):(\d\d)'de", lambda m: m[0] if m[0] in t else "%d:%s'de" % (int(m[1]) + 12, m[2]), y)
    return y


def _hatirlat_sozu(ham):
    """«Salı dörtte dişçi var, unutturma» da hatırlatma isteğidir (2.6.26, yeni söz B08: bilgisayar işine çevrilmişti, telefon çalmayacaktı)."""
    t = kucuk(ham)
    m = _KALKMA.search(t)
    if m and not _HATIRLAT.search(t) and len(t) == len(ham) and re.search(r"\d|\bsaat\b", _sayi_degistir(saat_sozu(t))) and len(t.split()) <= 25:      # 2.6.41 (yeni söz Q07): «yarın altı buçukta kalkmam lazım»
        return ham[:m.start()] + "beni uyandır" + ham[m.end():]
    if re.search(r"\b(?:bilgisayar|pc|sunucu|ekran)\w*", t) and re.search(r"\buyandır\b", t):
        return ham
    if _HATIRLAT.search(t) or not _UNUTTURMA.search(t) or not _ZAMANLI.search(_sayi_degistir(t)) or len(t.split()) > 40:
        return ham
    m = _UNUTTURMA.search(t)
    if re.match(r"kaçır|geç kal", m.group(0)) and re.search(r"\?|\b(?:ne|nasıl|neden|niye|hangi|kaçta)\b|\bm[ıiuü](?:y\w+)?\b", t):      # «geç kalmayayım diye ne yapayım» sorudur
        return ham
    if re.match(r"toplantı|randevu", m.group(0)):      # «çarşamba üç buçukta toplantı koy»: konu kalır
        return ham[:m.start()] + ham[m.start():m.end()].split()[0] + " hatırlat" + ham[m.end():] if len(t) == len(ham) else t
    if m.group(0) == "uyandır" and len(t) == len(ham):
        return ham[:m.start()] + "beni uyandır" + ham[m.end():]
    return (ham[:m.start()] + "hatırlat" + ham[m.end():]) if len(t) == len(ham) else re.sub(_UNUTTURMA, "hatırlat", t)


def coklu_hatirlat(ham, simdi=None):
    """Bir cümlede iki ayrı günün hatırlatması → [niyet, niyet]. Birinden emin olunamazsa None: eski yoldan sorulur."""
    from . import anla
    t = kucuk(ham)
    if not _HATIRLAT.search(t) or re.search(r"\bher\b|\bkadar\b|\bhariç\b|\bdeğil\b|\byok\b|\bhatta\b|daha doğrusu", t):
        return None
    p = [x.strip(" ,.;") for x in _AYIR.split(t) if x.strip(" ,.;")]
    if not 2 <= len(p) <= 6 or any(len(_GUN_SOZ.findall(x)) != 1 for x in p):
        return None
    l = []
    for x in p:
        ic = re.sub(r"\s+", " ", _GUN_SOZ.sub(" ", _HATIRLAT.sub(" ", x))).strip()
        if len(ic.split()) < 1 or not re.search(r"[a-zçğıöşü]{3}", ic):
            return None
        n = niyet(x if _HATIRLAT.search(x) else x + " hatırlat", simdi)
        if n.get("tur") != "hatirlat" or not n.get("zaman") or n.get("tekrar") or n["metin"] == "Hatırlatma":
            return None
        n["saatsiz"] = not re.search(r"\d|\bsaat\b|\bsabah|\bakşam|\böğle|\bgece", _sayi_degistir(x))
        if anla.SUPHE.search(kucuk(n["metin"])) or len(x.split()) > 14 or not n["saatsiz"] and anla.supheli(n, x) not in ("", "cümlenin tamamı"):
            return None
        m_ = re.sub(r"^(?:de|da)\s+", "", n["metin"], flags=re.I)
        n["metin"] = {"i": "İ", "ı": "I"}.get(m_[:1], m_[:1].upper()) + m_[1:]
        l.append(n)
    return l


def niyet(metin, simdi=None):
    """Döner: {"tur": hatirlat|not|uyandir|uyut|hatirlatma_sil|not_sil|is|soru, ..., "degistirir": bool}"""
    ham = _hatirlat_sozu(" ".join(str(metin or "").split()))
    if _HATIRLAT.search(kucuk(ham)):
        k_ = _DEGIL.sub("", saat_sozu(kucuk(ham)))
        ham = k_ if k_ != kucuk(ham) else ham
    if _HATIRLAT.search(kucuk(ham)):      # «on beş dakikaya», «yarım saate kadar» = o kadar sonra
        ham = re.sub(r"(?i)\b((?:yarım|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|\d+)(?:\s+(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?)\s+(dakika|saat)(?:ya|a|e)(?:\s+kadar)?\b", r"\1 \2 sonra", ham)
    t = kucuk(ham).strip(" .!?")
    if not t:
        return {"tur": "bos"}
    c_ = coklu_hatirlat(ham, simdi)
    if c_:
        return {"tur": "hatirlat_coklu", "liste": c_, "metin": ham, "degistirir": False}
    m = re.search(r"https?://\S+", ham)      # 2.1: «şunun fiyatını takip et https://… (900 liraya inince haber ver)»
    if m and re.search(r"takip|takibe|fiyat.*(haber|izle|düş|in)|haber ver", t):
        h_ = re.search(r"(\d[\d.,]*)\s*(?:tl|lira|₺)?['’]?\w*\s*(?:altına|inince|düşünce|inerse|düşerse)", kucuk(ham.replace(m.group(0), " ")))
        return {"tur": "takip", "adres": m.group(0).rstrip(").,;»\"'"), "hedef": h_.group(1) if h_ else None, "degistirir": False}
    if kilit_istegi(ham):
        return {"tur": "kilit", "degistirir": False}
    if telefon_isi_mi(ham):
        return {"tur": "telefon", "metin": ham, "degistirir": False}
    me = mesaj_mi(ham)
    if me and not _HATIRLAT.search(t):
        return {"tur": "mesaj", "kime": me[0], "ne": me[1], "metin": ham, "degistirir": False}
    if _HSIL.search(t):
        return {"tur": "hatirlatma_sil", "degistirir": True}
    if re.search(r"^(?:egemen,? )?(?:senin |su an )?teftis\w*\b.{0,30}$", duz(ham).strip()) and re.search(r"\b(?:acik|kapali|calisiyor|ne durumda|durumu?|nasil|var)\b", duz(ham)):      # 2.5.9
        return {"tur": "teftis", "metin": ham, "degistirir": False}
    from . import farkinda
    f_ = farkinda.ne_soruyor(duz(ham))
    if f_:
        return {"tur": "farkinda", "ne": f_, "metin": ham, "degistirir": False}
    if _NSIL.search(t) and not _HATIRLAT.search(t):
        return {"tur": "not_sil", "degistirir": True}
    if not _HATIRLAT.search(t):
        td = duz(t)
        if _EKRAN_R.search(td) and _EKRAN_PC.search(td) and not _EKRAN_DEGIL.search(td):
            return {"tur": "pc_ekran", "metin": ham, "degistirir": False}
        if _NE_YAPIYOR.search(td) and (_hizli_mi(td) or ("",))[0] != "saglik":
            return {"tur": "pc_durum", "metin": ham, "degistirir": False}
        z = _hizli_mi(td)
        if z:
            return {"tur": "pc_hizli", "ne": z[0], "soz": z[1], "metin": ham, "degistirir": False}
    if _UYUT.search(t):
        return {"tur": "uyut", "degistirir": True}
    if _UYANDIR.search(t):
        return {"tur": "uyandir", "degistirir": False}
    m = _IS.search(t)
    if not m and _PROG_AC.search(t):
        return {"tur": "pc_is", "metin": ham, "degistirir": False}
    if not m and _PC_DE.search(t) and (_EYLEM.search(t) or _SITE_FIIL.search(t)) and not _PC_SORU.search(t) and not _HATIRLAT.search(t):
        return {"tur": "pc_is", "metin": ham, "degistirir": False}      # «bilgisayarımdan YouTube'u aç, Furkan yaz»
    if m:
        is_metin = ham[-len(m.group(1) or m.group(2)):].strip()
        return {"tur": "is", "metin": is_metin, "degistirir": True}
    if not m and _YAPIM.search(t) and not _KOD_ISTER.search(t) and not _HATIRLAT.search(t) and not _K_NOT.search(t):
        return {"tur": "pc_is", "metin": ham, "degistirir": False}
    if _HATIRLAT.search(t):
        ar = aralik_coz(t, simdi or datetime.now())
        if ar:
            icerik = _temiz_metin(ar[2]) or "Hatırlatma"
            return {"tur": "hatirlat", "zaman": ar[1], "tekrar": ar[0], "metin": {"i": "İ", "ı": "I"}.get(icerik[:1], icerik[:1].upper()) + icerik[1:], "bitis_soylendi": ar[3], "degistirir": False}
        tk, t_ = tekrar_coz(t)
        t_ = _saat_kume_temizle(t_)      # 2.5.2: «7 gibi, hatta 8'e, tam 8'e» kümesinin sonuncusu alınır
        simdi_ = simdi or datetime.now()
        g_, t_ = (None, t_) if tk is not None else tarih_coz(t_, simdi_)
        z, kalan = zaman_coz(t_, simdi_, False) if tk is None and not g_ else zaman_coz(t_, simdi_.replace(hour=0, minute=0), True)      # «her gün 7'de» sabahtır; geçtiyse yarından başlar
        if g_:
            z = datetime(g_.year, g_.month, g_.day, z.hour if z else 9, z.minute if z else 0)
            if z <= simdi_:
                z = None      # «bugün ayın 24'ü» ve saat geçmiş: sorulsun
        if tk is not None:
            z = z or datetime(simdi_.year, simdi_.month, simdi_.day, 9, 0)
            z = z.replace(year=simdi_.year, month=simdi_.month, day=simdi_.day)
            if isinstance(tk, str):
                from . import bildirim
                z = datetime.strptime(bildirim.sonraki((simdi_ - timedelta(days=40)).replace(hour=z.hour, minute=z.minute).strftime("%Y-%m-%d %H:%M"), tk, simdi_), "%Y-%m-%d %H:%M")
            while not isinstance(tk, str) and z.weekday() not in tk or z <= simdi_:
                z += timedelta(days=1)
        icerik = _temiz_metin(kalan)
        if not icerik or icerik in ("uyandır", "uyan"):
            icerik = "Uyanma vakti" if re.search(r"uyandır", t) else "Hatırlatma"
        icerik = {"i": "İ", "ı": "I"}.get(icerik[:1], icerik[:1].upper()) + icerik[1:]
        return {"tur": "hatirlat", "zaman": z.strftime("%Y-%m-%d %H:%M") if z else None, "tekrar": tk if isinstance(tk, str) else ",".join(map(str, tk)) if tk else None, "metin": icerik, "degistirir": False}
    m = _NOT.search(t)
    if m and m.group(2).strip():
        bas = len(ham) - len(m.group(2))
        return {"tur": "not", "metin": ham[bas:].strip(" :,"), "degistirir": False}
    m = _NOT2.search(t)
    if m and m.group(1).strip() and len(m.group(1)) > 2:
        return {"tur": "not", "metin": ham[:len(m.group(1))].strip(" :,"), "degistirir": False}
    return {"tur": "soru", "metin": ham, "degistirir": False}


# ------------------------------------------------------------------ bulut ayarı (Sunucu'daki FreeLLMAPI; anahtar yalnız dosyada, ekranda gösterilmez)
def _bulut_yol():
    return ayar.yol(ayar.KLASOR_SISTEM, "jarvis-bulut.json")


def bulut_ayar():
    v = {"etkin": True, "adres": "http://127.0.0.1:3001/v1", "model": "auto", "anahtar": ""}
    try:
        with open(_bulut_yol(), encoding="utf-8") as f:
            v.update(json.load(f))
    except (OSError, ValueError):
        pass
    return v


def bulut_ayar_yaz(etkin=None, adres=None, model=None, anahtar=None):
    v = bulut_ayar()
    if etkin is not None:
        v["etkin"] = bool(etkin)
    if adres:
        a = str(adres).strip().rstrip("/")
        if not re.match(r"^https?://[\w.\-:\[\]]+(/[\w.\-/]*)?$", a):
            raise Hata("Adres geçersiz (örnek: http://127.0.0.1:3001/v1).")
        v["adres"] = a
    if model:
        v["model"] = str(model).strip()[:100]
    if anahtar is not None and str(anahtar).strip():
        v["anahtar"] = str(anahtar).strip()[:400]
    p = _bulut_yol()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    gec = p + ".yeni"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False)
    os.replace(gec, p)
    return bulut_gorunur()


def bulut_gorunur():
    v = bulut_ayar()
    return {"etkin": v["etkin"], "adres": v["adres"], "model": v["model"], "anahtar_var": bool(v.get("anahtar"))}


_BULUT_DURUM = {"zaman": 0.0, "acik": False, "hata": ""}


def bulut_acik_mi(tazele=False):
    v = bulut_ayar()
    if not v["etkin"]:
        return False
    if not tazele and time.time() - _BULUT_DURUM["zaman"] < 60:
        return _BULUT_DURUM["acik"]
    try:
        r = urllib.request.Request(v["adres"].rstrip("/") + "/models", headers=_bas(v))
        with urllib.request.urlopen(r, timeout=3) as c:
            c.read(200)
        _BULUT_DURUM.update(zaman=time.time(), acik=True, hata="")
    except Exception as h:      # noqa: BLE001
        _BULUT_DURUM.update(zaman=time.time(), acik=False, hata=str(h)[:200])
    return _BULUT_DURUM["acik"]


def _bas(v):
    b = {"Content-Type": "application/json"}
    if v.get("anahtar"):
        b["Authorization"] = "Bearer " + v["anahtar"]
    return b


SISTEM = ("Sen Egemen'sin: Furkan Bilgin'in kişisel asistanı. Konuştuğun kişi Furkan Bilgin'in kendisidir; ondan üçüncü kişi gibi söz etme. Her zaman Türkçe, kısa ve net cevap ver (en çok 5–6 cümle; cevap sesli de okunuyor). "
          "Bilmediğin şeyi uydurma; emin değilsen «emin değilim» de. Liste gerekiyorsa en çok 5 madde. Kullanıcıya «siz» diye konuş; hiçbir hitap sözü kullanma. Yalnız Türkçe yaz, araya yabancı kelime karıştırma. "
          "Bugünün tarihi: %s.")
# Yalnız sohbette: ekrandaki yazıyla çalışan yol (ekran.py) bunu almaz; ekrandaki bir yazı iş açtıramaz.
SISTEM_SOHBET = (SISTEM.replace(" Bugünün tarihi: %s.", "") + "\nELİNDEKİ İMKÂNLAR: Asıl bilgisayardaki ekip senin elin kolundur: internette arar ve sayfa okur, tarayıcı kullanır, Word / Excel / PDF / sunum / resim / program hazırlar, dosyalarla çalışır. "
          "Kullanıcı bir şey YAPMANI isterse ya da cevap güncel bilgi istiyorsa (haber, hava, fiyat, kur, maç, yeni ürün, «araştır», «bul») «yapamam», «erişemiyorum» DEME ve uydurma: "
          "yalnız tek satır yaz, başka hiçbir şey ekleme: [[IS]] işin tam ve anlaşılır açıklaması. İş yapılınca sonucu kullanıcıya kendiliğinden gelir. "
          "Bildiğin, sohbetle cevaplanacak sorularda [[IS]] kullanma, doğrudan cevap ver. "
          "Telefonun içinde bir şey isterse (uygulama açma, mesaj yazma, ekrana dokunma): ekranın kenarındaki MAVİ HALKAYA dokunup 🎤 ile söylemesinin yeterli olduğunu tek cümleyle belirt; sesli konuşma da oradan yapılır (bu sohbet ekranı telefonun ekranını görmez, o panel görür). "
          "Kullanıcının bildiğini ona anlatma, uzatma, «başka nasıl yardımcı olabilirim» gibi boş söz ekleme. "
          "Önceki cevaplarında «yapamam» dediysen yanlıştı. "
          "Bugünün tarihi: %s.")

# ---- 2.4.4: sohbet artık iş de yaptırır (işletme sahibi 23.12.2026: «sanırım çok büyük bir şey eksik»)
_IS_ISARET = re.compile(r"\[\[\s*[İIiı][ŞSşs]\s*\]\]\s*[:\-–]?\s*(.+)", re.S)
_YAPAMAM = re.compile(r"(?i)(eriş(emiyorum|emem|imim yok)|(aç|yap|ara|indir|oluştur|hazırla)(y?a|y?e)?m(am|em|ıyorum|iyorum)\b|internete (bağlı değil|bağlanam|çıkam)|güncel (bilgi|veri)\w* (yok|sahip değil|ulaşam))")
_EYLEM = re.compile(r"\b(araştır|arat|arar|ara\b|bul|hazırla|oluştur|yap\b|yapar|yaz\b|yazar|çiz|indir|karşılaştır|listele|aç\b|açar|açıp|haber|hava|fiyat|kur\b|kaç para)", re.I)
_SITE = [(re.compile(r"\byou\s?tube\w*(?:['’]?\w+)?"), "YouTube", "https://www.youtube.com/results?search_query=", "https://www.youtube.com/"),
         (re.compile(r"\bgoogle\s+(?:harita|maps)\w*(?:['’]?\w+)?|\bharita(?:da|lar|larda|yı|dan)?\b"), "Harita", "https://www.google.com/maps/search/?api=1&query=", "https://www.google.com/maps"),
         (re.compile(r"\bgoogle\w*(?:['’]?\w+)?"), "Google", "https://www.google.com/search?q=", "https://www.google.com/")]
_SITE_FIIL = re.compile(r"\b(aç|açar|açıp|açıver|ara|arar|arat|aratır|aratıp|arayıp|bul|bulur|yaz|yazar|yazıp|yazıver|gir|girip|git|gidip|göster|oynat|izlet|çal)\b")
_SITE_DOLGU = re.compile(r"\b(aç|açar|açıp|açıver|ara|arar|arat|aratır|aratıp|arayıp|bul|bulur|yaz|yazar|yazıp|yazıver|gir|girip|git|gidip|göster|gösterir|oynat|oynatır|izlet|çal|çalar|mısın|misin|musun|müsün|bana|benim|bizim|için|lütfen|şimdi|"
                         r"hemen|orada|oradan|arama|yerine|kısmına|kutusuna|ve|sonra|diye|kelimesini|adını|telefonumdan|telefondan|telefonda|telefonumda|bilgisayardan|bilgisayarda|bunu|becerebilir|yapabilir|şunu|bir)\b")


_HITAP = re.compile(r"(?i)(?:(?<=[.!?:\n])\s*|^\s*|,\s*|\s+)(?:abi(?:cim|ciğim|m)?|abla|kardeşim|hocam|dostum|patron|reis)(?=\s*[,.!?:;\n]|\s*$)")


def hitapsiz(cevap, soru=""):
    """2.4.8: istemde «kullanma» denmesine rağmen iki cevapta «abi» geçti (gece denemesi, 24.12.2026). Yalnız hitap olarak duran söz atılır."""
    if not cevap or re.search(r"(?i)cevap yaz|mesaj|mektup|yazar m[ıi]s[ıi]n", soru or ""):      # başkasına yazılacak metindeki «Ahmet abi» kalır
        return cevap
    y = re.sub(r"[ \t]+([,.!?;:])", r"\1", _HITAP.sub("", cevap)).strip()
    y = re.sub(r"^[,;:\s]+", "", y)
    return (y[:1].replace("i", "İ").upper() + y[1:]) if y and cevap.strip()[:1].isupper() else y or cevap


def durum_sozu():
    """2.4.6: beyin nerede olduğunu bilsin (24.12.2026: Asıl bilgisayarın üstünde çalışırken «bilgisayarına bağlanma imkânım yok» demişti)."""
    p = _pc_durum()
    if not p["var"]:
        return ""
    if not p["cevrimici"]:
        return " ŞU ANKİ DURUM: Asıl bilgisayar kapalı ya da uykuda; orada iş ancak açılınca yapılır."
    return (" ŞU ANKİ DURUM: Kullanıcının «Asıl bilgisayar»ı AÇIK ve bağlı; sen şu an onun üzerinde çalışıyorsun. «Bilgisayarım», «bağlı olduğun bilgisayar» dediği odur. "
            "Orada tarayıcı açabilir, program çalıştırabilir, dosya hazırlayabilirsin; «bilgisayara erişemiyorum» ya da «kapalı» DEME.")


_GUN = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


_OZ_KONU = {      # 2.6.28 (yeni söz D02): «kontaktör cızırdıyor, ses yapıyor» sorusuna klavye mikrofonunu anlattı. Kendi parçalarının bilgisi yalnız konu oysa verilir.
    "arama": re.compile(r"\b(?:ara(?:r\w*|yip|yabil\w*|yacak\w*|ma\w*)?|telefon (?:et|ac)\w*|kart\w*|konus\w*)\b"),
    "mesaj": re.compile(r"\b(?:yaz(?:ar\w*|iver|abil\w*)?|mesaj\w*|whatsapp\w*|sms|gonder\w*|haber ver\w*|soyle(?:yiver|r misin)?)\b"),
    "surum": re.compile(r"\b(?:guncel\w*|surum\w*|klavye\w*|mikrofon\w*|yaziya|yaziyor\w*|konusarak|konusup|konusun|baglaniyor\w*|dinli\w*|ses tani\w*|internetsiz|cevrimdisi|internet yok\w*|dugme\w*|uygulama\w*|yukle\w*|egemen\w*)\b"),
    "video": re.compile(r"\b(?:video\w*|film\w*|sahne\w*|canli\w*|kukla\w*|oynat\w*|animasyon\w*|slayt\w*|izle\w*|resim\w*|insanlar\w*|model\w*)\b"),
    "linux": re.compile(r"\b(?:lin[uai][kxsg]\w*|masaustu\w*|isletim\w*|terminal\w*|ubuntu\w*|sanal\w*|kurul\w*|hazir\w*)\b")}


def _oz_gerek(ad, soru):
    return soru is None or bool(_OZ_KONU[ad].search(duz(soru)))


def oz_bilgi(telefon=None, soru=None):
    """2.4.8: yapay zekâ kendi sisteminin farkında olsun (24.12.2026: «daha ekranda ne olduğunu, ne yaptığını bile bilmiyor»).
    İçinde iş adları ve hatırlatmalar var: YALNIZ Asıl bilgisayardaki modele gider, buluta gitmez. Her parça ayrı korunur; biri okunamazsa cevap yine verilir."""
    from . import ekip as EP
    l = ["Şu an: %s %s." % (_GUN[time.localtime().tm_wday], time.strftime("%d.%m.%Y, saat %H:%M"))]

    def dene(f):
        try:
            v = f()
            l.extend(v if isinstance(v, list) else [v] if v else [])
        except Exception:      # noqa: BLE001
            pass

    def isler():
        d = EP.simdi_ne()
        y = ["Şu an yaptığın iş: " + ("«%s» — %d dakikadır, %s%s." % (d["is"]["metin"], d["is"]["dk"], d["is"]["adim"], " (kendi denemen; kullanıcı iş verirse bırakırsın)" if d["is"]["deneme"] else "") if d["is"] else "yok, boşsun."),
             "Sıradaki işler: " + (", ".join("«%s»" % x for x in d["sira"][:3]) + (" ve %d iş daha" % (len(d["sira"]) - 3) if len(d["sira"]) > 3 else "") + "." if d["sira"] else "yok.")]
        ad = {"dogrulandi": "bitti, denendi", "teslim": "bitti", "cevap": "bitti", "kabul": "bitti", "dogrulanamadi": "bitti, bakılmalı", "basarisiz": "OLMADI", "danisma": "tam olmadı", "iptal": "durduruldu"}
        r = vt.oku("SELECT id, metin, durum, guncelleme FROM ekip_is WHERE tur != 'sohbet' AND durum IN ('dogrulandi', 'teslim', 'cevap', 'kabul', 'dogrulanamadi', 'basarisiz', 'danisma') AND COALESCE(kim, '') NOT LIKE ? ORDER BY guncelleme DESC LIMIT 12", "Gece denemesi%")      # 2.6.17: deneme işi kullanıcıya «yaptım» diye anlatılmaz
        from .farkinda import kaldirildi
        b = []
        for x in [x for x in r if not kaldirildi(x["metin"])][:5]:
            f = [q["ad"] for q in EP.dosyalar(x["id"])][:4]
            b.append("%s «%s» %s%s" % (str(x["guncelleme"])[5:16], gizli.sir_ort(re.sub(r"\s+", " ", x["metin"]))[:70], ad.get(x["durum"], x["durum"]), " (dosyalar: %s)" % ", ".join(f) if f else ""))
        return y + (["Son bitirdiğin işler: " + "; ".join(b) + "."] if b else [])

    def yer():
        i = (EP.durum().get("isciler") or [{}])[0]
        b = i.get("bilgi") or {}
        return "Neredesin: beynin «%s»da çalışıyor (%s, model %s, ekip sürümü %s); notlar, hatırlatmalar ve dosyalar Sunucu'daki Bilgin Depo'da (sürüm %s)." % (
            i.get("ad") or "Asıl bilgisayar", b.get("ekran_karti") or "ekran kartı bilinmiyor", b.get("model") or "?", i.get("surum") or "?", ayar.SURUM)

    def hat():
        r = vt.oku("SELECT metin, zaman FROM hatirlatma WHERE durum = 'bekliyor' ORDER BY zaman LIMIT 4")
        return "Kurulu hatırlatmalar: " + (", ".join("%s %s" % (str(x["zaman"])[5:16], x["metin"][:50]) for x in r) + "." if r else "yok.")

    def notl():
        r = vt.oku("SELECT baslik FROM not_ WHERE silindi IS NULL ORDER BY id DESC LIMIT 4")
        n = vt.tek("SELECT COUNT(*) AS s FROM not_ WHERE silindi IS NULL")["s"]
        return "Notlar: %d not var%s." % (n, "; en yenileri: " + ", ".join("«%s»" % x["baslik"][:40] for x in r) if r else "")

    def tel():
        t = telefon if isinstance(telefon, dict) else {}
        s_ = [x for x in ("pil yüzde %d%s" % (int(t["pil"]), ", şarjda" if t.get("sarj") else "") if str(t.get("pil", "")).isdigit() else "", "Egemen uygulaması sürüm %s" % str(t["surum"])[:20] if t.get("surum") else "", str(t.get("ag") or "")[:20]) if x]
        return "Kullanıcının telefonu: " + ", ".join(s_) + "." if s_ else ""
    for f in (isler, yer, hat, notl, tel):
        with vt.ana():
            dene(f)
    l.append("Yapabildiklerin: telefonda uygulama açma, düğmeye basma, yazı yazma, arama, ekranı okuma, not alma, hatırlatma (bir kez, her gün, haftanın günleri, ayın günü); bilgisayarda site ve program açma, ekranının resmini gösterme, sesini ayarlama, internette araştırma, "
             "program / internet sayfası / telefon uygulaması yazma, Excel, Word, PDF, sunum, resim, ses, video, devre çizimi, 3 boyutlu parça, plan ve vardiya hazırlama; komutları kendin çalıştırırsın, kullanıcıya komut yazdırmazsın. Anayasa ve günlük hayatta gereken kanunların resmî metni elinde (Araçlar → Kanunlar): hak sorusunda madde sana verilir, ezberden kanun söylemezsin.")
    def kopru():
        o = ((EP.durum().get("isciler") or [{}])[0].get("bilgi") or {}).get("ozellik") or {}
        return "Telefonla konuşma: «Ahmet'i ara, yarın gelemeyeceğimi söyle» denirse kişiyi arar, yapay zekâ olduğunu söyleyip onun adına konuşur, sonucu yazarsın. " + \
            ("Bunun kartı bilgisayara takılı." if o.get("kopru") else "Bunun için bilgisayara küçük bir ESP32 kartı takılması gerekiyor; şu an takılı değil, bu yüzden henüz yapamazsın. «Ahmet'i ara» derse yalnız aramayı başlatırsın.")
    def mesaj():      # 2.6.25 (ham söz A25): «Ahmet'e yaz geç kalacağım» sözünde arama kartını engel sandı, kime yazılacağını da söylemedi
        return ("Mesaj yazma («Ahmet'e yaz, geç kalacağım») telefonla konuşma kartıyla İLGİLİ DEĞİLDİR, kartı hiç söyleme: bunu telefondaki Egemen yapar. Cevabında KİME ve NE yazılacağını söyle, aynı cümleyi mavi halkadan 🎤 ile söylemesinin yettiğini, göndermeden önce soracağını ekle.")
    if _oz_gerek("mesaj", soru):
        dene(mesaj)
    if _oz_gerek("arama", soru):
        with vt.ana():
            dene(kopru)
    def surumler():      # 2.6.8 (gerçek sözle denemede: «otomatik güncellemiyor muydu» → «hangi programdan söz ediyorsunuz»)
        i_ = (EP.durum().get("isciler") or [{}])[0]
        return ("Güncellemen: sunucudaki parçan %s, bilgisayardaki parçan %s; ikisi de yeni sürümü kendiliğinden kurar, kullanıcı bir şey yapmaz. Telefon uygulaması 1.0.17'den sonra ekran kapalıyken, Wi-Fi'de kendiliğinden güncellenir; daha eskisi son kez dokunuş ister. Telefondaki sürümü buradan göremezsin. "
            "Kullanıcı telefonda kendisi güncellemek isterse yolu: ekranın kenarındaki yuvarlak Egemen düğmesi → Ayarlar → «Uygulama sürümü» → Güncelle (düğme yoksa «Yeni sürüm var mı, bak»); 1.0.19'dan sonra Egemen → Ayarlar'ın en üstünde de «Güncelle» var. Başka yer söyleme. "
            "Klavyede konuşarak yazma: klavye açılınca üstünde küçük mikrofon çıkar, basıp konuşulur, yeniden basınca biter; hazır ve kullanıcının telefonunda çalıştı (25.12.2026). Dinleme ve yazıya dökme kodunun çoğunu sen yazdın, düğmesini ve uygulamaya yerleştirmesini Claude yaptı; tek başına yaptığını söyleme. «Mikrofonu yapmadın mı» denirse: yapıldı, Egemen'in içinde; bunun için YENİ İŞ AÇMA, denemesini iste, çalışmıyorsa ne gördüğünü sor. Ayrı kurulan eski «Egemen Yaz» uygulaması bırakıldı, onu anma. «Bağlanıyorum, konuşun» yazısı: sesi yazıya bilgisayar çeviriyor, telefon ona bağlanırken konuşmaya başlanabilir, söz kaybolmaz. Bu yazma ŞU AN internet ister; internetsiz de aynı kalitede yazması istendi, sırada, daha yapılmadı. İnternetsiz çalışmazsa «kaliteden ödün vermeden önce ölçülecek» de, yeni bir düzen uydurma.") % (ayar.SURUM, i_.get("surum") or "bilinmiyor")
    if _oz_gerek("surum", soru):
        dene(surumler)
    def video():      # 2.6.22 (ham söz A30): «video modeli bende kurulu değil» dedi; kuruluydu
        o = ((EP.durum().get("isciler") or [{}])[0].get("bilgi") or {}).get("ozellik") or {}
        return "Video: gerçek hareketli video modeli bilgisayarda " + ("KURULU; yürüyen, konuşan insanlı, Türkçe sesli kısa filmi internete ve ücretli hizmete gerek kalmadan yaparsın. «Bende yok» deme; istenirse işe başla." if o.get("film") else "daha kurulu değil.")
    if _oz_gerek("video", soru):
        dene(video)
    def linux():      # 2.6.19: kaldırılmış eski denemeyi «çalışıyor» diye anlatıyordu
        from . import linux_masa as LM
        d = LM.durum()
        return "Linux masaüstü (gerçek Linux; bilgisayarda çalışır, Egemen'in içinden Yapılanlar → «Linux masaüstü» ile açılır): " + (
            "hazır, açılıyor." if d["hazir"] else "daha hazır değil" + (" (%s)" % d["metin"] if d["metin"] else "") + ".") + " Daha önceki, tarayıcı içindeki yazı ekranı denemesi kaldırıldı; ondan var gibi söz etme."
    if _oz_gerek("linux", soru):
        dene(linux)
    l.append("Kullanıcı çoğu zaman KONUŞARAK yazar; ses tanıma bazı sözleri sesçe benzeyen başka sözle yazar. Bir söz cümleye uymuyorsa sesçe benzeyen ve konuya uyan sözü düşün: tek uyan varsa onu anla ve ne anladığını söyle, sözün kendisini konu yapma. "
             "Onun sözlerinde sık çıkan yazım yanlışları (gerçek sözlerinden; düz anlamı cümleye uymuyorsa sağdakini anla): gözlük → gözcü (işlerini izleyip yanlış yola gideni durduran parçan), cloud → Claude, linus → Linux, pozisyon → işlev / seçenek, eklenti → özellik, dur → durma. Emin değilsen iş açma, «… mi demek istediniz» diye sor. "
             "«Neyse», «boş ver», «unuttum» dediği bölümden vazgeçmiştir: ona cevap verme, hatırlatma önerme, yalnız kalan isteği ele al. "
             "İstediği makine, parça ya da eşya sana yabancı gelirse «tanımıyorum» deme, ses yanlışı da sanma: adı ne iş yaptığını söyler; adından ne yaptığını tek cümleyle söyle, ölçü gibi eksikleri makul seçip [[IS]] ile çizime başla. "
             "Kendi uğraştığı konular (25.12.2026'da söyledi): robot kol, asenkron motor, jilet atma ve dizme makinesi, kazan, elektrik panosu, iç ve dış tasarım, zihin geliştirme. Yalnız SÖZDE GEÇEN kelime bunlardan birine uyuyorsa onu düşün; geçmiyorsa bu konuları açma. Zihni açılsın diye soru isterse tek kısa bilmece / mantık sorusu sor, cevabını söyleme, iş sorma. "
             "Kullanıcı söylemedikçe konuyu fırına bağlama: sen onun kişisel sistemisin; istediği şey birkaç anlama geliyorsa hangisini anladığını bir cümleyle söyle. "
             "Bir cümlede iki istek varsa ikisini de cevapla. Hangi iş olduğu belli olmayan «şu işi yap» sözünde uydurma, tek cümleyle hangi iş olduğunu sor. «Bu model» denip başka bir ürün geçmiyorsa senin modelindir; araştırılması istenirse [[IS]] ile işe çevir.")
    l.append("Kimin yaptığı sorulursa: yalnız «Son bitirdiğin işler»de ya da burada senin yaptığın yazan şeyi üstlen; yazmıyorsa «bunu ben mi yaptım, bilmiyorum» de. "
             "Sözdeki «bu, şu, o» konuşmada geçmiyorsa önce kendi durumuna bak (modelin, sürümün, son işin): uyan tek şey varsa onu anla ve ne anladığını söyle; yoksa kısaca sor.")
    l.append("Yapmadıkların: şifre ve banka ekranına dokunmazsın, para harcamazsın, gönderme ve silmeden önce sorarsın; bilgisayar kapalıyken bu işleri yapamazsın. Yaptığın dosyalar Depo → Asistan'da işin altında durur; «yaptığın X'i aç», «dün gece neler yaptın», «dur», «devam et» denebilir.")
    from . import tercih as TR
    try:
        kalici = TR.istem()
    except Exception:      # noqa: BLE001
        kalici = ""
    return ("\n" + kalici if kalici else "") + "\nKENDİ DURUMUN (kesin ve güncel bilgidir; kendinle, işlerinle, saatle ilgili soruyu buradan cevapla, «bilgim yok» deme; sorulmadan sayıp dökme; burada olmayanı uydurma):\n- " + "\n- ".join(l)


def _surum_en_az(*v):
    from . import ekip as EP
    i = (EP.durum().get("isciler") or [{}])[0]
    return bool(i.get("cevrimici")) and [int(x) for x in re.findall(r"\d+", str(i.get("surum") or "0"))[:3]] >= list(v)


def pc_ne_yapiyor(kim):
    """«Bilgisayarım şu an ne yapıyor?» — kayıtlardan, yapay zekâsız ve hemen."""
    from . import ekip as EP
    p = _pc_durum()
    if not p["var"]:
        return "Asıl bilgisayar Depo'ya bağlı değil."
    d, c = EP.simdi_ne(), []
    if not p["cevrimici"]:
        c.append("Bilgisayar kapalı ya da uykuda.")
    elif d["is"]:
        i = d["is"]
        c.append("Bilgisayar şu an %s: «%s». %s, şimdi %s." % ("kendini deniyor" if i["deneme"] else "çalışıyor", i["metin"], "Yeni başladı" if i["dk"] < 1 else "%d dakikadır sürüyor" % i["dk"], i["adim"]))
    else:
        c.append("Bilgisayar açık, şu an boş; iş bekliyor.")
    if d["sira"]:
        c.append("Sırada %d iş var%s." % (len(d["sira"]), ", ilki «%s»" % d["sira"][0] if len(d["sira"]) < 20 else ""))
    if d["son"] and not (d["is"] and d["son"]["dk"] > 120):
        c.append("En son «%s»: %s (%s)." % (d["son"]["metin"], d["son"]["durum"], "az önce" if d["son"]["dk"] < 2 else "%d dakika önce" % d["son"]["dk"] if d["son"]["dk"] < 90 else "%d saat önce" % round(d["son"]["dk"] / 60)))
    if _surum_en_az(2, 5, 6):
        x = EP.hizli({"soru": "açık pencereler", "hizli": "pencereler"}, kim, 4)
        if x and x["durum"] == "cevap" and (x.get("sonuc") or "").strip():
            c.append(x["sonuc"].strip())
    return " ".join(c)


def pc_ekran(kim):
    """Bilgisayarın o anki ekranı; süren işi beklemez. Döner: (söz, iş no ya da None). Resim yalnız Depo'da, bir gün sonra silinir; buluta gitmez."""
    from . import ekip as EP
    p = _pc_durum()
    if not p["cevrimici"]:
        return ("Bilgisayar kapalı ya da uykuda; ekranını gösteremem. «Bilgisayarı uyandır» diyebilirsiniz." if p["var"] else "Asıl bilgisayar Depo'ya bağlı değil."), None
    if not _surum_en_az(2, 5, 6):
        return "Ekranın resmini göndermek için bilgisayardaki ekibin yeni sürümü (2.5.6) kurulmalı. " + pc_ne_yapiyor(kim), None
    x = EP.hizli({"soru": "ekranın resmi", "hizli": "ekran"}, kim)
    if not x:
        return "Bilgisayar 20 saniyede cevap vermedi. " + pc_ne_yapiyor(kim), None
    EP.eski_ekranlari_sil()
    return (x.get("sonuc") or "").strip() or "Bilgisayarın ekranı.", x["id"] if x["durum"] == "cevap" and EP.dosyalar(x["id"]) else None


def pc_hizli(n, kim):
    from . import ekip as EP
    if not _pc_durum()["cevrimici"]:
        return "Bilgisayar kapalı ya da uykuda. «Bilgisayarı uyandır» diyebilirsiniz."
    if not _surum_en_az(2, 5, 6):
        return "Bunun için bilgisayardaki ekibin yeni sürümü (2.5.6) kurulmalı."
    if (n["ne"] == "saglik" or n["ne"].startswith("klasor:")) and not _surum_en_az(2, 5, 7):
        return "Bunun için bilgisayardaki ekibin yeni sürümü (2.5.7) kurulmalı."
    x = EP.hizli({"soru": n["metin"], "hizli": n["ne"]}, kim)
    return "Bilgisayar cevap vermedi." if not x else (n["soz"] or x.get("sonuc")) if x["durum"] == "cevap" else (x.get("sonuc") or "Yapılamadı.")


_DOLGU = re.compile(r"\b(?:onu|bunu|sunu|o|bu|su|bir|bi|de|da|ki|ya|iste|hadi|haydi|hemen|simdi|lutfen|tamam|yok|hayir|ben|sen|bana|benim|senin|kendin|oradan|buradan|ordan|burdan|orada|burada|demiyorum|diyorum|dedim|istiyorum|soyluyorum|"
                    r"yap\w*|et\w*|hallet\w*|bilgisayar\w*|bilgisayarda\w*|pc\w*|telefon\w*|artik|sana|once|az|daha|yine|oyle|boyle|degil|kardesim|abi|kanka|gel|git|bak|"
                    r"is|isi|isini|isimi|ama|sakin|guzelce|guzel|adam\s+akilli|duzgunce|duzgun|temiz|ha|hee|sey|seyi|seyleri|bozma\w*|silme\w*|dokunma\w*|dikkat\w*|iyice|olmadi|olmamis|begenmedim|begenmiyorum|bastan|sifirdan|kotu|sacma|berbat|hic|valla|yahu)\b")


def konusuz(metin):
    """«Onu demiyorum, sen bilgisayardan yap» — neyin yapılacağı sözde hiç geçmiyor (ham söz A06: uydurma işe başlıyordu)."""
    return not re.sub(r"[\W\d_]+", "", _DOLGU.sub(" ", duz(metin)))


def konusuz_cevap(metin, oturum):
    g = [x["content"] for x in gecmis_mesajlar(oturum) if x["role"] == "user" and x["content"].strip() != str(metin).strip() and not konusuz(x["content"])] if oturum else []
    from .farkinda import _kisa
    if re.search(r"\b(?:olmadi|olmamis|begenme\w*|begenmi\w*|bastan|sifirdan|kotu|berbat)\b", duz(metin)):
        return ("«%s» işini mi beğenmediniz? Neresi olmamış, bir cümleyle söyleyin; ona göre baştan yapayım." % _kisa(g[-1], 70)) if g else "Hangi işi beğenmediniz, neresi olmamış? Bir cümleyle söyleyin, ona göre baştan yapayım."
    return "Az önceki «%s» işini mi bilgisayardan yapayım, başka bir şeyi mi?" % _kisa(g[-1], 70) if g else "Hangi işi yapayım? Bir cümleyle söyleyin, hemen başlayayım."


def pc_isi(metin, oturum, kim, sesli=False):
    """Asıl bilgisayarda yapılacak iş. Yalnız bir site / arama açılacaksa ekip işine gerek yok: bilgisayar adresi hemen açar."""
    from . import ekip as EP
    if konusuz(metin):
        return _cevap(oturum, konusuz_cevap(metin, oturum), "komut", sesli)
    t = kucuk(metin)
    m = _YAPIM.search(t)
    if m and len(re.findall(r"\w+", re.sub(r"\b(bana|bir|şu|bi|lütfen|hemen|diyorum|istiyorum|sen)\b", " ", t))) <= 2:
        return _cevap(oturum, "Ne işe yarasın? Bir cümleyle söyleyin (örneğin «un stoğunu takip eden uygulama yap»), gerisini ben yaparım.", "komut", sesli)
    c_ = [x for x in re.split(r"(?<=[.!?])\s+", t) if any(r[0].search(x) for r in _SITE) or _SITE_FIIL.search(x)]      # «yanlış yerdesin», «öyle değil» gibi cümleler aranacak söz sanılmasın
    sade = re.sub(r"\b(ben\s+)?(sana\s+)?(diyorum|dedim|istiyorum|yapıyorum|söylüyorum)( ki)?\b|\btarayıcı(yı|dan|da|ya)?\b", " ", _PC_DE.sub(" ", " ".join(c_)))
    s, i = site_bul(sade), (EP.durum().get("isciler") or [{}])[0]
    if s and i.get("cevrimici") and len(s[1].split()) <= 6 and not re.search(r"\b(ilk|sonuç\w*|indir|kaydet|yorum|oynat|izle|listele|sonra)\b", t) and [int(x) for x in re.findall(r"\d+", str(i.get("surum") or "0"))[:3]] >= [2, 5, 5]:
        ham = {kucuk(w.strip(",.;:!?«»\"'")): w.strip(",.;:!?«»\"'") for w in str(metin).split()}
        iid = EP.is_ekle(json.dumps({"soru": metin, "ac": {"ad": s[0], "aranan": " ".join(ham.get(w, w) for w in s[1].split()), "adres": s[2]}}, ensure_ascii=False), "sohbet", kim)
        t0 = time.time()
        while time.time() - t0 < 20:
            x = EP.is_al(iid)
            if x["durum"] in EP.BITMIS:
                return _cevap(oturum, (x.get("sonuc") or "Açıldı.").strip(), "pc", sesli)
            time.sleep(.12)
    if not s and _AC_KISA.search(t) and _surum_en_az(2, 5, 9):      # Başlat menüsündeki program: tanınmazsa her zamanki yol
        x = EP.hizli({"soru": metin, "hizli": "program", "istek": str(metin)[:160]}, kim)
        if x and (x["durum"] == "cevap" or not (x.get("sonuc") or "").startswith("Bunu tanımıyorum")):
            return _cevap(oturum, (x.get("sonuc") or "Yapılamadı.").strip(), "pc", sesli)
    iid, soz = _is_ver(metin, metin, _kimden(kim), oturum)      # 2.6.7: iş bu konuşmaya bağlanır. Eskiden «sonucu buraya yazacağım» deyip yazmıyordu; soru da soramıyor, «olmadı bu» sözü de işi bulamıyordu
    mid = mesaj_yaz(oturum, "jarvis", soz, "bekliyor", is_id=iid, sesli=sesli)
    return {"cevap": soz, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "pc_cevrimici": bool(i.get("cevrimici")), "is_verildi": True}


def site_bul(metin):
    """(site adı, aranan, adres) ya da None."""
    import urllib.parse
    s = site_ac(metin)
    if not s:
        return None
    adres = s.rsplit("\n", 1)[1]
    m = re.search(r"«(.*?)» araması", s)
    return s.split("'")[0].split(" hazır")[0], m.group(1) if m else "", adres if adres.startswith("https://") else "https://" + urllib.parse.quote(adres)


def site_ac(metin):
    """«YouTube'u açıp Furkan yazar mısın?» → dokununca açılan adres (telefonda YouTube uygulaması açılır). Uymuyorsa None. Yapay zekâ gerekmez."""
    import urllib.parse
    t = kucuk(" ".join(str(metin or "").split()))
    for rx, ad, ara, ana in _SITE:
        m = rx.search(t)
        if not m:
            continue
        if not _SITE_FIIL.search(t) or len(t) > 160 or re.search(r"\b(nasıl|neden|niye|nedir|kim|özetle|araştır|indir|karşılaştır|rapor)\b", t):
            return None
        kalan = rx.sub(" ", t)
        kalan = re.sub(r"['’]\w+", "", _SITE_DOLGU.sub(" ", kalan))
        kalan = re.sub(r"[\s,.;:!?«»\"]+", " ", kalan).strip()
        if kalan:      # yazıldığı gibi (büyük harfler) geri alınır
            ham = {kucuk(w.strip(",.;:!?«»\"'")): w.strip(",.;:!?«»\"'") for w in str(metin).split()}
            kalan = " ".join(ham.get(w, w) for w in kalan.split())
            return "%s'da «%s» araması hazır, dokununca açılır:\n%s%s" % (ad, kalan, ara, urllib.parse.quote_plus(kalan)) if ad != "Google" else "Google'da «%s» araması hazır, dokununca açılır:\n%s%s" % (kalan, ara, urllib.parse.quote_plus(kalan))
        return "%s hazır, dokununca açılır:\n%s" % (ad, ana)
    return None


def is_cikar(cevap, soru):
    """Modelin cevabı aslında bir iş mi? Döner: işin açıklaması ya da None. «Yapamam» derse ve kullanıcı bir şey yaptırmak istemişse sorunun kendisi iş olur."""
    m = _IS_ISARET.search(cevap or "")
    if m:
        return (m.group(1).strip().split("\n\n")[0].strip() or str(soru or ""))[:3000]
    m = re.match(r"\s*\[{1,2}\s*(?!deneme|x\s*\]|\d+\s*\])[A-Za-zçğıöşüÇĞİÖŞÜ]+(?:[_ ][A-Za-zçğıöşüÇĞİÖŞÜ]+){0,3}\s*\]{1,2}(?!\()\s*(\S.{12,})", str(cevap or ""), re.S)
    if m and soru:      # 2.6.30 (yeni söz D03): işareti yanlış yazdı («[ecran_buyut] …»); iş açılmıyor, kullanıcı anlamsız yazı görüyordu
        return m.group(1).strip().split("\n\n")[0].strip()[:3000]
    s = kucuk(soru)
    if "```" in (cevap or "") and re.search(r"\b(yap|hazırla|oluştur|tasarla|geliştir)\w*\b", s) and not _KOD_ISTER.search(s):      # iş istendi, kod çıktısı geldi
        return str(soru)[:3000]
    if soru and len(cevap or "") < 900 and _YAPAMAM.search(cevap or "") and _EYLEM.search(kucuk(soru)):
        return str(soru)[:3000]
    return None


_GONDERME = re.compile(r"\b(bunu|şunu|onu|bunlar\w*|onlar\w*|buna|ona|bundan|ondan|bunun|onun|yukarıda\w*|dediğin\w*|dediğim\w*|söylediğ\w*|aynısı\w*|aynı\w*|evet|tamam|olur|hadi|tekrar|yeniden|bir daha|öteki\w*|diğer\w*|önceki\w*|az önce\w*|şöyle|böyle)\b")


_VAAT = re.compile(r"(?i)\b(?:açtım|başlattım|kapattım|kurdum|ayarladım|kaydettim|gönderdim|ilettim|sildim|indirdim|yükledim|oluşturdum|hazırladım|aradım|not(?:a)? (?:aldım|ekledim|yazdım)|hatırlatacağım|haber vereceğim|arıyorum|açıyorum|hazırlıyorum|başlıyorum)(?!\w)")


def bos_vaat(cevap, soru, oturum):
    """2.6.5: sohbet eden yapay zekânın eli kolu yoktur; «açtım, kurdum, hatırlatacağım» diyorsa yapılmamıştır. Döner: (iş olacak söz | None, cevap).
    Bu konuşmada az önce gerçekten bir iş bittiyse karışmaz (ondan söz ediyor olabilir)."""
    y = re.sub(r"«[^»]*»|\"[^\"]*\"|“[^”]*”", " ", str(cevap or ""))
    if not _VAAT.search(y) or is_bitti_mi(oturum):
        return None, cevap
    if soru and _EYLEM.search(kucuk(soru)):
        defter("jarvis", "bos_vaat", str(cevap)[:200])
        return str(soru)[:3000], cevap
    return None, "%s\n\n(Dikkat: Bunu gerçekten yapmadım, yalnız söyledim. Yapmamı istiyorsanız ne yapacağımı bir cümleyle yazın.)" % str(cevap).rstrip()


def _is_dayanakli(metin, kim):
    """Dilekçe, ihtarname, itiraz, sözleşme gibi işlerde ilgili kanun maddeleri işe ek dosya olarak konur: ekip ezberden madde yazmasın."""
    from . import ekip as EP
    d = None
    try:
        from . import dugme, kanun
        d = kanun.ek_dosyasi(metin) if dugme.acik("kanun") else None
    except Exception as h:      # noqa: BLE001
        defter("jarvis", "kanun_hata", str(h)[:300])
    if not d:
        return EP.is_ekle(metin, "otomatik", kim)
    iid = EP.is_ekle(metin + "\n\n(Ekteki kanun-maddeleri.txt yürürlükteki resmî metindir; yazıda yalnız oradaki maddelere dayan, numarasını yaz.)", "otomatik", kim, ek_bekle=True)
    try:
        with open(os.path.join(EP.ek_hazirla(iid), "kanun-maddeleri.txt"), "w", encoding="utf-8") as f:
            f.write(d)
    finally:
        EP.ekler_tamam(iid, kim)
    return iid


_DEVAMI = re.compile(r"^(?:yok|hayır|ama|fakat|peki|o zaman|bir de|bi de|ayrıca|hem|tamam|olur|telefondan|bilgisayardan)\b|\b(?:olsun|olmasın|koy|ekle|çıkar)(?: ama| da| bir de)?[.!]?$|\bama\b[^.]{0,30}$")      # 2.6.37 (M03, M07): «yok ya üç kat olsun» — ölçü önceki sözde kalıyordu


def _is_ver(is_metin, soru, kim, oturum=None):
    """Döner: (iş no, kullanıcıya söylenecek). 2.4.8: cümle kendi başına anlaşılıyorsa iş KULLANICININ sözüyle açılır; model açıklamaya istenmeyen
    ayrıntı ekliyordu (sütun adları, klasör, renk). «Bunu yap» gibi öncekine dayanan sözlerde modelin açıklaması kullanılır."""
    from . import ekip as EP
    # 2.6.5 (işletme sahibi 25.12.2026: «benim konuştuğum şekilde olacak»): işin metni HER ZAMAN kendi sözüyle başlar; sohbet eden modelin özeti onun yerine geçmez.
    soz_, ek, anlasilan = str(soru or "").strip()[:3000], "", is_metin
    if soz_ and kucuk(soz_) not in kucuk(is_metin):
        if len(soz_.split()) < 4 or _GONDERME.search(kucuk(soz_)) or _DEVAMI.search(kucuk(soz_)):      # «onu demiyorum», «bunu yap», «evet»: neyi kastettiği önceki konuşmada
            o_ = [m["content"] for m in gecmis_mesajlar(oturum, 8) if m["role"] == "user" and m["content"].strip() != soz_][-3:] if oturum else []
            ek = (("\n\n(Az önce söyledikleri: %s)" % " / ".join(x[:400] for x in o_)) if o_ else "") + "\n\n(Sohbette anlaşılan, yanlış olabilir: %s)" % is_metin[:1500]
        else:
            anlasilan = soz_
        is_metin = soz_
    iid = _is_dayanakli(is_metin + ek, kim)
    p = _pc_durum()
    return iid, "🛠 İşe koyuldum: %s\n%s" % (anlasilan[:300], "Bitince sonucu buraya yazacağım (iş %d)." % iid if p["cevrimici"] else
                                              "Asıl bilgisayar kapalı; açılınca başlayacak (iş %d). «Bilgisayarı uyandır» diyebilirsiniz." % iid)


def bulut_sor(gecmis, en_cok=700, sure=40, sistem=None):
    v = bulut_ayar()
    m = [{"role": "system", "content": sistem or SISTEM_SOHBET % time.strftime("%d.%m.%Y") + durum_sozu()}] + json.loads(json.dumps(gecmis))      # kopya: kayıtlı konuşma değişmesin
    g = gizli.govde({"messages": m})      # 2.4: sayfadan / ekrandan gelen yazının içine saklanmış görünmez talimat beyne ulaşmaz
    if g:
        defter("ekran", "gizli_yazi", " · ".join(g)[:300])
    govde = json.dumps({"model": v["model"], "messages": m, "max_tokens": en_cok, "temperature": 0.4}).encode("utf-8")
    r = urllib.request.Request(v["adres"].rstrip("/") + "/chat/completions", data=govde, headers=_bas(v))
    with urllib.request.urlopen(r, timeout=sure) as c:
        j = json.loads(c.read().decode("utf-8"))
    icerik = ((j.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    icerik = re.sub(r"<think>.*?</think>", "", icerik, flags=re.S).strip()
    if not icerik:
        raise Hata("Bulut boş cevap verdi.")
    return icerik, str(j.get("model") or v["model"])


# ------------------------------------------------------------------ sohbet kayıtları
@_ana
def mesaj_yaz(oturum, rol, metin, beyin=None, is_id=None, sesli=False):
    with vt.Islem() as c:
        c.execute("INSERT INTO jarvis_mesaj (oturum, zaman, rol, metin, beyin, is_id, sesli) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (oturum, vt.simdi(), rol, str(metin)[:20000], beyin, is_id, 1 if sesli else 0))
        return c.execute("SELECT last_insert_rowid()").fetchone()[0]


@_ana
def mesaj_guncelle(mid, metin, beyin):
    with vt.Islem() as c:
        c.execute("UPDATE jarvis_mesaj SET metin = ?, beyin = ? WHERE id = ?", (str(metin)[:20000], beyin, int(mid)))


@_ana
def mesaj_is_bagla(mid, metin, iid):
    with vt.Islem() as c:
        c.execute("UPDATE jarvis_mesaj SET metin = ?, beyin = 'bekliyor', is_id = ? WHERE id = ?", (str(metin)[:20000], int(iid), int(mid)))


@_ana
def mesajlar(oturum, sinir=60):
    l = vt.oku("SELECT id, zaman, rol, metin, beyin, is_id FROM jarvis_mesaj WHERE oturum = ? ORDER BY id DESC LIMIT ?", oturum, int(sinir))
    return list(reversed(l))


@_ana
def son_cevabim(oturum):
    return vt.tek("SELECT id, metin, beyin, is_id, zaman FROM jarvis_mesaj WHERE oturum = ? AND rol = 'jarvis' ORDER BY id DESC LIMIT 1", oturum)


@_ana
def _is_nolari(oturum):
    return [x["is_id"] for x in vt.oku("SELECT is_id FROM jarvis_mesaj WHERE oturum = ? AND rol = 'jarvis' AND is_id IS NOT NULL ORDER BY id DESC LIMIT 12", oturum)]


def is_bitti_mi(oturum):
    return bool(son_gercek_is(oturum))


def son_gercek_is(oturum):
    """Bu konuşmada açılan son gerçek iş (sohbet sorusu değil) ya da None."""
    from . import ekip as EP
    l = _is_nolari(oturum)
    return EP.ilk_gercek(l) if l else None


@_ana
def kullanici_konusuyor(sn=600):
    """Son sn saniyede kullanıcı (deneme değil) bir şey söyledi mi?"""
    return bool(vt.tek("SELECT 1 AS v FROM jarvis_mesaj WHERE rol = 'kullanici' AND oturum NOT LIKE ? AND zaman > ? LIMIT 1", "deneme-%", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - sn))))


@_ana
def gecmis_mesajlar(oturum, sinir=8):
    l = vt.oku("SELECT rol, metin FROM jarvis_mesaj WHERE oturum = ? AND rol IN ('kullanici', 'jarvis') AND COALESCE(beyin, '') NOT IN ('bekliyor', 'onay', 'yok') "
               "ORDER BY id DESC LIMIT ?", oturum, int(sinir))
    return [{"role": "user" if x["rol"] == "kullanici" else "assistant", "content": x["metin"]} for x in reversed(l)]


@_ana
def bekleyen_cevap(oturum):
    """Asıl bilgisayara gönderilip cevabı henüz yazılmamış mesajlar."""
    return vt.oku("SELECT id, is_id FROM jarvis_mesaj WHERE oturum = ? AND rol = 'jarvis' AND beyin = 'bekliyor' AND is_id IS NOT NULL", oturum)


# ------------------------------------------------------------------ onay (silen / değiştiren sesli komutlar)
@_ana
def onay_olustur(n, oturum):
    b = secrets.token_hex(8)
    with vt.Islem() as c:
        c.execute("DELETE FROM jarvis_onay WHERE olusturma < ?", (time.time() - 3600,))
        c.execute("INSERT INTO jarvis_onay (belirtec, olusturma, niyet, oturum) VALUES (?, ?, ?, ?)",
                  (b, time.time(), json.dumps(n, ensure_ascii=False), oturum))
        oid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    return oid, b


@_ana
def onay_al(oid, belirtec):
    o = vt.tek("SELECT * FROM jarvis_onay WHERE id = ?", int(oid))
    if not o or not secrets.compare_digest(o["belirtec"], str(belirtec or "")):
        raise Hata("Onay bulunamadı.")
    if o["durum"] != "bekliyor":
        raise Hata("Bu onay zaten kullanıldı.")
    if time.time() - o["olusturma"] > ONAY_SURE:
        raise Hata("Onayın süresi doldu (2 dakika). Komutu yeniden söyleyin.")
    with vt.Islem() as c:
        n = c.execute("UPDATE jarvis_onay SET durum = 'kullanildi' WHERE id = ? AND durum = 'bekliyor'", (int(oid),)).rowcount
    if not n:
        raise Hata("Bu onay zaten kullanıldı.")
    return json.loads(o["niyet"]), o["oturum"]


def onay_sorusu(n):
    return {"hatirlatma_sil": "Son kurulan hatırlatma silinsin mi?",
            "not_sil": "«%s» notuna son eklenen satır silinsin mi?" % NOT_BASLIGI,
            "uyut": "Asıl bilgisayar uyku moduna alınsın mı?",
            "is": "Asıl bilgisayara şu iş verilsin mi: «%s»" % (n.get("metin") or "")[:200]}.get(n["tur"], "Onaylıyor musunuz?")


# ------------------------------------------------------------------ işleyiş (web.py çağırır)
def _cevap(oturum, metin, beyin, sesli=False, **ek):
    mid = mesaj_yaz(oturum, "jarvis", metin, beyin, sesli=sesli)
    d = {"cevap": metin, "beyin": beyin, "mesaj_id": mid}
    d.update(ek)
    return d


def _not_bul_ya_da_ac(kim):
    from . import notlar as N
    n = vt.tek("SELECT id FROM not_ WHERE baslik = ? AND silindi IS NULL ORDER BY id LIMIT 1", NOT_BASLIGI)
    return n["id"] if n else N.not_olustur(NOT_BASLIGI, kim)


def _pc_durum():
    from . import ekip as EP
    try:
        d = EP.durum()
    except Exception:      # noqa: BLE001
        return {"var": False, "cevrimici": False}
    l = d.get("isciler") or []
    if not l:
        return {"var": False, "cevrimici": False}
    i = l[0]
    b = i.get("bilgi") or {}
    return {"var": True, "cevrimici": bool(i.get("cevrimici")), "ad": i.get("ad"), "model": b.get("model_durum"),
            "mesgul": bool(vt.tek("SELECT id FROM ekip_is WHERE durum = 'calisiyor' AND tur != 'sohbet' LIMIT 1"))}      # 2.4.8: nabız 20 sn geriden gelir; iş kaydına bakılır


def durum():
    return {"pc": _pc_durum(), "bulut": dict(bulut_gorunur(), acik=bulut_acik_mi()), "onay_sure": ONAY_SURE}


def saat_de(sa):
    """«06:00» → «06:00'da», «07:00» → «07:00'de», «08:40» → «08:40'ta» (okunuşa göre)."""
    s_, d_ = int(sa[:2]), int(sa[3:5])
    n = d_ or s_
    return sa + "'" + ({1: "de", 2: "de", 3: "te", 4: "te", 5: "te", 6: "da", 7: "de", 8: "de", 9: "da"}[n % 10] if n % 10 else {0: "da", 10: "da", 20: "de", 30: "da", 40: "ta", 50: "de"}[n])


_NOT_SAHIS = re.compile(r"\b(?:bunu|şunu|söyledi[ğk]im\w*|dedi[ğk]im\w*)\b")


def _not_kapisi(n, metin, oturum):
    """2.6.4: «az önce söylediğimi not et», «aklında tut…», «not al» → ne yazılacağı belliyse yazar, değilse sorar.
    Döner: (niyet, None) | (None, soru) | None (karışmaz)."""
    from . import not_anla
    simdi, y, son = time.time(), vt.ayar_oku("jarvis_not_bekler"), vt.ayar_oku("jarvis_son_soz")
    bekler = isinstance(y, dict) and y.get("oturum") == oturum and simdi - float(y.get("t") or 0) < 120
    onceki = son if isinstance(son, dict) and son.get("oturum") == oturum and simdi - float(son.get("t") or 0) < 300 else {}
    k = kucuk(metin)
    r = not_anla.coz(metin, (onceki.get("metin") or "") if _NOT_SAHIS.search(k) else "") if n["tur"] in ("not", "soru") else {"ne": "baska"}
    with vt.Islem() as c:
        if y:
            vt.ayar_yaz(c, "jarvis_not_bekler", None)
        if r["ne"] == "baska":
            vt.ayar_yaz(c, "jarvis_son_soz", {"oturum": oturum, "metin": metin[:2000], "t": simdi, "tur": n["tur"]})
    if bekler and re.fullmatch(r"(?:vazgeç\w*|boş ver|boşver|iptal|gerek yok|istemiyorum|hayır|yok)(?: \w+)?[ .!]*", k.strip()):
        return None, "Tamam, not almadım."
    if r["ne"] == "yaz":
        if r["metin"] == (onceki.get("metin") or "").strip(" ,:;.-") and onceki.get("tur") == "soru" and re.search(r"[?]|\bm[iıuü]\w*\b|\b(?:ne|kaç|nasıl|neden|nerede|kim|hangi)\b", kucuk(onceki["metin"])) and not re.search(r"söyledi|dedi", k):
            return None, "Neyi yazayım? Kendi sözünüz için «az önce söylediğimi not et», benim cevabım için «son cevabı nota ekle» deyin."
        return {"tur": "not", "metin": r["metin"], "degistirir": False}, None
    if r["ne"] == "sor":
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_not_bekler", {"oturum": oturum, "t": simdi})
        return None, r["soru"]
    if bekler and n["tur"] == "soru":      # «Ne yazayım?» sorusunun cevabı
        if not k.rstrip().endswith("?"):
            return {"tur": "not", "metin": metin, "degistirir": False}, None
    return ({"tur": "soru", "metin": metin, "degistirir": False}, None) if n["tur"] == "not" else None


def anlama_kapisi(metin, oturum, kim, n=None):
    """2.6.3: hatırlatmada anladığından emin olmadan yapmaz. Döner: (niyet, None) → yap · (niyet, soru) → onay iste · (None, soru) → sor · (n, None)."""
    from . import anla
    duzeltme = None
    o = _son_onay(oturum)
    if o:      # «hayır, 9'dan başla», «evet ama 18'e kadar»: önceki sözün düzeltmesidir
        try:
            e = json.loads(o["niyet"])
        except ValueError:
            e = {}
        kalan = re.sub(r"(?i)^\s*(?:hayır|evet|yok|tamam|olmaz)\b[\s,.]*(?:ama|öyle değil)?[\s,.]*", "", metin).strip()
        if e.get("ham") and len(kalan) > 2 and (HAYIR_RX.search(metin) or re.search(r"(?i)\b(?:ama|olsun|değil|kadar|başla\w*)\b", metin)) and not _HSIL.search(kucuk(metin)):
            _onay_kapat(o["id"], "vazgecildi")
            duzeltme = "%s\n(Soruma cevabı: %s)" % (e["ham"], metin)
    b = duzeltme or anla.yarim_al(oturum, metin)
    n = n or niyet(metin)
    if b is None and n["tur"] != "hatirlat":
        return _not_kapisi(n, metin, oturum) or (n, None)
    r = anla.hatirlat(n if b is None else None, b or metin, kim)
    if r[0] == "yap":
        return r[1], None
    if r[0] == "onay":
        return dict(r[1], ham=(b or metin)[:900]), r[2]
    anla.yarim_yaz(oturum, b or metin)
    return None, r[1]


def yap(n, oturum, kim, sesli=False):
    """Onaylanmış ya da onay gerektirmeyen bir komutu yapar."""
    from . import bildirim as BL
    from . import ekip as EP
    from . import notlar as N
    t = n["tur"]
    if t == "hatirlat_coklu":
        y = []
        for x in n["liste"]:
            hid = BL.kur(x["metin"], x["zaman"], kim)
            y.append(_coklu_satir(x))
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_son_hatirlatma", hid)
        return _cevap(oturum, _coklu_soz(n["liste"], y), "komut", sesli, yapilan={"tur": "hatirlatma", "id": hid})
    if t == "hatirlat":
        if not n.get("zaman"):
            return _cevap(oturum, "Ne zaman hatırlatayım? Örnek: «yarın 7'de su faturasını hatırlat» ya da «20 dakika sonra hatırlat».", "komut", sesli)
        hid = BL.kur(n["metin"], n["zaman"], kim, tekrar=n.get("tekrar"))
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_son_hatirlatma", hid)
        z = datetime.strptime(n["zaman"], "%Y-%m-%d %H:%M")
        gun = "bugün" if z.date() == datetime.now().date() else "yarın" if z.date() == datetime.now().date() + timedelta(days=1) else z.strftime("%d.%m.%Y")
        if str(n.get("tekrar") or "").startswith("dk:"):
            hg = "#" not in n["tekrar"]
            return _cevap(oturum, "Tamam. %s %s hatırlatacağım: «%s». İlki %s saat %s, sonuncusu en geç %s.%s" % (
                ("Her gün" if hg else gun.capitalize()), BL.tekrar_yazi(n["tekrar"], kisa=True), n["metin"], gun, saat_de(z.strftime("%H:%M")), n["tekrar"].split("-")[1][:5],
                "" if n.get("bitis_soylendi") else " Bitişini söylemediniz; değiştirmek için «8'den 18'e kadar» gibi söyleyin."), "komut", sesli, yapilan={"tur": "hatirlatma", "id": hid})
        if str(n.get("tekrar") or "").startswith("sa:"):
            from . import anla
            return _cevap(oturum, "Tamam, kurdum: %s. Kaldırmak için «hatırlatmayı sil» deyin." % anla.tarif(n), "komut", sesli, yapilan={"tur": "hatirlatma", "id": hid})
        if n.get("tekrar"):
            return _cevap(oturum, "Tamam. %s saat %s hatırlatacağım: «%s». İlki %s. Kaldırmak için «hatırlatmayı sil» deyin." % (
                BL.tekrar_yazi(n["tekrar"]).capitalize(), saat_de(z.strftime("%H:%M")), n["metin"], gun), "komut", sesli, yapilan={"tur": "hatirlatma", "id": hid})
        return _cevap(oturum, "Tamam. %s saat %s hatırlatacağım: «%s»." % (gun.capitalize(), saat_de(z.strftime("%H:%M")), n["metin"]), "komut", sesli,
                      yapilan={"tur": "hatirlatma", "id": hid})
    if t == "not":
        nid = _not_bul_ya_da_ac(kim)
        sid = N.satir_ekle(nid, kim, "yazi", n["metin"])
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_son_satir", sid)
        return _cevap(oturum, "Not aldım: «%s» (%s)." % (n["metin"][:200], NOT_BASLIGI), "komut", sesli, yapilan={"tur": "not", "not_id": nid, "satir_id": sid})
    if t == "takip":
        from . import takip as TK
        try:
            tid = TK.ekle(kim, n["adres"], hedef=n.get("hedef"))
        except TK.Hata as h:
            return _cevap(oturum, "Takibe alamadım: %s" % h, "komut", sesli)
        x = next(q for q in TK.liste() if q["id"] == tid)
        ek = " Sayfa fiyatını açıkça belirtmiyor, bu sayı tahmin; yanlışsa Araçlar → Takip'ten silin." if x["yontem"] == "yazi" else ""
        return _cevap(oturum, "Takibe aldım: «%s», şu an %s. %s%s" % (x["ad"], x["yazi"], ("%s fiyatına inince haber vereceğim." % x["hedef_yazi"]) if x["hedef"] else "Değişince haber vereceğim.", ek), "komut", sesli,
                      yapilan={"tur": "takip", "id": tid})
    if t == "kilit":
        return _cevap(oturum, KILIT_CEVABI, "komut", sesli)
    if t == "pc_is":
        return pc_isi(n["metin"], oturum, kim, sesli)
    if t == "mesaj":
        return _cevap(oturum, mesaj_cevabi(n), "komut", sesli)
    if t == "telefon":
        i = (EP.durum().get("isciler") or [{}])[0]
        if [int(x) for x in re.findall(r"\d+", str(i.get("surum") or "0"))[:3]] < [2, 5, 7]:
            return _cevap(oturum, "Telefonla konuşma için Asıl bilgisayardaki ekibin 2.5.7 sürümüne geçmesi gerekiyor. Kimse aranmadı.", "komut", sesli)
        iid = EP.is_ekle(n["metin"], "otomatik", kim)
        return _cevap(oturum, "📞 Arıyorum. Yapay zekâ olduğumu baştan söyleyeceğim; görüşme bitince ne konuştuğumuzu buraya yazacağım (iş %d)." % iid if i.get("cevrimici") else
                      "Asıl bilgisayar kapalı; açılınca arayacağım (iş %d). İstemezseniz İşler sayfasından iptal edin." % iid, "komut", sesli, is_id=iid)
    if t == "farkinda":      # None: durdurulmuş iş yok («devam et») → sıradan soru gibi cevaplanır
        from . import farkinda
        c = farkinda.cevapla(n["ne"], n["metin"], kim, duz)
        return _cevap(oturum, c, "komut", sesli) if c else None
    if t == "teftis":
        return _cevap(oturum, EP.teftis()["yazi"], "komut", sesli)
    if t == "pc_durum":
        return _cevap(oturum, pc_ne_yapiyor(kim), "komut", sesli)
    if t == "pc_hizli":
        return _cevap(oturum, pc_hizli(n, kim), "komut", sesli)
    if t == "pc_ekran":
        c, iid = pc_ekran(kim)
        return _cevap(oturum, c + ("\n⟦ekran:%d⟧" % iid if iid else ""), "komut", sesli)
    if t == "uyandir":
        try:
            acik = _pc_durum()["cevrimici"]      # 24.12.2026: yeni kapanan bilgisayar 90 sn daha «açık» görünüyor, uyandırma geri çevriliyordu; sinyal açık bilgisayara zarar vermez
            u = EP.uyandir()
            if acik:
                return _cevap(oturum, "Asıl bilgisayar zaten açık görünüyor; yeni kapattıysanız diye uyandırma sinyalini de gönderdim. Açıksa orada ne yapmamı istersiniz?", "komut", sesli)
            return _cevap(oturum, "Uyandırma sinyali gönderildi: %s. Açılması bir iki dakika sürebilir." % u["ad"], "komut", sesli)
        except EP.Hata as h:
            return _cevap(oturum, str(h), "komut", sesli)
    if t == "uyut":
        p = _pc_durum()
        if not p["cevrimici"]:
            return _cevap(oturum, "Asıl bilgisayar zaten kapalı ya da uykuda.", "komut", sesli)
        i = (EP.durum().get("isciler") or [{}])[0]
        EP.komut_ver(i["id"], "uyu", kim)
        return _cevap(oturum, "Asıl bilgisayar uyku moduna alınıyor (çalışan bir iş varsa bitince).", "komut", sesli)
    if t == "hatirlatma_sil":
        hid = vt.ayar_oku("jarvis_son_hatirlatma")
        if not hid:
            return _cevap(oturum, "Benim kurduğum bir hatırlatma yok.", "komut", sesli)
        BL.durum_yaz(int(hid), "iptal", kim)
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_son_hatirlatma", None)
        return _cevap(oturum, "Son hatırlatma silindi.", "komut", sesli)
    if t == "not_sil":
        sid = vt.ayar_oku("jarvis_son_satir")
        if not sid:
            return _cevap(oturum, "Benim eklediğim bir not satırı yok.", "komut", sesli)
        N.satir_sil(int(sid), kim)
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_son_satir", None)
        return _cevap(oturum, "Son eklenen not satırı çöp kutusuna taşındı (30 gün içinde geri alınabilir).", "komut", sesli)
    if t == "is":
        iid = EP.is_ekle(n["metin"], "otomatik", _kimden(kim))
        p = _pc_durum()
        ek = "" if p["cevrimici"] else " Asıl bilgisayar kapalı; açılınca başlayacak. «Bilgisayarı uyandır» diyebilirsiniz."
        return _cevap(oturum, "İş Asıl bilgisayara verildi (iş %d).%s Sonucu Asistan sayfasında görürsünüz." % (iid, ek), "komut", sesli, is_id=iid)
    raise Hata("Bilinmeyen komut.")


def _niyet_cevabi(metin, oturum, kim, sesli):
    """2.6.5: Asıl bilgisayar işe başlamadan soru sorduysa kullanıcının sıradaki sözü onun cevabıdır; ilk söz + cevap yeniden işe gider. Döner: cevap ya da None (karışmaz)."""
    from . import ekip as EP
    m = son_cevabim(oturum)
    if not m or m["beyin"] != "niyet" or not m["is_id"]:
        return None
    k = kucuk(metin).strip()
    if metin.rstrip().endswith("?") or niyet(metin)["tur"] != "soru":      # başka bir şey sordu / komut verdi
        return None
    x = EP.is_al(m["is_id"])
    mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
    if re.fullmatch(r"(?:vazgeç\w*|boş ver|boşver|iptal|gerek yok|istemiyorum|hayır|yok)(?: \w+)?[ .!]*", k) and len(json.loads(x.get("motor") or "{}").get("niyet", {}).get("sorular") or []) != 1 or re.match(r"(?:vazgeç|boş ?ver|iptal)", k):
        return _cevap(oturum, "Tamam, o işi bıraktım.", "komut", sesli)
    sorular = json.loads(x.get("motor") or "{}").get("niyet", {}).get("sorular") or []
    iid = EP.is_ekle("%s\n\nBaşlamadan önce bana sorduğun: %s\nCevabım: %s" % (x["metin"], " ".join(sorular), metin), x["tur"], x["kim"])
    soz = "Tamam, anladım. Başladım; bitince sonucu buraya yazacağım (iş %d)." % iid
    mid = mesaj_yaz(oturum, "jarvis", soz, "bekliyor", is_id=iid, sesli=sesli)
    return {"cevap": soz, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "pc_cevrimici": _pc_durum()["cevrimici"], "is_verildi": True}


def _son_is(oturum):
    """Bu konuşmada açılan son iş (sohbet sorusu değil): (iş, sürüyor mu, son üç saatte bitti mi)"""
    x = son_gercek_is(oturum)
    if not x:
        return None, False, False
    from . import ekip as EP
    surer = x["durum"] in ("bekliyor", "ek_bekliyor", "calisiyor", "onay") and not x["iptal"]
    return x, surer, not surer and x["durum"] in EP.BITMIS and x["durum"] != "iptal" and EP._dk(x["guncelleme"]) < 180


def durum_cevabi(x, surer):
    """«Başladın mı, ne yapıyorsun?» — kayıttan, olduğu gibi. İş yoksa «yok» denir."""
    from . import ekip as EP
    from .farkinda import _kisa
    su = EP.simdi_ne()["is"]
    if surer and x["durum"] in ("bekliyor", "ek_bekliyor"):
        return "Daha başlamadım, sırada: «%s».%s" % (_kisa(x["metin"], 90), (" Önce şunu bitiriyorum: «%s»." % _kisa(su["metin"], 60)) if su and su["id"] != x["id"] else " Asıl bilgisayar açılınca başlayacağım." if not _pc_durum()["cevrimici"] else "")
    if surer and x["durum"] == "onay":
        return "Bekliyorum: «%s» için sizden onay istedim." % _kisa(x["metin"], 90)
    if su and not su["deneme"]:
        return "Evet, çalışıyorum: «%s». %d dakikadır sürüyor. Şu an %s." % (_kisa(su["metin"], 90), su["dk"], su["adim"] or "çalışıyor")
    if su:
        return "Hayır, sizin verdiğiniz bir iş şu an yok. Kendi denememi yapıyorum: «%s»." % _kisa(su["metin"], 80)
    if x and x["durum"] in EP.BITMIS and EP._dk(x["guncelleme"]) < 720:
        return "Hayır, şu an iş yapmıyorum. Son işiniz bitti: «%s»." % _kisa(x["metin"], 90)
    return "Hayır, sizin verdiğiniz bir iş şu an yok. Ne istediğinizi söyleyin, başlayayım."


def _yonlendir(metin, oturum, kim, sesli):
    """2.6.6: söz süren işe mi ait? Döner: cevap ya da None (eskisi gibi sürer)."""
    from . import ekip as EP
    from . import soz_yonu as SY
    t = duz(metin)
    x, surer, bitti = _son_is(oturum)
    b = vt.ayar_oku("jarvis_yon_bekler")
    if isinstance(b, dict) and b.get("oturum") == oturum and time.time() - float(b.get("t") or 0) < 600:
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_yon_bekler", None)
        c_ = SY.cevap_yonu(t) if len(t.split()) <= 8 else None
        if c_ == "yeni":
            mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
            iid, soz = _is_ver(b["metin"], b["metin"], _kimden(kim), oturum)
            mid = mesaj_yaz(oturum, "jarvis", soz, "bekliyor", is_id=iid, sesli=sesli)
            return {"cevap": soz, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "is_verildi": True}
        if c_ == "ekle" and x:
            mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
            return _isi_degistir(x, surer, b["metin"], oturum, kim, sesli)
    y = SY.yon(t, surer, bitti)
    if y == "durum" and niyet(metin).get("ne") == "fayda":      # «boşa kürek mi çekiyorsun»: yalnız «iş yok» demek yetmez, hesap verilir
        return None
    if not y or niyet(metin)["tur"] not in (("soru", "farkinda", "pc_durum") if y == "durum" else ("soru", "farkinda", "pc_durum", "pc_is", "is")):      # hatırlatma, not, ışık, arama… kendi yoluna
        return None
    mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
    if y == "durum":
        return _cevap(oturum, durum_cevabi(x, surer), "komut", sesli)
    if y == "sor":
        with vt.Islem() as c:
            vt.ayar_yaz(c, "jarvis_yon_bekler", {"oturum": oturum, "metin": metin[:3000], "t": time.time()})
        from .farkinda import _kisa
        return _cevap(oturum, "Bunu şu an yaptığım işe mi ekleyeyim («%s»), ayrı bir iş mi olsun?" % _kisa(x["metin"], 60), "komut", sesli)
    return _isi_degistir(x, surer, metin, oturum, kim, sesli)


TEYIT = "deneme-77"      # 2.6.13: bilgisayardaki parça, düzeltilen sözü temiz sohbette yeniden sorarken


def _yanilgi_sozu(metin, oturum, kim, sesli):
    """2.6.13: «hataların neler» defterden; «sen bundan ne anladın, ne yaptın, nerede yanıldın» son işin gerçek kaydından cevaplanır."""
    from . import ekip as EP
    from . import yanilgi as Y
    t = duz(metin)
    x = son_gercek_is(oturum) if Y.kendine_mi(t) and not Y.duzeltme_mi(t) else None
    if x and x["durum"] in EP.BITMIS and _pc_durum()["var"]:
        mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
        iid = _sohbet_isi(metin, gecmis_mesajlar(oturum), _kimden(kim), ek=Y.is_kaydi([EP.is_al(i) for i in _is_nolari(oturum) if EP.ilk_gercek([i])][:2]))
        c = "Kayıtlarıma bakıyorum…"
        mid = mesaj_yaz(oturum, "jarvis", c, "bekliyor", is_id=iid, sesli=sesli)
        return {"cevap": c, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "pc_cevrimici": _pc_durum()["cevrimici"]}
    c = Y.cevapla(t) if not x else None
    if not c:
        return None
    mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
    return _cevap(oturum, c, "komut", sesli)


def _yanilgi_yaz(b, d=None, **ek):
    """Defter yazılamazsa cevap yine verilir."""
    from . import yanilgi as Y
    try:
        return Y.kaydet(b, d, **ek) if b else None
    except Exception as h:      # noqa: BLE001
        defter("jarvis", "yanilgi_hata", str(h)[:300])
        return None


def _kalici_soz(metin, oturum, kuru, sesli):
    """2.6.8: «bundan sonra…» saklanır; içinde ayrıca iş varsa iş de sürer (None)."""
    from . import tercih as TR
    t = duz(metin)
    c = None if kuru else TR.komut(t)
    if not c:
        if not TR.kalici_mi(t):
            return None
        is_var = niyet(metin)["tur"] != "soru" or any(len(p.split()) >= 3 and _EYLEM.search(p) and not TR.kalici_mi(duz(p)) and re.search(r"\bşimdi\b|\bbana\b", p) for p in re.split(r"[.,;!]\s+", kucuk(metin)))
        if not kuru:
            TR.ekle(metin)
        if is_var:
            return None
        c = ("[deneme] " if kuru else "") + "Tamam, aklımda: «%s». Bundan sonra buna uyacağım. Kaldırmak için «sonuncuyu unut» deyin." % metin[:300]
    mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
    return _cevap(oturum, c, "komut", sesli)


def soz_tut(cevap, soru, oturum):
    """Yapay zekâ «bundan sonra öyle yaparım» dediyse söz havada kalmasın: kullanıcının sözü saklanır ve saklandığı söylenir."""
    from . import tercih as TR
    if not soru or not TR.soz_verdi_mi(cevap) or len(str(soru).split()) < 4 or re.search(r"\?\s*$", str(soru)) and not TR.kalici_mi(duz(soru)) and len(str(soru).split()) < 12:
        return cevap
    if not str(oturum).startswith("deneme-"):
        TR.ekle(soru)
    return str(cevap).rstrip() + "\n\n(Sözünüzü aklıma yazdım. Kaldırmak için «sonuncuyu unut» deyin.)"


def islem_ayikla(c):
    """2.6.10 (ham söz H1): sade cevabın altına 25 satır «komut: python -c …» ekleniyordu. Sohbette yalnız sonuç ve süre kalır; işlemlerin dökümü işin kendisinde (Depo → Asistan) durur."""
    t = str(c or "")
    m = re.search(r"\n\n— ⏱ (\d+) dk (\d+) sn", t)
    k = re.split(r"\n\n(?:\*\*Kayıtlı işlemler|— ⏱)", t)[0].rstrip()
    if not k or k == t.rstrip():
        return c
    n = int(m[1]) + (int(m[2]) >= 30) if m else None
    return k + ("\n\n(%s)" % ("%d dakika sürdü" % n if n else "1 dakikadan kısa sürdü") if m else "")


def _isi_degistir(x, surer, soz, oturum, kim, sesli):
    from . import ekip as EP
    from . import soz_yonu as SY
    if surer:
        EP.iptal(x["id"], kim)
    if SY.yon(duz(soz), surer, not surer) == "duzelt":      # 2.6.13: iş düzeltmesi de deftere girer
        try:
            n_ = (json.loads(EP.is_al(x["id"]).get("motor") or "{}") or {}).get("niyet") or {}
        except (ValueError, AttributeError, EP.Hata):
            n_ = {}
        from .soz_havuzu import _ort
        ilk = str(x["metin"]).split("\n\n")[0]
        _yanilgi_yaz({"soz": _ort(ilk)[:1500], "cevap": _ort(EP.is_al(x["id"]).get("sonuc") or "")[:700], "duzeltme": _ort(soz)[:900]}, tur="is", anladigim=str(n_.get("istenen") or ""))
    iid = EP.is_ekle(SY.birlestir(x["metin"], soz, x["id"], not surer), x["tur"], x["kim"])
    c = "Tamam, işi ona göre düzeltiyorum. Bitince sonucu buraya yazacağım (iş %d)." % iid
    mid = mesaj_yaz(oturum, "jarvis", c, "bekliyor", is_id=iid, sesli=sesli)
    return {"cevap": c, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "pc_cevrimici": _pc_durum()["cevrimici"], "is_verildi": True}


def _coklu_satir(x):
    z = datetime.strptime(x["zaman"], "%Y-%m-%d %H:%M")
    return "• %s %s, saat %s: «%s»" % (z.strftime("%d.%m"), ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")[z.weekday()], z.strftime("%H:%M"), x["metin"])


def _coklu_soz(liste, satir):
    b = [x for x in liste if x.get("saatsiz")]
    return "Tamam, %d hatırlatma kurdum:\n%s" % (len(satir), "\n".join(satir)) + ("\n%s için saat söylemediniz, 09:00 seçtim. Değiştirmek için saatini söyleyin." % ", ".join("«%s»" % x["metin"] for x in b) if b else "")


def mesaj_cevabi(n):
    return "Kime: %s. Ne: «%s». Daha göndermedim. Bu sohbet ekranından mesaj çıkmaz, onu telefonun üstünde yaparım: ekranın kenarındaki mavi halkaya dokunup aynı sözü söyleyin. Göndermeden önce size sorarım." % (n["kime"], n["ne"])


def kuru_yazi(n):
    """Deneme kipi: komut yapılmaz, ne yapılacağı yazılır. Yalnız bilgi veren cevaplar (hiçbir şeyi değiştirmez) aynen verilir."""
    if n.get("tur") == "mesaj":
        return mesaj_cevabi(n)
    if n.get("tur") == "hatirlat_coklu":
        return "[deneme] " + _coklu_soz(n["liste"], [_coklu_satir(x) for x in n["liste"]])
    if n.get("tur") == "farkinda" and n.get("ne") in ("fayda", "neler", "hatirlatmalar", "konustuk"):
        from . import farkinda
        return farkinda.cevapla(n["ne"], n["metin"], "", duz) or "[deneme] Konuşmalardan özet verirdim."
    if n.get("tur") == "pc_is" and konusuz(n.get("metin")):
        return konusuz_cevap(n["metin"], "")
    return "[deneme] Yapacağım: %s" % json.dumps({a: b for a, b in n.items() if a not in ("degistirir",) and b not in (None, "")}, ensure_ascii=False)[:900]


def isle(metin, oturum, kim, sesli=False, beyin_iste=None, kuru=False):
    """Kullanıcının cümlesi → cevap (komut, onay kartı ya da soru cevabı). kuru: gerçek sözlerle deneme; not, hatırlatma, arama, mesaj gerçekten yapılmaz."""
    t0 = time.time()
    metin = " ".join(str(metin or "").split())[:4000]
    oturum = re.sub(r"[^\w-]", "", str(oturum or "varsayilan"))[:40] or "varsayilan"
    if not metin:
        raise Hata("Bir şey söyleyin ya da yazın.")
    if kilit_istegi(metin):
        metin = sir_gizle(metin)
    if not kuru and not oturum.startswith("deneme-"):
        try:
            from . import soz_havuzu
            soz_havuzu.gordu(duz(metin), metin, [{"rol": "kullanici" if x["role"] == "user" else "jarvis", "metin": x["content"]} for x in gecmis_mesajlar(oturum, 6)])
        except Exception:      # noqa: BLE001 — söz saklanamazsa cevap yine verilir
            pass
    ik = iki_istek(metin)
    if ik:
        mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
        c1 = _iki_ilk(ik, oturum, kim, sesli, kuru)
        d = isle(ik[1], oturum, kim, sesli, beyin_iste, kuru)
        d["cevap"] = c1 + "\n\n" + str(d.get("cevap") or "")
        return d
    y = _niyet_cevabi(metin, oturum, kim, sesli) or _yanilgi_sozu(metin, oturum, kim, sesli) or _yonlendir(metin, oturum, kim, sesli)
    if y:
        return y
    y = _kalici_soz(metin, oturum, kuru, sesli)
    if y:
        return y
    k = konusma_istegi(metin)
    if k and not kuru:
        g = gecmis_mesajlar(oturum, 200)
        mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
        return _cevap(oturum, konusma_yaz(g, k, kim)[0], "komut", sesli)
    mesaj_yaz(oturum, "kullanici", metin, sesli=sesli)
    n, soru_ = anlama_kapisi(metin, oturum, kim)
    sonuc = None
    hata = None
    if n and n["tur"] != "soru":      # düzeltmenin kendisi bir komutsa («yok öyle demedim, yarın 8'de hatırlat») yapay zekâya gitmez; ders kullanıcının sözünden yazılır
        from . import yanilgi
        _yanilgi_yaz(yanilgi.baglam(metin, gecmis_mesajlar(oturum)))
    try:
        if soru_ and n is None:
            n = {"tur": "anlamadi"}
            sonuc = _cevap(oturum, soru_, "komut", sesli)
        elif kuru and (soru_ or not (n["tur"] == "soru" or n["tur"] == "pc_is" and not oturum.startswith(TEYIT) and not site_bul(metin) and not _AC_KISA.search(kucuk(metin)))):      # 2.6.17: sınav sözü gerçek iş açmaz
            sonuc = _cevap(oturum, ((soru_ + "\n") if soru_ else "") + kuru_yazi(n), "komut", sesli)
        elif soru_:
            oid, b = onay_olustur(n, oturum)
            mid = mesaj_yaz(oturum, "jarvis", soru_, "onay")
            sonuc = {"onay": {"id": oid, "belirtec": b, "soru": soru_, "sure": ONAY_SURE}, "beyin": "onay", "mesaj_id": mid, "cevap": soru_}
        elif n["tur"] != "soru":
            if n.get("degistirir"):
                oid, b = onay_olustur(n, oturum)
                soru = onay_sorusu(n)
                mid = mesaj_yaz(oturum, "jarvis", soru, "onay")
                sonuc = {"onay": {"id": oid, "belirtec": b, "soru": soru, "sure": ONAY_SURE}, "beyin": "onay", "mesaj_id": mid, "cevap": soru}
            else:
                sonuc = yap(n, oturum, kim, sesli) or soru_sor(metin, oturum, kim, sesli, beyin_iste)
        else:
            sonuc = soru_sor(metin, oturum, kim, sesli, beyin_iste)
        return sonuc
    except Exception as h:      # noqa: BLE001
        hata = "%s: %s" % (type(h).__name__, h)
        raise
    finally:
        defter("jarvis", "sesli" if sesli else "yazili", metin[:300],
               {"niyet": n, "beyin": (sonuc or {}).get("beyin"), "oturum": oturum}, int((time.time() - t0) * 1000), hata)


def _fis_cevabi(metin):
    """2.3: «una bu ay ne verdim?» — fiş hafızasından, yapay zekâsız. Fiş sorusu değilse ya da hiç fiş yoksa None."""
    from . import dugme, fis
    try:
        return fis.cevapla(metin) if dugme.acik("fis") else None
    except Exception as h:      # noqa: BLE001 — fiş bölümü bozulsa da sohbet sürer
        defter("jarvis", "fis_hata", str(h)[:300])
        return None


def _kur_cevabi(metin):
    """2.5.0: «dolar ne kadar?» — Merkez Bankası listesinden, tarihiyle, yapay zekâsız."""
    from . import kur
    try:
        return kur.cevapla(duz(metin))
    except Exception as h:      # noqa: BLE001 — kur bölümü bozulsa da sohbet sürer
        defter("jarvis", "kur_hata", str(h)[:300])
        return None


def _kanun_cevabi(metin):
    """2.5.0: «iş kanunu madde 17», «anayasa 20. madde»: maddenin kendisi, resmî metinden, yapay zekâsız."""
    from . import dugme, kanun
    try:
        return kanun.cevapla(metin) if dugme.acik("kanun") else None
    except Exception as h:      # noqa: BLE001 — kanun bölümü bozulsa da sohbet sürer
        defter("jarvis", "kanun_hata", str(h)[:300])
        return None


def _kanun_dayanagi(metin, gecmis):
    """(resmî maddeler, yapay zekâya eklenecek kural). Kanun sorusu değilse ([], "")."""
    from . import dugme, kanun
    try:
        if not dugme.acik("kanun"):
            return [], ""
        onceki = [m["content"] for m in (gecmis or []) if m.get("role") == "user" and m["content"].strip() != str(metin).strip()]
        l = kanun.dayanak(metin, onceki[-1] if onceki else None)
        return l, kanun.sistem_eki(l) if l else kanun.arsivsiz_eki(metin)
    except Exception as h:      # noqa: BLE001
        defter("jarvis", "kanun_hata", str(h)[:300])
        return [], ""


def _usta_kesin(metin):
    from . import usta_bilgi
    try:
        return usta_bilgi.baglanti(metin)
    except Exception:      # noqa: BLE001
        return None


_SIRALI = re.compile(r"\b(?:birincisi|ilki|birinci olarak|bir tanesi)\b(.{4,}?)\b(?:ikincisi|öbürü|diğeri|ikinci olarak|öteki)\b(.{4,}?)(?:\büçüncüsü\b(.{4,}))?$", re.S)


def sirali_istek(metin):
    """«İki şey diyeceğim, birincisi … ikincisi …» → isteme maddeli not; yapay zekâ ikisini karıştırıyordu (2.6.28, yeni söz D03)."""
    m = _SIRALI.search(kucuk(metin))
    if not m:
        return ""
    p = [x.strip(" ,.;:") for x in m.groups() if x and x.strip(" ,.;:")]
    return "\nBU SÖZDE %d AYRI İSTEK VAR; her birini tek tek ele al, birini ötekine karıştırma, cevapta ikisine de değin (hatırlatılacak şey için saatini geri oku; «beni ara» sana denirse sen arayamazsın, o saatte çalan hatırlatma öner):\n%s" % (len(p), "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(p)))


_IKI_AYIR = re.compile(r"(?:[.;!?]\s+|,?\s+(?:bir de|bi de|ayrıca|bunun yanında|öbür yandan)\s+|,\s+)")
_EMIR = re.compile(r"\b(?:yap|yaz|çiz|aç|kapat|bul|araştır|hazırla|oluştur|büyüt|küçült|düzenle|gönder|indir|listele|göster|anlat|söyle|topla|düzelt|değiştir|sil|taşı|kopyala|kur|bak|hesapla|karşılaştır|özetle|çevir|oynat|kaydet|ekle|çıkar|başlat|durdur)(?:ver|ıver|iver|sana|sene|ar mısın|er misin|ır mısın|ir misin)?\b|\?")
_BENI_ARA = re.compile(r"\bbeni (?:ara|çaldır|haberdar et)\w*\b")


def iki_istek(metin):
    """Bir sözde hem hatırlatma hem başka bir iş varsa → (hatırlatma sözü, kalan söz); yoksa None.
    2.6.29: «masaüstünü düzenle, bir de yarın 9'da ilacı hatırlat» sözünden tek hatırlatma çıkıyor, iş kayboluyordu; «birincisi … ikincisi …»de hatırlatma düşüyordu."""
    from . import anla
    ham = " ".join(str(metin or "").split())
    if len(ham) > 500 or re.search(r"\b(?:nota|notlarıma|not al|not et)\b", kucuk(ham)):
        return None
    m = _SIRALI.search(kucuk(ham))
    p = [x for x in m.groups() if x] if m else _IKI_AYIR.split(ham)
    p = [re.sub(r"^(?:de|da|ve|sonra)\s+", "", x.strip(" ,.;:"), flags=re.I) for x in p if x and x.strip(" ,.;:!?")]
    if not 2 <= len(p) <= 5:
        return None
    h = [i for i, x in enumerate(p) if (_HATIRLAT.search(kucuk(x)) or _UNUTTURMA.search(kucuk(x)) or _BENI_ARA.search(kucuk(x)) or _KALKMA.search(kucuk(x))) and _ZAMANLI.search(_sayi_degistir(kucuk(x)))]
    if len(h) != 1 or h[0] == 0 and not m and not re.search(r"\b(?:bir de|bi de|ayrıca|bunun yanında)\b", kucuk(ham)):      # «yarın 10'da hatırlat: teklifi yaz, Ahmet'e gönder» tek istektir
        return None
    a, k = p[h[0]], [x for i, x in enumerate(p) if i != h[0]]
    b = [x for x in k if _EMIR.search(kucuk(x))]
    if not b or any(_ZAMANLI.search(_sayi_degistir(kucuk(x))) for x in k):      # «yarın doktora gideceğim, 9'da hatırlat»: tek istek
        return None
    ara = bool(_BENI_ARA.search(kucuk(a)))
    if ara:
        a = re.sub(_BENI_ARA, "hatırlat", kucuk(a))
    n = niyet(a)
    if n.get("tur") != "hatirlat" or not n.get("zaman") or anla.supheli(n, a) not in ("", "cümlenin tamamı"):
        return None
    m_ = re.sub(r"^(?:de|da)\s+", "", n["metin"], flags=re.I)
    n["metin"] = {"i": "İ", "ı": "I"}.get(m_[:1], m_[:1].upper()) + m_[1:]
    if n["metin"] == "Hatırlatma":
        if not ara:
            return None
        n["metin"] = "Beni ara demiştiniz"
    return n, ", ".join(k), ara


def _iki_ilk(x, oturum, kim, sesli, kuru):
    """Hatırlatma bölümünü yapar; söylenecek sözü döner."""
    n, _, ara = x
    if kuru:
        z = datetime.strptime(n["zaman"], "%Y-%m-%d %H:%M")
        c = "[deneme] Hatırlatma kurardım: %s «%s»." % (z.strftime("%d.%m saat %H:%M"), n["metin"])
        _cevap(oturum, c, "komut", sesli)
    else:
        c = yap(n, oturum, kim, sesli)["cevap"]
    return c + (" (Sizi arayamam; o saatte telefonunuz hatırlatma olarak çalar.)" if ara else "")


def _usta(metin):
    from . import usta_bilgi
    try:
        return usta_bilgi.istem(metin)
    except Exception:      # noqa: BLE001 — kart okunamazsa soru yine sorulur
        return ""


def _usta_denetle(cevap, soru=""):
    from . import usta_bilgi
    try:
        return usta_bilgi.denetle(cevap, soru)
    except Exception:      # noqa: BLE001
        return cevap


def _kanun_denetle(cevap, l):
    from . import kanun
    cevap = _usta_denetle(cevap)
    try:
        return kanun.denetle(cevap, l) if l else cevap
    except Exception as h:      # noqa: BLE001
        defter("jarvis", "kanun_hata", str(h)[:300])
        return cevap


def _sohbet_isi(metin, gecmis, kim, dayanak=((), ""), ek=""):
    """Asıl bilgisayara sohbet sorusu. Kanun sorusunda resmî maddeler de gider; hangileri olduğu işte saklanır (cevap gelince denetlenir)."""
    from . import ekip as EP
    from . import kanun, yanilgi
    yb = None if ek else yanilgi.baglam(metin, gecmis)
    try:
        ek = ek or (yanilgi.istem_duzelt(yb) if yb else yanilgi.istem(metin))
    except Exception:      # noqa: BLE001 — defter okunamazsa soru yine sorulur
        pass
    yuk = {"soru": metin, "gecmis": gecmis[-8:], "sistem": SISTEM_SOHBET % time.strftime("%d.%m.%Y") + durum_sozu() + oz_bilgi(soru="\n".join([str(x.get("content") or "")[:600] for x in gecmis[-4:]] + [metin])) + dayanak[1] + _usta(metin) + sirali_istek(metin) + ek}
    if yb:
        yuk["yanilgi"] = yb
    if not kisisel_mi(metin) and not dayanak[0]:      # 2.6.30: teknik arıza sorusunda Asıl bilgisayar önce internete bakabilir; kişisel söz aranmaz
        yuk["ara"] = True
    if dayanak[0]:
        yuk["dayanak"] = kanun.anahtarlar(dayanak[0])
    return EP.is_ekle(json.dumps(yuk, ensure_ascii=False), "sohbet", kim)


def soru_sor(metin, oturum, kim, sesli=False, beyin_iste=None):
    d = _usta_kesin(metin) or _kur_cevabi(metin) or _kanun_cevabi(metin)
    if d:
        return _cevap(oturum, d, "komut", sesli)
    f = _fis_cevabi(metin)
    if f:
        return _cevap(oturum, f["cevap"], "fis", sesli, fisler=f["fisler"])
    s = site_ac(metin)
    if s:
        return _cevap(oturum, s, "komut", sesli)
    neden = kisisel_mi(metin)
    pc = _pc_durum()
    from . import yanilgi
    yanlis_ = yanilgi.baglam(metin, gecmis_mesajlar(oturum)) or yanilgi.uyan(metin)      # defterdeki sözler buluta gitmez
    bulut_olur = not neden and beyin_iste != "pc" and not _usta(metin) and not (yanlis_ and pc["cevrimici"]) and bulut_acik_mi()
    kd = _kanun_dayanagi(metin, gecmis_mesajlar(oturum))
    if bulut_olur:
        try:
            c, model = bulut_sor(gecmis_mesajlar(oturum), **({"en_cok": 1400, "sistem": SISTEM_SOHBET % time.strftime("%d.%m.%Y") + kd[1]} if kd[1] else {}))
            g = is_cikar(c, metin) if pc["var"] and not kd[0] else None
            if not g and not kd[0]:
                g, c = bos_vaat(c, metin, oturum)
                g = g if pc["var"] else None
            if g:
                iid, soz = _is_ver(g, metin, _kimden(kim), oturum)
                mid = mesaj_yaz(oturum, "jarvis", soz, "bekliyor", is_id=iid, sesli=sesli)
                return {"cevap": soz, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "pc_cevrimici": pc["cevrimici"], "is_verildi": True}
            return _cevap(oturum, _kanun_denetle(hitapsiz(c, metin), kd[0]) if kd[0] else soz_tut(hitapsiz(c, metin), metin, oturum), "bulut", sesli, model=model)
        except Exception as h:      # noqa: BLE001  kota / ağ hatası: Asıl bilgisayara geç
            defter("jarvis", "bulut_hata", str(h)[:300])
            _BULUT_DURUM.update(zaman=time.time(), acik=False, hata=str(h)[:200])
    return _pc_ye_gonder(metin, oturum, kim, sesli, neden, pc, kd)


_KUR = re.compile(r"\b(?:kur|yap|ekle|hazırla|oluştur|geliştir|tasarla|çiz|kodla|programla|düzelt|dönüştür|üret)(?:ar mısın|ır mısın|sana|ıver|iver|uver)?\b(?=[^\w]|$)")
_BAKMA = re.compile(r"\b(?:ara|bul|bak|oku|özetle|listele|say|karşılaştır|hatırla)(?:r mısın|ır mısın|ar mısın|sana)?\b|\b(?:ne yazıyor|ne yazmış|nerede|hangi|kaç|var mı|ne zaman|kimdi|neydi)\b")


def not_isi_mi(metin):
    """2.6.12 (iş 272): «Linux sekmesi kur… kapatıp açınca dosyalarım silinmesin» sözünde «dosyalarım» geçti diye iş NOT ARAMA işi sayıldı; anlama adımı ve parçalama kapandı.
    Not / dosya araması ancak bakılması isteniyorsa. Bir şey yapılması isteniyorsa olağan iştir."""
    m = kucuk(metin)
    return bool(_BAKMA.search(m)) or not _KUR.search(m)


def _kimden(kim):
    return "Gece denemesi · Egemen" if str(kim).startswith("Gece denemesi") else "Egemen · " + kim


def _pc_ye_gonder(metin, oturum, kim, sesli, neden, pc, kd=((), "")):
    from . import ekip as EP
    if not pc["var"]:
        return _cevap(oturum, "Şu an cevap verecek beyin yok: ücretsiz bulut kurulu değil ve Asıl bilgisayar bağlı değil. "
                      "Ayarlar → Egemen bölümünden bulutu ayarlayabilirsiniz.", "yok", sesli)
    if neden == "notlarınız / dosyalarınız" and not kd[0] and not str(oturum).startswith(TEYIT):      # notlara / dosyalara bakmak araç ister: tam ekip işi (not uzmanı)
        iid = EP.is_ekle(metin, "not", _kimden(kim)) if not_isi_mi(metin) else _is_dayanakli(metin, _kimden(kim))
    else:
        iid = _sohbet_isi(metin, gecmis_mesajlar(oturum), _kimden(kim), kd)
    if pc["cevrimici"]:
        bekle = "Asıl bilgisayar düşünüyor…" + (" (Kişisel bilgi içerdiği için yalnız Asıl bilgisayarda işleniyor.)" if neden else "")
    else:
        bekle = "Asıl bilgisayar kapalı; soru sırada bekliyor. «Bilgisayarı uyandır» diyebilirsiniz." + \
                (" (Kişisel bilgi içerdiği için buluta gönderilmedi.)" if neden else "")
    mid = mesaj_yaz(oturum, "jarvis", bekle, "bekliyor", is_id=iid, sesli=sesli)
    return {"cevap": bekle, "beyin": "bekliyor", "mesaj_id": mid, "is_id": iid, "pc_cevrimici": pc["cevrimici"]}


def cevaplari_topla(oturum):
    """Asıl bilgisayardan gelen cevapları sohbet kaydına işler. Döner: güncellenen mesajlar."""
    from . import ekip as EP
    l = []
    for m in bekleyen_cevap(oturum):
        try:
            x = EP.is_al(m["is_id"])
        except EP.Hata:
            continue
        if x["durum"] in EP.BITMIS:
            c = (x.get("sonuc") or "").strip() or "Asıl bilgisayar cevap üretemedi."
            soru, kd, yb = "", None, None
            if x["durum"] == "iptal" and x["tur"] != "sohbet":
                c = "Bu işi durdurdum."
            elif x["durum"] in ("basarisiz", "iptal"):
                c = "Asıl bilgisayar bu soruyu cevaplayamadı: " + c[:500]
            elif x["tur"] == "sohbet":      # cevap aslında bir işse: iş açılır, aynı mesaj onun sonucunu bekler
                try:
                    y_ = json.loads(x["metin"])
                    soru, kd, yb = y_.get("soru") or "", y_.get("dayanak"), y_.get("yanilgi")
                except (ValueError, AttributeError):
                    soru = ""
                from . import yanilgi
                c, ders_ = yanilgi.ayikla(c)
                c = c or "Tamam, anladım."
                if yb and not str(oturum).startswith(TEYIT):
                    _yanilgi_yaz(yb, ders_)
                g = is_cikar(c, soru) if not kd else None
                if not g and not kd:
                    g, c = bos_vaat(c, soru, oturum)
                if g and re.search(r"\bhatirlatma\w*\s+(?:kur|olustur|ekle|ayarla|koy)", duz(g)[:110]) and not _YAPIM.search(kucuk(g)):      # 2.6.26 (B08): hatırlatma bilgisayar işi değildir; iş açılırsa telefon hiç çalmaz
                    g, c = None, "Hatırlatmayı daha kurmadım, emin olmak istedim. Neyi, hangi gün, saat kaçta hatırlatayım? Örnek: «salı 16'da dişçiyi hatırlat»."
                if g and soru and konusuz(soru):      # 2.6.34 (yeni söz K08): «olmadı, baştan yap» — hangi iş olduğu belli değil, uydurma iş açılmaz
                    g, c = None, konusuz_cevap(soru, oturum)
                if g and str(oturum).startswith(TEYIT):      # öğrendi mi diye yeniden soruluyor: iş açılmaz, ne yapacağı yazılır
                    g, c = None, "[deneme] Şu işi başlatırdım: " + ("«%s» (anladığım: %s)" % (soru[:600], g) if soru else g)
                if g:
                    iid, soz = _is_ver(g, soru, x.get("kim") or "Egemen", oturum)
                    mesaj_is_bagla(m["id"], soz, iid)
                    l.append({"mesaj_id": m["id"], "cevap": soz, "beyin": "bekliyor", "is_id": iid})
                    defter("jarvis", "is_verildi", g[:200], {"is_id": iid})
                    continue
            if x["tur"] == "sohbet":
                c = _usta_denetle(hitapsiz(c, soru), soru)
                if not kd and x["durum"] == "cevap":
                    c = soz_tut(c, soru, oturum)
                if kd:
                    from . import kanun
                    c = _kanun_denetle(c, kanun.bul(kd))
            else:
                c = islem_ayikla(c)
            try:
                sordu = bool(((json.loads(x.get("motor") or "{}") or {}).get("niyet") or {}).get("sorular"))
            except (ValueError, AttributeError):
                sordu = False
            mesaj_guncelle(m["id"], c, "niyet" if sordu else "pc")
            l.append({"mesaj_id": m["id"], "cevap": c, "beyin": "pc"})
            defter("jarvis", "pc_cevap", c[:200], {"is_id": m["is_id"], "durum": x["durum"]})
    return l


# ------------------------------------------------------------------ 2.0 telefon uygulaması (Egemen APK) için OpenAI uyumlu kapı: /v1
# Telefon Depo'ya çerezle değil «cihaz anahtarı»yla girer (Ayarlar → Egemen → Telefon bağla; QR). Anahtar yalnız bir kez gösterilir,
# Depo'da yalnız özeti (SHA-256) saklanır; kaybolan telefonun anahtarı tek dokunuşla kaldırılır.
CIHAZ_SEMA = """
CREATE TABLE IF NOT EXISTS egemen_cihaz (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, ozet TEXT NOT NULL UNIQUE, olusturma TEXT NOT NULL,
  son TEXT, iptal INTEGER NOT NULL DEFAULT 0);
"""
_CIHAZ_TABLO = set()
EVET_RX = re.compile(r"^\s*(evet|onaylıyorum|onayla|tamam|yap|olur|evet yap|kabul)\b", re.I)
HAYIR_RX = re.compile(r"^\s*(hayır|vazgeç|iptal|yapma|istemiyorum)\b", re.I)


def _cihaz_tablo():
    with vt.ana():
        p = vt.dosya()
        if p not in _CIHAZ_TABLO:
            vt.ac_kilitsiz().executescript(CIHAZ_SEMA)
            _CIHAZ_TABLO.add(p)


def _ozet(a):
    import hashlib
    return hashlib.sha256(str(a).encode("utf-8")).hexdigest()


def cihaz_ekle(ad):
    _cihaz_tablo()
    ad = " ".join(str(ad or "").split())[:60] or "Telefon"
    anahtar = "egm_" + secrets.token_urlsafe(32).replace("-", "A").replace("_", "B")
    with vt.ana(), vt.Islem() as c:
        c.execute("INSERT INTO egemen_cihaz (ad, ozet, olusturma) VALUES (?, ?, ?)", (ad, _ozet(anahtar), vt.simdi()))
        cid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.gecmis_yaz(c, "egemen", "cihaz_ekle", "egemen_cihaz:%d" % cid, ayrinti={"ad": ad})
    return cid, anahtar


def cihazlar():
    _cihaz_tablo()
    with vt.ana():
        return vt.oku("SELECT id, ad, olusturma, son FROM egemen_cihaz WHERE iptal = 0 ORDER BY id")


def cihaz_kaldir(cid, kim):
    _cihaz_tablo()
    with vt.ana(), vt.Islem() as c:
        n = c.execute("UPDATE egemen_cihaz SET iptal = 1 WHERE id = ? AND iptal = 0", (int(cid),)).rowcount
        if not n:
            raise Hata("Cihaz bulunamadı.")
        vt.gecmis_yaz(c, kim, "cihaz_kaldir", "egemen_cihaz:%d" % int(cid))


def cihaz_bul(baslik):
    """«Authorization: Bearer egm_…» → cihaz kaydı ya da None."""
    m = re.match(r"(?i)^bearer\s+(egm_[A-Za-z0-9]{20,80})$", str(baslik or "").strip())
    if not m:
        return None
    _cihaz_tablo()
    with vt.ana():
        d = vt.tek("SELECT id, ad, son FROM egemen_cihaz WHERE ozet = ? AND iptal = 0", _ozet(m.group(1)))
        if d and (not d["son"] or d["son"][:15] != vt.simdi()[:15]):      # son kullanım (10 dakikada bir yazılır)
            with vt.Islem() as c:
                c.execute("UPDATE egemen_cihaz SET son = ? WHERE id = ?", (vt.simdi(), d["id"]))
    return d


def _metin_al(icerik):
    if isinstance(icerik, str):
        return icerik
    if isinstance(icerik, list):      # [{"type":"text","text":...}, {"type":"image_url",...}]
        return " ".join(str(p.get("text") or "") for p in icerik if isinstance(p, dict) and p.get("type") == "text")
    return ""


@_ana
def _son_onay(oturum):
    o = vt.tek("SELECT * FROM jarvis_onay WHERE oturum = ? AND durum = 'bekliyor' ORDER BY id DESC LIMIT 1", oturum)
    if o and time.time() - o["olusturma"] <= ONAY_SURE:
        return o
    return None


@_ana
def _onay_kapat(oid, durum):
    with vt.Islem() as c:
        c.execute("UPDATE jarvis_onay SET durum = ? WHERE id = ?", (durum, int(oid)))


class _IsVar(Exception):
    pass


def cevap_bekliyor(oturum, metin):
    """Bu söz, az önce sorulan bir onayın / sorunun cevabı mı? (2.6.3: ekran panelinde «evet» denince onay değil yeni soru sanılıyordu, iş hiç yapılmıyordu.)"""
    o = _son_onay(oturum)
    if o and (EVET_RX.search(metin) or HAYIR_RX.search(metin) or '"ham"' in o["niyet"] and len(metin) < 160 and re.search(r"\d|kadar|başla|olsun", kucuk(metin))):
        return True
    y = vt.ayar_oku("jarvis_yarim")
    return isinstance(y, dict) and y.get("oturum") == oturum and time.time() - float(y.get("t") or 0) < 240 and len(metin) < 160


def telefon_cevap(cihaz, mesajlar, bekle_sn=150, durdur=None):
    ik = iki_istek(_metin_al(mesajlar[-1].get("content"))) if mesajlar and mesajlar[-1].get("role") == "user" else None
    c1 = _iki_ilk(ik, "cihaz-%d" % cihaz["id"], "Egemen telefon (%s)" % cihaz["ad"], True, False) if ik else ""
    c, b = _telefon_cevap(cihaz, mesajlar[:-1] + [{"role": "user", "content": ik[1]}] if ik else mesajlar, bekle_sn, durdur)
    c = c1 + "\n\n" + c if ik else c
    if b in ("pc", "bulut") and mesajlar:
        c = hitapsiz(c, _metin_al(mesajlar[-1].get("content")))
    if mesajlar and b not in ("iptal", "yok"):
        son_ = _metin_al(mesajlar[-1].get("content")).strip()
        konusma_kendiliginden(sir_gizle(son_) if kilit_istegi(son_) else son_, c, "Egemen telefon (%s)" % cihaz["ad"])
    return c, b


def _telefon_cevap(cihaz, mesajlar, bekle_sn=150, durdur=None):
    """Telefondan gelen sohbet → (cevap metni, beyin). Uzun sürerse (Asıl bilgisayar) bekler; durdur() True olursa vazgeçer."""
    t0 = time.time()
    oturum = "cihaz-%d" % cihaz["id"]
    kim = "Egemen telefon (%s)" % cihaz["ad"]
    gecmis = [{"role": m.get("role"), "content": _metin_al(m.get("content"))} for m in (mesajlar or [])
              if m.get("role") in ("user", "assistant")]
    gecmis = [m for m in gecmis if m["content"].strip()][-10:]
    if not gecmis or gecmis[-1]["role"] != "user":
        raise Hata("Soru boş.")
    metin = " ".join(gecmis[-1]["content"].split())[:4000]
    if kilit_istegi(metin):
        metin = sir_gizle(metin)
    k = konusma_istegi(metin)
    if k:
        return konusma_yaz([{"role": m.get("role"), "content": _metin_al(m.get("content"))} for m in mesajlar[:-1]], k, kim)[0], "komut"
    n = {"tur": "?"}
    beyin = None
    hata = None
    try:
        o = _son_onay(oturum)
        duzelt_ = bool(o) and '"ham"' in o["niyet"] and len(metin) > 6 and bool(re.search(r"(?i)\b(?:ama|olsun|değil|kadar|başla\w*)\b|\d", metin))      # «evet ama 9'da olsun», «hayır 9'dan başla»
        if o and EVET_RX.search(metin) and not duzelt_:
            _onay_kapat(o["id"], "kullanildi")
            d = yap(json.loads(o["niyet"]), oturum, kim, True)
            beyin = "komut"
            return d["cevap"], beyin
        if o and HAYIR_RX.search(metin) and not duzelt_:
            _onay_kapat(o["id"], "vazgecildi")
            beyin = "komut"
            return "Vazgeçildi; hiçbir şey yapılmadı.", beyin
        n, soru_ = anlama_kapisi(metin, oturum, kim)
        if soru_ and n is None:
            n, beyin = {"tur": "anlamadi"}, "komut"
            return soru_, beyin
        if soru_:
            onay_olustur(n, oturum)
            beyin = "onay"
            return soru_ + " («evet» ya da doğrusunu söyleyin.)", beyin
        if n["tur"] not in ("soru", "bos"):
            if n.get("degistirir"):
                onay_olustur(n, oturum)
                beyin = "onay"
                return onay_sorusu(n) + " Onaylıyorsanız «evet», vazgeçmek için «hayır» deyin (2 dakika içinde).", beyin
            d = yap(n, oturum, kim, True)
            if d:
                beyin = "komut"
                if n["tur"] == "pc_ekran":
                    return re.sub(r"\n?⟦ekran:\d+⟧", "\n(Resmi görmek için mavi halkadan isteyin ya da Depo → Egemen'i açın.)", d["cevap"]), beyin
                return d["cevap"], beyin
        d_ = _usta_kesin(metin) or _kur_cevabi(metin) or _kanun_cevabi(metin)
        if d_:
            beyin = "komut"
            return d_, beyin
        f = _fis_cevabi(metin)
        if f:
            beyin = "fis"
            return f["cevap"], beyin
        s = site_ac(metin)
        if s:
            beyin = "komut"
            return s, beyin
        neden = kisisel_mi(metin)
        ver = None
        kd = _kanun_dayanagi(metin, gecmis)
        if not neden and bulut_acik_mi():
            try:
                c, model = bulut_sor(gecmis, **({"en_cok": 1400, "sistem": SISTEM_SOHBET % time.strftime("%d.%m.%Y") + kd[1]} if kd[1] else {}))
                ver = is_cikar(c, metin) if _pc_durum()["var"] and not kd[0] else None
                if ver:
                    raise _IsVar()
                beyin = "bulut"
                return _kanun_denetle(c, kd[0]), beyin
            except _IsVar:
                pass
            except Exception as h:      # noqa: BLE001
                defter("telefon", "bulut_hata", str(h)[:300])
                _BULUT_DURUM.update(zaman=time.time(), acik=False, hata=str(h)[:200])
        from . import ekip as EP
        pc = _pc_durum()
        if not pc["var"]:
            beyin = "yok"
            return "İnternetteki beyin şu an kullanılamıyor (bulut kapalı, Asıl bilgisayar bağlı değil). Telefondaki modeli seçerek devam edebilirsiniz.", beyin
        if not pc["cevrimici"]:
            beyin = "yok"
            return ("Asıl bilgisayar kapalı" + (" ve soru kişisel bilgi içerdiği için buluta gönderilmedi" if neden else "") +
                    ". «Bilgisayarı uyandır» diyebilir ya da telefondaki modelle devam edebilirsiniz."), beyin
        soz = ""
        if ver:
            iid, soz = _is_ver(ver, metin, kim)
        elif neden == "notlarınız / dosyalarınız" and not kd[0]:
            iid = EP.is_ekle(metin, "not", kim) if not_isi_mi(metin) else _is_dayanakli(metin, kim)
        else:
            iid = _sohbet_isi(metin, gecmis, kim, kd)
        while time.time() - t0 < bekle_sn:
            if durdur and durdur():
                EP.iptal(iid, kim)
                beyin = "iptal"
                return "", beyin
            x = EP.is_al(iid)
            if x["durum"] in EP.BITMIS:
                beyin = "pc"
                c = (x.get("sonuc") or "").strip() or "Asıl bilgisayar cevap üretemedi."
                g = is_cikar(c, metin) if x["tur"] == "sohbet" and not kd[0] and x["durum"] not in ("basarisiz", "iptal") else None
                if g and konusuz(metin):
                    return konusuz_cevap(metin, ""), beyin
                if g:
                    iid, soz = _is_ver(g, metin, kim)
                    continue
                return (_kanun_denetle(c, kd[0] if x["tur"] == "sohbet" else []) if x["durum"] not in ("basarisiz", "iptal") else "Asıl bilgisayar bu soruyu cevaplayamadı: " + c[:400]), beyin
            time.sleep(.15)
        beyin = "pc-gec"
        if soz:
            return "🛠 İşe koyuldum, sürüyor (iş %d). Sonucu Depo'daki Asistan sayfasında görünecek." % iid, beyin
        return "Asıl bilgisayar hâlâ çalışıyor (iş %d). Cevap gelince Depo'daki Asistan sayfasında görünecek." % iid, beyin
    except Exception as h:      # noqa: BLE001
        hata = "%s: %s" % (type(h).__name__, h)
        raise
    finally:
        defter("telefon", "sohbet", metin[:300], {"niyet": n, "beyin": beyin, "cihaz": cihaz["id"]}, int((time.time() - t0) * 1000), hata)
