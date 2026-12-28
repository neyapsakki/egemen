"""Bilgin Depo 1.7 — Video (işletme sahibi 17.12.2026 07:50–07:53: «YouTube gibi, daha kapsamlı; canlı yayınlar, Türkiye'deki ve
dünyadaki canlı TV'ler. Siteden çok doğrudan videoları bulsun. Gerçekten erişip girebildiğim şeyler olsun, gereksiz hiçbir şey olmasın.
Herkes görsün.»)

İki kaynak:
  * YouTube araması: YouTube'un kendi web arama ucu (anahtar gerekmez). Sonuçlar kişiye göre süzülmez (giriş yok, geçmiş yok).
    Yalnız GERÇEKTEN oynayabilecekleri döner: kısa videolar (Shorts), henüz başlamamış yayınlar, «üyelere özel» videolar ve başka
    sitelerde oynatılması kapalı videolar (YouTube'un oEmbed cevabı 401/403) elenir. Oynatma YouTube'un kendi gizlilik kipindeki
    oynatıcısıyla (youtube-nocookie.com) olur; reklamlar sökülmez (YouTube kuralı).
  * Canlı TV: herkese açık, ücretsiz yayın listesi (iptv-org). Program her gece (ve ilk açılışta) her kanalı KENDİSİ dener: liste,
    görüntü listesi ve ilk görüntü parçası Depo sayfasından (tarayıcıdan) gerçekten çekilebiliyor mu (https + izinli kaynak). Çekilemeyen,
    şifreli / özel başlık isteyen, yetişkin, alışveriş kanalları ve yasal nedenle listeden çıkarılanlar hiç görünmez. Sitede oynamayan bir
    kanal olursa sayfa bildirir; o kanal bir sonraki denemeye kadar listeden düşer.
Favoriler / geçmiş her kişinin kendi veritabanında (ayar tablosu, «video_» önekli anahtarlar). Yeni ağ kapısı yok; dışarıya yalnız çıkış."""
import asyncio
import json
import os
import random
import re
import time
from urllib.parse import urljoin

import httpx

from . import ayar, vt

YT_ARA = "https://www.youtube.com/youtubei/v1/search?prettyPrint=false"
YT_SURUM = os.environ.get("DEPO_YT_SURUM", "2.20251201.01.00")
YT_OEMBED = "https://www.youtube.com/oembed"
KOKEN = ayar.TUNEL_KOKEN                    # kanal denemesi bu kaynaktan (sayfanın kendi adresi) yapılmış gibi sorulur
IPTV = os.environ.get("DEPO_IPTV", "https://iptv-org.github.io/api")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

# YouTube arama süzgeçleri (YouTube'un kendi «params» değerleri)
SUZGEC = {"video": "EgIQAQ==", "yeni": "EgQIAxAB", "uzun": "EgQQARgC", "canli": "EgJAAQ==", "izlenen": "CAMSAhAB",
          # 1.8.4 (işletme sahibi 18.12 07:52: «güncel, trend videolar en başta; yeni tarih / ilgi çekici seçebileyim»)
          "trend": "CAMSBAgDEAE=",      # bu hafta yüklenen, en çok izlenen önce
          "trend_ay": "CAMSBAgEEAE=",   # bu ay yüklenen, en çok izlenen önce
          "bugun": "CAISBAgCEAE=",      # bugün yüklenen, en yeni önce
          "tarih": "CAISAhAB"}          # en yeni önce (tarih sırası)
KESFET_SIRA = {"trend": ["trend", "trend", "trend_ay"], "yeni": ["bugun", "bugun", "yeni"], "ilgi": ["video", "uzun", "uzun", "yeni", "izlenen"],
               "klasik": ["izlenen"]}
TREND_GENEL = ["türkçe", "türkiye", "vlog türkçe", "komik videolar", "yeni şarkı", "belgesel", "yemek tarifi", "maç özeti", "oyun türkçe",
               "röportaj", "gezi vlog", "teknoloji", "bilim", "eğlence", "podcast türkçe", "dizi fragman", "film fragman türkçe"]

KATEGORI = {
    "general": "Genel", "news": "Haber", "documentary": "Belgesel", "science": "Bilim", "education": "Eğitim", "kids": "Çocuk",
    "animation": "Çizgi film", "movies": "Film", "series": "Dizi", "music": "Müzik", "sports": "Spor", "entertainment": "Eğlence",
    "comedy": "Komedi", "culture": "Kültür", "travel": "Gezi", "outdoor": "Doğa", "cooking": "Yemek", "lifestyle": "Yaşam",
    "family": "Aile", "business": "Ekonomi", "classic": "Klasik", "religious": "Din", "legislative": "Meclis", "weather": "Hava durumu",
    "auto": "Otomobil", "relax": "Dinlendirici", "public": "Kamu",
}
ELE_KATEGORI = {"xxx", "shop"}             # yetişkin ve alışveriş (tele-satış) kanalları hiç görünmez

_istemci = None


def istemci():
    global _istemci
    if _istemci is None:
        _istemci = httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=6.0), follow_redirects=True, headers={"User-Agent": UA},
                                     limits=httpx.Limits(max_connections=64, max_keepalive_connections=16))
    return _istemci


class Hata(Exception):
    pass


# ------------------------------------------------------------------ küçük önbellek
_ON = {}


def _on_al(k):
    v = _ON.get(k)
    if v and v[0] > time.time():
        return v[1]
    return None


def _on_koy(k, deger, sure):
    if len(_ON) > 500:
        simdi = time.time()
        for a in [a for a, v in _ON.items() if v[0] < simdi][:300] or list(_ON)[:200]:
            _ON.pop(a, None)
    _ON[k] = (time.time() + sure, deger)


# ------------------------------------------------------------------ YouTube
def _metin(o):
    if not o:
        return ""
    if isinstance(o, dict):
        if "simpleText" in o:
            return o["simpleText"]
        return "".join(r.get("text", "") for r in o.get("runs") or [])
    return str(o)


def _gez(o, ad, cikti):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == ad:
                cikti.append(v)
            else:
                _gez(v, ad, cikti)
    elif isinstance(o, list):
        for x in o:
            _gez(x, ad, cikti)
    return cikti


def _video(v):
    """YouTube'un videoRenderer kaydı → sade kayıt. Oynatılamayacak olanlar None."""
    vid = v.get("videoId")
    if not vid or not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
        return None
    if v.get("upcomingEventData"):                    # henüz başlamamış yayın / gösterim
        return None
    rozet = [((b.get("metadataBadgeRenderer") or {}).get("style") or "") for b in v.get("badges") or []]
    etiket = " ".join(_metin((b.get("metadataBadgeRenderer") or {}).get("label")) or "" for b in v.get("badges") or []).lower()
    if any("MEMBERS_ONLY" in r for r in rozet) or "üyelere özel" in etiket or "members only" in etiket:
        return None
    canli = any("LIVE" in r for r in rozet) or any("LIVE" in ((t.get("thumbnailOverlayTimeStatusRenderer") or {}).get("style") or "")
                                                     for t in v.get("thumbnailOverlays") or [])
    sure = _metin(v.get("lengthText"))
    if not canli and not sure:                        # süresi olmayan ve canlı olmayan: genelde kapalı / işlenmemiş
        return None
    kanal = v.get("ownerText") or v.get("longBylineText") or v.get("shortBylineText")
    kanal_id = ""
    try:
        kanal_id = kanal["runs"][0]["navigationEndpoint"]["browseEndpoint"]["browseId"]
    except (KeyError, IndexError, TypeError):
        pass
    izlenme = _metin(v.get("shortViewCountText")) or _metin(v.get("viewCountText"))
    return {"tur": "yt", "id": vid, "baslik": _metin(v.get("title"))[:200], "kanal": _metin(kanal)[:120], "kanal_id": kanal_id,
            "sure": "" if canli else sure, "izlenme": izlenme[:40], "zaman": _metin(v.get("publishedTimeText"))[:40], "canli": canli,
            "kaynak": "YouTube",
            "resim": "https://i.ytimg.com/vi/%s/mqdefault.jpg" % vid}


async def _yt_istek(govde, adres=None):
    govde = dict(govde, context={"client": {"clientName": "WEB", "clientVersion": YT_SURUM, "hl": "tr", "gl": "TR"}})
    try:
        r = await istemci().post(adres or YT_ARA, json=govde, headers={"Accept-Language": "tr-TR,tr;q=0.9", "Origin": "https://www.youtube.com"})
    except httpx.HTTPError:
        raise Hata("YouTube'a ulaşılamadı. İnternet bağlantısını kontrol edip yeniden deneyin.")
    if r.status_code != 200:
        raise Hata("YouTube şu an cevap vermedi (%d). Birazdan yeniden deneyin." % r.status_code)
    try:
        return r.json()
    except ValueError:
        raise Hata("YouTube cevabı okunamadı. Birazdan yeniden deneyin.")


# ------------------------------------------------------------------ 1.8.4 YouTube kanalları (işletme sahibi 18.12.2026 07:48:
# «YouTube'un içinde kanalları görsem, ona göre aramaları yapsam»): kanal ara, kanalın videoları, kanalın içinde ara.
YT_GEZ = "https://www.youtube.com/youtubei/v1/browse"
P_KANAL_ARA = "EgIQAg=="                       # arama: yalnız kanallar
P_KANAL_VIDEO = "EgZ2aWRlb3PyBgQKAjoA"         # kanal sayfası: «Videolar» sekmesi (yeniden eskiye)
P_KANAL_ICINDE = "EgZzZWFyY2jyBgQKAloA"        # kanal sayfası: «Ara»


def _resim_al(t):
    l = (t or {}).get("thumbnails") or (t or {}).get("sources") or []
    u = str((l[-1] if l else {}).get("url") or "")
    if u.startswith("//"):
        u = "https:" + u
    return u if u.startswith("https://") else ""


def _kanal(c):
    cid = c.get("channelId") or ""
    if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", cid):
        return None
    bilgi = [x for x in (_metin(c.get("subscriberCountText")), _metin(c.get("videoCountText"))) if x]
    return {"id": cid, "ad": _metin(c.get("title"))[:120], "resim": _resim_al(c.get("thumbnail")), "bilgi": " · ".join(bilgi)[:120]}


def _lockup(l):
    """YouTube'un yeni kanal sayfası biçimi (lockupViewModel) → sade video kaydı."""
    if "VIDEO" not in str(l.get("contentType") or "") or not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(l.get("contentId") or "")):
        return None
    md = ((l.get("metadata") or {}).get("lockupMetadataViewModel") or {})
    baslik = ((md.get("title") or {}).get("content") or "")[:200]
    sure, canli = "", False
    for b in _gez(l.get("contentImage") or {}, "thumbnailBadgeViewModel", []):
        t = str(b.get("text") or "")
        if re.fullmatch(r"\d{1,2}(:\d{2}){1,2}", t):
            sure = t
        if "LIVE" in str(b.get("badgeStyle") or "") or t.upper() in ("CANLI", "LIVE"):
            canli = True
    satir = [str(p.get("text", {}).get("content") or "") for p in _gez(md, "metadataParts", []) for p in (p if isinstance(p, list) else [p])]
    if not baslik or (not sure and not canli):
        return None
    vid = l["contentId"]
    return {"tur": "yt", "id": vid, "baslik": baslik, "kanal": "", "kanal_id": "", "sure": "" if canli else sure, "izlenme": (satir[0] if satir else "")[:40],
            "zaman": (satir[1] if len(satir) > 1 else "")[:40], "canli": canli, "kaynak": "YouTube", "resim": "https://i.ytimg.com/vi/%s/mqdefault.jpg" % vid}


