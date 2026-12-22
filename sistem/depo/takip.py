"""2.1 — Fiyat / sayfa takibi (işletme sahibi 22.12.2026: onaylanan yedi işin ilki).

* «Fiyat»: sayfadaki fiyatı bulur (sırayla: JSON-LD ürün bilgisi, mikroveri, OpenGraph / product etiketleri, en son sayfadaki «1.299,90 TL» yazısı);
  değişince, hedefin altına inince telefona bildirim gönderir. «Yazı»: verilen söz sayfada belirince / kaybolunca haber verir (ör. «stokta»).
* Yanlış alarm olmasın: farklı bir değer görülünce 10 dk sonra BİR KEZ DAHA bakılır; ikisi aynıysa kaydedilir ve bildirilir.
* Kibar: site başına en sık 6 saatte bir, tek istek, kendini tanıtan başlık. Site izin vermiyorsa (403 / 429 / doğrulama sayfası) dolanmaz, söyler.
* Güvenli: yalnız herkese açık internet adresleri. Ev ağı / bu bilgisayar / bulut iç adresleri, her yönlendirmede yeniden denetlenerek reddedilir;
  denetlenen adresle bağlanılan adres AYNIDIR (sonradan değişemez)."""
import asyncio
import html as _html
import ipaddress
import json
import re
import socket
import time
import urllib.parse
from html.parser import HTMLParser

from . import ayar, bildirim as BL, vt

SEMA = """
CREATE TABLE IF NOT EXISTS takip (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, adres TEXT NOT NULL, tur TEXT NOT NULL DEFAULT 'fiyat', aranan TEXT,
  hedef REAL, aralik INTEGER NOT NULL DEFAULT 12, deger REAL, para TEXT, onceki REAL, ilk REAL, en_dusuk REAL, var_mi INTEGER, yontem TEXT, aday TEXT, durum TEXT NOT NULL DEFAULT 'acik',
  hata TEXT, hata_sayi INTEGER NOT NULL DEFAULT 0, son_bakis TEXT, sonraki REAL NOT NULL DEFAULT 0, degisim TEXT, olusturma TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS takip_olcum (id INTEGER PRIMARY KEY, takip_id INTEGER NOT NULL, zaman TEXT NOT NULL, deger REAL, metin TEXT);
CREATE INDEX IF NOT EXISTS takip_olcum_i ON takip_olcum(takip_id, id);
"""
EN_COK = 100
EN_COK_BAYT = 6_000_000
ARALIKLAR = (6, 12, 24)
UA = "Mozilla/5.0 (compatible; BilginDepo/2.1; kisisel fiyat takibi)"
_TABLO = set()


class Hata(ValueError):
    pass


class Izinsiz(Hata):
    """Site otomatik bakışa izin vermiyor."""


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


# ------------------------------------------------------------------ güvenli getirme
def _izinli_ip(ip):
    a = ipaddress.ip_address(ip)
    if getattr(a, "ipv4_mapped", None):
        a = a.ipv4_mapped
    return a.is_global and not a.is_multicast


def _coz(host, kapi):
    try:
        l = {x[4][0].split("%")[0] for x in socket.getaddrinfo(host, kapi, type=socket.SOCK_STREAM)}
    except OSError:
        raise Hata("Site bulunamadı: %s" % host)
    if not l or not all(_izinli_ip(x) for x in l):      # bir tanesi bile iç adresse reddet
        raise Hata("Bu adrese bakılamaz (ev ağı / iç adres).")
    return sorted(l, key=lambda x: ":" in x)[0]


def _adres_denetle(u):
    p = urllib.parse.urlsplit((u or "").strip())
    if p.scheme not in ("http", "https") or not p.hostname:
        raise Hata("Adres https:// ile başlamalı.")
    if p.username or p.password:
        raise Hata("Adreste kullanıcı adı / parola olamaz.")
    kapi = p.port or (443 if p.scheme == "https" else 80)
    if kapi not in (80, 443, 8080, 8443):
        raise Hata("Bu kapıya bakılamaz.")
    return p, kapi


