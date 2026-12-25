"""2.5.6 — Egemen telefon uygulamasının içindeki «Yapılanlar» sayfası: iş verme, işin gidişini görme, yapılanları açıp deneme.

Uygulama, cihaz anahtarıyla (başlıkta) kısa ömürlü bir BİLET alır; sayfa yalnız o biletle ve yalnız /v1/yap/<bilet>/ altında çalışır: iş listesi, iş verme,
işin dosyaları. Notlar, dosyalar, ayarlar, kasa bu kapıdan görülmez. Bilet bellekte durur (Depo yeniden açılınca biter, uygulama yenisini alır);
telefonun erişimi kaldırılınca bileti de ölür."""
import asyncio
import os
import re
import secrets
import threading
import time

from starlette.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Route

from . import ayar, dosya as D, ekip as EP, jarvis as J, site_kutu as SK, uygulamacik as UY

SURE, EN_COK = 12 * 3600, 60
_B, _KILIT = {}, threading.Lock()
_J0 = {"Cache-Control": "no-store"}
CSP = ("default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self' blob:; frame-src 'self'; font-src 'none'; form-action 'none'; "
       "base-uri 'none'; frame-ancestors 'none'")
YERINDE = (".mp4", ".webm", ".mp3", ".wav", ".png", ".jpg", ".jpeg", ".webp", ".glb", ".stl")


def ver(cihaz):
    b, t = secrets.token_urlsafe(32), time.time()
    with _KILIT:
        for x in [k for k, v in _B.items() if v["bitis"] < t]:
            del _B[x]
        while len(_B) >= EN_COK:
            del _B[min(_B, key=lambda k: _B[k]["bitis"])]
        _B[b] = {"cihaz": int(cihaz["id"]), "ad": cihaz["ad"], "bitis": t + SURE}
    return b


def bak(b):
    with _KILIT:
        x = _B.get(str(b))
    if not x or x["bitis"] < time.time() or not any(c["id"] == x["cihaz"] for c in J.cihazlar()):
        return None
    return x


async def bilet(r):
    c = await asyncio.to_thread(J.cihaz_bul, r.headers.get("authorization")) if ayar.kok_hazir() else None
    if not c:
        return JSONResponse({"error": {"message": "Bu telefon Depo'ya bağlı değil."}}, status_code=401)
    return JSONResponse({"ok": True, "yol": "/v1/yap/%s/" % await asyncio.to_thread(ver, c)}, headers=_J0)


def biletli(f):
    async def s(r):
        x = await asyncio.to_thread(bak, r.path_params["b"]) if ayar.kok_hazir() else None
        if not x:
            return JSONResponse({"ok": False, "bilet": True, "hata": "Oturum süresi doldu; sayfa yenileniyor."}, status_code=401)
        r.state.kim = "Egemen telefon (%s)" % x["ad"]
        if r.method == "POST" and (r.headers.get("content-type") or "").split(";")[0] != "application/json":
            return PlainTextResponse("Geçersiz istek", status_code=415)
        try:
            return await f(r)
        except (EP.Hata, UY.Hata, ValueError, TypeError) as h:
            return JSONResponse({"ok": False, "hata": str(h)[:300]}, status_code=400)
    return s


async def _govde(r):
    g = await r.json()
    return g if isinstance(g, dict) else {}


@biletli
async def sayfa(r):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "statik", "yap.html"), encoding="utf-8") as f:
        return HTMLResponse(f.read(), headers=dict(_J0, **{"Content-Security-Policy": CSP, "Referrer-Policy": "no-referrer"}))


@biletli
async def liste(r):
    y, i, c = await asyncio.gather(asyncio.to_thread(EP.yapilanlar), asyncio.to_thread(EP.isler, 40), asyncio.to_thread(EP.durum))
    from .gizli import sir_ort
    y, i = [dict(x, metin=sir_ort(x.get("metin"))) for x in y], [dict(x, metin=sir_ort(x.get("metin"))) for x in i]      # eski sözlerdeki şifre / PIN rakamları listede görünmesin
    return JSONResponse({"ok": True, "yapilan": y, "isler": [{k: x.get(k) for k in ("id", "metin", "durum", "guncelleme")} for x in i], "acik": any(x.get("cevrimici") for x in (c if isinstance(c, list) else c.get("isciler") or []))}, headers=_J0)


@biletli
async def is_ver(r):
    g = await _govde(r)
    if J.kilit_istegi(str(g.get("metin") or "")[:400]):
        return JSONResponse({"ok": False, "hata": J.KILIT_CEVABI}, 400)
    return JSONResponse({"ok": True, "id": await asyncio.to_thread(EP.is_ekle, g.get("metin"), "otomatik", r.state.kim)})


