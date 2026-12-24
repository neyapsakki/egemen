"""2.6.0 — Birden çok dosyadan oluşan sayfalar («tarayıcıda Linux» gibi) Yapılanlar'dan açılıp çalışır.

Ekip, sayfanın klasörünü tek paket (<ad>.site.zip) olarak gönderir. Paket diske açılmaz; dosyalar paketin içinden okunur. Her açılışta yalnız O pakete ait, 6 saatlik rastgele bir adres
verilir (/v1/yap/site/<anahtar>/…). Sayfa kilitli kutuda (sandbox) çalışır: Depo'nun oturumuna, notlara, başka işlere ulaşamaz; internete çıkamaz."""
import io
import json
import mimetypes
import re
import secrets
import threading
import time
import zipfile

SINIR, ACIK_SINIR, ADET, SURE, EN_COK = 45 * 1024 * 1024, 200 * 1024 * 1024, 600, 6 * 3600, 40
UZANTI = ".site.zip"
_S, _KILIT = {}, threading.Lock()
CSP = ("sandbox allow-scripts allow-forms allow-modals allow-downloads; default-src 'self' 'unsafe-inline' 'unsafe-eval' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' blob:; "
       "connect-src 'self' data: blob:; form-action 'none'; base-uri 'none'; frame-ancestors 'self'")
TUR = {".wasm": "application/wasm", ".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html; charset=utf-8", ".htm": "text/html; charset=utf-8", ".css": "text/css", ".json": "application/json",
       ".svg": "image/svg+xml", ".bin": "application/octet-stream", ".txt": "text/plain; charset=utf-8"}


class Hata(ValueError):
    pass


def denetle(kaynak):
    """Paket güvenli mi ve açılacak sayfası var mı? Döner: ilk açılacak sayfanın adı. kaynak: bayt ya da yol."""
    try:
        with zipfile.ZipFile(io.BytesIO(kaynak) if isinstance(kaynak, (bytes, bytearray)) else kaynak) as z:
            l = [x for x in z.infolist() if not x.is_dir()]
            if len(l) > ADET or sum(x.file_size for x in l) > ACIK_SINIR:
                raise Hata("Sayfa paketi çok büyük.")
            ad = {x.filename for x in l}
            if any(a.startswith(("/", "\\")) or ".." in re.split(r"[/\\]", a) or ":" in a for a in ad):
                raise Hata("Sayfa paketi güvenli değil.")
            try:
                b = str(json.loads(z.read("egemen-site.json").decode("utf-8")).get("basla") or "")
            except (KeyError, ValueError, AttributeError):
                b = ""
            h = sorted((a for a in ad if a.lower().endswith((".html", ".htm")) and "/" not in a), key=lambda a: (a.lower() != "index.html", a))
            b = b if b in ad else h[0] if h else ""
            if not b.lower().endswith((".html", ".htm")):
                raise Hata("Pakette açılacak sayfa yok.")
            return b
    except zipfile.BadZipFile:
        raise Hata("Sayfa paketi bozuk.") from None


def ver(yol_):
    """Paket için geçici adres. Döner: «/v1/yap/site/<anahtar>/<ilk sayfa>»"""
    basla, a, t = denetle(yol_), secrets.token_urlsafe(24), time.time()
    with _KILIT:
        for k in [k for k, v in _S.items() if v["bitis"] < t]:
            del _S[k]
        while len(_S) >= EN_COK:
            del _S[min(_S, key=lambda k: _S[k]["bitis"])]
        _S[a] = {"yol": yol_, "bitis": t + SURE}
    return "/v1/yap/site/%s/%s" % (a, basla)


def oku(anahtar, ad):
    """Döner: (bayt, tür) ya da None."""
    with _KILIT:
        x = _S.get(anahtar)
    if not x or x["bitis"] < time.time():
        return None
    try:
        with zipfile.ZipFile(x["yol"]) as z:      # açık tutulmaz: Windows'ta yeni paket eskisinin yerine konamazdı
            v = z.read(ad)
    except (KeyError, OSError, ValueError, zipfile.BadZipFile):
        return None
    u = "." + ad.rsplit(".", 1)[-1].lower()
    return v, TUR.get(u) or mimetypes.guess_type(ad)[0] or "application/octet-stream"