def getir(adres, istemci=None):
    """(son adres, html). Ad bir kez çözülür, denetlenir ve o IP'ye bağlanılır (Host / SNI özgün ad)."""
    import httpx
    c = istemci or httpx.Client(timeout=httpx.Timeout(25, connect=10), follow_redirects=False, trust_env=False)
    try:
        for _ in range(6):
            p, kapi = _adres_denetle(adres)
            ip = _coz(p.hostname, kapi)
            hed = p._replace(netloc="%s:%d" % ("[%s]" % ip if ":" in ip else ip, kapi), fragment="")
            r = c.build_request("GET", urllib.parse.urlunsplit(hed), headers={
                "Host": p.hostname if kapi in (80, 443) else "%s:%d" % (p.hostname, kapi), "User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
                "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.5"}, extensions={"sni_hostname": p.hostname})
            y = c.send(r, stream=True)
            try:
                if y.status_code in (301, 302, 303, 307, 308) and y.headers.get("location"):
                    adres = urllib.parse.urljoin(adres, y.headers["location"])
                    continue
                if y.status_code in (401, 403, 429, 503):
                    raise Izinsiz("Site otomatik bakışa izin vermiyor (%d)." % y.status_code)
                if y.status_code in (404, 410):
                    raise Hata("Sayfa artık yok (%d)." % y.status_code)
                if y.status_code >= 400:
                    raise Hata("Site hata verdi (%d)." % y.status_code)
                b = bytearray()
                for x in y.iter_bytes():
                    b += x
                    if len(b) > EN_COK_BAYT:
                        raise Hata("Sayfa çok büyük.")
                kod = y.charset_encoding or (re.search(rb"charset=[\"']?([\w-]+)", bytes(b[:3000]), re.I) or [b"", b"utf-8"])[1].decode("ascii")
                try:
                    return adres, bytes(b).decode(kod, "replace")
                except LookupError:
                    return adres, bytes(b).decode("utf-8", "replace")
            finally:
                y.close()
        raise Hata("Çok fazla yönlendirme.")
    except httpx.HTTPError as e:
        raise Hata("Siteye ulaşılamadı (%s)." % type(e).__name__)
    finally:
        if istemci is None:
            c.close()


# ------------------------------------------------------------------ ayıklama
def sayi(m):
    """«1.299,90» «1,299.90» «1299.9» «1 299,90 TL» → 1299.9"""
    s = re.sub(r"[^\d.,]", "", str(m if m is not None else "").replace("\xa0", " "))
    s = s.strip(".,")
    if not s:
        return None
    n, v = s.rfind("."), s.rfind(",")
    if n >= 0 and v >= 0:
        s = s.replace("." if v > n else ",", "").replace(",", ".")
    elif v >= 0:
        s = s.replace(",", "") if s.count(",") > 1 else s.replace(",", ".")
    elif n >= 0 and (s.count(".") > 1 or re.fullmatch(r"\d{1,3}\.\d{3}", s)):
        s = s.replace(".", "")
    try:
        f = round(float(s), 2)
    except ValueError:
        return None
    return f if 0 < f < 1e10 else None


def _makine(m):
    """JSON-LD / content özniteliği: makine biçimi («1299.90»; nokta ondalıktır). Türkçe yazılmışsa ona göre."""
    s = str(m if m is not None else "").strip()
    if re.fullmatch(r"\d+(\.\d+)?", s):
        f = round(float(s), 2)
        return f if 0 < f < 1e10 else None
    return sayi(s)


class _Oku(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ld, self.meta, self.ozellik, self.baslik, self.metin = [], {}, [], "", []
        self._k, self._b, self._gizli, self._it = None, [], 0, None

    def handle_starttag(self, t, a):
        a = dict(a)
        if t == "script":
            self._k = "ld" if "ld+json" in (a.get("type") or "").lower() else "at"
            self._b = []
        elif t in ("style", "noscript", "template", "svg"):
            self._gizli += 1
        elif t == "title":
            self._k, self._b = "title", []
        if t == "meta":
            ad = (a.get("property") or a.get("name") or a.get("itemprop") or "").lower()
            if ad and a.get("content") is not None:
                self.meta.setdefault(ad, a["content"])
        ip = (a.get("itemprop") or "").lower().split()
        for x in ("price", "lowprice", "pricecurrency"):
            if x in ip and t != "meta":
                if a.get("content") is not None:
                    self.ozellik.append((x, a["content"], True))
                else:
                    self._it = (x, [])
        if t in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "td", "span", "section"):
            self.metin.append(" ")

    def handle_startendtag(self, t, a):
        self.handle_starttag(t, a)
        if t in ("style", "noscript", "template", "svg"):
            self._gizli -= 1
        if t in ("script", "title"):
            self._k = None

    def handle_endtag(self, t):
        if t == "script":
            if self._k == "ld":
                self.ld.append("".join(self._b))
            self._k = None
        elif t == "title" and self._k == "title":
            self.baslik = " ".join("".join(self._b).split())
            self._k = None
        elif t in ("style", "noscript", "template", "svg"):
            self._gizli = max(0, self._gizli - 1)
        elif self._it:
            self.ozellik.append((self._it[0], "".join(self._it[1]), False))
            self._it = None

    def handle_data(self, d):
        if self._k:
            self._b.append(d)
        elif not self._gizli:
            self.metin.append(d)
            if self._it:
                self._it[1].append(d)