@biletli
async def is_bak(r):
    iid = r.path_params["iid"]
    if r.method == "POST":
        g = await _govde(r)
        if g.get("islem") == "iptal":
            await asyncio.to_thread(EP.iptal, iid, r.state.kim)
        elif g.get("islem") == "talimat":
            await asyncio.to_thread(EP.talimat_ver, iid, g.get("talimat"), r.state.kim)
        else:
            raise EP.Hata("Bilinmeyen işlem.")
        return JSONResponse({"ok": True})
    x = await asyncio.to_thread(EP.is_al, iid, 0)
    return JSONResponse({"ok": True, "is": {"id": x["id"], "metin": x["metin"], "durum": x["durum"], "sonuc": x.get("sonuc"), "guncelleme": x.get("guncelleme"), "dosyalar": x.get("dosyalar") or [],
                                            "olaylar": [{"zaman": o["zaman"], "metin": o["metin"]} for o in (x.get("olaylar") or [])[-60:]]}}, headers=_J0)


@biletli
async def dosya(r):
    p = await asyncio.to_thread(EP.dosya_yolu, r.path_params["iid"], r.path_params["ad"])
    ad = os.path.basename(p)
    if os.path.splitext(p)[1].lower() in YERINDE and not r.query_params.get("indir"):
        return FileResponse(p, media_type=D.mime(p), content_disposition_type="inline", filename=ad, headers={"Cache-Control": "private, max-age=600"})
    return FileResponse(p, media_type="application/vnd.android.package-archive" if ad.lower().endswith(".apk") else "application/octet-stream", filename=ad, headers=_J0)


@biletli
async def calistir(r):
    """İşin yaptığı .html «Uygulamalarım»a konur (kayıtları saklansın diye) ve kilitli kutuda açılır."""
    def ekle():
        p = EP.dosya_yolu(r.path_params["iid"], r.path_params["ad"])
        if os.path.splitext(p)[1].lower() not in (".html", ".htm"):
            raise UY.Hata("Yalnız .html dosyası çalıştırılır.")
        with open(p, "rb") as f:
            return UY.ekle(f.read(UY.SINIR + 1), None, r.state.kim, r.path_params["iid"])[0]
    return JSONResponse({"ok": True, "id": await asyncio.to_thread(ekle)})


@biletli
async def kutu(r):
    return HTMLResponse(await asyncio.to_thread(UY.sayfa, r.path_params["uid"]), headers=dict(_J0, **{"Content-Security-Policy": UY.CSP, "Referrer-Policy": "no-referrer"}))


@biletli
async def veri(r):
    g = await _govde(r)
    await asyncio.to_thread(UY.veri_yaz, r.path_params["uid"], g.get("islem"), g.get("anahtar"), g.get("deger"))
    return JSONResponse({"ok": True})


@biletli
async def site_ac(r):
    """Çok dosyalı sayfa (2.6.0): yalnız o pakete ait geçici adres."""
    return JSONResponse({"ok": True, "yol": await asyncio.to_thread(lambda: SK.ver(EP.dosya_yolu(r.path_params["iid"], r.path_params["ad"])))}, headers=_J0)


async def site_ver(r):
    x = await asyncio.to_thread(SK.oku, r.path_params["t"], r.path_params["yol"])
    if not x:
        return PlainTextResponse("Bulunamadı ya da süresi doldu; Yapılanlar'dan yeniden açın.", status_code=404)
    v, tur = x
    b = {"Access-Control-Allow-Origin": "*", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cache-Control": "private, max-age=3600", "Accept-Ranges": "bytes"}
    if tur.startswith(("text/html", "image/svg")):
        b["Content-Security-Policy"] = SK.CSP
    m = re.fullmatch(r"bytes=(\d+)-(\d*)", r.headers.get("range") or "")
    if m and int(m[1]) < len(v):
        i, j = int(m[1]), min(len(v) - 1, int(m[2] or len(v) - 1))
        if j >= i:
            return Response(v[i:j + 1], 206, dict(b, **{"Content-Range": "bytes %d-%d/%d" % (i, j, len(v))}), media_type=tur)
    return Response(v, media_type=tur, headers=b)


YOLLAR = [Route("/v1/yap/site/{t}/{yol:path}", site_ver), Route("/v1/yap/{b}/site/{iid:int}/{ad}", site_ac, methods=["POST"]), Route("/v1/bilet", bilet, methods=["POST"]), Route("/v1/yap/{b}/", sayfa), Route("/v1/yap/{b}/liste", liste), Route("/v1/yap/{b}/is", is_ver, methods=["POST"]),
          Route("/v1/yap/{b}/is/{iid:int}", is_bak, methods=["GET", "POST"]), Route("/v1/yap/{b}/d/{iid:int}/{ad}", dosya), Route("/v1/yap/{b}/calistir/{iid:int}/{ad}", calistir, methods=["POST"]),
          Route("/v1/yap/{b}/kutu/{uid:int}", kutu), Route("/v1/yap/{b}/veri/{uid:int}", veri, methods=["POST"])]
