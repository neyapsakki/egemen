"""2.5.8 — İnternette arama. Sıra: SearXNG (kuruluysa) → Tavily (ücretsiz anahtar girildiyse) → DuckDuckGo → Vikipedi → bilgisayardaki internetsiz Vikipedi.
24.12.2026 (iş 78, 94): her arama boş dönüyordu — Vikipedi, tarayıcı gibi görünen programı geri çeviriyor (kimliğini söyleyeni kabul eder); DuckDuckGo çok sorulunca
«insan mısın» diye soruyor. İnsan sınaması DOLANILMAZ: o motor bir süre dinlendirilir, ötekine geçilir.
Tavily: ayda 1.000 arama ücretsiz, kart istemez. Anahtarı yalnız kullanıcı girer (ARAMA-ANAHTARI.cmd); bu bilgisayarda gizli klasörde durur, hiçbir yere yazdırılmaz."""
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from . import SURUM, ayar

KIMLIK = "BilginEkip/%s (https://blog.bilgin.biz.tr; kisisel asistan) Python-urllib/%d.%d" % (SURUM, *sys.version_info[:2])
ANAHTAR = "tavily.anahtar"
SINAMA = re.compile(r"bots use DuckDuckGo too|anomaly-modal|Select all squares|unusual traffic", re.I)

BOS_SOZ = set("için nasıl neler nedir hangi olan ilgili yapılabilir hakkında örnekleri yöntemleri with from that what".split())


class Dinlen(Exception):
    """Motor «yavaşla» dedi ya da insan sınaması istedi: sn saniye sorulmaz."""

    def __init__(self, metin, sn):
        super().__init__(metin)
        self.sn = sn


def _dosya():
    return ayar.KOK / "gunluk" / "arama-durum.json"