def _ld_urunler(d, l):
    if isinstance(d, list):
        for x in d:
            _ld_urunler(x, l)
    elif isinstance(d, dict):
        t = d.get("@type")
        t = t if isinstance(t, list) else [t]
        if any(str(x).split("/")[-1] in ("Product", "ProductGroup", "Vehicle", "Book", "Car", "IndividualProduct") for x in t) and (d.get("offers") or d.get("hasVariant")):
            l.append(d)
        for k in ("@graph", "mainEntity", "itemListElement", "item"):
            if k in d and "ItemList" not in t:
                _ld_urunler(d[k], l)


def _teklif(o):
    """offers → (fiyat, para)"""
    if isinstance(o, list):
        l = [x for x in (_teklif(y) for y in o) if x and x[0]]
        return min(l, key=lambda x: x[0]) if l else None
    if not isinstance(o, dict):
        return None
    ps = o.get("priceSpecification")
    ps = ps[0] if isinstance(ps, list) and ps else ps
    for k in ("price", "lowPrice"):
        f = _makine(o.get(k))
        if f:
            return f, o.get("priceCurrency") or (ps or {}).get("priceCurrency") if isinstance(ps, dict) or not ps else o.get("priceCurrency")
    if isinstance(ps, dict) and _makine(ps.get("price")):
        return _makine(ps.get("price")), ps.get("priceCurrency") or o.get("priceCurrency")
    return _teklif(o.get("offers")) if o.get("offers") else None


PARA_RX = re.compile(r"(?:(₺|TL|TRY|€|EUR|\$|USD|£)\s?(\d{1,3}(?:[.\s]\d{3})+(?:,\d{1,2})?|\d+(?:[.,]\d{1,2})?))|(?:(\d{1,3}(?:[.\s]\d{3})+(?:,\d{1,2})?|\d+(?:[.,]\d{1,2})?)\s?(₺|TL\b|TRY\b|€|EUR\b|\$|USD\b|£))")
PARA_AD = {"₺": "TRY", "TL": "TRY", "€": "EUR", "$": "USD", "£": "GBP"}


def _bot_sayfasi(baslik, metin):
    b = (baslik or "").lower()
    return any(x in b for x in ("just a moment", "attention required", "access denied", "robot check", "erişim engellendi", "are you a robot", "captcha")) and len(metin) < 4000


def ayikla(h):
    """{baslik, fiyat, para, yontem, metin}; yontem: urun (kesin) | etiket (kesin) | yazi (tahmin)"""
    p = _Oku()
    try:
        p.feed(h)
        p.close()
    except (AssertionError, ValueError):
        pass
    metin = " ".join("".join(p.metin).split())
    if _bot_sayfasi(p.baslik, metin):
        raise Izinsiz("Site otomatik bakışa izin vermiyor (doğrulama sayfası).")
    s = {"baslik": p.meta.get("og:title") or p.baslik, "fiyat": None, "para": None, "yontem": None, "metin": metin}
    ur = []
    for x in p.ld:
        try:
            _ld_urunler(json.loads(re.sub(r"[\x00-\x1f]", " ", x).strip().rstrip(";")), ur)
        except ValueError:
            continue
    for d in ur:
        t = _teklif(d.get("offers") or [v.get("offers") for v in d.get("hasVariant") or [] if isinstance(v, dict)])
        if t and t[0]:
            s.update(fiyat=t[0], para=t[1], yontem="urun", baslik=_html.unescape(str(d.get("name") or s["baslik"])))
            return _bitir(s)
    para = p.meta.get("product:price:currency") or p.meta.get("og:price:currency") or p.meta.get("pricecurrency") or next((v for k, v, _ in p.ozellik if k == "pricecurrency"), None)
    for k in ("product:sale_price:amount", "product:price:amount", "og:price:amount", "price"):
        f = _makine(p.meta.get(k))
        if f:
            s.update(fiyat=f, para=para, yontem="etiket")
            return _bitir(s)
    for k, v, mak in p.ozellik:
        f = (_makine(v) if mak else sayi(v)) if k != "pricecurrency" else None
        if f:
            s.update(fiyat=f, para=para, yontem="etiket")
            return _bitir(s)
    m = PARA_RX.search(metin)
    if m:
        f = sayi(m.group(2) or m.group(3))
        if f:
            s.update(fiyat=f, para=m.group(1) or m.group(4), yontem="yazi")
    return _bitir(s)