async def yt_kanal_ara(q):
    q = (q or "").strip()[:150]
    if not q:
        raise Hata("Aranacak kanal adını yazın.")
    k = ("kanal-ara", q)
    v = _on_al(k)
    if v is not None:
        return v
    j = await _yt_istek({"query": q, "params": P_KANAL_ARA})
    gor, l = set(), []
    for c in _gez(j, "channelRenderer", []):
        x = _kanal(c)
        if x and x["id"] not in gor:
            gor.add(x["id"])
            l.append(x)
    v = {"kanallar": l}
    _on_koy(k, v, 1800)
    return v


async def yt_kanal(cid, q="", devam=None):
    """Kanalın videoları (yeniden eskiye) ya da kanalın içinde arama; «Daha fazla» için devam."""
    if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", cid or ""):
        raise Hata("Geçersiz kanal.")
    q = (q or "").strip()[:150]
    k = ("kanal", cid, q, devam)
    v = _on_al(k)
    if v is not None:
        return v
    govde = {"continuation": devam} if devam else dict({"browseId": cid, "params": P_KANAL_ICINDE if q else P_KANAL_VIDEO}, **({"query": q} if q else {}))
    j = await _yt_istek(govde, YT_GEZ)
    meta = (_gez(j, "channelMetadataRenderer", []) or [{}])[0]
    kanal = {"id": cid, "ad": str(meta.get("title") or "")[:120], "resim": _resim_al(meta.get("avatar")), "aciklama": str(meta.get("description") or "")[:300]}
    ham = [_video(x) for x in _gez(j, "videoRenderer", [])] + [_lockup(x) for x in _gez(j, "lockupViewModel", [])]
    gor, adaylar = set(), []
    for x in ham:
        if x and x["id"] not in gor:
            gor.add(x["id"])
            x["kanal"] = x["kanal"] or kanal["ad"]
            x["kanal_id"] = cid
            adaylar.append(x)
    izin = await asyncio.gather(*[_oynar_mi(x["id"]) for x in adaylar])
    sonuc = [x for x, i in zip(adaylar, izin) if i]
    tok = [t.get("token") for t in _gez(j, "continuationCommand", []) if t.get("token")]
    v = {"kanal": kanal, "sonuc": sonuc, "devam": tok[-1] if tok else None}
    _on_koy(k, v, 900)
    return v


async def yt_bilgi(vid):
    """1.8.3 (işletme sahibi 18.12 06:56: «videonun kaç gün önce yayınlandığı ve tam tarihi yazsın»): yayın tarihi ve izlenme. 12 saat akılda."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid or ""):
        raise Hata("Geçersiz video.")
    k = ("bilgi", vid)
    v = _on_al(k)
    if v is not None:
        return v
    try:
        r = await istemci().post("https://www.youtube.com/youtubei/v1/player", json={"videoId": vid, "context": {"client": {
            "clientName": "WEB", "clientVersion": YT_SURUM, "hl": "tr", "gl": "TR"}}}, headers={"Origin": "https://www.youtube.com"}, timeout=8.0)
        j = r.json() if r.status_code == 200 else {}
    except (httpx.HTTPError, ValueError):
        j = {}
    mf = (j.get("microformat") or {}).get("playerMicroformatRenderer") or {}
    t = str(mf.get("publishDate") or mf.get("uploadDate") or "")[:10]
    izl = (j.get("videoDetails") or {}).get("viewCount")
    v = {"tarih": t if re.fullmatch(r"\d{4}-\d{2}-\d{2}", t) else "", "izlenme": int(izl) if str(izl or "").isdigit() else None}
    _on_koy(k, v, 43200 if v["tarih"] else 600)
    return v


async def _oynar_mi(vid):
    """Başka sitede (bizim sayfada) oynatılabiliyor mu? YouTube'un oEmbed ucu kapalı videolar için 401/403 döner. 24 saat akılda."""
    k = ("oe", vid)
    v = _on_al(k)
    if v is not None:
        return v
    try:
        r = await istemci().get(YT_OEMBED, params={"url": "https://www.youtube.com/watch?v=" + vid, "format": "json"}, timeout=5.0)
        sonuc = r.status_code == 200
        if r.status_code >= 500:            # YouTube'un kendi geçici hatası: eleme (göster), akılda tutma
            return True
    except httpx.HTTPError:
        return True
    _on_koy(k, sonuc, 86400)
    return sonuc


async def yt_ara(q, suzgec="video", devam=None):
    q = (q or "").strip()[:150]
    if not devam and not q:
        raise Hata("Aranacak bir şey yazın.")
    if suzgec not in SUZGEC:
        suzgec = "video"
    k = ("ara", q, suzgec, devam)
    v = _on_al(k)
    if v is not None:
        return v
    j = await _yt_istek({"continuation": devam} if devam else {"query": q, "params": SUZGEC[suzgec]})
    ham = [_video(x) for x in _gez(j, "videoRenderer", [])]
    gorulen, adaylar = set(), []
    for x in ham:
        if x and x["id"] not in gorulen:
            gorulen.add(x["id"])
            adaylar.append(x)
    if suzgec == "canli":
        adaylar = [x for x in adaylar if x["canli"]]
    izin = await asyncio.gather(*[_oynar_mi(x["id"]) for x in adaylar])
    sonuc = [x for x, i in zip(adaylar, izin) if i]
    tok = [t.get("token") for t in _gez(j, "continuationCommand", []) if t.get("token")]
    cikti = {"sonuc": sonuc, "devam": tok[-1] if tok else None, "elenen": len(adaylar) - len(sonuc)}
    _on_koy(k, cikti, 600 if suzgec != "canli" else 120)
    return cikti


KONULAR = [
    ("Belgesel", "belgesel türkçe"), ("Bilim", "bilim belgeseli"), ("Tarih", "tarih belgeseli"), ("Doğa", "doğa belgeseli 4k"),
    ("Uzay", "uzay belgeseli"), ("Teknoloji", "teknoloji inceleme"), ("Yemek", "yemek tarifi"), ("Gezi", "gezi vlog"),
    ("Müzik", "canlı konser"), ("Türkü", "türkü"), ("Spor", "maç özeti"), ("Tam film", "türk filmi full izle"),
    ("Çocuk", "çocuk çizgi film türkçe"), ("Komedi", "komedi"), ("Sohbet", "sohbet programı"),
]
SASIRT = [
    "japan street food", "documentary full", "national geographic", "deep sea creatures", "ancient civilizations documentary",
    "kuzey ışıkları", "buzul belgesel", "amazon jungle", "istanbul tarihi", "anadolu köy hayatı", "silk road documentary",
    "space station tour", "volcano eruption", "safari live", "train journey 4k", "old turkish movies", "tiny house tour",
    "how it's made", "wildlife documentary 4k", "mountain hiking", "classical music concert", "jazz live", "ottoman history",
    "life in antarctica", "street food india", "norway slow tv", "african wildlife", "ocean documentary", "inventions history",
]


async def sasirt():
    q = random.choice(SASIRT)
    s = random.choice(["video", "uzun", "izlenen"])
    j = await yt_ara(q, s)
    return dict(j, q=q, suzgec=s)


# ------------------------------------------------------------------ canlı TV (herkese açık, her gece denenen liste)
def _klasor():
    k = os.environ.get("DEPO_VIDEO_KLASOR") or os.path.join(ayar.PROGRAM, "video")
    os.makedirs(k, exist_ok=True)
    return k


def tv_dosyasi():
    return os.path.join(_klasor(), "tv.json")


TV_SURUM = 2
_TV = {"veri": None, "t": 0.0, "calisiyor": False, "ilerleme": None, "bozuk": {}}


def tv_oku():
    try:
        m = os.path.getmtime(tv_dosyasi())
    except OSError:
        return None
    if _TV["veri"] is None or m != _TV["t"]:
        try:
            with open(tv_dosyasi(), encoding="utf-8") as f:
                _TV["veri"] = json.load(f)
            _TV["t"] = m
        except (OSError, ValueError):
            return None
    return _TV["veri"]


def _kalite(s):
    m = re.match(r"(\d+)", str(s or ""))
    return int(m.group(1)) if m else 0


def _cors_ok(r):
    a = r.headers.get("access-control-allow-origin")
    return a == "*" or a == KOKEN


async def _liste_al(cl, url, bas, sinir=1500000):
    """Yayın listesini okur; gövde en çok «sinir» bayt ve 12 sn (bazı adresler liste değil, hiç bitmeyen ham yayındır: sonsuza dek okunmasın).
    Dönüş: (cevap, metin ya da None). Metin kesildiyse yarım kalan son satır atılır."""
    async with asyncio.timeout(12):
        async with cl.stream("GET", url, headers=bas, timeout=8.0) as r:
            if r.status_code != 200:
                return r, None
            govde = b""
            async for parca in r.aiter_bytes():
                govde += parca
                if b"#EXTM3U" not in govde[:1024].upper() and len(govde) >= 1024:
                    return r, None
                if len(govde) >= sinir:
                    return r, govde.decode("utf-8", "replace").rsplit("\n", 1)[0]
            return r, govde.decode("utf-8", "replace")


async def kanal_dene(url, cl=None, tarayici=True):
    """Tarayıcının yapacağını yapar: liste → (varsa) görüntü listesi → son görüntü parçasının ilk 2 KB'ı. Hepsi https olmalı, hepsi
    bu sayfanın adresine izin vermeli. Dönüş: (oynar mı, en yüksek görüntü yüksekliği ya da 0, neden)."""
    cl = cl or istemci()
    if tarayici and not url.startswith("https://"):
        return False, 0, "https değil"
    bas = {"Origin": KOKEN} if tarayici else {}
    _cors = _cors_ok if tarayici else (lambda r_: True)
    https_sart = "https://" if tarayici else "http"
    try:
        if not tarayici and not await guvenli_adres(url):
            return False, 0, "iç ağ adresi"
        r, t = await _liste_al(cl, url, bas)
        if r.status_code != 200 or not _cors(r):
            return False, 0, "liste %d" % r.status_code
        if not t or "#EXTM3U" not in t[:1024].upper():
            return False, 0, "m3u değil"
        yukseklik = 0
        if "#EXT-X-STREAM-INF" in t:
            satirlar = [s.strip() for s in t.splitlines()]
            secenek = []
            for i, s in enumerate(satirlar):
                if s.startswith("#EXT-X-STREAM-INF"):
                    m = re.search(r"RESOLUTION=\d+x(\d+)", s)
                    for s2 in satirlar[i + 1:]:
                        if s2 and not s2.startswith("#"):
                            secenek.append((int(m.group(1)) if m else 0, urljoin(str(r.url), s2)))
                            break
            if not secenek:
                return False, 0, "görüntü listesi yok"
            yukseklik = max(h for h, _ in secenek)
            alt = sorted(secenek)[0][1]       # en düşük görüntü (en hızlı deneme); hepsi aynı sunucuda
            if not alt.startswith(https_sart):
                return False, 0, "görüntü https değil"
            r, t = await _liste_al(cl, alt, bas)
            if r.status_code != 200 or not _cors(r) or not t:
                return False, yukseklik, "görüntü listesi %d" % r.status_code
        if "#EXT-X-KEY" in t and "METHOD=NONE" not in t:
            return False, yukseklik, "şifreli"
        parca = [s.strip() for s in t.splitlines() if s.strip() and not s.startswith("#")]
        if not parca:
            return False, yukseklik, "parça yok"
        p = urljoin(str(r.url), parca[-1])
        if not p.startswith(https_sart):
            return False, yukseklik, "parça https değil"
        async with cl.stream("GET", p, headers=dict(bas, Range="bytes=0-2047"), timeout=8.0) as r2:      # gövde indirilmez; yalnız cevap kodu ve izin
            if r2.status_code not in (200, 206) or not _cors(r2):
                return False, yukseklik, "parça %d" % r2.status_code
        return True, yukseklik, "tamam"
    except (httpx.HTTPError, UnicodeDecodeError, ValueError, TimeoutError) as h:
        return False, 0, type(h).__name__