def _durum():
    try:
        d = json.loads(_dosya().read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _yaz(ad, son):
    d = _durum()
    d[ad] = son
    try:
        _dosya().parent.mkdir(parents=True, exist_ok=True)
        _dosya().write_text(json.dumps(d), encoding="utf-8")
    except OSError:
        pass


def duz_adres(u):
    """«https://tr.wikipedia.org/wiki/Enerji_verimliliği» → tarayıcının yaptığı gibi kodlanmış adres (iş 94: 'ascii' hatası)."""
    p = urllib.parse.urlsplit(str(u).strip())
    try:
        ev = p.hostname.encode("idna").decode() if p.hostname and not p.hostname.isascii() else p.hostname or ""
    except UnicodeError:
        ev = p.hostname or ""
    if p.port:
        ev += ":%d" % p.port
    return urllib.parse.urlunsplit((p.scheme, ev, urllib.parse.quote(p.path, safe="/%:@!$&'()*+,;=~-._"), urllib.parse.quote(p.query, safe="=&%/:?@!$'()*+,;~-._"), ""))


def getir(adres, veri=None, baslik=None, sure=20):
    r = urllib.request.Request(duz_adres(adres), data=veri, headers=dict({"User-Agent": KIMLIK, "Accept-Language": "tr,en;q=0.8"}, **(baslik or {})))
    try:
        with urllib.request.urlopen(r, timeout=sure) as c:
            return c.read(4_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as h:
        if h.code in (429, 432, 433):
            b = h.headers.get("Retry-After") or ""
            raise Dinlen("çok sorulmuş (%d)" % h.code, max(60, min(int(b), 6 * 3600)) if b.isdigit() else 900) from None
        raise


def _temiz(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", t or ""))).strip()


def searxng(q, n):
    k = (ayar.oku().get("arama") or {}).get("searxng")
    if not k:
        return None
    return [(r.get("title", ""), r.get("url"), r.get("content", "")) for r in json.loads(getir(k.rstrip("/") + "/search?format=json&q=" + urllib.parse.quote(q))).get("results", [])[:n]]


def tavily(q, n):
    k = (ayar.gizli_oku(ANAHTAR) or "").strip()
    if not k:
        return None
    j = json.loads(getir("https://api.tavily.com/search", json.dumps({"query": q[:390], "max_results": min(n, 10), "search_depth": "basic"}).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + k}))
    return [(r.get("title", ""), r.get("url"), r.get("content", "")) for r in j.get("results") or []]


def duckduckgo(q, n):
    t = getir("https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": q, "kl": "tr-tr"}))
    if SINAMA.search(t) and "result__a" not in t:
        raise Dinlen("insan sınaması istedi", 1800)
    l = []
    for p in re.split(r'(?=<a[^>]+class="result__a")', t)[1:]:
        m = re.match(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', p, re.S)
        if not m:
            continue
        u = html.unescape(m[1])
        u = (urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get("uddg") or [u])[0]
        if u.startswith("//"):
            u = "https:" + u
        if "duckduckgo.com/y.js" in u:      # reklam
            continue
        o = re.search(r'class="result__snippet"[^>]*>(.*?)</a>', p, re.S)
        l.append((_temiz(m[2]), u, _temiz(o[1]) if o else ""))
    return l[:n]


def _viki_sor(dil, q, n):
    j = json.loads(getir("https://%s.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=%d&srsearch=%s" % (dil, min(n, 4), urllib.parse.quote(q))))
    return [(r["title"], "https://%s.wikipedia.org/wiki/%s" % (dil, urllib.parse.quote(r["title"].replace(" ", "_"))), _temiz(r.get("snippet"))) for r in j.get("query", {}).get("search", [])]


def vikipedi(q, n):
    """Vikipedi bütün kelimeleri birden arar; uzun soruda hiçbir şey bulmaz. Boşsa kelimelerden herhangi biri yeter."""
    if re.fullmatch(r"[\x00-\x7f]+", q) and re.search(r"(?i)\b(energy|heat|oven|bakery|bread|efficiency|recovery|saving|insulation|industrial|how|what|the|of|and|for|water|power|cost|health|machine|system|process|industry|management|production|history|effects?|types?)\b", q):
        return _viki_sor("en", q, n)      # 2.5.9 (iş 111): İngilizce söz Türkçe Vikipedi'de aranınca «heat» için NBA maçları geliyordu
    l = _viki_sor("tr", q, n)
    k = [x for x in dict.fromkeys(re.findall(r"\w{4,}", q)) if x.lower() not in BOS_SOZ][:8]
    if not l and len(k) > 1:
        l = _viki_sor("tr", " OR ".join(k), n)
    return l + _viki_sor("en", q, n)


def doaj(q, n):
    """Açık erişimli hakemli dergiler (DOAJ, resmî ücretsiz arabirim; DergiPark dergilerinin çoğu da burada). Özetin kendisi gelir: [(başlık, adres, özet)]."""
    j = json.loads(getir("https://doaj.org/api/search/articles/%s?pageSize=%d" % (urllib.parse.quote(q, safe=""), n), sure=15))
    l = []
    for r in j.get("results") or []:
        b = r.get("bibjson") or {}
        u = next((x.get("url") for x in b.get("link") or [] if x.get("type") == "fulltext" and str(x.get("url")).startswith("http")), "") or next(("https://doi.org/" + str(x.get("id")) for x in b.get("identifier") or [] if x.get("type") == "doi"), "")
        if u and len(b.get("abstract") or "") > 300:
            l.append((_temiz(b.get("title")), u, _temiz(b["abstract"])[:3500], "%s, %s" % ((b.get("journal") or {}).get("title") or "dergi", b.get("year") or "")))
    return l


def yerel_vikipedi(q, n):
    from .uzman import vikipedi as V
    if not V.var():
        return None
    return [(a, "https://tr.wikipedia.org/wiki/" + urllib.parse.quote(str(a).replace(" ", "_")), m + "  (tamamı bu bilgisayarda: belge_oku no=\"v:%s\")" % a) for a, m in V.ara(q, min(n, 5))]


MOTOR = [("SearXNG", searxng), ("Tavily", tavily), ("DuckDuckGo", duckduckgo), ("Vikipedi", vikipedi), ("İnternetsiz Vikipedi", yerel_vikipedi)]


def ara(q, adet=8):
    """Döner: ([(başlık, adres, özet, motor)], [neden bulunamadı…])."""
    l, gor, hata, d = [], set(), [], _durum()
    for ad, f in MOTOR:
        if len(l) >= adet or ad == "İnternetsiz Vikipedi" and any(m == "Vikipedi" for *_, m in l):
            continue
        if d.get(ad, 0) > time.time():
            hata.append("%s dinleniyor (%d dk)" % (ad, (d[ad] - time.time()) / 60 + 1))
            continue
        try:
            r = f(q, adet)
        except Dinlen as h:
            _yaz(ad, time.time() + h.sn)
            hata.append("%s: %s" % (ad, h))
            continue
        except Exception as h:      # noqa: BLE001 — ağ, biçim: öteki motora geçilir
            hata.append("%s: %s" % (ad, str(h)[:120]))
            continue
        for b, u, o in r or []:
            if u and u.startswith("http") and u not in gor and len(l) < adet + 2:
                gor.add(u)
                l.append((b.strip()[:150], u, re.sub(r"\s+", " ", o or "").strip()[:300], ad))
    return l, hata


def guclu():
    """Vikipedi dışında, şu an sorulabilecek bir arama yeri var mı? Yoksa boşuna beklenmez (2.9.63)."""
    d, t = _durum(), time.time()
    return bool((ayar.oku().get("arama") or {}).get("searxng")) or d.get("DuckDuckGo", 0) <= t or bool((ayar.gizli_oku(ANAHTAR) or "").strip()) and d.get("Tavily", 0) <= t


def anahtar_gir():
    """Kullanıcının kendi anahtarını kendisinin girdiği küçük pencere (yazılan görünmez)."""
    import getpass
    print("Tavily anahtarını yapıştırın (sağ tık yapıştırır, yazı görünmez), sonra Enter'a basın.\n")
    k = re.sub(r"\s", "", getpass.getpass("Anahtar: "))
    if not re.fullmatch(r"tvly-[\w-]{10,200}", k):
        print("\n✘ Bu bir Tavily anahtarına benzemiyor («tvly-» ile başlar). Hiçbir şey değişmedi.")
        return 1
    eski = ayar.gizli_oku(ANAHTAR)
    ayar.gizli_yaz(ANAHTAR, k)
    try:
        r = tavily("ekmek fırını enerji tasarrufu", 3)
    except Exception as h:      # noqa: BLE001
        ayar.gizli_yaz(ANAHTAR, eski) if eski else ayar.gizli_sil(ANAHTAR)
        print("\n✘ Anahtar kabul edilmedi (%s). Eski ayar duruyor." % str(h)[:80])
        return 1
    _yaz("Tavily", 0)
    print("\n✔ Tamam, arama çalışıyor. Örnek sonuç: %s" % (r[0][0] if r else "-"))
    return 0


if __name__ == "__main__":
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["anahtar"]:
        sys.exit(anahtar_gir())
    s, h = ara(" ".join(sys.argv[1:]) or "ekmek")
    print("\n".join("%s\n   %s  [%s]" % (b, u, m) for b, u, _, m in s) or "Sonuç yok.", "\n" + "; ".join(h) if h else "")