def _bitir(s):
    p = str(s["para"] or "").strip().upper()
    s["para"] = PARA_AD.get(p, p if re.fullmatch(r"[A-Z]{3}", p) else "TRY" if s["fiyat"] else None)
    s["baslik"] = " ".join(str(s["baslik"] or "").split())[:200]
    return s


def _kat(t):
    return " ".join((t or "").replace("İ", "i").replace("I", "ı").lower().split())


def bak(adres, tur="fiyat", aranan=None, getir_=None):
    son, h = (getir_ or getir)(adres)
    s = ayikla(h)
    s["adres"] = son
    if tur == "yazi":
        s["var_mi"] = _kat(aranan) in _kat(s["metin"])
    elif not s["fiyat"]:
        raise Hata("Sayfada fiyat bulunamadı. (Fiyat sonradan yüklenen sitelerde görünmeyebilir.)")
    return s


# ------------------------------------------------------------------ kayıt
def para_yaz(f, p="TRY"):
    if f is None:
        return "—"
    s = "{:,.2f}".format(f).replace(",", "·").replace(".", ",").replace("·", ".")
    return "%s %s" % (s, {"TRY": "₺", "EUR": "€", "USD": "$", "GBP": "£"}.get(p or "TRY", p))


def dene(adres, tur="fiyat", aranan=None):
    """Kaydetmeden önce kullanıcıya gösterilir: «bulduğum fiyat bu; doğru mu?»"""
    if tur == "yazi" and not (aranan or "").strip():
        raise Hata("Hangi yazı aranacak?")
    s = bak(adres, tur, aranan)
    return {"baslik": s["baslik"], "fiyat": s["fiyat"], "para": s["para"], "yazi": para_yaz(s["fiyat"], s["para"]) if s["fiyat"] else None, "yontem": s["yontem"],
            "var_mi": s.get("var_mi"), "adres": s["adres"]}


def ekle(kim, adres, ad=None, tur="fiyat", aranan=None, hedef=None, aralik=12):
    tablolar()
    if tur not in ("fiyat", "yazi"):
        raise Hata("Tür geçersiz.")
    if vt.deger("SELECT COUNT(*) FROM takip") >= EN_COK:
        raise Hata("En çok %d sayfa takip edilir." % EN_COK)
    s = bak(adres, tur, aranan) if tur == "fiyat" or (aranan or "").strip() else dene(adres, tur, aranan)
    hedef = sayi(hedef) if isinstance(hedef, str) else (float(hedef) if hedef else None)
    aralik = int(aralik) if int(aralik or 12) in ARALIKLAR else 12
    ad = " ".join(str(ad or s["baslik"] or urllib.parse.urlsplit(adres).hostname).split())[:200]
    var = vt.tek("SELECT id FROM takip WHERE adres = ? AND tur = ? AND COALESCE(aranan, '') = ?", adres.strip(), tur, (aranan or "").strip())
    if var:
        raise Hata("Bu sayfa zaten takipte.")
    with vt.Islem() as c:
        c.execute("INSERT INTO takip (ad, adres, tur, aranan, hedef, aralik, deger, para, ilk, en_dusuk, var_mi, yontem, son_bakis, sonraki, olusturma) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (ad, adres.strip()[:2000], tur, (aranan or "").strip()[:200] or None, hedef, aralik, s["fiyat"], s["para"], s["fiyat"], s["fiyat"],
                   None if s.get("var_mi") is None else int(s["var_mi"]), s["yontem"], vt.simdi(), time.time() + aralik * 3600, vt.simdi()))
        tid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        c.execute("INSERT INTO takip_olcum (takip_id, zaman, deger, metin) VALUES (?, ?, ?, ?)", (tid, vt.simdi(), s["fiyat"], None if tur == "fiyat" else ("var" if s["var_mi"] else "yok")))
        vt.gecmis_yaz(c, kim, "takip_ekle", "takip:%d" % tid, None, {"ad": ad})
    return tid