async def _iptv_indir(cl):
    veri = {}
    for ad in ("channels", "streams", "logos", "blocklist"):
        r = await cl.get("%s/%s.json" % (IPTV, ad), timeout=60.0)
        r.raise_for_status()
        veri[ad] = r.json()
    return veri


def _adaylar(veri):
    """Kanal başına denenecek yayınlar (en yüksek kaliteden başlayarak). Türkiye'nin bütün kanalları; dünyada 720p ve üstü
    (kalitesi bilinmeyenler de denenir: gerçek yükseklik denemede ölçülür)."""
    yasak = {b.get("channel") for b in veri.get("blocklist") or []}
    kanallar = {}
    for c in veri["channels"]:
        if c.get("is_nsfw") or c.get("closed") or c["id"] in yasak:
            continue
        if ELE_KATEGORI & set(c.get("categories") or []):
            continue
        kanallar[c["id"]] = c
    logo = {}
    for lg in veri.get("logos") or []:
        if lg.get("channel") in kanallar and not lg.get("feed") and lg.get("url", "").startswith("https://"):
            logo.setdefault(lg["channel"], lg["url"])
    yay = {}
    for s in veri["streams"]:
        c = kanallar.get(s.get("channel"))
        u = s.get("url") or ""
        if not c or s.get("user_agent") or s.get("referrer"):
            continue
        if not (u.startswith("https://") or (c.get("country") == "TR" and u.startswith("http://"))):
            continue
        k = _kalite(s.get("quality"))
        if c.get("country") != "TR" and k and k < 720:
            continue
        yay.setdefault(c["id"], []).append((k, u))
    cikti = []
    for cid, l in yay.items():
        c = kanallar[cid]
        l = sorted(set(l), key=lambda x: -x[0])[:4]
        cikti.append({"id": cid, "ad": c.get("name") or cid, "ulke": c.get("country") or "", "turler": [x for x in c.get("categories") or [] if x in KATEGORI],
                      "logo": logo.get(cid, ""), "aday": l})
    return cikti


async def tv_denetle(sinir=None, eszaman=40):
    """Bütün listeyi baştan dener ve tv.json'u yazar: önce Türkiye, sonra dünya; liste parça parça tazelenir."""
    if _TV["calisiyor"]:
        return None
    _TV["calisiyor"] = True
    b = time.time()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=6.0), follow_redirects=True, headers={"User-Agent": UA},
                                     limits=httpx.Limits(max_connections=eszaman + 8, max_keepalive_connections=eszaman)) as cl:
            veri = await _iptv_indir(cl)
            adaylar = _adaylar(veri)
            if sinir:
                adaylar = adaylar[:sinir]
            _TV["ilerleme"] = [0, len(adaylar)]
            kilit = asyncio.Semaphore(eszaman)
            sonuc = []

            async def bir(c):
                try:
                    await asyncio.wait_for(bir_(c), 60)      # tek kanal en çok 1 dakika
                except Exception:      # noqa: BLE001
                    pass
                _TV["ilerleme"][0] += 1

            async def bir_(c):
                async with kilit:
                    bulundu = False
                    for k, u in (c["aday"] if c["ulke"] == "TR" else c["aday"][:2]):
                        tamam, yuk, _ = await kanal_dene(u, cl)
                        if tamam:
                            kal = yuk or k
                            if c["ulke"] != "TR" and kal and kal < 720:
                                bulundu = True
                                break
                            sonuc.append({"id": c["id"], "ad": c["ad"], "ulke": c["ulke"], "turler": c["turler"], "logo": c["logo"], "url": u, "kalite": kal})
                            bulundu = True
                            break
                    if not bulundu and c["ulke"] == "TR":      # 1.8: tarayıcıdan doğrudan açılmayan Türk kanalı sunucu üzerinden (vekil) denenir
                        for k, u in c["aday"]:
                            tamam, yuk, _ = await kanal_dene(u, cl, tarayici=False)
                            if tamam:
                                sonuc.append({"id": c["id"], "ad": c["ad"], "ulke": c["ulke"], "turler": c["turler"], "logo": c["logo"], "url": u,
                                              "kalite": yuk or k, "vekil": True})
                                break

            eski = {k["id"]: k for k in (tv_oku() or {}).get("kanallar") or []}
            denenen = set()

            def yaz(bitti):
                # henüz yeniden denenmemiş kanallar önceki listeden kalır; liste parça parça tazelenir
                l = sonuc + [k for i, k in eski.items() if i not in denenen]
                l.sort(key=lambda x: (x["ulke"] != "TR", x["ad"].lower()))
                d_ = {"zaman": time.strftime("%Y-%m-%d %H:%M"), "sure_sn": int(time.time() - b), "denenen": _TV["ilerleme"][0], "kanallar": l,
                      "surum": TV_SURUM if bitti else 0}      # yarım liste «eski» sayılır: program o sırada kapanırsa açılışta yeniden denenir
                gec = tv_dosyasi() + ".yeni"
                with open(gec, "w", encoding="utf-8") as f:
                    json.dump(d_, f, ensure_ascii=False)
                os.replace(gec, tv_dosyasi())
                return d_

            # önce Türkiye (birkaç dakikada liste görünür), sonra dünya (uzun sürer; her 600 kanalda liste yazılır)
            tr = [c for c in adaylar if c["ulke"] == "TR"]
            dunya = [c for c in adaylar if c["ulke"] != "TR"]
            for grup in [tr] + [dunya[i:i + 600] for i in range(0, len(dunya), 600)]:
                await asyncio.gather(*[bir(c) for c in grup])
                denenen.update(c["id"] for c in grup)
                d = yaz(False)
                if grup is tr:
                    ayar.olcum("video", "Türkiye kanalları denendi", "%d/%d oynuyor" % (len(sonuc), len(tr)), "%d sn" % d["sure_sn"])
            denenen.update(eski)
            d = yaz(True)
        _TV["bozuk"].clear()
        ayar.olcum("video", "canlı TV denendi", "%d/%d kanal oynuyor" % (len(sonuc), len(adaylar)), "%d sn" % d["sure_sn"])
        return d
    except Exception as h:      # noqa: BLE001  liste indirilemezse eski liste aynen durur
        ayar.olcum("video", "canlı TV denemesi yapılamadı", type(h).__name__, str(h)[:200])
        return None
    finally:
        _TV["calisiyor"] = False
        _TV["ilerleme"] = None


def tv_liste(ulke="TR", tur="", q=""):
    d = tv_oku()
    if not d:
        return {"hazir": False, "calisiyor": _TV["calisiyor"], "ilerleme": _TV["ilerleme"], "kanallar": [], "ulkeler": [], "turler": []}
    simdi = time.time()
    bozuk = {k for k, t in _TV["bozuk"].items() if t > simdi}
    hepsi = [k for k in d["kanallar"] if k["id"] not in bozuk]
    sayi = {}
    for k in hepsi:
        sayi[k["ulke"]] = sayi.get(k["ulke"], 0) + 1
    ulke = (ulke or "TR").upper()
    l = [k for k in hepsi if ulke == "HEPSI" or k["ulke"] == ulke]
    tsay = {}
    for k in l:
        for t in k["turler"]:
            tsay[t] = tsay.get(t, 0) + 1
    if tur:
        l = [k for k in l if tur in k["turler"]]
    q = (q or "").strip().lower()
    if q:
        l = [k for k in l if q in k["ad"].lower()]
    return {"hazir": True, "zaman": d["zaman"], "calisiyor": _TV["calisiyor"], "kanallar": l[:600], "toplam": len(l),
            "ulkeler": sorted(([u, n] for u, n in sayi.items()), key=lambda x: -x[1]),
            "turler": [[t, KATEGORI.get(t, t), n] for t, n in sorted(tsay.items(), key=lambda x: -x[1])]}


def tv_bozuk(kid):
    """Sayfada açılmayan kanal: bir sonraki denemeye kadar (en çok 12 saat) listeden düşer."""
    d = tv_oku() or {}
    if any(k["id"] == kid for k in d.get("kanallar") or []):
        _TV["bozuk"][kid] = time.time() + 12 * 3600
        return True
    return False


async def tv_zamanlayici():
    """İlk açılışta liste yoksa / 20 saatten eskiyse 3 dk sonra; sonra her gece 04:40'ta (Korgun'un yoğun saatlerinin dışında)."""
    await asyncio.sleep(float(os.environ.get("DEPO_VIDEO_ILK_BEKLE", "180")))
    while True:
        try:
            yas = time.time() - os.path.getmtime(tv_dosyasi())
        except OSError:
            yas = 1e9
        if (tv_oku() or {}).get("surum") != TV_SURUM:      # 1.8: eski düzen liste (vekil kanallar yok) → bir kez yeniden denenir; o sırada eski liste görünür
            yas = 1e9
        if yas > 20 * 3600:
            await tv_denetle()
        simdi = time.localtime()
        hedef = time.mktime((simdi.tm_year, simdi.tm_mon, simdi.tm_mday, 4, 40, 0, 0, 0, -1))
        if hedef <= time.time():
            hedef += 86400
        await asyncio.sleep(min(max(60, hedef - time.time()), 6 * 3600))
        if abs(time.time() - hedef) < 120:
            await tv_denetle()


# ------------------------------------------------------------------ favoriler / geçmiş (kişinin kendi veritabanı)
_ALAN = ("tur", "id", "baslik", "kanal", "resim", "sure", "canli", "logo", "ulke", "url", "kalite", "embed", "kaynak", "dikey", "muzik", "klasor")
TURLER = ("yt", "tv", "dm", "vm", "ia", "nasa", "pt", "wm", "dosya")      # 1.8.3: «dosya» = kişinin kendi müzik dosyası (albümde)


def _temiz(o):
    if not isinstance(o, dict) or o.get("tur") not in TURLER or not o.get("id") or len(str(o["id"])) > (600 if o.get("tur") == "dosya" else 200):
        raise Hata("Geçersiz video.")
    x = {k: o.get(k) for k in _ALAN if o.get(k) not in (None, "")}
    for k in ("baslik", "kanal"):
        if k in x:
            x[k] = str(x[k])[:200]
    if x["tur"] == "yt" and not re.fullmatch(r"[A-Za-z0-9_-]{11}", str(x["id"])):
        raise Hata("Geçersiz video.")
    if x["tur"] == "dosya" and (".." in str(x["id"]).replace("\\", "/").split("/") or str(x["id"]).startswith(("/", "\\"))):
        raise Hata("Geçersiz dosya.")
    if "muzik" in x:
        x["muzik"] = bool(x["muzik"])
    for k in ("resim", "logo", "url", "embed"):
        if k in x and not str(x[k]).startswith("https://"):
            x.pop(k)
    return x


