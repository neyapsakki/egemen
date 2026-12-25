"""2.6.18 — Egemen'in içinden gerçek Linux masaüstü (telefon tarafı).

Linux, Asıl bilgisayarda (Bilgin Ekip) çalışır; telefon kapansa da açık kalır. Depo yalnız köprüdür: Ekip dışarı doğru bağlanır (kapı açılmaz), telefon biletiyle gelir,
ikisi eşleştirilir, görüntü ve tuşlar geçer. Hiçbir şey saklanmaz, yazılmaz."""
import asyncio
import json
import os
import secrets
import time

from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route, WebSocketRoute
from starlette.websockets import WebSocketDisconnect, WebSocketState

from . import ayar, ekip as EP, telefon_yap as TY, vt

ACILIS = 75      # bilgisayar uykudan yeni kalkmış Linux'u bu kadar saniyede açar
EN_BUYUK = 4 * 1024 * 1024
_K = {"ws": None, "durum": {}, "zaman": 0.0}      # Ekip'in kumanda bağlantısı (tek bilgisayar)
_BEKLEYEN = {}      # no → Future(Ekip'in görüntü bağlantısı)
CSP = "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self'; form-action 'none'; base-uri 'none'; frame-ancestors 'self'"


def durum():
    acik = _K["ws"] is not None
    d = _K["durum"] if acik else {}
    return {"acik": acik, "hazir": bool(acik and d.get("hazir")), "metin": str(d.get("metin") or ("" if acik else "Bilgisayar kapalı ya da Depo'ya bağlı değil."))[:200], "yuzde": d.get("yuzde")}


HABER = "linux_haber"      # ayar: "" | "bekliyor" | "verildi"


def haber_iste():
    """2.6.35 (yeni söz L04): «Linux açılınca bana haber et». Döner: söylenecek söz."""
    d = durum()
    if d["hazir"]:
        return "Linux hazır, şimdi açabilirsiniz: Yapılanlar → «Linux masaüstü»."
    with vt.ana():
        with vt.Islem() as c:
            vt.ayar_yaz(c, HABER, "bekliyor")
    return "Tamam. Linux açılmaya hazır olunca telefonunuza bildirim göndereceğim. Şu anki durum: %s" % (d["metin"] or "hazırlanıyor.")


def _hazir_oldu(simdi=None):
    """Linux ilk kez hazır olunca telefon çalar (hatırlatma yolundan; telefon listeyi beş dakikada bir alır). Bir kez."""
    from datetime import datetime, timedelta
    from . import bildirim as BL
    with vt.ana():
        if vt.ayar_oku(HABER) == "verildi":
            return False
        with vt.Islem() as c:
            vt.ayar_yaz(c, HABER, "verildi")
        BL.kur("Linux hazır. Egemen → Yapılanlar → «Linux masaüstü»", ((simdi or datetime.now()) + timedelta(minutes=7)).strftime("%Y-%m-%d %H:%M"), "Egemen")
    return True


async def _kapat(ws, kod=1000):
    try:
        if ws.application_state != WebSocketState.DISCONNECTED:
            await ws.close(code=kod)
    except (RuntimeError, OSError):
        pass


async def _isci(ws):
    k = await asyncio.to_thread(EP.isci_bul, ws.headers.get("x-ekip-anahtar")) if ayar.kok_hazir() else None
    if not k or ws.headers.get("origin"):      # tarayıcıdan gelen istek işçi olamaz
        await ws.close(code=4401)
        return False
    await ws.accept()
    return True


async def ws_kumanda(ws):
    """Ekip'in sürekli açık kumanda bağlantısı: {durum: {hazir, metin, yuzde}} söyler, {ac: no} duyar."""
    if not await _isci(ws):
        return
    eski, _K["ws"] = _K["ws"], ws
    if eski is not None:
        await _kapat(eski)
    try:
        while True:
            m = json.loads(await ws.receive_text())
            if isinstance(m.get("durum"), dict):
                _K["durum"], _K["zaman"] = m["durum"], time.time()
                if m["durum"].get("hazir"):
                    try:
                        await asyncio.to_thread(_hazir_oldu)
                    except Exception as h:      # noqa: BLE001 — bildirim kurulamazsa bağlantı kopmasın
                        print("linux haber:", str(h)[:200])
            if m.get("olmadi") in _BEKLEYEN:
                f = _BEKLEYEN[m["olmadi"]]
                if not f.done():
                    f.set_exception(EP.Hata(str(m.get("neden") or "Linux açılamadı.")[:200]))
    except (WebSocketDisconnect, ValueError, RuntimeError, KeyError):
        pass
    finally:
        if _K["ws"] is ws:
            _K["ws"], _K["durum"] = None, {}


async def ws_goruntu(ws):
    """Ekip'in tek masaüstü bağlantısı; telefonun beklediği numarayla gelir."""
    f = _BEKLEYEN.get(ws.path_params["no"])
    if not await _isci(ws):
        return
    if f is None or f.done():
        await _kapat(ws, 4404)
        return
    bitti = asyncio.Event()
    f.set_result((ws, bitti))
    await bitti.wait()      # pompa telefon tarafında döner; bu uç yalnız bağlantıyı yaşatır


async def _pompa(a, b):
    while True:
        m = await a.receive()
        if m["type"] == "websocket.disconnect":
            return
        v = m.get("bytes")
        if v is None:
            continue
        if len(v) > EN_BUYUK:
            return
        await b.send_bytes(v)


async def ws_telefon(ws):
    x = await asyncio.to_thread(TY.bak, ws.path_params["b"]) if ayar.kok_hazir() else None
    kaynak = ws.headers.get("origin", "")
    if not x or (kaynak and kaynak.split("://")[-1] != ws.headers.get("host") and not os.environ.get("DEPO_DENEME")):
        await ws.close(code=4401)
        return
    await ws.accept(subprotocol="binary" if "binary" in (ws.headers.get("sec-websocket-protocol") or "") else None)
    k = _K["ws"]
    if k is None:
        await ws.close(code=4503)
        return
    no, f = secrets.token_urlsafe(16), asyncio.get_running_loop().create_future()
    _BEKLEYEN[no] = f
    bitti = None
    try:
        await k.send_text(json.dumps({"ac": no}))
        es, bitti = await asyncio.wait_for(f, ACILIS)
        g = [asyncio.create_task(_pompa(ws, es)), asyncio.create_task(_pompa(es, ws))]
        try:
            await asyncio.wait(g, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for t in g:
                t.cancel()
            await asyncio.gather(*g, return_exceptions=True)
        await _kapat(es)
    except (asyncio.TimeoutError, EP.Hata, RuntimeError, WebSocketDisconnect):
        pass
    finally:
        _BEKLEYEN.pop(no, None)
        if bitti:
            bitti.set()
        await _kapat(ws, 1000 if bitti else 4504)


@TY.biletli
async def sayfa(r):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "statik", "linux.html"), encoding="utf-8") as f:
        return HTMLResponse(f.read(), headers={"Cache-Control": "no-store", "Content-Security-Policy": CSP, "Referrer-Policy": "no-referrer"})


@TY.biletli
async def durum_ver(r):
    return JSONResponse(dict(durum(), ok=True), headers={"Cache-Control": "no-store"})


YOLLAR = [Route("/v1/yap/{b}/linux/", sayfa), Route("/v1/yap/{b}/linux/durum", durum_ver), WebSocketRoute("/v1/yap/{b}/linux/ws", ws_telefon),
          WebSocketRoute("/api/ekip/isci/linux", ws_kumanda), WebSocketRoute("/api/ekip/isci/linux/{no}", ws_goruntu)]