def liste():
    tablolar()
    l = vt.oku("SELECT * FROM takip ORDER BY CASE WHEN durum = 'acik' THEN 0 ELSE 1 END, ad")
    for x in l:
        x["yazi"] = para_yaz(x["deger"], x["para"]) if x["tur"] == "fiyat" else ("sayfada var" if x["var_mi"] else "sayfada yok")
        x["onceki_yazi"] = para_yaz(x["onceki"], x["para"]) if x["onceki"] else None
        x["hedef_yazi"] = para_yaz(x["hedef"], x["para"]) if x["hedef"] else None
        x["en_dusuk_yazi"] = para_yaz(x["en_dusuk"], x["para"]) if x["en_dusuk"] else None
        x.pop("aday", None)
        x.pop("sonraki", None)
    return l


def gecmis(tid):
    tablolar()
    return vt.oku("SELECT zaman, deger, metin FROM takip_olcum WHERE takip_id = ? ORDER BY id DESC LIMIT 200", int(tid))


def degistir(tid, kim, g):
    tablolar()
    x = vt.tek("SELECT * FROM takip WHERE id = ?", int(tid))
    if not x:
        raise Hata("Takip bulunamadı.")
    with vt.Islem() as c:
        if g.get("islem") == "sil":
            c.execute("DELETE FROM takip_olcum WHERE takip_id = ?", (x["id"],))
            c.execute("DELETE FROM takip WHERE id = ?", (x["id"],))
            vt.gecmis_yaz(c, kim, "takip_sil", "takip:%d" % x["id"], x)
            return
        if "ad" in g and str(g["ad"]).strip():
            c.execute("UPDATE takip SET ad = ? WHERE id = ?", (str(g["ad"]).strip()[:200], x["id"]))
        if "hedef" in g:
            c.execute("UPDATE takip SET hedef = ? WHERE id = ?", (sayi(g["hedef"]) if g["hedef"] not in (None, "") else None, x["id"]))
        if g.get("aralik") in ARALIKLAR:
            c.execute("UPDATE takip SET aralik = ?, sonraki = ? WHERE id = ?", (g["aralik"], time.time() + g["aralik"] * 3600, x["id"]))
        if g.get("durum") in ("acik", "durdu"):
            c.execute("UPDATE takip SET durum = ?, hata = NULL, hata_sayi = 0, sonraki = ? WHERE id = ?", (g["durum"], time.time() + 60, x["id"]))


def _bildir(x, metin):
    BL.herkese({"baslik": "🏷 " + x["ad"][:60], "metin": metin, "id": None, "etiket": "takip-%d" % x["id"], "sessiz": bool(vt.ayar_oku("bildirim_sessiz", True)), "adres": "/#takip"})