def benim():
    """Kayıtlı TV kanallarının yayın adresi her açılışta güncel listeden alınır (kanal adresini değiştirse de favori çalışır)."""
    guncel = {k["id"]: k for k in (tv_oku() or {}).get("kanallar") or []}

    def tazele(l):
        for x in l:
            if x.get("tur") == "tv" and x.get("id") in guncel:
                x["url"] = guncel[x["id"]]["url"]
                x["kalite"] = guncel[x["id"]].get("kalite")
                x["vekil"] = bool(guncel[x["id"]].get("vekil"))
        return l
    ay = vt.ayar_oku("video_ayar", {}) or {}
    ayar_ = {"gecmis_kaydet": ay.get("gecmis_kaydet", True) is not False, "arama_kaydet": ay.get("arama_kaydet", True) is not False,
             "kesfet_sira": ay.get("kesfet_sira") if ay.get("kesfet_sira") in SIRALAR else "trend"}
    return {"favoriler": tazele(vt.ayar_oku("video_fav", []) or []),
            "gecmis": tazele(vt.ayar_oku("video_gecmis", []) or []) if ayar_["gecmis_kaydet"] else [],
            "aramalar": (vt.ayar_oku("video_aramalar", []) or []) if ayar_["arama_kaydet"] else [],
            "albumler": vt.ayar_oku("video_albumler", []) or [], "kanallar": vt.ayar_oku("video_kanallar", []) or [], "ayar": ayar_}


def _tk(t):
    """Türkçe küçük harf (İ→i, I→ı) — «Yol TÜRKÜLERİ» ile «yol türküleri» aynı sayılır."""
    return str(t).replace("İ", "i").replace("I", "ı").lower()


def _ayni(y, x):
    return y.get("tur") == x["tur"] and str(y.get("id")) == str(x["id"])


def benim_yaz(islem, oge=None, g=None):
    """1.8.3 (işletme sahibi 18.12.2026 06:45): arama geçmişi (tek tek / hepsini sil), izleme geçmişinden tek silme, «geçmişi kaydetme»
    ayarları, albümler (aç, adını değiştir, sil, parça ekle / çıkar; internetteki müzik videosu da kendi MP3'i de girer)."""
    g = g or {}
    with vt.Islem() as c:
        def oku(a):
            r = c.execute("SELECT deger FROM ayar WHERE anahtar = ?", (a,)).fetchone()
            try:
                return json.loads(r[0]) if r else []
            except ValueError:
                return []
        if islem == "fav-ekle":
            x = _temiz(oge)
            l = [y for y in oku("video_fav") if not (y.get("tur") == x["tur"] and y.get("id") == x["id"])]
            vt.ayar_yaz(c, "video_fav", ([dict(x, eklendi=vt.simdi())] + l)[:300])
        elif islem == "fav-sil":
            x = _temiz(oge)
            vt.ayar_yaz(c, "video_fav", [y for y in oku("video_fav") if not (y.get("tur") == x["tur"] and y.get("id") == x["id"])])
        elif islem == "gecmis-ekle":
            x = _temiz(oge)
            r_ = c.execute("SELECT deger FROM ayar WHERE anahtar = 'video_ayar'").fetchone()
            if not (r_ and json.loads(r_[0]).get("gecmis_kaydet") is False):      # kapalıysa tutulmaz
                l = [y for y in oku("video_gecmis") if not (y.get("tur") == x["tur"] and y.get("id") == x["id"])]
                vt.ayar_yaz(c, "video_gecmis", ([dict(x, izlendi=vt.simdi())] + l)[:150])
        elif islem == "gecmis-sil":
            x = _temiz(oge)
            vt.ayar_yaz(c, "video_gecmis", [y for y in oku("video_gecmis") if not _ayni(y, x)])
        elif islem == "gecmis-temizle":
            vt.ayar_yaz(c, "video_gecmis", [])
        elif islem in ("arama-ekle", "arama-sil"):
            q = " ".join(str(g.get("q") or "").split())[:120]
            if len(q) < 2:
                raise Hata("Arama boş.")
            l = [y for y in oku("video_aramalar") if _tk(y) != _tk(q)]
            kapali = False
            if islem == "arama-ekle":
                r_ = c.execute("SELECT deger FROM ayar WHERE anahtar = 'video_ayar'").fetchone()
                kapali = bool(r_ and json.loads(r_[0]).get("arama_kaydet") is False)      # kapalıysa tutulmaz
                l = [q] + l
            if not kapali:
                vt.ayar_yaz(c, "video_aramalar", l[:40])
        elif islem in ("kanal-ekle", "kanal-sil"):      # 1.8.4: kaydedilen kanallar (Favoriler → Kanallarım)
            kn = g.get("kanal") or {}
            cid = str(kn.get("id") or "")
            if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", cid):
                raise Hata("Geçersiz kanal.")
            l = [y for y in oku("video_kanallar") if y.get("id") != cid]
            if islem == "kanal-ekle":
                rs = str(kn.get("resim") or "")
                l = [{"id": cid, "ad": str(kn.get("ad") or "")[:120], "resim": rs if rs.startswith("https://") else "", "eklendi": vt.simdi()}] + l
            vt.ayar_yaz(c, "video_kanallar", l[:300])
        elif islem == "arama-temizle":
            vt.ayar_yaz(c, "video_aramalar", [])
        elif islem == "ayar" and g.get("ad") == "kesfet_sira":      # 1.8.4: Keşfet açılınca ilk ne gelsin (trend / yeni / ilgi / klasik)
            r_ = c.execute("SELECT deger FROM ayar WHERE anahtar = 'video_ayar'").fetchone()
            ay = json.loads(r_[0]) if r_ else {}
            ay["kesfet_sira"] = g.get("deger") if g.get("deger") in SIRALAR else "trend"
            vt.ayar_yaz(c, "video_ayar", ay)
        elif islem == "ayar":
            ad = g.get("ad")
            if ad not in ("gecmis_kaydet", "arama_kaydet"):
                raise Hata("Bilinmeyen ayar.")
            r_ = c.execute("SELECT deger FROM ayar WHERE anahtar = 'video_ayar'").fetchone()
            ay = json.loads(r_[0]) if r_ else {}
            ay[ad] = bool(g.get("deger"))
            vt.ayar_yaz(c, "video_ayar", ay)
            if not ay[ad]:      # kapatınca eskisi de silinir (görünmesin istendi)
                vt.ayar_yaz(c, "video_gecmis" if ad == "gecmis_kaydet" else "video_aramalar", [])
        elif islem.startswith("album-"):
            al = oku("video_albumler")
            if islem == "album-yeni":
                ad = " ".join(str(g.get("ad") or "").split())[:60]
                if not ad:
                    raise Hata("Albüm adı yazın.")
                if any(_tk(a["ad"]) == _tk(ad) for a in al):
                    raise Hata("Bu adda bir albüm zaten var.")
                al.append({"id": "a" + hashlib.sha1((ad + vt.simdi()).encode()).hexdigest()[:10], "ad": ad, "ogeler": [], "olusturma": vt.simdi()})
            else:
                a = next((a for a in al if a["id"] == g.get("id")), None)
                if not a:
                    raise Hata("Albüm bulunamadı.")
                if islem == "album-ad":
                    ad = " ".join(str(g.get("ad") or "").split())[:60]
                    if not ad:
                        raise Hata("Albüm adı yazın.")
                    a["ad"] = ad
                elif islem == "album-sil":
                    al = [b for b in al if b is not a]
                elif islem == "album-ekle":
                    x = _temiz(oge)
                    if any(_ayni(y, x) for y in a["ogeler"]):
                        raise Hata("Bu parça zaten «%s» albümünde." % a["ad"])
                    if len(a["ogeler"]) >= 500:
                        raise Hata("Bir albüme en çok 500 parça girer.")
                    a["ogeler"].append(dict(x, eklendi=vt.simdi()))
                elif islem == "album-cikar":
                    x = _temiz(oge)
                    a["ogeler"] = [y for y in a["ogeler"] if not _ayni(y, x)]
                elif islem == "album-tasi":      # sıra: yukarı / aşağı
                    x = _temiz(oge)
                    i = next((i for i, y in enumerate(a["ogeler"]) if _ayni(y, x)), None)
                    j = None if i is None else i + (-1 if g.get("yon") == "yukari" else 1)
                    if i is not None and 0 <= j < len(a["ogeler"]):
                        a["ogeler"][i], a["ogeler"][j] = a["ogeler"][j], a["ogeler"][i]
                else:
                    raise Hata("Bilinmeyen işlem.")
            vt.ayar_yaz(c, "video_albumler", al[:200])
        else:
            raise Hata("Bilinmeyen işlem.")
    return benim()


# ====================================================================== 1.8 (işletme sahibi 17.12.2026 08:27–08:32)
# «YouTube'a bağımlı olmayayım; birçok kaynaktan, her konudan video. Her açılışta yepyeni videolar denk gelsin. Kısa videolar da olsun.
#  Video'yu yalnız ben göreyim. Türkiye'nin canlı kanalları daha çok olsun.»
#   * Kaynaklar: YouTube, Dailymotion, Vimeo (seçkiler), Internet Archive, NASA, Wikimedia Commons, PeerTube. Biri bozulsa diğerleri çalışır.
#   * Keşfet: her seferinde rastgele konular + bütün kaynaklar; daha önce gösterilen video bir daha gelmez (kişinin «görülenler» listesi).
#   * Kısa: dikey kısa videolar (YouTube Shorts + Dailymotion'ın 1 dakikadan kısa videoları), yine görülmemişler.
#   * Canlı TV vekili: tarayıcının doğrudan açamadığı (http ya da başka siteye izin vermeyen) Türk kanalları Depo üzerinden aktarılır.
import base64
import hashlib
import hmac
import html
import ipaddress
import socket
from urllib.parse import quote, urlsplit

KAYNAK_AD = {"yt": "YouTube", "dm": "Dailymotion", "vm": "Vimeo", "ia": "Internet Archive", "nasa": "NASA", "wm": "Wikimedia", "pt": "PeerTube"}
WM_UA = "BilginDepo/%s (kisisel video sayfasi)" % ayar.SURUM


