"""Fırın programı (Korgun) için ses kapısı: POST /yerel/ses-yazi — yalnız bu bilgisayarın kendi içinden.

İçinde müşteri adı geçer: ses, ipucu ve çıkan yazı HİÇBİR YERE yazılmaz (disk, günlük, ölçüm, son istek bilgisi); yalnız bellekte durur,
cevap verilince bırakılır. Ortak model kullanılır, ikinci model yüklenmez. Sırada öne geçer, süren çeviriyi kesmez.

İstek : multipart/form-data — «ses» (webm/opus ya da mp4/aac dosyası, en çok 30 sn) ve isteğe bağlı «ipucu» (müşteri ve ürün adları).
Cevap : {"ok": true, "metin": "...", "sure_sn": 1.6}  ya da  {"ok": false, "neden": "..."}"""
import asyncio
import io

import numpy as np
from starlette.requests import Request
from starlette.responses import JSONResponse

from . import ses

EN_COK_SN = 30
EN_COK_BAYT = 1_000_000        # 30 sn telefon kaydı ~0,1–0,6 MB. 1 MB'ın altında kaldığı için gelen dosya diskteki geçici dosyaya taşmaz
EN_COK_IPUCU = 600             # Whisper'ın ipucu yeri dar (~200 parça); uzunu son virgülden kesilir
BEKLEME_SN = 5.0


def icerden_mi(bas, istemci):
    """Cloudflare tüneli de 127.0.0.1'den bağlanır; bu yüzden adres yetmez, başlıklara da bakılır."""
    b = {k.lower(): v for k, v in bas.items()}
    if (b.get("host") or "").split(":")[0].strip() != "127.0.0.1" or istemci != "127.0.0.1":
        return False
    # sec-fetch-site: bu bilgisayardaki bir tarayıcıda açık yabancı sayfa da 127.0.0.1'e istek atabilir
    return not any(k.startswith(("cf-", "x-forwarded")) or k in ("cdn-loop", "forwarded", "sec-fetch-site", "origin") for k in b)


def _hayir(neden, kod=200):
    return JSONResponse({"ok": False, "neden": neden}, kod, headers={"Cache-Control": "no-store"})


def coz(ham):
    """Sıkıştırılmış ses → 16 kHz tek kanal. iPhone'un mp4'ünde başlık sonda olabilir; dosyanın bütünü bellekte olduğu için fark etmez."""
    import av
    cikti, n = [], 0
    with av.open(io.BytesIO(ham), mode="r") as c:
        if not c.streams.audio:
            raise ValueError("ses yok")
        rs = av.AudioResampler(format="s16", layout="mono", rate=ses.ORNEK)
        try:
            for fr in c.decode(audio=0):
                for f in rs.resample(fr):
                    cikti.append(f.to_ndarray().reshape(-1))
                    n += len(cikti[-1])
                if n > (EN_COK_SN + 1.5) * ses.ORNEK:
                    raise OverflowError
            for f in rs.resample(None):
                cikti.append(f.to_ndarray().reshape(-1))
        except av.error.FFmpegError:      # sonda yarım kalmış parça: gelene kadarı kullanılır
            pass
    return np.concatenate(cikti).astype(np.float32) / 32768.0 if cikti else np.zeros(0, dtype=np.float32)


def ipucu_kirp(t):
    t = " ".join(str(t or "").split())
    if len(t) <= EN_COK_IPUCU:
        return t
    k = t[:EN_COK_IPUCU]
    return k[:k.rfind(",")] if "," in k else k[:k.rfind(" ")] if " " in k else k


async def _govde(r):
    if int(r.headers.get("content-length") or 0) > EN_COK_BAYT:
        return None
    b = bytearray()
    async for p in r.stream():
        b += p
        if len(b) > EN_COK_BAYT:
            return None
    return bytes(b)


async def ses_yazi(r: Request):
    if not icerden_mi(r.headers, r.client.host if r.client else ""):
        return _hayir("yetkisiz", 403)
    try:
        ham = await _govde(r)
        if ham is None:
            return _hayir("ses çok büyük, en çok 30 saniye", 413)
        gonderildi = False

        async def al():
            nonlocal gonderildi
            if gonderildi:
                return {"type": "http.disconnect"}
            gonderildi = True
            return {"type": "http.request", "body": ham, "more_body": False}
        try:
            f = await Request(r.scope, al).form(max_files=1, max_fields=4)
        except Exception:      # noqa: BLE001
            return _hayir("istek okunamadı: multipart/form-data, «ses» ve «ipucu»", 400)
        d = f.get("ses")
        if d is None or isinstance(d, str):
            return _hayir("«ses» dosyası yok", 400)
        ses_ham, ipucu = await d.read(), ipucu_kirp(f.get("ipucu"))
        try:
            x = await asyncio.to_thread(coz, ses_ham)
        except OverflowError:
            return _hayir("en çok 30 saniye")
        except Exception:      # noqa: BLE001
            return _hayir("ses dosyası açılamadı")
        sure = len(x) / ses.ORNEK
        if sure < 0.2:
            return _hayir("ses boş")
        if sure > EN_COK_SN + 1:
            return _hayir("en çok 30 saniye")
        if not ses.yuklu():      # model bellekte değil: arkada yüklenmeye başlar, istek bekletilmez
            asyncio.create_task(ses.sessiz_isit())
            return _hayir("mesgul")
        try:
            metin = await ses.cevir_oncelikli(x, ipucu, BEKLEME_SN)
        except asyncio.TimeoutError:
            return _hayir("mesgul")
        except Exception:      # noqa: BLE001 — ayrıntı yazılmaz
            return _hayir("yazıya çevrilemedi")
        if not metin:
            return _hayir("söz duyulmadı")
        return JSONResponse({"ok": True, "metin": metin, "sure_sn": round(sure, 1)}, headers={"Cache-Control": "no-store"})
    except Exception:      # noqa: BLE001
        return _hayir("beklenmeyen hata", 500)