def isle(x, getir_=None):
    """Bir takibe bakar. Döner: 'ayni' | 'aday' | 'degisti' | 'hata' | 'durdu'."""
    t = time.time()
    try:
        s = bak(x["adres"], x["tur"], x["aranan"], getir_)
        if x["tur"] == "fiyat" and x["yontem"] in ("urun", "etiket") and s["yontem"] == "yazi":
            raise Hata("Sayfanın fiyat bilgisi okunamadı.")      # kesin bilgi kaybolunca rastgele bir sayıya düşüp yanlış alarm verme
        if x["tur"] == "fiyat" and x["para"] and s["para"] != x["para"]:
            raise Hata("Para birimi değişmiş görünüyor (%s → %s)." % (x["para"], s["para"]))
    except Hata as e:
        n = x["hata_sayi"] + 1
        dur = n >= (3 if isinstance(e, Izinsiz) else 8)
        with vt.Islem() as c:
            c.execute("UPDATE takip SET hata = ?, hata_sayi = ?, durum = ?, son_bakis = ?, sonraki = ? WHERE id = ?",
                      (str(e)[:200], n, "durdu" if dur else "acik", vt.simdi(), t + min(24, x["aralik"] * n) * 3600, x["id"]))
        if dur:
            _bildir(x, "Takip durdu: %s" % e)
        return "durdu" if dur else "hata"
    yeni = s["fiyat"] if x["tur"] == "fiyat" else int(s["var_mi"])
    eski = x["deger"] if x["tur"] == "fiyat" else x["var_mi"]
    if eski is not None and abs(float(yeni) - float(eski)) < 0.005:
        with vt.Islem() as c:
            c.execute("UPDATE takip SET hata = NULL, hata_sayi = 0, aday = NULL, son_bakis = ?, sonraki = ? WHERE id = ?", (vt.simdi(), t + x["aralik"] * 3600, x["id"]))
        return "ayni"
    if x["aday"] != repr(float(yeni)):      # ilk kez görülen farklı değer: 10 dk sonra doğrula
        with vt.Islem() as c:
            c.execute("UPDATE takip SET aday = ?, son_bakis = ?, sonraki = ? WHERE id = ?", (repr(float(yeni)), vt.simdi(), t + 600, x["id"]))
        return "aday"
    with vt.Islem() as c:
        if x["tur"] == "fiyat":
            c.execute("UPDATE takip SET onceki = deger, deger = ?, en_dusuk = ?, degisim = ?, aday = NULL, hata = NULL, hata_sayi = 0, son_bakis = ?, sonraki = ? WHERE id = ?",
                      (yeni, min(yeni, x["en_dusuk"] or yeni), vt.simdi(), vt.simdi(), t + x["aralik"] * 3600, x["id"]))
        else:
            c.execute("UPDATE takip SET var_mi = ?, degisim = ?, aday = NULL, hata = NULL, hata_sayi = 0, son_bakis = ?, sonraki = ? WHERE id = ?",
                      (yeni, vt.simdi(), vt.simdi(), t + x["aralik"] * 3600, x["id"]))
        c.execute("INSERT INTO takip_olcum (takip_id, zaman, deger, metin) VALUES (?, ?, ?, ?)",
                  (x["id"], vt.simdi(), yeni if x["tur"] == "fiyat" else None, None if x["tur"] == "fiyat" else ("var" if yeni else "yok")))
        c.execute("DELETE FROM takip_olcum WHERE takip_id = ? AND id NOT IN (SELECT id FROM takip_olcum WHERE takip_id = ? ORDER BY id DESC LIMIT 1000)", (x["id"], x["id"]))
    if x["tur"] == "fiyat":
        if x["hedef"] and yeni > x["hedef"]:      # hedef konduysa yalnız hedefe inince haber ver
            return "degisti"
        yon = "düştü" if yeni < eski else "yükseldi"
        _bildir(x, "%s %s → %s (%%%.0f)%s" % ("Hedefe indi:" if x["hedef"] else "Fiyat %s:" % yon, para_yaz(eski, x["para"]), para_yaz(yeni, x["para"]), abs(yeni - eski) / eski * 100, ""))
    else:
        _bildir(x, "«%s» yazısı sayfada %s." % (x["aranan"], "göründü" if yeni else "artık yok"))
    return "degisti"


def bir_tur(getir_=None):
    tablolar()
    n = 0
    for x in vt.oku("SELECT * FROM takip WHERE durum = 'acik' AND sonraki <= ? ORDER BY sonraki LIMIT 5", time.time()):
        isle(x, getir_)
        n += 1
    return n


def _uye_turu(u):
    with vt.baglam(u):
        if vt.var_mi():
            bir_tur()


async def zamanlayici():
    from . import kimlik as K
    while True:
        await asyncio.sleep(60)
        try:
            if ayar.kok_hazir():
                await asyncio.to_thread(bir_tur)
                for u in await asyncio.to_thread(K.acik_uyeler):
                    try:
                        await asyncio.to_thread(_uye_turu, u)
                    except Exception:      # noqa: BLE001
                        pass
        except Exception:      # noqa: BLE001 — sonraki turda yeniden denenir
            pass