def _sure_yaz(sn):
    try:
        sn = int(float(sn))
    except (TypeError, ValueError):
        return ""
    if sn <= 0:
        return ""
    s, d, sa = sn % 60, (sn // 60) % 60, sn // 3600
    return "%d:%02d:%02d" % (sa, d, s) if sa else "%d:%02d" % (d, s)


def _sayi_yaz(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        return ""
    if n >= 1000000:
        return ("%.1f Mn" % (n / 1e6)).replace(".", ",") + " görüntüleme"
    if n >= 1000:
        return "%d B görüntüleme" % (n // 1000)
    return "%d görüntüleme" % n if n else ""


async def _json(url, params=None, basliklar=None, sure=10.0):
    r = await istemci().get(url, params=params, headers=basliklar, timeout=sure)
    r.raise_for_status()
    return r.json()


async def dm_ara(q, sayfa=1, kisa=False, uzun=False, n=20, sirala=None):
    p = {"search": q, "limit": n, "page": sayfa, "family_filter": "true", "private": "false",
         "fields": "id,title,allow_embed,duration,views_total,thumbnail_360_url,owner.screenname"}
    if kisa:
        p["shorter_than"] = 1
    if uzun:
        p["longer_than"] = 3
    if sirala:
        p["sort"] = sirala
    j = await _json("https://api.dailymotion.com/videos", p)
    c = []
    for x in j.get("list") or []:
        if not x.get("allow_embed") or not re.fullmatch(r"[A-Za-z0-9]{4,12}", str(x.get("id") or "")):
            continue
        c.append({"tur": "dm", "id": x["id"], "baslik": (x.get("title") or "")[:200], "kanal": (x.get("owner.screenname") or "")[:120],
                  "sure": _sure_yaz(x.get("duration")), "izlenme": _sayi_yaz(x.get("views_total")), "resim": x.get("thumbnail_360_url") or "",
                  "kaynak": "Dailymotion"})
    return c


VIMEO_KANAL = ["staffpicks", "documentaryfilm", "shortoftheweek", "animation", "nicetype", "everythinganimated", "hd", "musicbed", "wineaftercoffee"]


async def vm_secki(kanal=None, sayfa=None):
    kanal = kanal or random.choice(VIMEO_KANAL)
    k = ("vm", kanal, sayfa or 1)
    v = _on_al(k)
    if v is not None:
        return v
    r = await istemci().get("https://vimeo.com/channels/%s/videos/rss" % kanal, params={"page": sayfa or 1}, timeout=10.0)
    r.raise_for_status()
    c = []
    for it in re.findall(r"<item>(.*?)</item>", r.text, re.S):
        oy = re.search(r'<media:player url="(https://player\.vimeo\.com/video/(\d+)[^"]*)"', it)
        if not oy:
            continue
        bas = re.search(r"<title>(.*?)</title>", it, re.S)
        res = re.search(r'<media:thumbnail[^>]*url="([^"]+)"', it)
        sur = re.search(r'<media:content[^>]*duration="(\d+)"', it)
        kim = re.search(r"<media:credit[^>]*>(.*?)</media:credit>", it, re.S)
        c.append({"tur": "vm", "id": oy.group(2), "baslik": html.unescape(bas.group(1).strip())[:200] if bas else "", "kanal": html.unescape(kim.group(1).strip())[:120] if kim else "",
                  "sure": _sure_yaz(sur.group(1)) if sur else "", "resim": html.unescape(res.group(1)) if res else "", "embed": html.unescape(oy.group(1)),
                  "kaynak": "Vimeo"})
    _on_koy(k, c, 3600)
    return c


IA_KOLEKSIYON = ["feature_films", "classic_tv", "prelinger", "classic_cartoons", "short_films", "silent_films", "SciFi_Horror", "film_noir", "comedy_films"]


async def ia_ara(q=None, sayfa=1, n=12):
    if q:
        sorgu = "(%s) AND mediatype:movies AND -access-restricted-item:true" % re.sub(r'[():"\\\[\]{}^~*?]', " ", q)
    else:
        sorgu = "collection:(%s) AND mediatype:movies AND -access-restricted-item:true" % random.choice(IA_KOLEKSIYON)
    j = await _json("https://archive.org/advancedsearch.php", [("q", sorgu), ("fl[]", "identifier"), ("fl[]", "title"), ("fl[]", "runtime"), ("fl[]", "year"),
                                                                ("fl[]", "creator"), ("rows", n), ("page", sayfa), ("output", "json"), ("sort[]", "downloads desc")])
    c = []
    for d in (j.get("response") or {}).get("docs") or []:
        kim = d.get("identifier") or ""
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}", kim):
            continue
        yap = d.get("creator")
        yap = yap[0] if isinstance(yap, list) and yap else (yap or "")
        sure = str(d.get("runtime") or "")
        c.append({"tur": "ia", "id": kim, "baslik": str(d.get("title") or kim)[:200], "kanal": (str(yap) + (" · %s" % d["year"] if d.get("year") else ""))[:120].strip(" ·"),
                  "sure": sure if re.fullmatch(r"[\d:]{3,8}", sure) else "", "resim": "https://archive.org/services/img/" + kim, "kaynak": "Internet Archive"})
    return c


NASA_KONU = ["mars", "moon", "nebula", "galaxy", "earth from space", "rocket launch", "astronaut", "jupiter", "saturn", "sun", "hubble", "webb telescope",
             "space station", "aurora", "black hole", "comet", "apollo", "rover", "spacewalk", "exoplanet"]


async def nasa_ara(q=None, sayfa=1):
    j = await _json("https://images-api.nasa.gov/search", {"q": q or random.choice(NASA_KONU), "media_type": "video", "page": sayfa})
    c = []
    for it in ((j.get("collection") or {}).get("items") or [])[:40]:
        d = (it.get("data") or [{}])[0]
        kim = d.get("nasa_id") or ""
        if not re.fullmatch(r"[A-Za-z0-9._~ -]{1,150}", kim):
            continue
        res = next((l.get("href") for l in it.get("links") or [] if l.get("render") == "image" or str(l.get("href", "")).endswith(".jpg")), "")
        c.append({"tur": "nasa", "id": kim, "baslik": str(d.get("title") or kim)[:200], "kanal": "NASA" + (" · " + d["date_created"][:4] if d.get("date_created") else ""),
                  "sure": "", "resim": res.replace("http://", "https://").replace(" ", "%20"), "kaynak": "NASA"})
    return c


async def nasa_coz(kim):
    if not re.fullmatch(r"[A-Za-z0-9._~ -]{1,150}", kim or ""):
        raise Hata("Geçersiz video.")
    try:
        j = await _json("https://images-api.nasa.gov/asset/" + quote(kim))
    except httpx.HTTPError:
        raise Hata("NASA videosu şu an açılamadı.")
    l = [str(x.get("href", "")) for x in (j.get("collection") or {}).get("items") or []]
    mp4 = [u for u in l if u.lower().endswith(".mp4")]
    if not mp4:
        raise Hata("Bu NASA kaydında oynatılabilir video yok.")

    def sec(ad):
        return next((u for u in mp4 if ("~%s." % ad) in u), None)
    kal = [(ad, e) for ad, e in (("Yüksek", sec("orig")), ("Orta", sec("medium")), ("Düşük", sec("mobile") or sec("small"))) if e]
    if not kal:
        kal = [("Video", mp4[0])]
    return {"kaliteler": [[ad, u.replace("http://", "https://").replace(" ", "%20")] for ad, u in kal]}


WM_KONU = ["volcano", "waterfall", "aurora", "timelapse", "wildlife", "ocean", "microscope", "bird", "glacier", "storm", "forest", "experiment", "eclipse", "coral reef"]


async def wm_ara(q=None, n=12):
    j = await _json("https://commons.wikimedia.org/w/api.php", {"action": "query", "generator": "search", "gsrsearch": "filetype:video " + (q or random.choice(WM_KONU)),
                    "gsrnamespace": 6, "gsrlimit": n, "prop": "videoinfo", "viprop": "url|mime|derivatives", "viurlwidth": 480, "format": "json"},
                    basliklar={"User-Agent": WM_UA})
    c = []
    for p_ in ((j.get("query") or {}).get("pages") or {}).values():
        v = (p_.get("videoinfo") or [{}])[0]
        tur = [d for d in v.get("derivatives") or [] if str(d.get("type", "")).startswith("video/webm") and str(d.get("src", "")).startswith("https://")]
        if not tur or not v.get("thumburl") or float(v.get("duration") or 0) < 8:
            continue
        tur.sort(key=lambda d: d.get("height") or 0)
        orta = next((d for d in tur if (d.get("height") or 0) >= 480), tur[-1])
        ad = re.sub(r"^File:|\.[A-Za-z0-9]{2,5}$", "", p_.get("title") or "").replace("_", " ")
        c.append({"tur": "wm", "id": str(p_.get("pageid")), "baslik": ad[:200], "kanal": "Wikimedia Commons", "sure": _sure_yaz(v.get("duration")), "resim": v["thumburl"],
                  "url": orta["src"], "kaynak": "Wikimedia"})
    return c


async def pt_ara(q, n=8):
    j = await _json("https://sepiasearch.org/api/v1/search/videos", [("search", q), ("count", n), ("nsfw", "false"), ("durationMin", 60), ("sort", "-match")])
    c = []
    for x in j.get("data") or []:
        e = str(x.get("embedUrl") or "")
        if not e.startswith("https://") or not x.get("thumbnailUrl"):
            continue
        c.append({"tur": "pt", "id": (urlsplit(e).hostname or "") + "/" + str(x.get("uuid") or x.get("id")), "baslik": str(x.get("name") or "")[:200],
                  "kanal": str((x.get("channel") or {}).get("displayName") or (x.get("account") or {}).get("displayName") or "")[:120],
                  "sure": _sure_yaz(x.get("duration")), "izlenme": _sayi_yaz(x.get("views")), "resim": x["thumbnailUrl"], "embed": e, "kaynak": "PeerTube"})
    return c


def _karistir(listeler, adet):
    """Kaynaklar sırayla birer birer (tek kaynak listeyi doldurmasın); her kaynağın kendi içi karışık."""
    l = [list(x) for x in listeler if x]
    for x in l:
        random.shuffle(x)
    random.shuffle(l)
    c, gorulen = [], set()
    while l and len(c) < adet:
        for x in list(l):
            if not x:
                l.remove(x)
                continue
            o = x.pop()
            a = o["tur"] + ":" + str(o["id"])
            if a not in gorulen:
                gorulen.add(a)
                c.append(o)
            if len(c) >= adet:
                break
    return c


async def _topla(isler):
    s = await asyncio.gather(*isler, return_exceptions=True)
    return [x if isinstance(x, list) else (x.get("sonuc") if isinstance(x, dict) else []) for x in s]


async def hepsi_ara(q, kaynak="hepsi", suzgec="video", devam=None, dil="tr"):
    """Bütün kaynaklarda arama. kaynak: hepsi / yt / dm / ia / nasa / wm / pt."""
    q = (q or "").strip()[:150]
    if kaynak == "yt" or devam:
        return dict(await yt_ara(q, suzgec, devam), kaynak="yt")
    if not q:
        raise Hata("Aranacak bir şey yazın.")
    tek = {"ia": lambda: ia_ara(q, n=24), "nasa": lambda: nasa_ara(q), "wm": lambda: wm_ara(q, 24), "pt": lambda: pt_ara(q, 20)}
    if kaynak in tek:
        try:
            return {"sonuc": await tek[kaynak](), "devam": None, "kaynak": kaynak}
        except (httpx.HTTPError, ValueError, KeyError):
            raise Hata("%s şu an cevap vermedi. Başka bir kaynak seçin." % KAYNAK_AD[kaynak])
    k = ("hepsi", q)
    v = _on_al(k)
    if v is None:
        l = await _topla([yt_ara(q, "video"), ia_ara(q), nasa_ara(q), wm_ara(q), pt_ara(q)])
        l[0] = l[0][:14]
        for i in range(1, len(l)):
            l[i] = l[i][:8]
        v = l
        if any(l):
            _on_koy(k, v, 600)
    if not any(v):
        raise Hata("Kaynaklara ulaşılamadı. İnternet bağlantısını kontrol edip yeniden deneyin.")
    sonuc = _karistir(v, 48)
    if dil == "tr":      # 1.8.2: Türkçe sonuçlar öne
        sonuc = sorted(sonuc, key=lambda o: not turkce_mu(o))
    return {"sonuc": sonuc, "devam": None, "kaynak": "hepsi"}


# Keşfet konuları: (kategori, [aramalar]). Hem Türkçe hem dünya; her açılışta rastgele seçilir.
KESFET = [
    ("Bilim", ["bilim belgeseli", "science explained", "fizik deneyleri", "kurzgesagt", "veritasium", "evrim ağacı", "chemistry experiment", "matematik güzelliği", "how the universe works"]),
    ("Yapay zekâ", ["yapay zeka", "Anthropic Claude", "artificial intelligence explained", "AI agents demo", "large language models", "robotics breakthrough", "machine learning nedir", "AI news"]),
    ("Teknoloji", ["teknoloji inceleme", "how it's made", "engineering marvels", "yeni icatlar", "chip manufacturing", "elektrikli araç teknoloji", "retro tech", "linux", "mega projeler"]),
    ("Uzay", ["uzay belgeseli", "james webb", "spacex starship", "kara delik", "mars keşfi", "astronomy 4k", "apollo footage"]),
    ("Doğa", ["doğa belgeseli 4k", "wildlife documentary", "deep sea creatures", "kuzey ışıkları", "yağmur ormanı", "african safari", "timelapse nature", "birds of paradise"]),
    ("Tarih", ["tarih belgeseli", "osmanlı tarihi", "ancient civilizations", "göbeklitepe", "roma imparatorluğu", "ikinci dünya savaşı belgesel", "silk road", "arkeoloji keşif"]),
    ("Gezi", ["gezi vlog", "japan travel 4k", "train journey", "köy hayatı", "norway fjords", "walking tour 4k", "anadolu gezi", "island life", "karavan gezi"]),
    ("Yemek", ["yemek tarifi", "street food", "ekmek yapımı", "fırın lezzetleri", "sourdough bread", "pastry chef", "sokak lezzetleri", "japanese cooking", "usta fırıncı"]),
    ("Usta işi", ["restoration video", "woodworking", "el sanatları", "demirci ustası", "blacksmith", "tiny house build", "marangoz", "primitive technology", "tamir atölyesi"]),
    ("Müzik", ["canlı konser", "türkü", "tiny desk concert", "klasik müzik konser", "jazz live", "anadolu rock", "piano performance", "ney taksim", "world music"]),
    ("Kısa film", ["kısa film", "award winning short film", "animation short film", "stop motion", "experimental film", "belgesel kısa"]),
    ("Sanat", ["resim nasıl yapılır", "ebru sanatı", "architecture documentary", "hat sanatı", "museum tour", "sculpture process", "mimari belgesel", "photography tips"]),
    ("İş ve para", ["girişimcilik hikayeleri", "ekonomi nedir", "how money works", "küçük işletme büyütme", "factory tour", "business documentary", "yatırım temelleri"]),
    ("Sağlık", ["sağlıklı yaşam", "human body documentary", "uyku bilimi", "egzersiz evde", "beslenme bilimi", "meditation guide"]),
    ("Düşünce", ["felsefe nedir", "psikoloji", "ted talk", "stoacılık", "tedx türkçe", "philosophy explained", "hayat dersleri söyleşi"]),
    ("Spor", ["maç özeti", "en güzel goller", "dağcılık belgesel", "formula 1 onboard", "okçuluk", "extreme sports 4k", "güreş", "tennis best points"]),
    ("Otomobil", ["araba inceleme", "classic car restoration", "motor yenileme", "off road", "kamyon hayatı", "engine rebuild timelapse"]),
    ("Komedi", ["komedi skeç", "stand up türkçe", "komik hayvanlar", "try not to laugh animals", "güldür güldür", "eski türk filmleri komik sahneler"]),
    ("Film", ["türk filmi full izle", "yeşilçam full", "classic movie full", "western full movie", "belgesel film full", "public domain movies"]),
    ("Dinlendirici", ["yağmur sesi", "fireplace 4k", "slow tv", "aquarium 4k", "lofi", "ocean waves", "kar yağışı ambiyans"]),
]
KESFET_EK = {      # kategoriye uyan ek kaynaklar (Hepsi'nde hepsi denenir)
    "Uzay": ["nasa", "nasa", "wm"], "Bilim": ["nasa", "wm"], "Doğa": ["wm", "wm"], "Kısa film": ["vm", "vm"], "Sanat": ["vm"], "Film": ["ia", "ia"],
    "Tarih": ["ia"], "Komedi": ["ia"], "Müzik": ["vm"], "Gezi": ["vm", "wm"],
}

# 1.8.2: Türkçe öncelikli konular (her arama Türkçe; YouTube'da Türkçe sonuç verir). «Karışık» seçilince yukarıdaki dünya listesi kullanılır.
KESFET_TR = [
    ("Bilim", ["evrim ağacı", "bilim belgeseli türkçe", "fizik deneyleri türkçe", "kimya deneyleri", "barış özcan bilim", "matematik nasıl çalışır", "bilim insanı söyleşi", "beyin nasıl çalışır türkçe", "bilimsel gerçekler türkçe"]),
    ("Yapay zekâ", ["yapay zeka nedir türkçe", "yapay zeka haberleri", "claude yapay zeka türkçe", "yapay zeka ile kod yazma", "robot teknolojisi türkçe", "yapay zeka geleceği söyleşi", "chatgpt türkçe anlatım", "yapay zeka araçları türkçe"]),
    ("Teknoloji", ["teknoloji inceleme türkçe", "nasıl üretilir fabrika türkçe", "yeni icatlar türkçe", "işlemci nasıl üretilir", "elektrikli araç inceleme türkçe", "mega projeler türkiye", "teknoloji haberleri", "bilgisayar toplama türkçe"]),
    ("Uzay", ["uzay belgeseli türkçe", "james webb türkçe", "kara delik nedir", "mars belgeseli türkçe", "türk astronot", "evrenin sırları belgesel", "güneş sistemi belgeseli türkçe"]),
    ("Doğa", ["doğa belgeseli türkçe", "vahşi yaşam belgeseli türkçe", "türkiye doğası drone", "okyanus belgeseli türkçe", "yayla hayatı", "karadeniz doğası", "kuşlar belgeseli türkçe"]),
    ("Tarih", ["tarih belgeseli", "osmanlı tarihi belgesel", "göbeklitepe belgesel", "roma imparatorluğu türkçe", "ikinci dünya savaşı belgeseli türkçe", "selçuklu tarihi", "anadolu medeniyetleri belgesel", "ilber ortaylı tarih"]),
    ("Gezi", ["gezi vlog türkiye", "köy hayatı", "anadolu gezisi", "karavan gezisi", "japonya gezisi türkçe", "dünya turu türk gezgin", "istanbul yürüyüş turu", "doğu karadeniz gezi"]),
    ("Yemek", ["yemek tarifi", "sokak lezzetleri türkiye", "ekmek yapımı", "fırın lezzetleri", "ekşi maya ekmek tarifi", "usta fırıncı", "köy yemekleri", "pastane ustası"]),
    ("Usta işi", ["el sanatları", "demirci ustası", "marangoz atölyesi", "restorasyon türkçe", "tamir atölyesi", "bakırcı ustası", "çömlek yapımı", "eski usta meslekler"]),
    ("Müzik", ["türkü", "canlı konser türkçe", "anadolu rock", "ney taksim", "türk sanat müziği", "bağlama dinletisi", "akustik türkçe şarkılar"]),
    ("Kısa film", ["kısa film türkçe", "ödüllü türk kısa film", "animasyon kısa film türkçe", "kısa belgesel türkçe"]),
    ("Sanat", ["ebru sanatı", "hat sanatı", "resim nasıl yapılır", "mimari belgesel türkçe", "müze gezisi türkçe", "minyatür sanatı", "çini sanatı"]),
    ("İş ve para", ["girişimcilik hikayeleri", "ekonomi nedir türkçe", "küçük işletme nasıl büyür", "fabrika gezisi türkçe", "yatırım temelleri türkçe", "türk girişimci başarı hikayesi"]),
    ("Sağlık", ["sağlıklı yaşam", "uyku bilimi türkçe", "evde egzersiz", "beslenme bilimi türkçe", "insan vücudu belgeseli türkçe", "doktor anlatıyor"]),
    ("Düşünce", ["felsefe nedir", "psikoloji türkçe", "tedx türkçe", "stoacılık", "hayat dersleri söyleşi", "ilber ortaylı söyleşi", "kitap önerileri türkçe"]),
    ("Spor", ["maç özeti", "en güzel goller", "güreş", "dağcılık belgeseli türkçe", "formula 1 türkçe", "basketbol maç özeti"]),
    ("Otomobil", ["araba inceleme", "motor yenileme", "klasik araba restorasyonu türkçe", "off road türkiye", "kamyon hayatı", "tır şoförü vlog"]),
    ("Komedi", ["komedi skeç", "stand up türkçe", "güldür güldür", "yeşilçam komik sahneler", "komik hayvanlar türkçe", "kemal sunal komik sahneler"]),
    ("Film", ["türk filmi full izle", "yeşilçam full film", "belgesel film türkçe full", "kemal sunal full film", "türk dizisi ilk bölüm"]),
    ("Dinlendirici", ["yağmur sesi", "şömine sesi", "lofi türkçe", "dalga sesi", "kar yağışı ambiyans", "dere sesi doğa"]),
]
_TR_HARF = set("ğışİĞŞ")            # yalnız Türkçede olan harfler (ç ö ü Almanca / Fransızcada da var)
_TR_KELIME = {"ve", "bir", "için", "icin", "nasıl", "nasil", "nedir", "ile", "bu", "neden", "belgesel", "belgeseli", "tarifi", "dünya", "izle",
              "sesi", "hayatı", "gezi", "usta", "köy", "mı", "olan", "yeni", "ilk", "büyük", "oldu", "geldi", "bölüm", "bolum", "tarihi",
              "neler", "hakkında", "nerede", "kadar", "gibi", "daha", "çok", "cok", "şey", "ama", "değil", "degil", "nasılsın", "evde", "tam"}
_TR_ON = ("türk", "turkiye", "turkce", "osmanlı", "osmanli")
_KELIME_RE = re.compile(r"[0-9a-zçğıöşüâîû]+")


def turkce_mu(o):
    """1.8.2: başlık / kanal Türkçe mi — yalnız Türkçeye özgü harf (ğ ı ş İ) ya da tam kelime olarak sık Türkçe sözcük
    (ör. «milk» içindeki «ilk», «Poland» içindeki «olan» sayılmaz)."""
    s = str(o.get("baslik") or "") + " " + str(o.get("kanal") or "")
    if any(h in _TR_HARF for h in s):
        return True
    for k in _KELIME_RE.findall(s.lower()):
        if k in _TR_KELIME or k.startswith(_TR_ON):
            return True
    return False


def _dil_ayir(l, adet, dil):
    """dil == 'tr': yalnız Türkçe (1.8.2, işletme sahibi 18.12 01:22: «İngilizce, yabancı kaynaklar çıkmasını istemiyorum»)
    ve huzur veren içerik (rahatsız edici başlıklar elenir)."""
    if dil != "tr":
        return [l, l[len(l) // 2:]]
    trl = [x for x in l if turkce_mu(x) and huzurlu_mu(x)]
    return [trl[0::2], trl[1::2]]


# 1.8.2 (işletme sahibi 18.12 01:22: «sağlıklı, huzurlu, insana hoşnutluk verecek kaynaklar olsun»): Keşfet / Kısa / Müzik'te başlığında
# bunlar geçen video gelmez (arama sekmesinde kişi ne ararsa o gelir; orada süzülmez).
_RAHATSIZ = ("kaza anı", "kaza", "kazası", "kazasında", "kazada", "öldü", "ceset", "cesedi", "vuruldu", "bıçakladı", "kavgası", "kavgada", "korkutan", "cinayet", "öldürdü", "öldürüldü", "vahşet", "dehşet", "şiddet", "kavga", "dayak", "linç", "korku filmi", "korkunç",
             "cin ", "cinler", "musallat", "lanetli", "paranormal", "intihar", "ölüm anı", "son anları", "savaş görüntüleri", "çatışma anı", "patlama anı",
             "deprem anı", "yangın anı", "taciz", "tecavüz", "skandal", "ifşa", "rezalet", "olay yaratan", "tartışma çıktı", "kapıştı", "küfür",
             "+18", "18+", "müstehcen", "siyaset", "miting", "seçim sonuçları", "kumar", "bahis", "casino", "uyuşturucu", "silahlı", "infaz", "kan donduran")


_RAHATSIZ_KELIME = {k.strip() for k in _RAHATSIZ if " " not in k.strip()}
_RAHATSIZ_SOZ = [k for k in _RAHATSIZ if " " in k.strip()]


def huzurlu_mu(o):
    """Tek kelimeler TAM kelime olarak aranır («kaza» var, «kazandı» / «kazan kebabı» elenmez); birden çok kelimelik sözler olduğu gibi."""
    s = " " + (str(o.get("baslik") or "") + " " + str(o.get("kanal") or "")).replace("I", "ı").replace("İ", "i").lower() + " "
    if any(k in s for k in _RAHATSIZ_SOZ):
        return False
    return not (set(re.findall(r"[0-9a-zçğıöşüâîû+]+", s)) & _RAHATSIZ_KELIME)


def gorulen_oku():
    return vt.ayar_oku("video_gorulen", []) or []


def gorulen_yaz(yeniler):
    if not yeniler:
        return
    with vt.Islem() as c:
        r = c.execute("SELECT deger FROM ayar WHERE anahtar = 'video_gorulen'").fetchone()
        try:
            l = json.loads(r[0]) if r else []
        except ValueError:
            l = []
        var = set(l)
        l += [a for a in yeniler if a not in var]
        vt.ayar_yaz(c, "video_gorulen", l[-8000:])


def _ek_is(ad):
    return {"nasa": lambda: nasa_ara(sayfa=random.randint(1, 3)), "wm": lambda: wm_ara(), "vm": lambda: vm_secki(sayfa=random.randint(1, 4)),
            "ia": lambda: ia_ara(sayfa=random.randint(1, 12))}[ad]()


def _vk(o):
    return o["tur"] + ":" + str(o["id"])


_HAVUZ = {}          # (tür, dil) → önceden hazırlanmış, henüz gösterilmemiş videolar
_HAVUZ_DOLUYOR = set()
_GOREV = set()
HAVUZ_HEDEF = {"kesfet": 72, "kisa": 60}
SIRALAR = ("trend", "yeni", "ilgi", "klasik")


def _arkada(c):
    g = asyncio.get_running_loop().create_task(c)
    _GOREV.add(g)
    g.add_done_callback(_GOREV.discard)


async def _havuz_doldur(tur, dil, sira="ilgi"):
    """1.8.2 (işletme sahibi 18.12 01:22: «direkt videolar önüme gelsin… çok yavaş»): Keşfet ve Kısa'nın «Karışık» listesi arkada önceden
    hazırlanır; sayfa açılınca bekletmeden gelir, gösterilen kadarı arkada yeniden doldurulur."""
    k = (tur, dil, sira)
    if k in _HAVUZ_DOLUYOR:
        return
    _HAVUZ_DOLUYOR.add(k)
    try:
        l = _HAVUZ.setdefault(k, [])
        for _ in range(4):
            if len(l) >= HAVUZ_HEDEF[tur]:
                break
            r = await (_kesfet_hesapla("", 24, dil, isaretle=False, sira=sira) if tur == "kesfet" else _kisa_hesapla("", 30, dil, isaretle=False))
            var = {_vk(o) for o in l}
            l.extend(o for o in r["sonuc"] if _vk(o) not in var)
    except Exception as h:      # noqa: BLE001 — hazırlık olmazsa sayfa eskisi gibi kendisi arar
        ayar.olcum("video", "ön hazırlık olmadı", "%s: %s" % (type(h).__name__, str(h)[:150]))
    finally:
        _HAVUZ_DOLUYOR.discard(k)


async def _havuzdan(tur, dil, adet, sira="ilgi"):
    gorulen = set(await asyncio.to_thread(gorulen_oku))
    l = _HAVUZ.get((tur, dil, sira)) or []
    l[:] = [o for o in l if _vk(o) not in gorulen]
    if len(l) < adet * 0.7:
        _arkada(_havuz_doldur(tur, dil, sira))
        return None
    cikti, l[:] = l[:adet], l[adet:]
    await asyncio.to_thread(gorulen_yaz, [_vk(o) for o in cikti])
    _arkada(_havuz_doldur(tur, dil, sira))
    return cikti


async def havuz_isit():
    """Program açıldıktan sonra (Canlı TV listesiyle aynı bekleme) Türkçe Keşfet ve Kısa önceden hazırlanır."""
    await asyncio.sleep(float(os.environ.get("DEPO_VIDEO_ILK_BEKLE", "180")) / 3)
    ilk = ((vt.ayar_oku("video_ayar", {}) or {}).get("kesfet_sira") if hasattr(vt, "ayar_oku") else None) or "trend"
    await _havuz_doldur("kesfet", "tr", ilk if ilk in SIRALAR else "trend")
    await _havuz_doldur("kisa", "tr")


async def kesfet(kategori="", adet=24, dil="tr", sira="ilgi"):
    sira = sira if sira in SIRALAR else "ilgi"
    if not kategori:
        h = await _havuzdan("kesfet", dil, adet, sira)
        if h is not None:
            return {"sonuc": h, "kategoriler": [k for k, _ in KESFET], "hazir": True, "sira": sira}
    return dict(await _kesfet_hesapla(kategori, adet, dil, sira=sira), sira=sira)


async def _kesfet_hesapla(kategori="", adet=24, dil="tr", isaretle=True, sira="ilgi"):
    """Her çağrıda başka konular; daha önce gösterilenler gelmez. Gösterilenler «görüldü» yazılır.
    dil='tr' (varsayılan): Türkçe aramalar, Türkçe sonuçlar öne, yabancı kaynaklar (Vimeo, Arşiv, NASA, Wikimedia) yok.
    dil='karisik': dünya listesi + bütün kaynaklar (1.8.1 davranışı)."""
    gorulen = set(await asyncio.to_thread(gorulen_oku))
    tr = dil == "tr"
    katlar = dict(KESFET_TR if tr else KESFET)
    cikti = []
    for _ in range(3):      # görülmemiş yeterince çıkmazsa başka konularla yeniden (en çok 3 tur)
        if kategori in katlar:
            konular = [(kategori, q) for q in random.sample(katlar[kategori], min(4 if tr else 3, len(katlar[kategori])))]
            ekler = [] if tr else KESFET_EK.get(kategori, [])
        else:
            konular = [(k, random.choice(katlar[k])) for k in random.sample(list(katlar), 8 if tr else 6)]
            ekler = [] if tr else ["vm", "vm", "ia", "nasa", "wm"]
        if sira in ("trend", "yeni") and not kategori and tr:      # güncel: genel Türkçe aramalar da katılır
            konular = konular[:5] + [("Genel", q) for q in random.sample(TREND_GENEL, 4)]
        isler = []
        for _k, q in konular:
            isler.append(yt_ara(q, random.choice(KESFET_SIRA.get(sira) or KESFET_SIRA["ilgi"])))
        isler += [_ek_is(e) for e in ekler]
        l = await _topla(isler)
        yt = [x for i in range(len(konular)) for x in l[i]]
        gruplar = _dil_ayir(yt, adet, dil) + l[len(konular):]      # YouTube iki pay (en zengin kaynak), diğerleri birer pay
        var = {o["tur"] + ":" + str(o["id"]) for o in cikti}
        gruplar = [[o for o in g if (o["tur"] + ":" + str(o["id"])) not in gorulen and (o["tur"] + ":" + str(o["id"])) not in var and not o.get("canli")] for g in gruplar]
        cikti += _karistir(gruplar, adet - len(cikti))
        if len(cikti) >= adet * 0.7:
            break
    if isaretle:
        await asyncio.to_thread(gorulen_yaz, [o["tur"] + ":" + str(o["id"]) for o in cikti])
    return {"sonuc": cikti, "kategoriler": [k for k, _ in KESFET]}


def _kisa(v):
    """YouTube Shorts kaydı (shortsLockupViewModel) → sade kayıt."""
    try:
        vid = v["onTap"]["innertubeCommand"]["reelWatchEndpoint"]["videoId"]
    except (KeyError, TypeError):
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid or ""):
        return None
    om = v.get("overlayMetadata") or {}
    return {"tur": "yt", "id": vid, "baslik": str((om.get("primaryText") or {}).get("content") or "")[:200], "kanal": "",
            "izlenme": str((om.get("secondaryText") or {}).get("content") or "")[:40], "sure": "", "resim": "https://i.ytimg.com/vi/%s/oar2.jpg" % vid,
            "dikey": True, "kaynak": "YouTube"}


async def yt_kisa(q):
    k = ("kisa", q)
    v = _on_al(k)
    if v is not None:
        return v
    j = await _yt_istek({"query": q, "params": "EgIQCQ=="})
    c = [x for x in (_kisa(y) for y in _gez(j, "shortsLockupViewModel", [])) if x]
    izin = await asyncio.gather(*[_oynar_mi(x["id"]) for x in c])
    c = [x for x, i in zip(c, izin) if i]
    _on_koy(k, c, 600)
    return c


async def kisa(kategori="", adet=30, dil="tr"):
    if not kategori:
        h = await _havuzdan("kisa", dil, adet)
        if h is not None:
            return {"sonuc": h, "hazir": True}
    return await _kisa_hesapla(kategori, adet, dil)


async def _kisa_hesapla(kategori="", adet=30, dil="tr", isaretle=True):
    gorulen = set(await asyncio.to_thread(gorulen_oku))
    tr = dil == "tr"
    katlar = dict(KESFET_TR if tr else KESFET)
    cikti = []
    for _ in range(3):
        if kategori in katlar:
            konular = random.sample(katlar[kategori], min(4 if tr else 3, len(katlar[kategori])))
        else:
            konular = [random.choice(katlar[k]) for k in random.sample(list(katlar), 7 if tr else 5)]
        l = await _topla([yt_kisa(q) for q in konular])
        if tr:
            hep = [x for g in l for x in g]
            l = _dil_ayir(hep, adet, dil)
        var = {o["tur"] + ":" + str(o["id"]) for o in cikti}
        gr = [[o for o in g if (o["tur"] + ":" + str(o["id"])) not in gorulen and (o["tur"] + ":" + str(o["id"])) not in var] for g in l]
        cikti += _karistir(gr, adet - len(cikti))
        if len(cikti) >= adet * 0.6:
            break
    if isaretle:
        await asyncio.to_thread(gorulen_yaz, [o["tur"] + ":" + str(o["id"]) for o in cikti])
    return {"sonuc": cikti}


def gorulen_sifirla():
    with vt.Islem() as c:
        vt.ayar_yaz(c, "video_gorulen", [])


# ------------------------------------------------------------------ canlı TV vekili (yalnız yönetici; yalnız imzalı adresler)
_IMZA = os.urandom(32)      # her açılışta yeni: verilen adresler program yeniden açılınca geçersiz olur (liste zaten sürekli yenilenir)


def _imza(u):
    return hmac.new(_IMZA, u.encode("utf-8"), hashlib.sha256).hexdigest()[:32]


def vekil_adres(u):
    return "/video/akis?u=%s&i=%s" % (base64.urlsafe_b64encode(u.encode("utf-8")).decode().rstrip("="), _imza(u))


async def guvenli_adres(u):
    """http(s) ve yalnız internetteki (genel) adresler: bu bilgisayara, ev ağına (Korgun dahil) ya da özel ağlara giden adres reddedilir."""
    try:
        p = urlsplit(u)
        if p.scheme not in ("http", "https") or not p.hostname:
            return False
        bilgiler = await asyncio.get_running_loop().getaddrinfo(p.hostname, p.port or (443 if p.scheme == "https" else 80), type=socket.SOCK_STREAM)
        return bool(bilgiler) and all(ipaddress.ip_address(b[4][0]).is_global for b in bilgiler)
    except (OSError, ValueError):
        return False


_BASLIK_ETIKET = ("#EXTM3U", "#EXT-X-VERSION", "#EXT-X-TARGETDURATION", "#EXT-X-MEDIA-SEQUENCE", "#EXT-X-DISCONTINUITY-SEQUENCE", "#EXT-X-PLAYLIST-TYPE",
                  "#EXT-X-INDEPENDENT-SEGMENTS", "#EXT-X-START", "#EXT-X-ALLOW-CACHE", "#EXT-X-SERVER-CONTROL", "#EXT-X-PART-INF")
CANLI_PARCA = 24      # canlı yayında yalnız son parçalar aktarılır (bazı kanalların listesi saatlerce geriye gider: binlerce satır)


def _liste_cevir(metin, taban):
    """Yayın listesindeki her adres vekil adresine çevrilir (alt listeler, görüntü parçaları, anahtar / harita adresleri).
    Çok uzun CANLI listeler son CANLI_PARCA parçaya kısaltılır (sıra numaraları kurala uygun ilerletilir)."""
    def etiket(t):
        return re.sub(r'URI="([^"]+)"', lambda m: 'URI="%s"' % vekil_adres(urljoin(taban, m.group(1))), t)
    satir = [x.strip() for x in metin.splitlines() if x.strip()]
    canli_medya = "#EXT-X-STREAM-INF" not in metin and "#EXT-X-ENDLIST" not in metin and "#EXT-X-PLAYLIST-TYPE:VOD" not in metin
    bas, parca, bekleyen = [], [], []
    for t in satir:
        if t.startswith("#"):
            if not parca and not bekleyen and t.startswith(_BASLIK_ETIKET):
                bas.append(t)
            else:
                bekleyen.append(t)
        else:
            parca.append((bekleyen, t))
            bekleyen = []
    if canli_medya and len(parca) > CANLI_PARCA * 2:
        atilan, parca = parca[:-CANLI_PARCA], parca[-CANLI_PARCA:]
        harita = next((e for et, _ in reversed(atilan) for e in reversed(et) if e.startswith("#EXT-X-MAP")), None)
        if harita and not any(e.startswith("#EXT-X-MAP") for e in parca[0][0]):
            parca[0] = ([harita] + parca[0][0], parca[0][1])
        kesinti = sum(1 for et, _ in atilan for e in et if e == "#EXT-X-DISCONTINUITY")

        def ilerlet(ad, n):
            for i, t in enumerate(bas):
                if t.startswith(ad + ":"):
                    try:
                        bas[i] = "%s:%d" % (ad, int(t.split(":", 1)[1]) + n)
                    except ValueError:
                        pass
                    return
            if n:
                bas.append("%s:%d" % (ad, n))
        ilerlet("#EXT-X-MEDIA-SEQUENCE", len(atilan))
        ilerlet("#EXT-X-DISCONTINUITY-SEQUENCE", kesinti)
    c = [etiket(t) for t in bas]
    for et, u in parca:
        c += [etiket(t) for t in et]
        c.append(vekil_adres(urljoin(taban, u)))
    c += [etiket(t) for t in bekleyen]
    return "\n".join(c) + "\n"


_vekil_ist = None


async def vekil_ac(kanal=None, u=None, i=None, aralik=None):
    """Dönüş: ("liste", metin) ya da ("akis", cevap, istemci_baglami). Kanal kimliğiyle (listeden) ya da imzalı adresle."""
    global _vekil_ist
    if kanal:
        k = next((x for x in (tv_oku() or {}).get("kanallar") or [] if x["id"] == kanal), None)
        if not k:
            raise Hata("Kanal listede yok.")
        hedef = k["url"]
    else:
        try:
            hedef = base64.urlsafe_b64decode((u or "") + "=" * (-len(u or "") % 4)).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            raise Hata("Geçersiz adres.")
        if not i or not hmac.compare_digest(_imza(hedef), i):
            raise Hata("Geçersiz adres.")
    if _vekil_ist is None:
        _vekil_ist = httpx.AsyncClient(timeout=httpx.Timeout(20.0, connect=6.0), follow_redirects=False, headers={"User-Agent": UA},
                                       limits=httpx.Limits(max_connections=32, max_keepalive_connections=8))
    bas = {"Range": aralik} if aralik else {}
    for _ in range(5):      # yönlendirmeler elle izlenir: her adım yeniden «iç ağ değil» denetiminden geçer
        if not await guvenli_adres(hedef):
            raise Hata("Bu adres açılamaz.")
        istek = _vekil_ist.build_request("GET", hedef, headers=bas)
        r = await _vekil_ist.send(istek, stream=True)
        if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("location"):
            hedef = urljoin(hedef, r.headers["location"])
            await r.aclose()
            continue
        break
    else:
        raise Hata("Çok fazla yönlendirme.")
    tur = (r.headers.get("content-type") or "").lower()
    yol = urlsplit(hedef).path.lower()
    if r.status_code == 200 and ("mpegurl" in tur or yol.endswith((".m3u8", ".m3u"))):
        govde = b""
        async for parca in r.aiter_bytes():
            govde += parca
            if len(govde) > 8 * 1024 * 1024:
                break
        await r.aclose()
        metin = govde.decode("utf-8", "replace")
        if "#EXTM3U" in metin[:1024].upper():
            return "liste", _liste_cevir(metin, hedef), None
        raise Hata("Yayın listesi okunamadı.")
    return "akis", r, None


# ---------------------------------------------------------------- 1.8.2 MÜZİK (işletme sahibi 18.12.2026 01:23: «videonun içine müzik tarafı
# da koy… kategoriler olsun, türkü, pop, hip-hop, her şey»). Müzik videoları YouTube'dan (oynatılabilenler), kategoriye göre; kişinin kendi
# ses dosyaları (MP3 vb.) Dosyalar'dan çalınır (bkz. muzik_dosyalari). Kısa video ve canlı yayın gelmez.
MUZIK = [
    ("Türkü", ["türkü", "en güzel türküler", "bozlak", "uzun hava türkü", "türkü dinle", "bağlama türkü", "neşet ertaş türküleri", "aşık veysel"]),
    ("Halk müziği", ["türk halk müziği", "thm konser", "yöresel türküler", "ege zeybek", "rumeli türküleri", "kerkük türküleri"]),
    ("Sanat müziği", ["türk sanat müziği", "tsm şarkılar", "zeki müren şarkıları", "müzeyyen senar", "tsm fasıl", "klasik türk musikisi"]),
    ("Pop", ["türkçe pop şarkılar", "türkçe pop 2024", "türkçe pop hit", "90'lar türkçe pop", "akustik türkçe pop", "türkçe pop akustik cover"]),
    ("Rock", ["türkçe rock", "anadolu rock", "barış manço", "cem karaca", "türkçe rock şarkılar", "erkin koray"]),
    ("Arabesk", ["arabesk şarkılar", "müslüm gürses", "orhan gencebay", "ferdi tayfur", "arabesk fantezi", "ibrahim tatlıses"]),
    ("Rap / Hip-hop", ["türkçe rap", "türkçe hip hop", "türkçe rap şarkılar", "türkçe rap klip"]),
    ("Tasavvuf", ["tasavvuf musikisi", "ilahi", "ney taksimi", "mevlevi ayini müziği", "sufi müzik türk", "kudüm ney"]),
    ("Enstrümantal", ["enstrümantal türk müziği", "bağlama enstrümantal", "piyano türkçe şarkılar", "kanun taksim", "ud taksim", "klarnet taksim"]),
    ("Karadeniz", ["karadeniz türküleri", "kemençe", "karadeniz horon", "karadeniz şarkıları"]),
    ("Klasik", ["klasik müzik", "senfoni orkestrası konser", "piyano klasik müzik", "türk besteci klasik müzik", "keman konçerto"]),
    ("Caz", ["caz müzik", "türk caz", "jazz piyano", "akustik caz"]),
    ("Dinlendirici", ["huzur veren müzik", "rahatlatıcı müzik", "lofi türkçe", "doğa sesleri müzik", "uyku müziği", "çalışma müziği"]),
    ("Nostalji", ["eski türkçe şarkılar", "80'ler türkçe şarkılar", "yeşilçam şarkıları", "plak kayıtları türkçe", "unutulmaz türkçe şarkılar"]),
    ("Çocuk", ["çocuk şarkıları türkçe", "okul öncesi şarkılar", "ninni türkçe"]),
]


async def muzik(kategori="", adet=30):
    katlar = dict(MUZIK)
    if kategori in katlar:
        konular = random.sample(katlar[kategori], min(4, len(katlar[kategori])))
    else:
        konular = [random.choice(katlar[k]) for k in random.sample(list(katlar), 6)]
    l = await _topla([yt_ara(q, random.choice(["video", "video", "izlenen"])) for q in konular])
    l = [[o for o in g if not o.get("canli") and huzurlu_mu(o)] for g in l]
    if not any(l):
        raise Hata("Şu an müzik getirilemedi. İnternet bağlantısını kontrol edip birazdan yeniden deneyin.")
    return {"sonuc": _karistir(l, adet), "kategoriler": [k for k, _ in MUZIK]}


SES_UZANTI = (".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".flac", ".wma")


def muzik_dosyalari(kokler, rel, gizli=(), sure=4.0, en_cok=2000):
    """Kişinin erişebildiği klasörlerdeki ses dosyaları (MP3 vb.). 10 TB diskte en çok 4 sn aranır. «Ses» klasörü (sesli notlar) hariç."""
    bul, bitis = [], time.time() + sure
    for kok in kokler:
        for d, alt, fs in os.walk(kok):
            if time.time() > bitis or len(bul) >= en_cok:
                return bul
            alt[:] = sorted(a for a in alt if a not in gizli and a != "Ses" and not a.startswith("."))
            for f in sorted(fs):
                if f.lower().endswith(SES_UZANTI) and not f.endswith(".depo-parca"):
                    y = rel(os.path.join(d, f))
                    bul.append({"ad": os.path.splitext(f)[0], "yol": y, "klasor": os.path.dirname(y)})
    return bul
