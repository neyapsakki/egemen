"""Bilgin Depo — web uygulaması (Starlette).

Girişsiz açık olanlar: blog ana sayfası (yalnız YAYINDAKİ yazılar), yayındaki yazı, o yazının dosyaları, giriş sayfası, sabit dosyalar.
Geri kalan her şey girişli. Yazma istekleri ayrıca «X-Depo: 1» başlığı ister (başka siteden gelen sahte istek çalışmaz)."""
import asyncio
import concurrent.futures
import contextvars
import json
import os
import re
import threading
import time
import urllib.parse

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response, StreamingResponse
from starlette.routing import Mount, Route, WebSocketRoute
from starlette.staticfiles import StaticFiles
from starlette.websockets import WebSocket, WebSocketDisconnect

from . import aktar as A, anlam as AN, asildisk as AD_, ayar, bildirim as BL, celiskiler as CL, dugme as DG, ekran as ER, esitle as ES, fis as F, kanun as KN, guncelle as GU, kesin as KE, ogren as OG, olcer as OL, telefon as TE, telefon_yap as TY, sozler as SZ, uygulamacik as UY, linuxs as LX, takip as TK, jarvis as J, kisi_sesi as KS, blog as B, dosya as D, ekip as EP, eklenti as EK, kimlik as K, notlar as N, ses as S, video as V, vt, yedek as Y, yerel_ses

STATIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "statik")
SITE_AD = os.environ.get("DEPO_SITE_AD", "Furkan Bilgin")


# 2.4.6: beyinden cevap bekleyen istekler kendi kolunda durur. Ortak kolda beklerken cevabı getirecek isteğe yer kalmıyordu (20 kişi aynı anda sorunca herkes 4 dk bekledi)
_BEYIN_KOLU = concurrent.futures.ThreadPoolExecutor(max_workers=64, thread_name_prefix="beyin")


def istemci_ip(r):
    ip = r.client.host if r.client else ""
    if ip in ("127.0.0.1", "::1"):
        ip = r.headers.get("cf-connecting-ip") or r.headers.get("x-forwarded-for", "").split(",")[0].strip() or ip
    return ip


def oturum_al(r):
    k = K.oturum(r.cookies.get(K.CEREZ))
    if not k:      # 1.8.5: «Bilgin Kaydet» eklentisinin anahtarı — yalnız /api/eklenti/* yollarında geçer
        a = r.headers.get("x-depo-anahtar")
        if a and EK.anahtar_gecer_mi(r.url.path):
            k = K.oturum(a)
    return k


def cerez_alani(r):
    """1.2: oturum çerezi bilgin.biz.tr altındaki adlarda «Domain=bilgin.biz.tr» yazılır: internet adresi (blog.) ile ev ağı adresi (ev-blog.)
    aynı girişi görür (Korgun'daki gibi). IP / 127.0.0.1'de çerez yalnız o adrese aittir."""
    h = (r.headers.get("host") or "").split(":")[0].lower().rstrip(".")
    if h == ayar.ALAN or h.endswith("." + ayar.ALAN):
        return ayar.ALAN
    if r.headers.get("cf-connecting-ip"):
        return ayar.ALAN
    return None


def cerez_yaz(yan, r, b):
    alan = cerez_alani(r)
    guvenli = r.url.scheme == "https" or r.headers.get("x-forwarded-proto") == "https" or bool(r.headers.get("cf-connecting-ip"))
    if alan:
        yan.delete_cookie(K.CEREZ)      # eski (yalnız bu adrese ait) çerez kalkar; yerine iki adresin ortak çerezi
    yan.set_cookie(K.CEREZ, b, max_age=K.OMUR, httponly=True, samesite="lax", secure=guvenli, domain=alan)
    if alan:
        yan.set_cookie("depo_alan", "1", max_age=K.OMUR, samesite="lax", secure=guvenli, domain=alan)


def hata_json(h, kod=400):
    return JSONResponse({"ok": False, "hata": str(h)}, status_code=kod)


def girisli(f):
    async def sarici(r: Request):
        if not ayar.kok_hazir():
            return JSONResponse({"ok": False, "hata": "10 TB disk bağlı değil. Disk takılınca kendiliğinden açılır.", "disk_yok": True}, status_code=503)
        k = await asyncio.to_thread(oturum_al, r)
        if not k:
            return JSONResponse({"ok": False, "hata": "Giriş gerekli.", "giris": True}, status_code=401)
        if r.method not in ("GET", "HEAD") and r.headers.get("x-depo") != "1":
            return JSONResponse({"ok": False, "hata": "Geçersiz istek."}, status_code=403)
        r.state.kul = k
        if r.method not in ("GET", "HEAD"):
            GU.SON_KULLANIM[0] = time.time()
            D.boyut_unut()      # 13.12: bir şey yazılınca saklı klasör boyutları yeniden hesaplanır
        jeton = vt.AKTIF.set(k if k.get("rol") == "uye" else None)      # 1.6: istek, giren kişinin kendi alanında çalışır
        try:
            return await f(r)
        except (D.Hata, N.Hata, B.Hata, BL.Hata, K.Hata, V.Hata, EK.Hata, EP.Hata, TK.Hata, AN.Hata, F.Hata, SZ.Hata, UY.Hata, TE.Hata, GU.Hata, KS.Hata, OG.Hata, OL.Hata, KE.Hata, AD_.Hata, ValueError) as h:
            return hata_json(h)
        finally:
            vt.AKTIF.reset(jeton)
    return sarici


def yonetici(f):
    """1.6: yalnız yönetici (blog, yedek, kullanıcılar, ekran kartı ayarı). Üyeye «yetkiniz yok»."""
    async def sarici(r: Request):
        if (r.state.kul.get("rol") or "yonetici") == "uye":
            return JSONResponse({"ok": False, "hata": "Bu bölüm yalnız yöneticiye açık."}, status_code=403)
        return await f(r)
    return sarici


def uye_mi(r):
    return (getattr(r.state, "kul", None) or {}).get("rol") == "uye"


async def govde(r):
    try:
        return await r.json()
    except ValueError:
        return {}


# ------------------------------------------------------------------ açık sayfalar
def host_turu(r):
    """1.1 (işletme sahibi 14.12.2026): bilgin.biz.tr (ve www.) = herkese açık blog; blog.bilgin.biz.tr ve ev ağı adresi = doğrudan giriş / panel."""
    h = (r.headers.get("host") or "").split(":")[0].lower().rstrip(".")
    if h in (ayar.ALAN, "www." + ayar.ALAN):
        return "acik"
    return "panel"


async def ana(r: Request):
    if not ayar.kok_hazir():
        return HTMLResponse(_disk_yok_html(), status_code=503)
    if host_turu(r) == "acik":      # herkese açık site: yalnız yayındaki yazılar (panel bu adreste hiç açılmaz)
        return HTMLResponse(await asyncio.to_thread(B.acik_liste_html, SITE_AD), headers={"Cache-Control": "no-cache"})
    k = await asyncio.to_thread(oturum_al, r)
    if k:
        return FileResponse(os.path.join(STATIK, "uygulama.html"), headers={"Cache-Control": "no-cache"})
    if not await asyncio.to_thread(K.kullanici_var) or os.environ.get("DEPO_PANEL_GIRIS", "1") == "1":
        return RedirectResponse("/giris", 303)      # 1.1: panel adresi girişe gider (blog listesi bilgin.biz.tr'de)
    return HTMLResponse(await asyncio.to_thread(B.acik_liste_html, SITE_AD) +
                        "<!-- giriş: /giris -->", headers={"Cache-Control": "no-cache"})


def _acik_ana(r):
    """2.9.2: panel adresinde «/» girişe gider; ziyaretçi için yazı listesi /yazilar."""
    return "/" if host_turu(r) == "acik" else "/yazilar"


async def acik_yazilar(r: Request):
    return HTMLResponse(await asyncio.to_thread(B.acik_liste_html, SITE_AD, _acik_ana(r)), headers={"Cache-Control": "no-cache"})


async def acik_yazi(r: Request):
    try:
        y = await asyncio.to_thread(B.al, None, r.path_params["kisa"])
        ic = r.path_params.get("ad")
        tek = B.ic_sayfa(y, ic) if ic else (B.tek_sayfa(y) or B.ic_sayfa(y))
        if ic and not tek:
            raise B.Hata("Sayfa bulunamadı.")
        if tek:      # 2.9.2: yalnız bir web sayfasından oluşan yazı doğrudan açılır; değişmediyse telefon yeniden indirmez (304)
            t = D.tam(tek)
            if os.path.isfile(t):
                s = os.stat(t)
                iz = '"%x-%x"' % (s.st_mtime_ns, s.st_size)
                bas = {"Cache-Control": "no-cache", "ETag": iz}
                if iz in [x.strip().removeprefix("W/") for x in r.headers.get("if-none-match", "").split(",")]:
                    return Response(status_code=304, headers=bas)
                return FileResponse(t, media_type="text/html", headers=bas)
        return HTMLResponse(await asyncio.to_thread(B.acik_yazi_html, None, SITE_AD, _acik_ana(r), y), headers={"Cache-Control": "no-cache"})
    except (B.Hata, D.Hata):
        return HTMLResponse(B.sayfa("Bulunamadı", "<p class='b-bos'>Bu yazı yok ya da yayında değil.</p>", SITE_AD, _acik_ana(r)), status_code=404)


async def acik_dosya(r: Request):
    yol_ = r.query_params.get("yol", "")
    k = None
    if not await asyncio.to_thread(B.yayindaki_dosya_mi, yol_):
        k = await asyncio.to_thread(oturum_al, r)
        if not k:
            return PlainTextResponse("Bulunamadı", status_code=404)
    try:
        with vt.baglam(k):      # 1.6: üye yalnız kendi alanındaki dosyayı açabilir
            t = D.tam(yol_)
    except D.Hata:
        return PlainTextResponse("Bulunamadı", status_code=404)
    if not os.path.isfile(t):
        return PlainTextResponse("Bulunamadı", status_code=404)
    return FileResponse(t, media_type=D.mime(t), headers={"Cache-Control": "public, max-age=86400"})


async def giris_sayfa(r: Request):
    if host_turu(r) == "acik":      # açık sitede giriş yok: panel adresine
        return RedirectResponse("https://%s/giris" % ayar.TUNEL_AD, 303)
    return FileResponse(os.path.join(STATIK, "giris.html"), headers={"Cache-Control": "no-cache"})


async def api_giris(r: Request):
    if not ayar.kok_hazir():
        return JSONResponse({"ok": False, "hata": "10 TB disk bağlı değil."}, status_code=503)
    g = await govde(r)
    b, k = await asyncio.to_thread(K.giris, g.get("ad"), g.get("parola"), istemci_ip(r), r.headers.get("user-agent", ""))
    if not b:
        return hata_json(k, 401)
    yan = JSONResponse({"ok": True})
    cerez_yaz(yan, r, b)
    return yan


async def api_cikis(r: Request):
    b = r.cookies.get(K.CEREZ)
    if b:
        await asyncio.to_thread(K.cikis, b)
    yan = JSONResponse({"ok": True})
    yan.delete_cookie(K.CEREZ)
    alan = cerez_alani(r)
    if alan:
        yan.delete_cookie(K.CEREZ, domain=alan)
        yan.delete_cookie("depo_alan", domain=alan)
    return yan


async def robots(r: Request):
    """1.1: arama motorları paneli görmesin. Açık sitede yalnız yazılar taranır."""
    if host_turu(r) == "acik":
        return PlainTextResponse("User-agent: *\nDisallow: /giris\nDisallow: /api/\nDisallow: /dosya\nDisallow: /onizleme\nAllow: /\n")
    return PlainTextResponse("User-agent: *\nDisallow: /\n")


async def sw_js(r: Request):
    """1.1: bildirimler için servis çalışanı (kökten sunulur ki bütün sayfaları kapsasın)."""
    return FileResponse(os.path.join(STATIK, "sw.js"), media_type="text/javascript",
                        headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"})


async def saglik(r: Request):
    return JSONResponse({"ok": True, "surum": ayar.SURUM, "disk": ayar.kok_hazir()})


def _disk_yok_html():
    return """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Disk bağlı değil</title><meta http-equiv="refresh" content="20"><link rel="stylesheet" href="/statik/uygulama.css"></head>
<body class="tek"><div class="kart orta"><h1>10 TB disk bağlı değil</h1><p>Disk laptopa takılınca bu sayfa kendiliğinden açılır.</p>
<p class="soluk">Korgun bundan etkilenmez; çalışmaya devam eder.</p></div></body></html>"""


# ------------------------------------------------------------------ hızlı yola geçiş (tünelden ev ağına; yeniden giriş istemez)
_DEVRET = {}


@girisli
async def api_devret(r):
    import secrets as _s
    an = time.time()
    for k_ in [k_ for k_, v in _DEVRET.items() if v[1] < an]:
        _DEVRET.pop(k_, None)
    kod = _s.token_urlsafe(24)
    _DEVRET[kod] = (r.state.kul["id"], an + 60)
    return JSONResponse({"ok": True, "adres": "https://%s:%d/devret?kod=%s" % (ayar.YEREL_AD, ayar.PORT_YEREL, kod)})


async def devret(r: Request):
    # 1.3: sayfa artık ev ağı adresine taşınmaz (Korgun'daki yöntem). Eski bir bağlantıdan gelinirse internet adresine gönderilir.
    if ayar.TUNEL_KOKEN and not os.environ.get("DEPO_DEVRET_ESKI"):
        return RedirectResponse(ayar.TUNEL_KOKEN + "/" + ("#" + r.query_params.get("s") if r.query_params.get("s") else ""), 303)
    v = _DEVRET.pop(r.query_params.get("kod", ""), None)
    if not v or v[1] < time.time():
        return RedirectResponse("/", 303)
    b = await asyncio.to_thread(K.oturum_ac, v[0], r.headers.get("user-agent", "") + " (ev ağı)")
    yan = RedirectResponse("/" + ("#" + r.query_params.get("s") if r.query_params.get("s") else ""), 303)
    cerez_yaz(yan, r, b)
    return yan



# ------------------------------------------------------------------ 1.7 / 1.8 video (işletme sahibi 17.12.2026 08:29: yalnız yönetici görür)
@girisli
@yonetici
async def api_video_ara(r):
    q = r.query_params
    j = await V.hepsi_ara(q.get("q", ""), q.get("kaynak", "hepsi"), q.get("suzgec", "video"), q.get("devam") or None, _dil(q))
    return JSONResponse(dict(j, ok=True))


def _dil(q):
    return "karisik" if q.get("dil") == "karisik" else "tr"


@girisli
@yonetici
async def api_video_kesfet(r):
    q = r.query_params
    if q.get("kisa") == "1":
        return JSONResponse(dict(await V.kisa(q.get("kat", ""), dil=_dil(q)), ok=True), headers={"Cache-Control": "no-store"})
    if q.get("muzik") == "1":      # 1.8.2
        return JSONResponse(dict(await V.muzik(q.get("kat", "")), ok=True), headers={"Cache-Control": "no-store"})
    return JSONResponse(dict(await V.kesfet(q.get("kat", ""), dil=_dil(q), sira=q.get("sira", "ilgi")), ok=True), headers={"Cache-Control": "no-store"})


@girisli
@yonetici
async def api_video_muzik_dosya(r):
    """1.8.2: kişinin kendi ses dosyaları (MP3 vb.) — Video → Müzik → «Benim müziklerim»."""
    l = await asyncio.to_thread(V.muzik_dosyalari, D.uye_kokleri_listesi(), D.rel, D.GIZLI)
    return JSONResponse({"ok": True, "dosyalar": l}, headers={"Cache-Control": "no-store"})


@girisli
@yonetici
async def api_video_kanal(r):
    """1.8.4: ?ara=… kanal arar; ?id=UC… kanalın videoları (q varsa kanalın içinde arama)."""
    q = r.query_params
    if q.get("ara") is not None and not q.get("id"):
        return JSONResponse(dict(await V.yt_kanal_ara(q.get("ara", "")), ok=True))
    return JSONResponse(dict(await V.yt_kanal(q.get("id", ""), q.get("q", ""), q.get("devam") or None), ok=True))


@girisli
@yonetici
async def api_video_bilgi(r):
    """1.8.3: YouTube videosunun yayın tarihi (oynatıcıda «25 Ekim 2009 · 6.264 gün önce»)."""
    return JSONResponse(dict(await V.yt_bilgi(r.query_params.get("id", "")), ok=True))


@girisli
@yonetici
async def api_video_coz(r):
    return JSONResponse(dict(await V.nasa_coz(r.query_params.get("id", "")), ok=True))


@girisli
@yonetici
async def api_video_tv(r):
    if r.method == "POST":
        g = await govde(r)
        return JSONResponse({"ok": True, "dustu": V.tv_bozuk(str(g.get("id") or ""))})
    q = r.query_params
    return JSONResponse(dict(V.tv_liste(q.get("ulke", "TR"), q.get("tur", ""), q.get("q", "")), ok=True), headers={"Cache-Control": "no-store"})


@girisli
@yonetici
async def api_video_benim(r):
    if r.method == "POST":
        g = await govde(r)
        if g.get("islem") == "gorulen-sifirla":
            await asyncio.to_thread(V.gorulen_sifirla)
            return JSONResponse({"ok": True})
        return JSONResponse(dict(await asyncio.to_thread(V.benim_yaz, str(g.get("islem") or ""), g.get("oge"), g), ok=True))
    return JSONResponse(dict(await asyncio.to_thread(V.benim), ok=True), headers={"Cache-Control": "no-store"})


@girisli
@yonetici
async def video_akis(r):
    """1.8 canlı TV vekili: tarayıcının doğrudan açamadığı Türk kanalları Depo üzerinden aktarılır. Yalnız listedeki kanal ya da imzalı adres."""
    q = r.query_params
    tur, veri, _ = await V.vekil_ac(q.get("k"), q.get("u"), q.get("i"), r.headers.get("range"))
    if tur == "liste":
        return Response(veri, media_type="application/vnd.apple.mpegurl", headers={"Cache-Control": "no-store"})
    bas = {k: veri.headers[k] for k in ("content-type", "content-length", "content-range", "accept-ranges", "content-encoding") if k in veri.headers}
    bas["Cache-Control"] = "no-store"

    async def aktar():
        try:
            async for parca in veri.aiter_raw(65536):
                yield parca
        finally:
            await veri.aclose()
    return StreamingResponse(aktar(), status_code=veri.status_code, headers=bas)


# ------------------------------------------------------------------ durum
@girisli
async def api_durum(r):
    yan = await _durum_json(r)
    if cerez_alani(r) and not r.cookies.get("depo_alan"):      # 1.2: 1.1'den kalan oturum çerezi ortak çereze çevrilir (yeniden giriş gerekmez)
        cerez_yaz(yan, r, r.cookies.get(K.CEREZ))
    return yan


async def api_yerel(r):
    """1.2 ev ağı hızlı yolu: telefonun yoklaması. Oturum çerezi bu adrese de ulaştıysa «o: 1». Hiçbir şey değişmez."""
    k = await asyncio.to_thread(oturum_al, r) if ayar.kok_hazir() else None
    return JSONResponse({"ok": 1, "o": 1 if k else 0}, headers={"Cache-Control": "no-store"})


async def _durum_json(r):
    if uye_mi(r):      # 1.6: üye diskin genelini, yedekleri görmez; kendi kullanımını ve sınırını görür
        kul = r.state.kul
        try:
            kullanim = await asyncio.to_thread(D.uye_kullanim)
        except D.Hata:
            kullanim = None
        return JSONResponse({"ok": True, "kul": kul["ad"], "rol": "uye", "surum": ayar.SURUM, "disk": None, "ses": S.durum(), "yedek": None,
                             "kullanim": kullanim, "kota_gb": kul.get("kota_gb"), "site": SITE_AD, "tunel": ayar.TUNEL_AD, "yerel": ayar.YEREL_AD,
                             "yerel_port": ayar.PORT_YEREL, "yerel_koken": ayar.YEREL_KOKEN, "tunel_koken": ayar.TUNEL_KOKEN, "acik_site": ayar.ALAN,
                             "disk_uyari": []})
    return JSONResponse({"ok": True, "kul": r.state.kul["ad"], "rol": "yonetici", "surum": ayar.SURUM, "disk": D.disk_durumu(), "ses": S.durum(),
                         "yedek": await asyncio.to_thread(Y.durum), "site": SITE_AD, "tunel": ayar.TUNEL_AD, "yerel": ayar.YEREL_AD,
                         "yerel_port": ayar.PORT_YEREL, "yerel_koken": ayar.YEREL_KOKEN, "tunel_koken": ayar.TUNEL_KOKEN, "acik_site": ayar.ALAN, "disk_uyari": await asyncio.to_thread(disk_uyarilari)})


def disk_uyarilari():
    """1.1 (Pusula §8): disk %80'i geçince uyarı (laptopun C: diski ve 10 TB veri diski)."""
    import shutil as _sh
    out, gor = [], set()
    for ad, yol_ in (("Laptop diski (C:)", ayar.PROGRAM), ("10 TB veri diski", ayar.kok() or "")):
        if not yol_:
            continue
        try:
            u = _sh.disk_usage(yol_)
        except OSError:
            continue
        if (u.total, u.used) in gor:
            continue
        gor.add((u.total, u.used))
        y = round(u.used * 100 / u.total, 1) if u.total else 0
        if y >= float(os.environ.get("DEPO_DISK_ESIK", "80")):
            out.append({"ad": ad, "yuzde": y, "bos": u.free, "toplam": u.total})
    return out


# ------------------------------------------------------------------ notlar
@girisli
async def api_notlar(r):
    if r.method == "POST":
        g = await govde(r)
        nid = await asyncio.to_thread(N.not_olustur, g.get("baslik"), r.state.kul["ad"])
        return JSONResponse({"ok": True, "id": nid})
    return JSONResponse({"ok": True, "notlar": await asyncio.to_thread(N.not_listesi, r.query_params.get("q"))})


@girisli
async def api_not(r):
    nid = int(r.path_params["nid"])
    if r.method == "GET":
        return JSONResponse({"ok": True, "not": await asyncio.to_thread(N.not_al, nid)})
    if r.method == "DELETE":
        await asyncio.to_thread(N.not_sil, nid, r.state.kul["ad"])
        return JSONResponse({"ok": True})
    g = await govde(r)
    await asyncio.to_thread(N.not_guncelle, nid, r.state.kul["ad"], g.get("baslik"), g.get("sabit"))
    return JSONResponse({"ok": True})


@girisli
async def api_satir_ekle(r):
    nid = int(r.path_params["nid"])
    g = await govde(r)
    tur = g.get("tur", "yazi")
    if tur == "dosya":
        yol_ = g.get("yol") or ""
        t = D.tam(yol_)
        if not os.path.isfile(t):
            raise D.Hata("Yüklenen dosya bulunamadı.")
        sid = await asyncio.to_thread(N.satir_ekle, nid, r.state.kul["ad"], "dosya", "", g.get("neden", ""), g.get("sonra_id"),
                                      D.rel(t), g.get("dosya_ad") or os.path.basename(t), os.path.getsize(t), D.mime(t))
    else:
        metin = (g.get("metin") or "")
        if not metin.strip() and not g.get("bos_olur"):      # 1.4: yazı sayfasında Enter ile açılan boş paragraf olabilir
            raise ValueError("Boş satır eklenmez.")
        sid = await asyncio.to_thread(N.satir_ekle, nid, r.state.kul["ad"], tur, metin if g.get("bos_olur") else metin.strip(), g.get("neden", ""),
                                      g.get("sonra_id"), None, None, None, None, g.get("ses"), g.get("bicim") or "p")
    return JSONResponse({"ok": True, "id": sid})


@girisli
async def api_satir(r):
    sid = int(r.path_params["sid"])
    if r.method == "DELETE":
        await asyncio.to_thread(N.satir_sil, sid, r.state.kul["ad"])
        return JSONResponse({"ok": True})
    g = await govde(r)
    await asyncio.to_thread(N.satir_guncelle, sid, r.state.kul["ad"], g.get("metin"), g.get("neden"), g.get("bicim"), g.get("tamam"))
    return JSONResponse({"ok": True})


@girisli
async def api_satir_tasi(r):
    sid = int(r.path_params["sid"])
    g = await govde(r)
    await asyncio.to_thread(N.satir_tasi, sid, r.state.kul["ad"], g.get("not_id"), g.get("sonra_id"), bool(g.get("en_uste")))
    return JSONResponse({"ok": True})


@girisli
async def api_satir_kopyala(r):
    sid = int(r.path_params["sid"])
    g = await govde(r)
    yeni = await asyncio.to_thread(N.satir_kopyala, sid, r.state.kul["ad"], int(g.get("not_id")), g.get("sonra_id"))
    return JSONResponse({"ok": True, "id": yeni})


@girisli
async def api_toplu(r):
    """Seçilen satırlar topluca: taşı / kopyala / sil / bloga gönder."""
    g = await govde(r)
    idler = [int(x) for x in g.get("satirlar") or []]
    islem, kim = g.get("islem"), r.state.kul["ad"]
    if not idler:
        raise ValueError("Satır seçilmedi.")
    if islem == "sil":
        for s in idler:
            await asyncio.to_thread(N.satir_sil, s, kim)
    elif islem in ("tasi", "kopyala"):
        hedef = int(g.get("not_id"))
        for s in idler:
            await asyncio.to_thread(N.satir_tasi if islem == "tasi" else N.satir_kopyala, s, kim, hedef)
    elif islem == "bloga":
        if uye_mi(r):
            raise ValueError("Blog yalnız yöneticiye açık.")
        yid = g.get("yazi_id")
        if not yid:
            yid = await asyncio.to_thread(B.olustur, g.get("baslik") or "", kim)
        n = await asyncio.to_thread(B.satirlardan, int(yid), idler, kim)
        return JSONResponse({"ok": True, "yazi_id": int(yid), "eklenen": n})
    else:
        raise ValueError("Geçersiz işlem.")
    return JSONResponse({"ok": True})


@girisli
async def api_gecmis(r):
    return JSONResponse({"ok": True, "gecmis": await asyncio.to_thread(N.gecmis, r.query_params.get("hedef"))})


@girisli
async def api_geri_al(r):
    await asyncio.to_thread(N.geri_al, int(r.path_params["gid"]), r.state.kul["ad"])
    return JSONResponse({"ok": True})


# ------------------------------------------------------------------ 1.1 dışarı ver (panoya / .md / PDF)
def _idler(q, ogeler=None):
    """notlar=1,2 (eski) ya da ogeler=n1,s45,n2 (1.4: not ya da paragraf, seçilen sırayla)."""
    l_ = [x for x in str(ogeler if ogeler else (q or "")).replace(" ", "").split(",") if x]
    if not l_ or len(l_) > 500:
        raise ValueError("Not seçilmedi.")
    try:
        return A.ogeleri_coz(l_) and l_
    except N.Hata:
        raise ValueError("Not seçimi geçersiz.")


@girisli
async def api_disa(r):
    idler = _idler(r.query_params.get("notlar"), r.query_params.get("ogeler"))
    md = await asyncio.to_thread(A.notlar_md, idler)
    if r.query_params.get("bicim") == "md":
        ad = await asyncio.to_thread(A.dosya_adi, idler)
        return Response(md.encode("utf-8"), media_type="text/markdown; charset=utf-8", headers={
            "Content-Disposition": "attachment; filename*=UTF-8''%s" % urllib.parse.quote(ad + ".md"), "Cache-Control": "no-store"})
    return JSONResponse({"ok": True, "metin": md})


@girisli
async def yazdir(r):
    idler = _idler(r.query_params.get("notlar"), r.query_params.get("ogeler"))
    return HTMLResponse(await asyncio.to_thread(A.yazdir_html, idler, SITE_AD), headers={"Cache-Control": "no-store"})


# ------------------------------------------------------------------ 1.1 hatırlatma ve bildirim
@girisli
async def api_bildirim(r):
    if r.method == "POST":
        g = await govde(r)
        islem = g.get("islem")
        if islem == "abone":
            a_ = g.get("abonelik") or {}
            k_ = a_.get("keys") or {}
            await asyncio.to_thread(BL.abone_ol, a_.get("endpoint"), k_.get("p256dh"), k_.get("auth"), r.headers.get("user-agent", ""))
        elif islem == "birak":
            await asyncio.to_thread(BL.abonelikten_cik, (g.get("abonelik") or {}).get("endpoint"))
        elif islem == "dene":
            n, h_ = await asyncio.to_thread(BL.herkese, {"baslik": "Bilgin Depo", "metin": "Deneme bildirimi: bildirimler çalışıyor ✓", "etiket": "deneme",
                                                         "sessiz": bool(vt.ayar_oku("bildirim_sessiz", True)), "adres": "/#hatirlatmalar"})
            return JSONResponse({"ok": True, "gonderilen": n, "hata": h_})
        elif islem == "sessiz":
            with vt.Islem() as c:
                vt.ayar_yaz(c, "bildirim_sessiz", bool(g.get("deger")))
        else:
            raise ValueError("Geçersiz işlem.")
    return JSONResponse({"ok": True, "anahtar": await asyncio.to_thread(BL.vapid_acik), "cihazlar": await asyncio.to_thread(BL.abonelikler),
                         "sessiz": bool(vt.ayar_oku("bildirim_sessiz", True))})


@girisli
async def api_hatirlatmalar(r):
    if r.method == "POST":
        g = await govde(r)
        hid = await asyncio.to_thread(BL.kur, g.get("metin"), g.get("zaman"), r.state.kul["ad"], g.get("not_id"), g.get("satir_id"), g.get("tekrar"))
        return JSONResponse({"ok": True, "id": hid})
    return JSONResponse({"ok": True, "hatirlatmalar": await asyncio.to_thread(BL.liste, bool(r.query_params.get("hepsi"))), "simdi": time.strftime("%Y-%m-%d %H:%M")})


@girisli
async def api_hatirlatma(r):
    hid, g = int(r.path_params["hid"]), await govde(r)
    if g.get("islem") == "ertele":
        return JSONResponse({"ok": True, "zaman": await asyncio.to_thread(BL.ertele, hid, r.state.kul["ad"], int(g.get("dakika") or 10))})
    await asyncio.to_thread(BL.durum_yaz, hid, g.get("durum"), r.state.kul["ad"], g.get("zaman"))
    return JSONResponse({"ok": True})


# ------------------------------------------------------------------ blog
@girisli
@yonetici
async def api_bloglar(r):
    if r.method == "POST":
        g = await govde(r)
        return JSONResponse({"ok": True, "id": await asyncio.to_thread(B.olustur, g.get("baslik"), r.state.kul["ad"])})
    return JSONResponse({"ok": True, "yazilar": await asyncio.to_thread(B.liste)})


@girisli
@yonetici
async def api_blog(r):
    yid = int(r.path_params["yid"])
    kim = r.state.kul["ad"]
    if r.method == "GET":
        return JSONResponse({"ok": True, "yazi": await asyncio.to_thread(B.al, yid)})
    if r.method == "DELETE":
        await asyncio.to_thread(B.sil, yid, kim)
        return JSONResponse({"ok": True})
    g = await govde(r)
    if "yayinda" in g:
        await asyncio.to_thread(B.yayimla, yid, kim, bool(g["yayinda"]))
    if "baslik" in g or "ozet" in g:
        await asyncio.to_thread(B.guncelle, yid, kim, g.get("baslik"), g.get("ozet"))
    return JSONResponse({"ok": True})


@girisli
@yonetici
async def api_blok(r):
    kim = r.state.kul["ad"]
    if r.method == "POST":
        g = await govde(r)
        yid = int(g.get("yazi_id"))
        if g.get("tur") in ("resim", "video", "dosya"):
            t = D.tam(g.get("yol") or "")
            if not os.path.isfile(t):
                raise D.Hata("Dosya bulunamadı.")
            bid = await asyncio.to_thread(B.blok_ekle, yid, kim, g["tur"], g.get("metin", ""), D.rel(t), os.path.basename(t), D.mime(t))
        else:
            bid = await asyncio.to_thread(B.blok_ekle, yid, kim, "yazi", g.get("metin", ""))
        return JSONResponse({"ok": True, "id": bid})
    bid = int(r.path_params["bid"])
    if r.method == "DELETE":
        await asyncio.to_thread(B.blok_sil, bid, kim)
        return JSONResponse({"ok": True})
    g = await govde(r)
    if "yon" in g:
        await asyncio.to_thread(B.blok_kaydir, bid, kim, int(g["yon"]))
    if "metin" in g:
        await asyncio.to_thread(B.blok_guncelle, bid, kim, g["metin"])
    return JSONResponse({"ok": True})


# ------------------------------------------------------------------ dosyalar
@girisli
async def api_dosyalar(r):
    j = await asyncio.to_thread(D.listele, r.query_params.get("yol", ""))
    j["disk"] = await asyncio.to_thread(D.disk_durumu)
    if uye_mi(r):      # 1.6: üye diskin geneli yerine kendi alanını görür
        j["alan"] = {"kullanim": await asyncio.to_thread(D.uye_kullanim), "kota_gb": r.state.kul.get("kota_gb")}
    for o in j["ogeler"]:
        if o["klasor"]:
            b_ = D.sakli_boyut(o["yol"])
            if b_:
                o["k_boyut"] = b_
    return JSONResponse({"ok": True, **j})


@girisli
async def api_ozellik(r):
    """13.12.2026: «Özellikler» — boyut, dosya / klasör sayısı, tarihler, disk (toplam / dolu / boş)."""
    return JSONResponse({"ok": True, **(await asyncio.to_thread(D.ozellik, r.query_params.get("yol", "")))})


@girisli
async def api_boyutlar(r):
    """13.12.2026: bir klasördeki alt klasörlerin boyutları (listede klasörün altında yazar). Her biri en çok 8 sn taranır."""
    yol_ = r.query_params.get("yol", "")
    j = await asyncio.to_thread(D.listele, yol_)
    out = {}
    for o in j["ogeler"]:
        if o["klasor"]:
            try:
                out[o["yol"]] = await asyncio.to_thread(D.klasor_boyutu, o["yol"], 8.0)
            except D.Hata:
                continue
    try:
        bu = await asyncio.to_thread(D.klasor_boyutu, yol_, 8.0)
    except D.Hata:
        bu = None
    return JSONResponse({"ok": True, "boyutlar": out, "bu": bu})


@girisli
async def api_klasor(r):
    g = await govde(r)
    return JSONResponse({"ok": True, "yol": await asyncio.to_thread(D.klasor_ac, g.get("ust", ""), g.get("ad"), r.state.kul["ad"])})


@girisli
async def api_tasi(r):
    g = await govde(r)
    return JSONResponse({"ok": True, "yol": await asyncio.to_thread(D.tasi, g.get("kaynak"), g.get("hedef"), r.state.kul["ad"], g.get("yeni_ad"))})


@girisli
async def api_kopyala(r):
    g = await govde(r)
    return JSONResponse({"ok": True, "yol": await asyncio.to_thread(D.kopyala, g.get("kaynak"), g.get("hedef"), r.state.kul["ad"])})


@girisli
async def api_sil(r):
    g = await govde(r)
    for y in g.get("yollar") or [g.get("yol")]:
        await asyncio.to_thread(D.sil, y, r.state.kul["ad"])
    return JSONResponse({"ok": True})


@girisli
async def api_cop(r):
    if r.method == "POST":
        return JSONResponse({"ok": True, "sonuc": await asyncio.to_thread(D.cop_geri, int(r.path_params["cid"]), r.state.kul["ad"])})
    return JSONResponse({"ok": True, "cop": await asyncio.to_thread(D.cop_listesi)})


@girisli
async def api_yukle(r):
    q = r.query_params
    if r.method == "GET":
        return JSONResponse({"ok": True, "ofset": await asyncio.to_thread(D.yukleme_durumu, q.get("klasor", ""), q.get("ad", ""), q.get("kimlik", ""))})
    veri = await r.body()
    if len(veri) > D.PARCA + 1024:
        raise ValueError("Parça çok büyük.")
    yeni = await asyncio.to_thread(D.parca_yaz, q.get("klasor", ""), q.get("ad", ""), q.get("kimlik", ""), int(q.get("ofset", "0")), veri)
    return JSONResponse({"ok": True, "ofset": yeni})


@girisli
async def api_yukle_bitir(r):
    g = await govde(r)
    ad_yeni = None
    if g.get("not_id"):         # nota eklenen dosya: notun klasörüne, saatli okunur adla
        n = vt.tek("SELECT klasor FROM not_ WHERE id = ?", int(g["not_id"]))
        if not n or n["klasor"] != g.get("klasor"):
            raise D.Hata("Not klasörü uyuşmuyor.")
        ad_yeni = N.not_dosya_adi(g.get("ad", "dosya"))
    yol_ = await asyncio.to_thread(D.yukleme_bitir, g.get("klasor", ""), g.get("ad", ""), g.get("kimlik", ""), int(g.get("boyut", -1)),
                                   r.state.kul["ad"], ad_yeni)
    return JSONResponse({"ok": True, "yol": yol_})


@girisli
async def dosya_ver(r):
    t = D.tam(r.query_params.get("yol", ""))
    if not os.path.isfile(t):
        return PlainTextResponse("Bulunamadı", status_code=404)
    b = {"Cache-Control": "private, max-age=3600"}
    if r.query_params.get("indir"):
        return FileResponse(t, media_type="application/octet-stream", filename=os.path.basename(t), headers=b)
    if os.path.splitext(t)[1].lower() in (".html", ".htm", ".xhtml", ".svg", ".xml"):      # 2.3: sayfa dosyası kilitli kutuda açılır (Depo'nun oturumuna, notlarına erişemez)
        b["Content-Security-Policy"] = "sandbox allow-scripts allow-forms allow-modals allow-popups"
    return FileResponse(t, media_type=D.mime(t), headers=b, content_disposition_type="inline", filename=os.path.basename(t))


@girisli
async def onizleme(r):
    p = await asyncio.to_thread(D.onizleme, r.query_params.get("yol", ""), min(int(r.query_params.get("en", "480")), 1600))
    if not p:
        return Response(status_code=204)
    return FileResponse(p, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=2592000, immutable"})


@girisli
async def api_ara(r):
    q = (r.query_params.get("q") or "").strip()
    if len(q) < 2:
        return JSONResponse({"ok": True, "notlar": [], "dosyalar": []})
    notlar_ = await asyncio.to_thread(N.not_listesi, q)

    def dosya_ara():
        bul, ql, bitis = [], q.lower(), time.time() + 3        # en çok 3 sn aranır (10 TB diskte bütün tarama uzun sürer)
        for d, alt, fs in (x for k_ in D.uye_kokleri_listesi() for x in os.walk(k_)):
            if time.time() > bitis:
                break
            alt[:] = [a for a in alt if a not in D.GIZLI]
            for f in fs:
                if ql in f.lower() and not f.endswith(".depo-parca"):
                    bul.append({"ad": f, "yol": D.rel(os.path.join(d, f)), "mime": D.mime(f)})
                    if len(bul) >= 100:
                        return bul
        return bul
    dosyalar_, yakin = await asyncio.gather(asyncio.to_thread(dosya_ara), asyncio.to_thread(_anlamca, q, {n["id"] for n in notlar_}))
    return JSONResponse({"ok": True, "notlar": notlar_[:50], "dosyalar": dosyalar_, "yakin": yakin})


def _anlamca(q, var):
    """2.1: kelimesi geçmeyen ama anlamca yakın notlar (model kuruluysa; en az 2 sözcük ya da 6 harf)."""
    if len(q) < 6 and " " not in q:
        return []
    try:
        l = [x for x in AN.ara(q) if x[0] not in var]
    except Exception as e:      # noqa: BLE001 — anlam araması bozulsa da kelime araması çalışsın
        ayar.olcum("anlam araması hatası", "", str(e)[:120])
        return []
    ad = {n["id"]: n for n in vt.oku("SELECT id, baslik, guncelleme FROM not_ WHERE silindi IS NULL AND id IN (%s)" % ",".join("?" * len(l)), *[x[0] for x in l])} if l else {}
    return [dict(ad[i], parca=p) for i, _, p in l if i in ad]


# ------------------------------------------------------------------ 2.1 Araçlar: Linux, sayfa takibi, anlam modeli
async def linux_dosya(r: Request):
    if not await asyncio.to_thread(oturum_al, r):
        return RedirectResponse("/giris", 303)
    ad = r.path_params.get("ad") or "linux.html"
    p = LX.yol(ad)
    if not p:
        return PlainTextResponse("Bulunamadı", status_code=404)
    tur = {"html": "text/html; charset=utf-8", "js": "text/javascript", "css": "text/css", "wasm": "application/wasm", "json": "application/json", "txt": "text/plain; charset=utf-8"}.get(ad.rsplit(".", 1)[-1], "application/octet-stream")
    return FileResponse(p, media_type=tur, headers={"Cache-Control": "private, max-age=31536000, immutable" if r.query_params.get("d") else "no-cache"})


@girisli
async def api_arac(r):
    if r.method == "POST":
        if uye_mi(r):
            return JSONResponse({"ok": False, "hata": "Bu bölüm yalnız yöneticiye açık."}, status_code=403)
        g = await govde(r)
        f = {"linux": LX.kur, "anlam": AN.kur}.get(g.get("kur"))
        if not f:
            raise ValueError("Bilinmeyen araç.")
        threading.Thread(target=f, daemon=True, name="arac-kur").start()
        await asyncio.sleep(0.2)
    return JSONResponse({"ok": True, "linux": await asyncio.to_thread(LX.durum), "anlam": {"hazir": AN.kurulu(), "is": dict(AN.KUR)},
                         "takip": await asyncio.to_thread(lambda: len(TK.liste())), "celiski": await asyncio.to_thread(CL.say), "soz": await asyncio.to_thread(SZ.say), "kanun": await asyncio.to_thread(lambda: DG.acik("kanun")), "olcer": await asyncio.to_thread(lambda: DG.acik("olcer") and not vt.uye())}, headers={"Cache-Control": "no-store"})


@girisli
async def api_kanun(r):
    """2.5.0: kanun arşivi. GET: liste / kanun / madde / arama / konular / değişenler. POST: şimdi güncelle, kanun ekle, kanun çıkar, elle PDF (yönetici)."""
    q, bas = r.query_params, {"Cache-Control": "no-store"}
    if r.method == "POST":
        if uye_mi(r):
            return JSONResponse({"ok": False, "hata": "Bu bölüm yalnız yöneticiye açık."}, status_code=403)
        if q.get("pdf"):
            veri = await r.body()
            if len(veri) > KN.EN_COK_BAYT:
                raise ValueError("Dosya çok büyük (en çok 25 MB).")
            await asyncio.to_thread(KN.pdf_ekle, int(q["pdf"]), veri)
            return JSONResponse({"ok": True})
        g = await govde(r)
        i = g.get("islem")
        if i == "guncelle":
            if not KN.DURUM["suruyor"]:
                threading.Thread(target=KN.guncelle, args=(True,), daemon=True, name="kanun").start()
                await asyncio.sleep(0.3)
        elif i == "ekle":
            await asyncio.to_thread(KN.kanun_ekle, g.get("no"))
        elif i == "cikar":
            await asyncio.to_thread(KN.kanun_cikar, g.get("no"))
        else:
            raise ValueError("Bilinmeyen işlem.")
        return JSONResponse({"ok": True})
    if q.get("ara"):
        l = await asyncio.to_thread(KN.ara, q["ara"][:300], 20)
        return JSONResponse({"ok": True, "sonuc": [{"kanun": x["kanun"], "kisa": x["kisa"], "no": x["no"], "baslik": x["baslik"], "bas": x["metin"][:160], "konu": x["konu"]} for x in l]}, headers=bas)
    if q.get("konu"):
        return JSONResponse(dict(await asyncio.to_thread(KN.konu, int(q["konu"])), ok=True), headers=bas)
    if q.get("degisen"):
        return JSONResponse({"ok": True, "liste": await asyncio.to_thread(KN.degisenler)}, headers=bas)
    if q.get("no") and q.get("madde"):
        x = await asyncio.to_thread(KN.madde, int(q["no"]), q["madde"].replace("-", " ").replace("_", "/"))
        if not x:
            raise ValueError("Bu madde arşivde yok.")
        return JSONResponse({"ok": True, "madde": x}, headers=bas)
    if q.get("no"):
        k, l = await asyncio.to_thread(KN.maddeler, int(q["no"]))
        return JSONResponse({"ok": True, "kanun": k, "maddeler": l}, headers=bas)
    return JSONResponse({"ok": True, "liste": await asyncio.to_thread(KN.liste), "konular": await asyncio.to_thread(KN.konu_listesi), "durum": dict(KN.DURUM), "denetim": await asyncio.to_thread(KN.konu_denetle)}, headers=bas)


@girisli
async def api_celiski(r):
    """2.2: çelişen notlar. Notlara dokunulmaz; yalnız gösterilir ya da «sorun değil» denir."""
    if r.method == "POST":
        g = await govde(r)
        i = g.get("islem")
        if i == "yoksay":
            await asyncio.to_thread(CL.yoksay, int(g.get("id") or 0))
        elif i == "bildirim":
            await asyncio.to_thread(CL.bildirim_yaz, bool(g.get("acik")))
        elif i == "bak":
            await asyncio.to_thread(CL.tara)
        else:
            raise ValueError("Bilinmeyen işlem.")
    return JSONResponse({"ok": True, "liste": await asyncio.to_thread(CL.liste), "bildirim": await asyncio.to_thread(CL.bildirim_acik)}, headers={"Cache-Control": "no-store"})


@girisli
async def api_takip(r):
    kim = r.state.kul["ad"]
    if r.method == "POST":
        g = await govde(r)
        if g.get("islem") == "dene":
            return JSONResponse(dict(await asyncio.to_thread(TK.dene, str(g.get("adres") or ""), g.get("tur") or "fiyat", g.get("aranan")), ok=True))
        tid = await asyncio.to_thread(TK.ekle, kim, str(g.get("adres") or ""), g.get("ad"), g.get("tur") or "fiyat", g.get("aranan"), g.get("hedef") or None, g.get("aralik") or 12)
        return JSONResponse({"ok": True, "id": tid})
    return JSONResponse({"ok": True, "takipler": await asyncio.to_thread(TK.liste)}, headers={"Cache-Control": "no-store"})


@girisli
async def api_takip_bir(r):
    tid = r.path_params["tid"]
    if r.method == "POST":
        g = await govde(r)
        if g.get("islem") == "bak":
            x = await asyncio.to_thread(vt.tek, "SELECT * FROM takip WHERE id = ?", tid)
            if not x:
                raise ValueError("Takip bulunamadı.")
            return JSONResponse({"ok": True, "sonuc": await asyncio.to_thread(TK.isle, x)})
        await asyncio.to_thread(TK.degistir, tid, r.state.kul["ad"], g)
        return JSONResponse({"ok": True})
    return JSONResponse({"ok": True, "gecmis": await asyncio.to_thread(TK.gecmis, tid)}, headers={"Cache-Control": "no-store"})


# ------------------------------------------------------------------ yedek, ayarlar
@girisli
@yonetici
async def api_yedek(r):
    if r.method == "POST":
        g = await govde(r)
        if g.get("islem") == "saatler":
            await asyncio.to_thread(Y.saatleri_yaz, g.get("saatler") or [], r.state.kul["ad"])
        elif g.get("islem") == "simdi":
            asyncio.get_running_loop().run_in_executor(None, Y.korgun_yedekle, r.state.kul["ad"])
            await asyncio.sleep(0.3)
        elif g.get("islem") == "depo_dene":      # 2.3: Depo'nun kendi yedeği gerçekten açılıyor mu
            await asyncio.to_thread(Y.depo_yedekle)
            await asyncio.to_thread(Y.depo_dene, r.state.kul["ad"])
    return JSONResponse({"ok": True, "yedek": await asyncio.to_thread(Y.durum)})


@girisli
async def api_ses_ayar(r):
    if r.method == "POST":
        g = await govde(r)
        if uye_mi(r):      # 1.6: ekran kartı ve «bellekte tut» bütün Depo'nun ayarı; üye yalnız kendi sözlüğünü / düzeltmelerini / kaydı değiştirir
            g.pop("cihaz", None)
            g.pop("bellekte", None)
        with vt.Islem() as c:
            if g.get("cihaz") in ("cuda", "cpu"):
                vt.ayar_yaz(c, "ses_cihaz", g["cihaz"])
            if "sozluk" in g:
                vt.ayar_yaz(c, "ses_sozluk", str(g["sozluk"])[:1000])
            if "duzelt" in g:      # 1.1: «yanlış = doğru» düzeltmeleri
                vt.ayar_yaz(c, "ses_duzelt", str(g["duzelt"])[:3000])
            for a_ in ("bellekte", "kaydet"):      # 1.1: modeli bellekte tut / ses kaydını sakla
                if a_ in g:
                    vt.ayar_yaz(c, "ses_" + a_, bool(g[a_]))
        if g.get("bellekte"):
            asyncio.get_running_loop().create_task(_sessiz_isit())
    return JSONResponse({"ok": True, "ayar": S.ayarlar(), "durum": S.durum()})


async def _sessiz_isit():
    try:
        await S.isit()
    except Exception:      # noqa: BLE001 — durum ekranında yazar
        pass


@girisli
async def api_ses_isit(r):
    """1.1 (Pusula §4): not açılınca model ve bağlantı önceden ısınır; 🎤'ye basınca beklemez."""
    if not S.durum()["yuklu"] and not S.durum().get("yukleniyor"):
        asyncio.get_running_loop().create_task(_sessiz_isit())
    return JSONResponse({"ok": True, "yuklu": S.durum()["yuklu"]})


@girisli
async def api_cihazlar(r):
    kid = r.state.kul["id"]
    if r.method == "POST":
        g = await govde(r)
        await asyncio.to_thread(K.cihaz_kaldir, kid, g.get("belirtec"))
    l = await asyncio.to_thread(K.cihazlar, kid)
    for x in l:
        x["bu"] = x["belirtec"] == r.state.kul["oturum"]
    return JSONResponse({"ok": True, "cihazlar": l})


@girisli
async def api_parola(r):
    g = await govde(r)
    k = await asyncio.to_thread(K.kullanici_kaydi, r.state.kul["id"])
    if not K.parola_dogru(g.get("eski") or "", k["parola"]):
        raise ValueError("Şu anki parola yanlış.")
    if len(g.get("yeni") or "") < 8:
        raise ValueError("Yeni parola en az 8 karakter olmalı.")
    await asyncio.to_thread(K.parola_degistir, k["id"], g["yeni"])
    return JSONResponse({"ok": True})


@girisli
async def api_gorunum(r):
    """Gizle / göster ve tema ayarları (her düğmenin gizle / göster ayarı)."""
    if r.method == "POST":
        g = await govde(r)
        with vt.Islem() as c:
            vt.ayar_yaz(c, "gorunum", g.get("gorunum") or {})
    return JSONResponse({"ok": True, "gorunum": vt.ayar_oku("gorunum", {})})


# ------------------------------------------------------------------ 1.6: kullanıcılar (yalnız yönetici)
@girisli
@yonetici
async def api_kullanicilar(r):
    kim = r.state.kul["ad"]
    if r.method == "POST":
        g = await govde(r)
        await asyncio.to_thread(K.uye_ekle, g.get("ad"), g.get("parola"), g.get("klasor"), g.get("kota_gb"), kim)
    l = await asyncio.to_thread(K.uyeler)
    for u in l:
        if u.get("rol") == "uye":
            try:
                u["kullanim"] = await asyncio.to_thread(D.uye_kullanim, dict(u, rol="uye"))
            except D.Hata:
                u["kullanim"] = None
    return JSONResponse({"ok": True, "kullanicilar": l, "min_bos_gb": D.min_bos_gb()})


@girisli
@yonetici
async def api_kullanici(r):
    kid, kim = int(r.path_params["kid"]), r.state.kul["ad"]
    g = await govde(r)
    if g.get("islem") == "sil":
        await asyncio.to_thread(K.uye_sil, kid, kim)
    else:
        await asyncio.to_thread(K.uye_guncelle, kid, kim, g.get("parola") or None, g.get("klasor"),
                                g["kota_gb"] if "kota_gb" in g else "__yok__", g.get("durum"))
        D._KULLANIM.pop(kid, None)
    return JSONResponse({"ok": True})


@girisli
@yonetici
async def api_kullanici_ayar(r):
    """Diskte en az … GB boş kalsın (üyelerin yüklemesi bu sınırda durur). 0 = kapalı."""
    g = await govde(r)
    try:
        v = max(0.0, float(str(g.get("min_bos_gb", 200)).replace(",", ".")))
    except ValueError:
        raise ValueError("Sayı yazın (GB).")
    with vt.Islem() as c:
        vt.ayar_yaz(c, "uye_min_bos_gb", v)
        vt.gecmis_yaz(c, r.state.kul["ad"], "uye_min_bos", None, ayrinti={"gb": v})
    return JSONResponse({"ok": True, "min_bos_gb": v})


# ------------------------------------------------------------------ sesle yazma (WebSocket)
async def ws_ses(ws: WebSocket):
    if not ayar.kok_hazir():
        await ws.close(code=4503)
        return
    k = await asyncio.to_thread(K.oturum, ws.cookies.get(K.CEREZ))
    kaynak = ws.headers.get("origin", "")
    izinli = {"https://" + ayar.TUNEL_AD, ayar.TUNEL_KOKEN, "https://" + ayar.YEREL_AD + (":%d" % ayar.PORT_YEREL), "https://" + ayar.YEREL_AD,
              "http://127.0.0.1:%d" % ayar.PORT_TUNEL, "http://localhost:%d" % ayar.PORT_TUNEL}
    if not k and not kaynak:      # 2.5.5: «Egemen Yaz» (konuşarak yazma uygulaması) çerezle değil cihaz anahtarıyla gelir; tarayıcı bu başlığı koyamaz
        c_ = await asyncio.to_thread(J.cihaz_bul, ws.headers.get("authorization"))
        k = {"rol": "yonetici", "ad": c_["ad"]} if c_ else None
        if c_:
            GU.telefon_kullanimi("ws_ses")      # 215: cihaz anahtarlı ses bağlantısı da «son kullanım» sayılır
    if not k or (kaynak and kaynak not in izinli and not os.environ.get("DEPO_DENEME")):
        await ws.close(code=4401)
        return
    await ws.accept()
    vt.AKTIF.set(k if k.get("rol") == "uye" else None)      # 1.6: kayıt ve sözlük konuşan kişinin alanında
    o = S.Oturum(ws.query_params.get("bicim", "pcm"))      # 1.8.4: telefon sıkıştırılmış ses gönderebilir
    gonderici = None
    t0 = time.time()
    yol_ = "ev ağı" if (ws.headers.get("host") or "").split(":")[0] == ayar.YEREL_AD else "internet"

    async def canli_dongu():
        ilk = True
        while True:
            await asyncio.sleep(0.2)
            try:
                c = await o.canli()
            except Exception as h:      # noqa: BLE001
                await ws.send_json({"t": "hata", "hata": "Ses tanıma çalışmadı: " + str(h)[:200], "durum": S.durum()})
                return
            if c is not None:
                if ilk:
                    ilk = False
                    ayar.olcum("dikte", "ilk yazı ekranda", "%.1f sn (bağlantıdan beri)" % (time.time() - t0), yol_)
                await ws.send_json({"t": "canli", **c, "sure": round(o.sure(), 1)})

    try:
        try:
            await S.isit()
            await ws.send_json({"t": "hazir", "durum": S.durum()})
            if time.time() - t0 > 1.5:
                ayar.olcum("dikte", "hazır oldu", "%.1f sn bekledi" % (time.time() - t0), yol_)
        except Exception as h:      # noqa: BLE001
            await ws.send_json({"t": "hata", "hata": "Ses tanıma açılamadı: " + str(h)[:200], "durum": S.durum()})
        gonderici = asyncio.create_task(canli_dongu())
        while True:
            m = await ws.receive()
            if m["type"] == "websocket.disconnect":
                break
            if m.get("bytes"):
                o.ekle(m["bytes"])
            elif m.get("text"):
                k_ = json.loads(m["text"])
                if k_.get("t") == "bicim":      # 1.8.4: telefon sıkıştırmayı açamadıysa ham sese döner
                    o.bicim = "webm" if k_.get("bicim") == "webm" else "pcm"
                    continue
                if k_.get("t") == "baglam":      # 1.8.4: notun başlığı ve son paragrafları
                    o.baglam = " ".join(str(k_.get("metin") or "").split())[-300:]
                    continue
                if k_.get("t") == "iptal":
                    await ws.send_json({"t": "iptal"})
                    break
                if k_.get("t") == "bitir":
                    gonderici.cancel()
                    await ws.send_json({"t": "isleniyor"})
                    son = await o.bitir(kaydet=not ws.query_params.get("komut"))      # 1.1: sesli komutun kaydı saklanmaz
                    await ws.send_json({"t": "son", **son, "olcum": S.durum().get("son_olcum")})
                    iyilestir = not ws.query_params.get("komut") or ws.query_params.get("iyilestir")      # 1.9: Asistan kutusu kaydetmeden iyileştirir
                    if son.get("metin") and iyilestir and S.buyuk_hazir() and o.son_ses is not None:      # 1.5
                        try:
                            iyi = await S.iyilestir(o.son_ses)
                            if iyi and iyi != son["metin"]:
                                await ws.send_json({"t": "iyi", "metin": iyi, "eski": son["metin"]})
                        except Exception as h:      # noqa: BLE001
                            ayar.olcum("ses", "iyileştirme hatası", "%s: %s" % (type(h).__name__, str(h)[:200]))
                    break
    except WebSocketDisconnect:
        pass
    finally:
        if gonderici:
            gonderici.cancel()
        try:
            await ws.close()
        except Exception:      # noqa: BLE001
            pass


# ------------------------------------------------------------------ 2.0 JARVIS (konuşarak / yazarak asistan)
def _j_hata(f):
    async def s_(r):
        try:
            return await f(r)
        except (J.Hata, EP.Hata, BL.Hata, N.Hata) as h:
            return JSONResponse({"ok": False, "hata": str(h)}, status_code=400)
    return s_


@girisli
@yonetici
@_j_hata
async def api_jarvis_durum(r):
    o = r.query_params.get("oturum") or "varsayilan"
    d = await asyncio.to_thread(J.durum)
    yeni = await asyncio.to_thread(J.cevaplari_topla, o)
    m = await asyncio.to_thread(J.mesajlar, o, 40) if r.query_params.get("mesajlar") else None
    return JSONResponse(dict(d, ok=True, yeni=yeni, mesajlar=m))


@girisli
@yonetici
@_j_hata
async def api_jarvis_sor(r):
    g = await govde(r)
    d = await asyncio.to_thread(J.isle, g.get("metin"), g.get("oturum"), r.state.kul["ad"], bool(g.get("sesli")), g.get("beyin"))
    return JSONResponse(dict(d, ok=True))


@girisli
@yonetici
@_j_hata
async def api_jarvis_onay(r):
    g = await govde(r)
    n, oturum = await asyncio.to_thread(J.onay_al, int(r.path_params["oid"]), g.get("belirtec"))
    if g.get("vazgec"):
        await asyncio.to_thread(J.mesaj_yaz, oturum or "varsayilan", "jarvis", "Vazgeçildi; hiçbir şey yapılmadı.", "komut")
        return JSONResponse({"ok": True, "cevap": "Vazgeçildi; hiçbir şey yapılmadı.", "beyin": "komut"})
    d = await asyncio.to_thread(J.yap, n, oturum or "varsayilan", r.state.kul["ad"], bool(g.get("sesli")))
    await asyncio.to_thread(J.defter, "jarvis", "onaylandi", n.get("tur"), n)
    return JSONResponse(dict(d, ok=True))


@girisli
@yonetici
@_j_hata
async def api_jarvis_ayar(r):
    if r.method == "POST":
        g = await govde(r)
        v = await asyncio.to_thread(J.bulut_ayar_yaz, g.get("etkin"), g.get("adres"), g.get("model"), g.get("anahtar"))
        acik = await asyncio.to_thread(J.bulut_acik_mi, True)
        return JSONResponse({"ok": True, "bulut": dict(v, acik=acik, hata=J._BULUT_DURUM["hata"])})
    return JSONResponse({"ok": True, "bulut": dict(J.bulut_gorunur(), acik=await asyncio.to_thread(J.bulut_acik_mi))})


@girisli
@yonetici
async def api_jarvis_defter(r):
    return JSONResponse({"ok": True, "kayitlar": await asyncio.to_thread(J.defter_oku, min(int(r.query_params.get("sinir", 200)), 2000), r.query_params.get("tur"))})


# ------------------------------------------------------------------ 2.0 Egemen telefon uygulaması: OpenAI uyumlu kapı (/v1, cihaz anahtarıyla)
def _v1_cihaz(r):
    if not ayar.kok_hazir():
        return None, JSONResponse({"error": {"message": "Depo diski bağlı değil."}}, status_code=503)
    c = J.cihaz_bul(r.headers.get("authorization"))
    if not c:
        return None, JSONResponse({"error": {"message": "Geçersiz cihaz anahtarı. Depo → Ayarlar → Egemen → Telefon bağla."}}, status_code=401)
    if r.method == "POST":                         # 219 M7: kullanım yalnız POST isteklerinde sayılır; telefonun arkada yaptığı GET sorguları güncellemeyi sonsuza kadar erteletmesin
        GU.telefon_kullanimi(r.url.path)
    return c, None


async def v1_models(r):
    c, h = await asyncio.to_thread(_v1_cihaz, r)
    if h:
        return h
    return JSONResponse({"object": "list", "data": [{"id": "egemen", "object": "model", "owned_by": "bilgin-depo", "created": 1797800000}]})


async def v1_sohbet(r):
    c, h = await asyncio.to_thread(_v1_cihaz, r)
    if h:
        return h
    try:
        g = await r.json()
    except ValueError:
        g = {}
    mesajlar = g.get("messages") or []
    akis = bool(g.get("stream"))
    kimlik = "chatcmpl-egemen-%d" % int(time.time() * 1000)
    dur = threading.Event()

    def calis():
        return J.telefon_cevap(c, mesajlar, durdur=dur.is_set)

    if not akis:
        try:
            metin, beyin = await asyncio.get_running_loop().run_in_executor(_BEYIN_KOLU, calis)
        except J.Hata as e:
            return JSONResponse({"error": {"message": str(e)}}, status_code=400)
        return JSONResponse({"id": kimlik, "object": "chat.completion", "created": int(time.time()), "model": "egemen",
                             "choices": [{"index": 0, "message": {"role": "assistant", "content": metin}, "finish_reason": "stop"}],
                             "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}})

    def parca(delta, bitis=None):
        return "data: " + json.dumps({"id": kimlik, "object": "chat.completion.chunk", "created": int(time.time()), "model": "egemen",
                                      "choices": [{"index": 0, "delta": delta, "finish_reason": bitis}]}, ensure_ascii=False) + "\n\n"

    async def uret():
        gorev = asyncio.get_running_loop().run_in_executor(_BEYIN_KOLU, calis)
        yield parca({"role": "assistant"})
        try:
            while True:
                try:
                    metin, beyin = await asyncio.wait_for(asyncio.shield(gorev), timeout=5)
                    break
                except asyncio.TimeoutError:
                    if await r.is_disconnected():
                        dur.set()
                        return
                    yield ": bekliyor\n\n"      # bağlantı kopmasın (Asıl bilgisayar düşünüyor)
        except J.Hata as e:
            metin = str(e)
        except Exception as e:      # noqa: BLE001
            metin = "Hata: %s" % str(e)[:300]
        parcalar = re.findall(r"\S+\s*", metin or "") or [""]
        for i in range(0, len(parcalar), 3):      # yazı ekranda akarak gelsin
            yield parca({"content": "".join(parcalar[i:i + 3])})
            await asyncio.sleep(0.015)
        yield parca({}, "stop")
        yield "data: [DONE]\n\n"

    return StreamingResponse(uret(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


def _v1_resim(g):
    import base64
    b = g.get("resim")
    if not b:
        return None
    try:
        v = base64.b64decode(str(b), validate=True)
    except ValueError:
        raise ER.Hata("Ekran resmi bozuk geldi.") from None
    if len(v) > 8 << 20:
        raise ER.Hata("Ekran resmi çok büyük.")
    return v


def _pcm(b):
    import numpy as np
    if len(b) < 3200 or len(b) > 16000 * 2 * 180:
        raise KS.Hata("Ses çok kısa ya da çok uzun (en çok 3 dakika).")
    return np.frombuffer(b[:len(b) // 2 * 2], dtype="<i2").astype(np.float32) / 32768.0


def _kim(x):
    try:
        return KS.kim(x)
    except Exception:      # noqa: BLE001 — kim olduğu anlaşılamasa da konuşma yazıya çevrilir
        return None


@girisli
@yonetici
async def api_kisi(r):
    """Kimin sesi: kaydet (tarayıcıdan webm / opus), adını değiştir, sil, dene."""
    if r.method == "POST":
        kim, i = r.state.kul["ad"], r.query_params.get("islem")
        if i == "kur":
            await asyncio.to_thread(KS.kur)
        elif i in ("kaydet", "dene"):
            b = await r.body()
            if len(b) > 12 << 20:
                raise KS.Hata("Kayıt çok uzun.")
            x = (await asyncio.to_thread(S._webm_coz, b)).astype("float32") / 32768.0
            if i == "dene":
                return JSONResponse({"ok": True, "kim": await asyncio.to_thread(KS.kim, x)})
            await asyncio.to_thread(KS.kaydet, r.query_params.get("ad"), x, kim, r.query_params.get("id"))
        elif i in ("sil", "ad"):
            await asyncio.to_thread(KS.sil, int(r.query_params.get("id") or 0), kim, r.query_params.get("ad") if i == "ad" else None)
        else:
            raise KS.Hata("Bilinmeyen işlem.")
    return JSONResponse({"ok": True, "kurulu": KS.kurulu(), "kisiler": await asyncio.to_thread(KS.liste)}, headers=_J0)


# 215: telefon yeniden denemede aynı istek_id gönderir; aynı iş iki kez yapılmasın diye
# kısa süreli hafıza: istek_id -> (zaman, «suruyor» ya da «bitti», cevap sözlüğü)
_V1_AYNI, _V1_AYNI_K, _V1_AYNI_OMUR = {}, threading.Lock(), 600


def _v1_ayni(iid, durum, yanit=None):
    """İstek tekrarını kaydet/çık; ömür dolanları at."""
    if not iid:
        return
    with _V1_AYNI_K:
        _V1_AYNI[iid] = (time.time(), durum, yanit)
        for k in [k for k, v in _V1_AYNI.items() if time.time() - v[0] > _V1_AYNI_OMUR]:
            del _V1_AYNI[k]


def _v1_ayni_sil(a_id):
    """219 M4: işareti sil; aynı istek (hata ya da yarıda kesilme sonrası) yeniden yapılabilsin."""
    if not a_id:
        return
    with _V1_AYNI_K:
        _V1_AYNI.pop(a_id, None)


async def v1_egemen(r):
    """2.3: telefondaki Egemen'in ekran yardımcısı. GET notlar · POST not / geri / ekran (soru; cevap satır satır JSON gelir ki bağlantı kopmasın)."""
    c, h = await asyncio.to_thread(_v1_cihaz, r)
    if h:
        return h
    ne, kim = r.path_params["ne"], "Egemen telefon (%s)" % c["ad"]
    iid = r.query_params.get("istek_id") or ""      # 215: telefon yeniden denemede aynı kimliği taşır
    # 219 M6: saklama anahtarı yalnız istek_id değil, cihaz kimliğiyle birlikte (c["id"] + istek_id);
    # biri ötekinin cevabını alamasın. Cihazda "id" yoksa boş ön ek kullanılır (eski davranışa düşmez, çökmez).
    cid = c["id"] if isinstance(c, dict) and "id" in c else ""
    a_id = "%s:%s" % (cid, iid) if iid else ""
    if r.method == "POST" and iid:                  # aynı iş iki kez yapılmasın: «sürüyor» işaretle, cevabı sakla
        e = _V1_AYNI.get(a_id)
        if e and time.time() - e[0] <= _V1_AYNI_OMUR:
            if e[1] != "suruyor":
                return JSONResponse(e[2], headers=_J0)
            # 219 M5: ilki sürüyorsa 409 verme; bitmesini yarım saniyede bir bakarak en çok 55 sn bekle.
            t0 = time.time()
            while time.time() - t0 < 55:
                await asyncio.sleep(0.5)
                e = _V1_AYNI.get(a_id)
                if not e:                           # ilki hata ile silindiyse: isteği baştan yap
                    _v1_ayni(a_id, "suruyor")
                    break
                if e[1] != "suruyor":
                    return JSONResponse(e[2], headers=_J0)
            else:
                return JSONResponse({"error": {"message": "İstek hâlâ sürüyor; az sonra yeniden dene."}}, status_code=503)
        else:
            _v1_ayni(a_id, "suruyor")
    try:
        if ne == "esitle" and r.method == "POST":      # 2.7: telefondaki notlar (yardımcı kapalı olsa da çalışır)
            if int(r.headers.get("content-length") or 0) > 24 << 20:
                raise ES.Hata("Gönderilen çok büyük.")
            g = await govde(r)
            d = dict(await asyncio.to_thread(ES.esitle, g if isinstance(g, dict) else {}, kim), ok=True)
            _v1_ayni(a_id, "bitti", d)
            return JSONResponse(d, headers=_J0)
        if ne == "ek" and r.method == "POST":      # 2.8: telefonda nota eklenen resim
            if int(r.headers.get("content-length") or 0) > 24 << 20:
                raise ES.Hata("Gönderilen çok büyük.")
            d = {"ok": True, "id": await asyncio.to_thread(ES.ek, r.query_params.get("not"), r.query_params.get("k"), r.query_params.get("ad"), await r.body(), kim)}
            _v1_ayni(a_id, "bitti", d)
            return JSONResponse(d, headers=_J0)
        if ne == "tablo" and r.method == "POST":      # 2.8: telefondaki tablonun Excel kopyası → Dosyalar / Tablolar
            if int(r.headers.get("content-length") or 0) > 24 << 20:
                raise ES.Hata("Gönderilen çok büyük.")
            d = {"ok": True, "yol": await asyncio.to_thread(ES.tablo, r.query_params.get("k"), r.query_params.get("ad"), await r.body(), kim)}
            _v1_ayni(a_id, "bitti", d)
            return JSONResponse(d, headers=_J0)
        if ne == "resim" and r.method == "GET":
            return Response(await asyncio.to_thread(ES.resim, r.query_params.get("satir") or 0, r.query_params.get("en") or 1200), media_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400"})
        if ne != "hatirlatmalar" and not await asyncio.to_thread(DG.acik, "ekran"):
            raise ER.Hata("Ekran yardımcısı kapalı. Depo → Ayarlar → Egemen özellikleri'nden açılır.")
        if r.method == "GET" and ne == "notlar":
            return JSONResponse({"ok": True, "notlar": await asyncio.to_thread(ER.not_listesi)}, headers=_J0)
        if int(r.headers.get("content-length") or 0) > 14 << 20:
            raise ER.Hata("Gönderilen çok büyük.")
        if r.method == "GET" and ne == "kisiler":
            return JSONResponse({"ok": True, "kurulu": KS.kurulu(), "kisiler": await asyncio.to_thread(KS.liste)}, headers=_J0)
        if r.method == "POST" and ne in ("ses", "kisi"):      # gövde: 16 kHz tek kanal 16 bit ham ses
            x = _pcm(await r.body())
            if ne == "kisi":
                i = await asyncio.to_thread(KS.kaydet, urllib.parse.unquote(r.query_params.get("ad") or ""), x, kim, r.query_params.get("id"))
                d = {"ok": True, "id": i, "kisiler": await asyncio.to_thread(KS.liste)}
            else:
                p, k = await asyncio.gather(S.cevir(x, kesin=True, onceki="Claude'u aç, YouTube'u aç, TikTok'u aç, Google'da ara, WhatsApp, Instagram, Chrome, Haritalar, Ayarlar, geri dön, aşağı in, bunu not al, hatırlat."), asyncio.to_thread(_kim, x))
                d = {"ok": True, "metin": " ".join(t for _, _, t in p if t).strip(), "kim": k}
            _v1_ayni(a_id, "bitti", d)      # 215: yeniden denemede aynı iş iki kez yapılmasın, aynı cevap dönsün
            return JSONResponse(d)
        g = await govde(r) if r.method == "POST" else {}
        g = g if isinstance(g, dict) else {}
        if ne == "hatirlatmalar":      # 2.6.3: telefonun kendi içinde çalan hatırlatmalar
            if g.get("isler"):
                await asyncio.to_thread(BL.telefondan, g["isler"], kim)
            d = {"ok": True, "hatirlatmalar": await asyncio.to_thread(BL.telefon_listesi, c.get("ad") or "telefon")}
            _v1_ayni(a_id, "bitti", d)
            return JSONResponse(d, headers=_J0)
        if r.method == "POST" and ne == "not":
            d = dict(await asyncio.to_thread(ER.not_ekle, g, _v1_resim(g), kim), ok=True)
            _v1_ayni(a_id, "bitti", d)      # 215: not iki kez ekilmesin
            return JSONResponse(d)
        if r.method == "POST" and ne == "geri":
            d = {"ok": True, "n": await asyncio.to_thread(ER.geri_al, g.get("satirlar"), kim)}
            _v1_ayni(a_id, "bitti", d)
            return JSONResponse(d)
        if r.method == "POST" and ne in ("ekran", "adim"):
            resim = _v1_resim(g)
        else:
            _v1_ayni_sil(a_id)                     # 219 M4: 404 dalında da «sürüyor» işareti kalmasın
            return JSONResponse({"error": {"message": "Bulunamadı."}}, status_code=404)
    except (ER.Hata, ES.Hata, KS.Hata, N.Hata, D.Hata, ValueError, TypeError) as e:
        _v1_ayni_sil(a_id)                         # 219 M4: hata veren dalda da işaret silinsin; aynı istek yeniden yapılabilsin
        return JSONResponse({"error": {"message": str(e)[:300]}}, status_code=400)
    except Exception as e:      # noqa: BLE001      219 M4: beklenmedik hata; işaret silinsin, 400 dön
        _v1_ayni_sil(a_id)
        return JSONResponse({"error": {"message": "Beklenmedik hata: %s" % str(e)[:200]}}, status_code=400)
    dur, dm = threading.Event(), {"m": ""}

    async def _uret():
        gorev = asyncio.get_running_loop().run_in_executor(_BEYIN_KOLU, (lambda: ER.adim(c, g, lambda m: dm.update(m=m), dur.is_set)) if ne == "adim" else (lambda: ER.sor(c, g, resim, lambda m: dm.update(m=m), dur.is_set)))
        son, t = "", time.time()
        while not gorev.done():
            await asyncio.wait({gorev}, timeout=.25)
            if dm["m"] != son or time.time() - t > 5:
                son, t = dm["m"], time.time()
                yield json.dumps({"durum": son}, ensure_ascii=False) + "\n"
                if await r.is_disconnected():
                    dur.set()
                    _v1_ayni_sil(a_id)             # 219 M4: akış yarıda kesilirse «sürüyor» işareti kalmasın
                    return
        try:
            j = gorev.result()
        except (ER.Hata, J.Hata, EP.Hata, N.Hata, D.Hata) as e:
            j = {"hata": str(e)[:300]}
        except Exception as e:      # noqa: BLE001
            j = {"hata": "Beklenmedik hata: %s" % str(e)[:200]}
        if iid:
            if isinstance(j, dict) and j.get("hata"):
                _v1_ayni_sil(a_id)                 # 219 M4: hata dönen akışta işaret silinsin; yeniden deneme başarılı olabilir
            else:
                _v1_ayni(a_id, "bitti", j)      # 215: hata saklanmaz; yeniden deneme başarılı olabilir
        yield json.dumps(j, ensure_ascii=False) + "\n"

    async def uret():
        try:
            async for x in _uret():
                yield x
        finally:      # telefon bağlantıyı yarıda keserse iş bırakılır, «sürüyor» işareti kalmaz
            dur.set()
            e = _V1_AYNI.get(a_id)
            if e and e[1] == "suruyor":
                _v1_ayni_sil(a_id)

    return StreamingResponse(uret(), media_type="application/x-ndjson", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@girisli
@yonetici
@_j_hata
async def api_egemen_cihaz(r):
    if r.method == "POST":
        g = await govde(r)
        if g.get("kaldir"):
            await asyncio.to_thread(J.cihaz_kaldir, int(g["kaldir"]), r.state.kul["ad"])
            return JSONResponse({"ok": True, "cihazlar": await asyncio.to_thread(J.cihazlar)})
        cid, anahtar = await asyncio.to_thread(J.cihaz_ekle, g.get("ad"))
        ev = (r.headers.get("host") or "").split(":")[0].lower()
        koken = "https://" + (r.headers.get("host") or ayar.TUNEL_AD)
        if ev in ("127.0.0.1", "localhost"):
            koken = "http://" + r.headers.get("host")
        elif ev == ayar.YEREL_AD.lower():      # 2.4.2: ev Wi-Fi'sindeyken bağlanan telefon dışarıda da çalışsın; ev adresi dışarıdan açılmaz
            koken = ayar.TUNEL_KOKEN
        adres = koken + "/v1"
        return JSONResponse({"ok": True, "id": cid, "adres": adres, "anahtar": anahtar, "qr": adres + "#anahtar=" + anahtar,
                             "cihazlar": await asyncio.to_thread(J.cihazlar)})
    return JSONResponse({"ok": True, "cihazlar": await asyncio.to_thread(J.cihazlar)})


class Basliklar:
    """Güvenlik başlıkları; sayfalar telefonda saklanmasın diye uygulama sayfasına no-cache."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        host = b""
        for k_, v_ in scope.get("headers") or []:
            if k_ == b"host":
                host = v_.split(b":")[0].lower().rstrip(b".")
        acik = host in (ayar.ALAN.encode(), b"www." + ayar.ALAN.encode())
        yol_ = scope.get("path") or ""
        if acik and not (yol_ in ("/", "/robots.txt", "/saglik") or yol_.startswith(("/yazi/", "/acik/", "/statik/blog.css", "/statik/ikon"))):
            # 1.1: açık sitede panel / API yok — panel adresine gönderilir (çerez de orada)
            from starlette.responses import RedirectResponse as _R
            return await _R("https://%s%s" % (ayar.TUNEL_AD, yol_ if yol_.startswith("/giris") else "/"), 303)(scope, receive, send)

        t0 = time.time()
        sorgu = scope.get("query_string") or b""

        async def gonder(m):
            if m["type"] == "http.response.start":
                h = list(m.get("headers", []))
                if yol_.startswith("/statik/") and b"v=" in sorgu:      # 1.3: sürümlü dosya telefonda saklanır (her açılışta yeniden inmez)
                    h = [x for x in h if x[0].lower() != b"cache-control"] + [(b"cache-control", b"public, max-age=31536000, immutable")]
                gecen = time.time() - t0
                if gecen > 1.0 and not yol_.startswith(("/dosya", "/onizleme", "/api/yukle", "/ws/", "/video/akis", "/api/video/", "/linux/", "/api/takip")):
                    ayar.olcum("yavaş istek", yol_, "%.1f sn" % gecen)
                if not acik:      # 1.1: panel adresleri (blog. ve ev ağı) arama motorlarına kapalı
                    h.append((b"x-robots-tag", b"noindex, nofollow, noarchive"))
                h += [(b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"same-origin"), (b"x-frame-options", b"DENY"),
                      (b"permissions-policy", b"microphone=(self), camera=(), geolocation=()")]
                m["headers"] = h
            await send(m)
        return await self.app(scope, receive, gonder)


class YerelCors:
    """1.2 (Korgun'daki gibi): yalnız Host = ev ağı adresi VE Origin = internet adresi olan isteklere çapraz izin. Ön soru (OPTIONS) programa girmez;
    Chrome'un «yerel ağ» izni sorusu da cevaplanır. Başka hiçbir siteye izin verilmez."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        bas = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers") or []}
        host = (bas.get("host") or "").lower()
        yerel_host = ayar.YEREL_KOKEN.split("://", 1)[-1].lower()
        koken = bas.get("origin", "")
        if not (koken == ayar.TUNEL_KOKEN and (host == yerel_host or host == yerel_host.rsplit(":", 1)[0])):
            return await self.app(scope, receive, send)
        if scope.get("method") == "OPTIONS" and bas.get("access-control-request-method"):
            h = [(b"access-control-allow-origin", koken.encode()), (b"access-control-allow-credentials", b"true"),
                 (b"access-control-allow-methods", b"GET, POST, PUT, PATCH, DELETE, HEAD"),
                 (b"access-control-allow-headers", (bas.get("access-control-request-headers") or "content-type").encode("latin-1")[:2000]),
                 (b"access-control-max-age", b"600"), (b"vary", b"Origin"), (b"content-length", b"0")]
            if bas.get("access-control-request-private-network") == "true" or bas.get("access-control-request-local-network") == "true":
                h += [(b"access-control-allow-private-network", b"true"), (b"access-control-allow-local-network", b"true")]
            await send({"type": "http.response.start", "status": 204, "headers": h})
            await send({"type": "http.response.body", "body": b""})
            return

        async def gonder(m):
            if m["type"] == "http.response.start":
                h = [x for x in (m.get("headers") or []) if x[0].lower() not in (b"access-control-allow-origin", b"access-control-allow-credentials")]
                h += [(b"access-control-allow-origin", koken.encode()), (b"access-control-allow-credentials", b"true"),
                      (b"access-control-expose-headers", b"content-disposition, content-length, content-range"), (b"vary", b"Origin")]
                m = dict(m, headers=h)
            await send(m)
        return await self.app(scope, receive, gonder)


# ------------------------------------------------------------------ 1.8.5: «Bilgin Kaydet» eklentisi
_BAGLA_HTML = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Bilgin Kaydet'i bağla · Bilgin Depo</title>
<link rel="stylesheet" href="/statik/uygulama.css?v=21"></head><body class="tek">
<div class="kart orta" style="max-width:420px">
<h2 style="margin:0 0 6px">📝 Bilgin Kaydet'i bağla</h2>
<p class="soluk">Firefox'taki «Bilgin Kaydet» eklentisi bu Depo'ya bağlanacak. Eklenti yalnız notlarınızı listeleyebilir ve seçtiğiniz nota kayıt ekleyebilir; dosyalara ve ayarlara erişemez.</p>
<p class="soluk kucuk">Giriş: <b>%(ad)s</b>. Bağlantıyı istediğiniz zaman Ayarlar → Cihazlar'dan kaldırabilirsiniz.</p>
<button class="dugme ana-d" style="width:100%%;min-height:48px" id="bagla">Bağla</button>
<p id="durum" class="kucuk" style="margin:12px 0 0;min-height:20px"></p>
<p class="kucuk" style="margin:10px 0 0;text-align:center"><a href="/">Depo'ya dön</a></p>
</div>
<script>
(function () {
  var b = document.getElementById('bagla'), d = document.getElementById('durum'), emin = false, alindi = false;
  window.addEventListener('message', function (e) {
    if (e.source === window && e.data && e.data.tip === 'bk-alindi') { alindi = true; d.textContent = '\u2713 Bağlandı. Bu sekmeyi kapatabilirsiniz.'; d.style.color = 'var(--basari)'; b.hidden = true; }
  });
  b.onclick = function () {
    if (!emin) { emin = true; b.textContent = 'Emin misiniz? Bağlamak için yeniden dokunun'; setTimeout(function () { if (!alindi) { emin = false; b.textContent = 'Bağla'; } }, 4000); return; }
    b.disabled = true; d.textContent = 'Bağlanıyor…';
    fetch('/api/eklenti/bagla', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Depo': '1' }, body: JSON.stringify({ cihaz: navigator.userAgent }) })
      .then(function (r) { return r.json(); }).then(function (j) {
        if (!j.ok) throw new Error(j.hata || 'Bağlanamadı.');
        window.postMessage({ tip: 'bk-anahtar', anahtar: j.anahtar, adres: location.origin, kullanici: j.kullanici }, location.origin);
        setTimeout(function () { if (!alindi) { d.textContent = 'Eklenti bu tarayıcıda bulunamadı. Bu sayfayı eklentinin kurulu olduğu Firefox\'ta açın.'; d.style.color = 'var(--tehlike)'; b.disabled = false; emin = false; b.textContent = 'Bağla'; } }, 2500);
      }).catch(function (e) { d.textContent = e.message; d.style.color = 'var(--tehlike)'; b.disabled = false; emin = false; b.textContent = 'Bağla'; });
  };
})();
</script></body></html>"""


async def eklenti_bagla_sayfa(r: Request):
    if host_turu(r) == "acik":
        return RedirectResponse("https://%s/eklenti-bagla" % ayar.TUNEL_AD, 303)
    k = await asyncio.to_thread(oturum_al, r)
    if not k:
        return RedirectResponse("/giris?sonra=/eklenti-bagla", 303)
    import html as _h
    return HTMLResponse(_BAGLA_HTML % {"ad": _h.escape(k["ad"])}, headers={"Cache-Control": "no-store"})


@girisli
async def api_eklenti_bagla(r):
    if not r.cookies.get(K.CEREZ):      # yeni anahtarı yalnız girişli tarayıcı (çerez) üretebilir; eklenti anahtarı kendini çoğaltamaz
        return JSONResponse({"ok": False, "hata": "Giriş gerekli."}, status_code=401)
    g = await govde(r)
    ua = str(g.get("cihaz") or "")
    cihaz = "Bilgin Kaydet · Firefox" + (" (Android)" if "Android" in ua else "")
    b = await asyncio.to_thread(K.oturum_ac, r.state.kul["id"], cihaz)
    return JSONResponse({"ok": True, "anahtar": b, "kullanici": r.state.kul["ad"]}, headers={"Cache-Control": "no-store"})


# 1.9: eklenti dosyası (AMO'da imzalanmış .xpi) C:\BilginDepo\eklenti-dosyalari\ içinde durur (program güncellemesinde silinmez).
# Firefox kendi kendini buradan günceller (manifest «update_url»); telefona ilk kurulum için Ayarlar'da indirme bağlantısı var.
EKLENTI_KLASOR = os.path.join(ayar.PROGRAM, "eklenti-dosyalari")
_XPI = re.compile(r"^bilgin-kaydet-(\d+(?:\.\d+){1,3})\.xpi$")


def _xpi_listesi():
    try:
        adlar = os.listdir(EKLENTI_KLASOR)
    except OSError:
        return []
    l = [(tuple(int(x) for x in m.group(1).split(".")), m.group(1), a) for a in adlar for m in [_XPI.match(a)] if m]
    return sorted(l, reverse=True)


def _xpi_ozet(ad):
    import hashlib
    h = hashlib.sha256()
    with open(os.path.join(EKLENTI_KLASOR, ad), "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


async def eklenti_guncelleme(r):
    """Firefox'un güncelleme denetimi (girişsiz; içinde gizli bilgi yok)."""
    l = await asyncio.to_thread(_xpi_listesi)
    up = []
    for _, surum, ad in l[:3]:
        up.append({"version": surum, "update_link": "https://%s/eklenti/%s" % (ayar.TUNEL_AD, ad),
                   "update_hash": "sha256:" + await asyncio.to_thread(_xpi_ozet, ad)})
    return JSONResponse({"addons": {EK.EKLENTI_KIMLIK: {"updates": up}}}, headers={"Cache-Control": "no-cache"})


async def eklenti_xpi(r):
    ad = r.path_params["ad"]
    if not _XPI.match(ad) or not os.path.isfile(os.path.join(EKLENTI_KLASOR, ad)):
        return PlainTextResponse("Eklenti dosyası yok.", status_code=404)
    return FileResponse(os.path.join(EKLENTI_KLASOR, ad), media_type="application/x-xpinstall", headers={"Cache-Control": "no-cache"})


@girisli
@yonetici
async def api_eklenti_yukle(r):
    """İmzalı .xpi'yi telefondan yükleme (AMO'dan indirilen). Kimliği ve sürümü dosyanın içinden okunur."""
    import io
    import zipfile
    veri = await r.body()
    if not veri or len(veri) > 5 * 1024 * 1024:
        raise EK.Hata("Dosya boş ya da çok büyük (en çok 5 MB).")
    try:
        z = zipfile.ZipFile(io.BytesIO(veri))
        m = json.loads(z.read("manifest.json").decode("utf-8-sig"))
        adlar = z.namelist()
    except (zipfile.BadZipFile, KeyError, ValueError):
        raise EK.Hata("Bu bir Firefox eklentisi (.xpi) değil.") from None
    kimlik = ((m.get("browser_specific_settings") or m.get("applications") or {}).get("gecko") or {}).get("id")
    surum = str(m.get("version") or "")
    if kimlik != EK.EKLENTI_KIMLIK or not re.match(r"^\d+(\.\d+){1,3}$", surum):
        raise EK.Hata("Bu dosya Bilgin Kaydet eklentisi değil (kimlik: %s)." % (kimlik or "yok"))
    imzali = any(a.startswith("META-INF/") and a.lower().endswith((".rsa", ".sf", "cose.sig")) for a in adlar)
    os.makedirs(EKLENTI_KLASOR, exist_ok=True)
    hedef = os.path.join(EKLENTI_KLASOR, "bilgin-kaydet-%s.xpi" % surum)
    with open(hedef + ".yeni", "wb") as f:
        f.write(veri)
    os.replace(hedef + ".yeni", hedef)
    return JSONResponse({"ok": True, "surum": surum, "imzali": imzali})


@girisli
async def api_eklenti_bilgi(r):
    l = await asyncio.to_thread(_xpi_listesi)
    return JSONResponse({"ok": True, "son": ({"surum": l[0][1], "adres": "/eklenti/" + l[0][2]} if l else None),
                         "klasor": EKLENTI_KLASOR})


@girisli
async def api_eklenti_durum(r):
    return JSONResponse({"ok": True, "kullanici": r.state.kul["ad"], "surum": ayar.SURUM})


@girisli
async def api_eklenti_notlar(r):
    if r.method == "POST":
        g = await govde(r)
        nid = await asyncio.to_thread(N.not_olustur, str(g.get("baslik") or "")[:200], r.state.kul["ad"])
        return JSONResponse({"ok": True, "id": nid})
    return JSONResponse({"ok": True, "notlar": await asyncio.to_thread(EK.notlar)})


@girisli
async def api_eklenti_kaydet(r):
    g = await govde(r)
    try:
        nid = int(g.get("not_id"))
    except (TypeError, ValueError):
        raise EK.Hata("Not seçilmedi.")
    s = await asyncio.to_thread(EK.kaydet, nid, r.state.kul["ad"], g)
    return JSONResponse(dict(s, ok=True))


# ------------------------------------------------------------------ 1.9: «Bilgin Ekip» (Asıl bilgisayardaki yapay zekâ ekibi)
def _bildir(baslik, metin, adres):
    try:
        BL.herkese({"baslik": baslik, "metin": metin[:180], "adres": adres, "etiket": "ekip"})
    except Exception:      # noqa: BLE001 — bildirim gitmese de iş yürür
        pass


@girisli
@yonetici
async def api_ekip_durum(r):
    return JSONResponse(dict(await asyncio.to_thread(EP.durum), ok=True, onaysiz=await asyncio.to_thread(EP.onaysiz_mi)))


@girisli
@yonetici
async def api_ekip_onaysiz(r):
    """1.9.1: «Asistan onay sormadan çalışsın» anahtarı (para / satın alma yine sorulur)."""
    g = await govde(r)
    await asyncio.to_thread(EP.onaysiz_yaz, bool(g.get("acik")))
    return JSONResponse({"ok": True, "onaysiz": bool(g.get("acik"))})


@girisli
@yonetici
async def api_ekip_kod(r):
    return JSONResponse({"ok": True, "kod": await asyncio.to_thread(EP.eslestirme_kodu_uret), "gecerlilik_dk": 10}, headers={"Cache-Control": "no-store"})


@girisli
@yonetici
async def api_ekip_uyandir(r):
    g = await govde(r)
    return JSONResponse(dict(await asyncio.to_thread(EP.uyandir, g.get("isci_id")), ok=True))


@girisli
@yonetici
async def api_ekip_isci_sil(r):
    await asyncio.to_thread(EP.isci_kaldir, int(r.path_params["iid"]))
    return JSONResponse({"ok": True})


@girisli
@yonetici
async def api_ekip_komut(r):
    g = await govde(r)
    m = await asyncio.to_thread(EP.komut_ver, int(r.path_params["iid"]), g.get("komut"), r.state.kul["ad"])
    return JSONResponse({"ok": True, "metin": m})


@girisli
@yonetici
async def api_ekip_isler(r):
    if r.method == "POST":
        g = await govde(r)
        from . import jarvis as _J
        if _J.kilit_istegi(str(g.get("metin") or "")[:400]):
            return JSONResponse({"ok": False, "hata": _J.KILIT_CEVABI}, 400)
        iid = await asyncio.to_thread(EP.is_ekle, g.get("metin"), g.get("tur"), r.state.kul["ad"], bool(g.get("ek_var")), bool(g.get("kritik")), bool(g.get("gece")), {"karsi": bool(g.get("karsi"))})
        return JSONResponse({"ok": True, "id": iid})
    return JSONResponse({"ok": True, "isler": await asyncio.to_thread(EP.isler)})


@girisli
@yonetici
async def api_ekip_is(r):
    iid = int(r.path_params["iid"])
    if r.method == "POST":
        g = await govde(r)
        islem = g.get("islem")
        if islem == "iptal":
            await asyncio.to_thread(EP.iptal, iid, r.state.kul["ad"])
        elif islem == "talimat":
            await asyncio.to_thread(EP.talimat_ver, iid, g.get("talimat"), r.state.kul["ad"])
        elif islem == "ekler_tamam":
            await asyncio.to_thread(EP.ekler_tamam, iid, r.state.kul["ad"])
        elif islem == "yeniden":
            await asyncio.to_thread(EP.yeniden, iid, r.state.kul["ad"])
        elif islem == "kabul_duzelt":
            await asyncio.to_thread(EP.kabul_duzelt, iid, g.get("metin"), r.state.kul["ad"])
        elif islem == "hemen":
            await asyncio.to_thread(EP.hemen_basla, iid, r.state.kul["ad"])
        elif islem == "sonucu_kabul":
            await asyncio.to_thread(EP.sonucu_kabul, iid, r.state.kul["ad"])
        else:
            raise EP.Hata("Bilinmeyen işlem.")
        return JSONResponse({"ok": True})
    return JSONResponse({"ok": True, "is": await asyncio.to_thread(EP.is_al, iid, r.query_params.get("sonra", 0))})


@girisli
@yonetici
async def api_ekip_danisma(r):
    x = await asyncio.to_thread(EP.is_al, int(r.path_params["iid"]))
    if not x.get("danisma"):
        return PlainTextResponse("Bu iş için danışma dosyası yok.", status_code=404)
    ad = "DANISMA-IS-%d_%s.md" % (x["id"], time.strftime("%d-%m_%H%M"))
    return PlainTextResponse(x["danisma"], media_type="text/markdown; charset=utf-8",
                             headers={"Content-Disposition": "attachment; filename=\"%s\"" % ad, "Cache-Control": "no-store"})


@girisli
@yonetici
async def api_ekip_onay(r):
    g = await govde(r)
    d = await asyncio.to_thread(EP.onay_cevapla, int(r.path_params["oid"]), bool(g.get("evet")), r.state.kul["ad"])
    return JSONResponse({"ok": True, "durum": d})


def isci_gerekli(f):
    async def sarici(r: Request):
        if not ayar.kok_hazir():
            return JSONResponse({"ok": False, "hata": "Depo diski hazır değil."}, status_code=503)
        isci = await asyncio.to_thread(EP.isci_bul, r.headers.get("x-ekip-anahtar"))
        if not isci:
            return JSONResponse({"ok": False, "hata": "İşçi anahtarı geçersiz.", "eslestir": True}, status_code=401)
        if r.method not in ("GET", "HEAD") and r.headers.get("x-depo") != "1":
            return JSONResponse({"ok": False, "hata": "Geçersiz istek."}, status_code=403)
        r.state.isci = isci
        try:
            return await f(r)
        except (EP.Hata, N.Hata, ValueError) as h:
            return hata_json(h)
    return sarici


async def api_isci_eslestir(r):
    if r.headers.get("x-depo") != "1":
        return JSONResponse({"ok": False, "hata": "Geçersiz istek."}, status_code=403)
    g = await govde(r)
    try:
        b = await asyncio.to_thread(EP.eslestir, g.get("kod"), g.get("ad"), g.get("mac"), g.get("ip"), g.get("bilgi"))
    except EP.Hata as h:
        return hata_json(h, 400)
    return JSONResponse({"ok": True, "anahtar": b}, headers={"Cache-Control": "no-store"})


@isci_gerekli
async def api_isci_nabiz(r):
    g = await govde(r)
    n = await asyncio.to_thread(EP.nabiz, r.state.isci, g.get("surum"), g.get("bilgi"), g.get("ip"))
    return JSONResponse(dict(n, ok=True, sunucu_saati=time.time()))


_ISCI_IS_SAY = {}


@isci_gerekli
async def api_isci_sozler(r):
    """2.6.11: yanlış anlaşılan gerçek sözler (yalnız kendi bilgisayarına; anlama ölçümü için)."""
    from . import soz_havuzu
    return JSONResponse({"ok": True, "sozler": await asyncio.to_thread(soz_havuzu.liste)})


@isci_gerekli
async def api_isci_yanilgi(r):
    """2.6.13: yanılgı defteri (yalnız kendi bilgisayarına). GET: hepsi. POST {ara}: söze benzeyenler; {no, sonuc, cevap}: teyit sonucu."""
    from . import yanilgi as Y
    if r.method == "GET":
        return JSONResponse({"ok": True, "l": await asyncio.to_thread(Y.liste)})
    g = await govde(r)
    if g.get("ara"):
        return JSONResponse({"ok": True, "l": await asyncio.to_thread(Y.uyan, str(g["ara"])[:4000])})
    return JSONResponse({"ok": await asyncio.to_thread(Y.teyit_yaz, int(g.get("no") or 0), g.get("sonuc"), g.get("cevap"))})


@isci_gerekli
async def api_isci_konus(r):
    """2.6.5: gerçek sözlerle deneme: söz, kullanıcının telefonda yazdığı sohbetin geçtiği yoldan geçer (J.isle); yalnız «deneme-» konuşmasında ve kuru kipte (not, hatırlatma, arama, mesaj yapılmaz)."""
    from . import jarvis as J
    if r.method == "GET":
        o = "deneme-" + re.sub(r"\D", "", r.query_params.get("oturum") or "")[:12]
        await asyncio.to_thread(J.cevaplari_topla, o)
        return JSONResponse({"ok": True, "mesajlar": await asyncio.to_thread(J.mesajlar, o)})
    g = await govde(r)
    o = "deneme-" + re.sub(r"\D", "", str(g.get("oturum") or ""))[:12]
    if g.get("iptal"):      # 2.6.15: boşa giden deneme durdurulur (yalnız deneme konuşmasının işi)
        x = await asyncio.to_thread(J.son_gercek_is, o)
        if x and x["durum"] not in EP.BITMIS:
            await asyncio.to_thread(EP.iptal, x["id"], "Gece denemesi")
        return JSONResponse({"ok": True})
    if await asyncio.to_thread(J.kullanici_konusuyor):
        return JSONResponse({"ok": True, "mesgul": True})
    d = await asyncio.to_thread(J.isle, str(g.get("metin") or "")[:4000], o, "Gece denemesi", False, None, True)
    return JSONResponse({"ok": True, "cevap": d.get("cevap"), "beyin": d.get("beyin")})


@isci_gerekli
async def api_isci_is_ekle(r):
    """1.9.1: Asıl bilgisayar kendisi iş açar — Telegram'dan gelen mesaj ya da zamanlanmış görev (ör. sabah bülteni). Saatte en çok 30."""
    g = await govde(r)
    kaynak = {"telegram": "Telegram", "zamanli": "Zamanlanmış görev", "deneme": "Gece denemesi"}.get(g.get("kaynak"), "Asıl bilgisayar")
    s = time.time()
    l = [t for t in _ISCI_IS_SAY.get(r.state.isci["id"], []) if s - t < 3600]
    if len(l) >= 30:
        return JSONResponse({"ok": False, "hata": "Bu saatte çok fazla iş açıldı (30)."}, status_code=429)
    _ISCI_IS_SAY[r.state.isci["id"]] = l + [s]
    iid = await asyncio.to_thread(EP.is_ekle, g.get("metin"), g.get("tur") or "otomatik", "%s · %s" % (kaynak, r.state.isci.get("ad") or "işçi"))
    if kaynak != "Gece denemesi":      # deneme işleri telefonu gece çaldırmaz
        _bildir("Asistan: yeni iş (%s)" % kaynak, str(g.get("metin") or ""), "/#ekip/%s" % iid)
    return JSONResponse({"ok": True, "id": iid})


@isci_gerekli
async def api_isci_al(r):
    g = await govde(r)
    son = time.time() + min(25.0, max(0.0, float(g.get("bekle") or 0)))      # 2.4.6: iş yoksa istek açık tutulur; telefonda her adım ~2 sn kısalır
    while True:
        n = EP.YENI_IS
        x = await asyncio.to_thread(EP.sonraki_is, r.state.isci, g.get("yalniz"), g.get("kisi") is True, g.get("bak") is True, g.get("haric") if isinstance(g.get("haric"), list) else ())
        if x or time.time() >= son:
            return JSONResponse({"ok": True, "is": x})
        t = min(son, time.time() + 5)      # sayaç kaçsa bile 5 sn'de bir bakılır
        while EP.YENI_IS == n and time.time() < t:
            await asyncio.sleep(.06)


@isci_gerekli
async def api_isci_is(r):
    iid = int(r.path_params["iid"])
    if r.method == "GET":
        x = await asyncio.to_thread(EP.is_al, iid)
        if x.get("isci_id") != r.state.isci["id"]:
            raise EP.Hata("Bu iş bu işçiye ait değil.")
        return JSONResponse({"ok": True, "is": {"id": x["id"], "durum": x["durum"], "iptal": bool(x["iptal"]), "talimat": x.get("talimat")}})
    g = await govde(r)
    islem = g.get("islem")
    if islem == "olay":
        d = await asyncio.to_thread(EP.olay_yaz, r.state.isci, iid, g.get("tur"), g.get("metin"), g.get("veri"))
        return JSONResponse(dict(d, ok=True))
    if islem == "onay":
        oid = await asyncio.to_thread(EP.onay_iste, r.state.isci, iid, g.get("soru"), g.get("ayrinti"))
        if not str((await asyncio.to_thread(EP.is_al, iid)).get("kim") or "").startswith("Gece denemesi"):
            _bildir("🔐 Onay gerekiyor", str(g.get("soru") or ""), "/#ekip/%d" % iid)
        return JSONResponse({"ok": True, "onay_id": oid})
    if islem == "kabul":
        return JSONResponse(dict(await asyncio.to_thread(EP.kabul_yaz, r.state.isci, iid, g.get("maddeler")), ok=True))
    if islem == "kabul_oku":
        return JSONResponse(dict(await asyncio.to_thread(EP.kabul_oku, r.state.isci, iid), ok=True))
    if islem == "bitir":
        d = await asyncio.to_thread(EP.bitir, r.state.isci, iid, g.get("durum"), g.get("sonuc"), g.get("dogrulama"), g.get("danisma"),
                                    bool(g.get("dogrulama_gecti")), g.get("motor"))
        if str(d.get("kim") or "").startswith("Gece denemesi"):
            pass
        elif d.get("tur") == "sohbet":      # 2.0: JARVIS sorusu — bildirim cevabın kendisi, tıklayınca JARVIS ekranı
            _bildir("Egemen cevap verdi", d.get("sonuc_ozet") or "", "/#egemen")
        else:
            _bildir(EP.DURUM_AD.get(d["durum"], d["durum"]), d["metin"], "/#ekip/%d" % iid)
        return JSONResponse(dict(d, ok=True))
    raise EP.Hata("Bilinmeyen işlem.")


@isci_gerekli
async def api_isci_dosya(r):
    veri = await r.body()
    ad = await asyncio.to_thread(EP.dosya_kaydet, r.state.isci, int(r.path_params["iid"]), r.query_params.get("ad"), veri)
    return JSONResponse({"ok": True, "ad": ad})


@girisli
@yonetici
async def api_yapilanlar(r):
    return JSONResponse({"ok": True, "liste": await asyncio.to_thread(EP.yapilanlar)}, headers=_J0)


@girisli
@yonetici
async def api_ekip_site(r):
    """2.6.0: çok dosyalı sayfayı (Linux gibi) Yapılanlar'dan çalıştırma; yalnız o pakete ait geçici adres."""
    from . import site_kutu
    return JSONResponse({"ok": True, "yol": await asyncio.to_thread(lambda: site_kutu.ver(EP.dosya_yolu(int(r.path_params["iid"]), r.path_params["ad"])))}, headers=_J0)


@girisli
@yonetici
async def api_ekip_dosya(r):
    yol_ = await asyncio.to_thread(EP.dosya_yolu, int(r.path_params["iid"]), r.path_params["ad"])
    if r.query_params.get("ac") and os.path.splitext(yol_)[1].lower() in (".mp4", ".webm", ".mp3", ".wav", ".pdf", ".png", ".jpg", ".jpeg", ".webp"):      # 2.5.5: Yapılanlar sayfasında yerinde açılır
        return FileResponse(yol_, media_type=D.mime(yol_), content_disposition_type="inline", filename=os.path.basename(yol_), headers={"Cache-Control": "private, max-age=600"})
    return FileResponse(yol_, filename=os.path.basename(yol_), media_type=D.mime(yol_), headers={"Cache-Control": "no-store"})


@girisli
@yonetici
async def api_ekip_ek_yukle(r):
    """Telefondan işe ek (fotoğraf / belge / video). Akış olarak diske yazılır (büyük video belleği doldurmaz)."""
    iid = int(r.path_params["iid"])
    ad = EP.guvenli_ad(r.query_params.get("ad"))
    k = await asyncio.to_thread(EP.ek_hazirla, iid)
    yol_ = os.path.join(k, ad)
    toplam = 0
    try:
        with open(yol_ + ".yeni", "wb") as f:
            async for p in r.stream():
                toplam += len(p)
                if toplam > EP.EK_SINIR:
                    raise EP.Hata("Ek çok büyük (en çok 500 MB).")
                f.write(p)
        if not toplam:
            raise EP.Hata("Ek boş geldi.")
        os.replace(yol_ + ".yeni", yol_)
    except BaseException:
        try:
            os.remove(yol_ + ".yeni")
        except OSError:
            pass
        raise
    return JSONResponse({"ok": True, "ad": ad, "boyut": toplam})


@girisli
@yonetici
async def api_ekip_ek_al(r):
    yol_ = await asyncio.to_thread(EP.ek_yolu, int(r.path_params["iid"]), r.path_params["ad"])
    return FileResponse(yol_, filename=os.path.basename(yol_), media_type=D.mime(yol_), headers={"Cache-Control": "no-store"})


@isci_gerekli
async def api_isci_ek(r):
    iid = int(r.path_params["iid"])
    x = await asyncio.to_thread(EP.is_al, iid)
    if x.get("isci_id") != r.state.isci["id"]:
        raise EP.Hata("Bu iş bu işçiye ait değil.")
    yol_ = await asyncio.to_thread(EP.ek_yolu, iid, r.path_params["ad"])
    return FileResponse(yol_, filename=os.path.basename(yol_), media_type="application/octet-stream", headers={"Cache-Control": "no-store"})


@isci_gerekli
async def api_isci_soz(r):
    """2.3: toplantıda verilen sözler (aday). Kullanıcı «Takip et» demeden hatırlatma kurulmaz."""
    g = await govde(r)
    x = await asyncio.to_thread(EP.is_al, int(g.get("is_id") or 0))
    if x.get("isci_id") != r.state.isci["id"]:
        raise EP.Hata("Bu iş bu işçiye ait değil.")
    def _yaz():
        with vt.ana():
            return SZ.toplantidan(x["id"], g.get("sozler") or []) if DG.acik("soz") else 0
    n = await asyncio.to_thread(_yaz)
    if n:
        _bildir("Toplantıda %d söz bulundu" % n, "Takip edeyim mi?", "/#sozler")
    return JSONResponse({"ok": True, "eklenen": n})


# ------------------------------------------------------------------ 2.3: fişler, uygulamalar, sözler, özellik düğmeleri
_J0 = {"Cache-Control": "no-store"}


@girisli
async def api_fisler(r):
    if r.method == "POST":      # gövde = fotoğraf
        if not DG.acik("fis"):
            raise ValueError("Fiş hafızası kapalı (Ayarlar → Egemen özellikleri).")
        veri = b""
        async for p in r.stream():
            veri += p
            if len(veri) > F.SINIR:
                raise F.Hata("Fotoğraf çok büyük (en çok 25 MB).")
        fid = await asyncio.to_thread(F.ekle, r.query_params.get("ad"), veri, r.state.kul["ad"])
        ct = contextvars.copy_context()      # okuma arka planda; aynı kişinin alanında
        threading.Thread(target=lambda: ct.run(F.isle, fid), daemon=True, name="fis-oku").start()
        return JSONResponse({"ok": True, "id": fid})
    q = r.query_params.get("q") or ""
    return JSONResponse({"ok": True, "fisler": await asyncio.to_thread(F.liste, q), "kurulu": F.kurulu(), "acik": await asyncio.to_thread(DG.acik, "fis"),
                         "cevap": await asyncio.to_thread(F.cevapla, q) if q else None}, headers=_J0)


@girisli
async def api_fis(r):
    fid, kim = r.path_params["fid"], r.state.kul["ad"]
    if r.method == "POST":
        g = await govde(r)
        i = g.get("islem")
        if i == "duzelt":
            await asyncio.to_thread(F.duzelt, fid, g, kim)
        elif i in ("sil", "geri"):
            await asyncio.to_thread(F.sil, fid, kim, i == "geri")
        elif i == "yeniden":
            await asyncio.to_thread(F.isle, fid)
        else:
            raise ValueError("Bilinmeyen işlem.")
    return JSONResponse({"ok": True, "fis": await asyncio.to_thread(F.al, fid)}, headers=_J0)


@girisli
async def fis_resim(r):
    p = await asyncio.to_thread(F.yol, r.path_params["fid"])
    return FileResponse(p, media_type=D.mime(p), headers={"Cache-Control": "private, max-age=86400"})


@girisli
async def api_uygulamalar(r):
    if r.method == "POST":
        g = await govde(r)
        if not DG.acik("uygulama"):
            raise ValueError("Uygulamalarım kapalı (Ayarlar → Egemen özellikleri).")
        if g.get("is_id"):
            if uye_mi(r):
                return JSONResponse({"ok": False, "hata": "Bu bölüm yalnız yöneticiye açık."}, status_code=403)
            p = await asyncio.to_thread(EP.dosya_yolu, int(g["is_id"]), str(g.get("dosya") or ""))
        else:
            p = await asyncio.to_thread(D.tam, str(g.get("yol") or ""))
        if os.path.splitext(p)[1].lower() not in (".html", ".htm") or not os.path.isfile(p):
            raise UY.Hata("Yalnız .html dosyası uygulama olarak eklenir.")
        def _oku():
            with open(p, "rb") as f:
                return f.read(UY.SINIR + 1)
        uid, var = await asyncio.to_thread(UY.ekle, await asyncio.to_thread(_oku), g.get("ad"), r.state.kul["ad"], int(g["is_id"]) if g.get("is_id") else None)
        return JSONResponse({"ok": True, "id": uid, "guncellendi": var})
    return JSONResponse({"ok": True, "uygulamalar": await asyncio.to_thread(UY.liste), "acik": await asyncio.to_thread(DG.acik, "uygulama")}, headers=_J0)


@girisli
async def api_uygulama(r):
    uid, g, kim = r.path_params["uid"], await govde(r), r.state.kul["ad"]
    i = g.get("islem")
    if i in ("sil", "geri"):
        await asyncio.to_thread(UY.sil, uid, kim, i == "geri")
    elif i == "ad":
        await asyncio.to_thread(UY.ad_degistir, uid, g.get("ad"), kim)
    else:
        raise ValueError("Bilinmeyen işlem.")
    return JSONResponse({"ok": True})


@girisli
async def api_uygulama_veri(r):
    """Kilitli kutudaki uygulamanın kayıt köprüsü; isteği kutu değil, onu açan Depo sayfası yapar."""
    g = await govde(r)
    await asyncio.to_thread(UY.veri_yaz, r.path_params["uid"], g.get("islem"), g.get("anahtar"), g.get("deger"))
    return JSONResponse({"ok": True})


@girisli
async def uygulama_ic(r):
    if not await asyncio.to_thread(DG.acik, "uygulama"):
        return PlainTextResponse("Uygulamalarım kapalı.", status_code=403)
    h = await asyncio.to_thread(UY.sayfa, r.path_params["uid"])
    return HTMLResponse(h, headers={"Cache-Control": "no-store", "Content-Security-Policy": UY.CSP, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"})


@girisli
async def api_sozler(r):
    if r.method == "POST":
        g = await govde(r)
        await asyncio.to_thread(SZ.cevapla, int(g.get("id") or 0), g.get("islem"), r.state.kul["ad"], g.get("tarih"))
    return JSONResponse(dict(await asyncio.to_thread(SZ.liste), ok=True, acik=await asyncio.to_thread(DG.acik, "soz")), headers=_J0)


@girisli
@yonetici
async def api_dugme(r):
    if r.method == "POST":
        g = await govde(r)
        await asyncio.to_thread(DG.yaz, str(g.get("ad") or ""), g.get("deger"), r.state.kul["ad"])
    return JSONResponse(dict(await asyncio.to_thread(DG.hepsi), ok=True), headers=_J0)


@girisli
async def api_ogren(r):
    """2.3 Kişisel Üniversite. Uzun hazırlıklar arka planda; sayfa durumu sorar."""
    if not await asyncio.to_thread(DG.acik, "ogren"):
        return JSONResponse({"ok": True, "acik": False}, headers=_J0)
    q, T = r.query_params, asyncio.to_thread
    if r.method == "GET":
        d = await T(OG.kavram_al, q["kavram"]) if q.get("kavram") else await T(OG.ders_al, q["ders"]) if q.get("ders") else {"tekrarlar": await T(OG.tekrarlar)} if q.get("tekrar") else await T(OG.karisik) if q.get("karisik") else await T(OG.liste)
        return JSONResponse(dict(d, ok=True, acik=True), headers=_J0)
    g = await govde(r)
    i, kim = g.get("islem"), r.state.kul["ad"]
    if i == "yeni":
        return JSONResponse({"ok": True, "id": await T(OG.yeni_ders, g.get("konu"), g.get("seviye"), kim)})
    if i == "cevap":
        return JSONResponse(dict(await T(OG.cevapla, g.get("soru"), g.get("cevap"), g.get("ipucu")), ok=True))
    if i == "ipucu":
        return JSONResponse({"ok": True, "ipucu": await T(OG.ipucu, g.get("soru"), g.get("sira") or 0)})
    if i == "cozum":
        return JSONResponse(dict(await T(OG.cozum, g.get("soru")), ok=True))
    if i == "teshis":
        return JSONResponse(dict(await T(OG.teshis, g.get("soru")), ok=True))
    if i == "hoca":
        return JSONResponse(dict(await T(OG.hocaya_sor, g.get("kavram"), g.get("metin"), g.get("soru")), ok=True))
    if i == "ciz":
        k = (await T(OG.kavram_al, g.get("kavram"), False))["kavram"]
        if not k["grafik"]:
            raise OG.Hata("Bu kavramda grafik yok.")
        return JSONResponse({"ok": True, "nokta": await T(OG.ciz, k["grafik"], g.get("deger") or {})})
    if i == "hesap":
        return JSONResponse(dict(await T(KE.calis, {"islem": "hesapla", "ifade": g.get("ifade")}), ok=True))
    if i == "yeniden":
        await T(OG._hazirlat, (await T(OG._kavram, g.get("kavram")))["id"]) if g.get("kavram") else await T(OG.yeniden, g.get("ders"))
    elif i == "sil":
        await T(OG.ders_sil, g.get("ders"), kim)
    else:
        raise OG.Hata("Bilinmeyen işlem.")
    return JSONResponse({"ok": True})


@girisli
@yonetici
async def api_asildisk(r):
    """2.4.1: Asıl bilgisayarın bu diskteki alanı (kullanım, sınır, «daha yer verilsin mi?»)."""
    if r.method == "POST":
        g = await govde(r)
        if g.get("islem") == "hayir":
            d = await asyncio.to_thread(AD_.hayir)
        else:
            d = await asyncio.to_thread(AD_.sinir_yaz, g.get("gb"), r.state.kul["ad"])
    else:
        d = await asyncio.to_thread(AD_.durum)
    return JSONResponse(dict(d, ok=True), headers=_J0)


@girisli
async def api_olcer(r):
    """2.4 Sıcaklık kaydı (yalnız işletme sahibinin alanı)."""
    if not await asyncio.to_thread(DG.acik, "olcer"):
        return JSONResponse({"ok": True, "acik": False}, headers=_J0)
    if vt.uye():
        raise OL.Hata("Bu bölüm yalnız yöneticinindir.")
    q, T, kim = r.query_params, asyncio.to_thread, r.state.kul["ad"]
    if r.method == "GET":
        if q.get("csv"):
            ad, m = await T(OL.csv, q["csv"])
            return Response(m.encode("utf-8"), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename*=UTF-8''" + urllib.parse.quote("%s %s.csv" % (ad, time.strftime("%d-%m-%Y"))), "Cache-Control": "no-store"})
        d = await T(OL.ayrinti, q["id"], q.get("saat")) if q.get("id") else {"olcerler": await T(OL.liste)}
        return JSONResponse(dict(d, ok=True, acik=True), headers=_J0)
    g = await govde(r)
    i = g.get("islem")
    if i == "ekle":
        oid, a = await T(OL.ekle, g.get("ad"), g.get("alt"), g.get("ust"), g.get("birim"), kim)
        ev = "%s://%s" % ("http" if (r.headers.get("host") or "").startswith(("127.", "localhost")) else "https", r.headers.get("host") or "")
        return JSONResponse({"ok": True, "id": oid, "anahtar": a, "program": OL.arduino(ev, a)}, headers=_J0)
    if i == "duzelt":
        await T(OL.duzelt, g.get("id"), g.get("ad"), g.get("alt"), g.get("ust"), kim)
    elif i == "sil":
        await T(OL.sil, g.get("id"), kim)
    else:
        raise OL.Hata("Bilinmeyen işlem.")
    return JSONResponse({"ok": True})


async def v1_olcum(r):
    """Ölçerin tek kapısı: {"deger": 4.2} + Authorization: Bearer olc_… Okuma yoktur."""
    if int(r.headers.get("content-length") or 0) > 500:
        return JSONResponse({"ok": False}, status_code=413)
    try:
        g = json.loads(await r.body())
        a = (r.headers.get("authorization") or "")[7:].strip()

        def yaz():
            if not DG.acik("olcer"):
                raise OL.Hata("Sıcaklık kaydı kapalı.")
            with vt.ana():
                return OL.yaz(a, g.get("deger"))
        d = await asyncio.to_thread(yaz)
    except (ValueError, AttributeError):
        return JSONResponse({"ok": False, "hata": "Gövde okunamadı."}, status_code=400)
    except OL.Hata as h:
        return JSONResponse({"ok": False, "hata": str(h)}, status_code=400)
    return JSONResponse(dict(d, ok=True)) if d else JSONResponse({"ok": False, "hata": "Anahtar geçersiz."}, status_code=401)


@girisli
async def api_telefon(r):
    """2.3: kabloyla Sunucu'ya takılan telefonun yedeği. Şifre yalnız bu istekte geçer; saklanmaz, günlüğe yazılmaz."""
    if not await asyncio.to_thread(DG.acik, "telefon"):
        return JSONResponse({"ok": True, "acik": False}, headers=_J0)
    if r.method == "POST":
        g = await govde(r)
        i, kim = g.get("islem"), r.state.kul["ad"]
        if i == "basla":
            await asyncio.to_thread(TE.basla, g.get("tur"), g.get("kimlik"), g.get("sifre"), kim)
        elif i == "durdur":
            await asyncio.to_thread(TE.durdur)
        elif i == "incele":
            await asyncio.to_thread(TE.incele, int(g.get("id") or 0), g.get("sifre"))
        elif i == "apple":
            await asyncio.to_thread(TE.apple_goster, int(g.get("id") or 0))
        elif i == "sil":
            await asyncio.to_thread(TE.sil, int(g.get("id") or 0), kim)
        else:
            raise TE.Hata("Bilinmeyen işlem.")
    d = await asyncio.to_thread(TE.durum)
    if r.query_params.get("cihaz"):
        d["cihazlar"] = await asyncio.to_thread(TE.cihazlar)
    return JSONResponse(dict(d, ok=True, acik=True), headers=_J0)


@girisli
@yonetici
async def api_guncelle(r):
    """2.3: Depo'yu telefondan yenileme. Kaynak değiştirilemez: yalnız işletmenin kendi deposu."""
    if r.method == "POST":
        g = await govde(r)
        if g.get("ekip"):      # 2.5.2: Asıl bilgisayardaki yapay zekâ
            await asyncio.to_thread(GU.ekip_basla, str(g.get("surum") or ""), r.state.kul["ad"])
            return JSONResponse(dict(await asyncio.to_thread(EP.guncelleme_durumu), ok=True), headers=_J0)
        await asyncio.to_thread(GU.basla, str(g.get("surum") or ""), r.state.kul["ad"])
        return JSONResponse(dict(await asyncio.to_thread(GU.durum), ok=True), headers=_J0)
    if r.query_params.get("ekip"):
        return JSONResponse(dict(await asyncio.to_thread(GU.ekip_bak if r.query_params.get("bak") else EP.guncelleme_durumu), ok=True), headers=_J0)
    return JSONResponse(dict(await asyncio.to_thread(GU.bak if r.query_params.get("bak") else GU.durum), ok=True), headers=_J0)


@isci_gerekli
async def api_isci_onay(r):
    return JSONResponse(dict(await asyncio.to_thread(EP.onay_durumu, r.state.isci, int(r.path_params["oid"])), ok=True))


@isci_gerekli
async def api_isci_celiski(r):
    def _oku():
        with vt.ana():
            CL.tara()
            return CL.liste()[:60]
    return JSONResponse({"ok": True, "liste": await asyncio.to_thread(_oku)})


@isci_gerekli
async def api_isci_notlar(r):
    """Not uzmanı: yöneticinin notlarında arama (yalnız okuma). Yazma ise onaylı «nota ekle» ile."""
    q = (r.query_params.get("q") or "").strip()
    nid = r.query_params.get("not")
    def _oku():
        with vt.ana():
            if nid:
                n = N.not_al(int(nid))
                return {"not": {"id": n["id"], "baslik": n["baslik"], "guncelleme": n["guncelleme"],
                                "metin": A.notlar_md(["n%d" % n["id"]])[:60000]}}
            l = N.not_listesi(q) if q else N.not_listesi()
            return {"notlar": [{"id": x["id"], "baslik": x["baslik"], "guncelleme": x["guncelleme"],
                                "son_metin": (x.get("son_metin") or "")[:200]} for x in l[:30]]}
    return JSONResponse(dict(await asyncio.to_thread(_oku), ok=True))


@isci_gerekli
async def api_isci_nota_ekle(r):
    """Yalnız kullanıcı onayladıktan sonra çağrılır (işçi tarafı onayı ister); Depo yine de onaylı onay kaydı arar."""
    g = await govde(r)
    oid = int(g.get("onay_id") or 0)
    o = await asyncio.to_thread(EP.onay_durumu, r.state.isci, oid) if oid else {"durum": "yok"}
    if o.get("durum") != "evet":
        raise EP.Hata("Nota yazmak için önce kullanıcı onayı gerekir.")
    def _yaz():
        with vt.ana():
            nid = g.get("not_id")
            if not nid:
                nid = N.not_olustur(str(g.get("baslik") or "Asistan notu")[:200], "asistan")
            for p in [x for x in re.split(r"\n{2,}", str(g.get("metin") or "")) if x.strip()][:200]:
                N.satir_ekle(int(nid), "asistan", "yazi", p.strip()[:20000])
            return nid
    nid = await asyncio.to_thread(_yaz)
    return JSONResponse({"ok": True, "not_id": nid})


def uygulama():
    yollar = [
        Route("/", ana), Route("/yazilar", acik_yazilar), Route("/yazi/{kisa}", acik_yazi), Route("/yazi/{kisa}/{ad}", acik_yazi), Route("/acik/dosya", acik_dosya), Route("/giris", giris_sayfa),
        Route("/saglik", saglik), Route("/api/yerel", api_yerel), Route("/robots.txt", robots), Route("/sw.js", sw_js), Route("/api/giris", api_giris, methods=["POST"]), Route("/api/cikis", api_cikis, methods=["POST"]),
        Route("/api/durum", api_durum), Route("/api/devret", api_devret, methods=["POST"]), Route("/devret", devret),
        Route("/api/notlar", api_notlar, methods=["GET", "POST"]),
        Route("/eklenti-bagla", eklenti_bagla_sayfa), Route("/api/eklenti/bagla", api_eklenti_bagla, methods=["POST"]),
        Route("/api/eklenti/durum", api_eklenti_durum), Route("/api/eklenti/notlar", api_eklenti_notlar, methods=["GET", "POST"]),
        Route("/api/eklenti/kaydet", api_eklenti_kaydet, methods=["POST"]), Route("/api/eklenti/bilgi", api_eklenti_bilgi), Route("/api/eklenti/yukle", api_eklenti_yukle, methods=["POST"]),
        Route("/eklenti/guncelleme.json", eklenti_guncelleme), Route("/eklenti/{ad}", eklenti_xpi),
        Route("/api/ekip/durum", api_ekip_durum), Route("/api/ekip/onaysiz", api_ekip_onaysiz, methods=["POST"]), Route("/api/ekip/kod", api_ekip_kod, methods=["POST"]),
        Route("/api/ekip/uyandir", api_ekip_uyandir, methods=["POST"]), Route("/api/ekip/isci/{iid:int}/sil", api_ekip_isci_sil, methods=["POST"]),
        Route("/api/ekip/isci/{iid:int}/komut", api_ekip_komut, methods=["POST"]),
        Route("/api/ekip/isler", api_ekip_isler, methods=["GET", "POST"]), Route("/api/ekip/is/{iid:int}", api_ekip_is, methods=["GET", "POST"]),
        Route("/api/ekip/is/{iid:int}/danisma.md", api_ekip_danisma), Route("/api/ekip/onay/{oid:int}", api_ekip_onay, methods=["POST"]),
        Route("/api/ekip/isci/eslestir", api_isci_eslestir, methods=["POST"]), Route("/api/ekip/isci/nabiz", api_isci_nabiz, methods=["POST"]),
        Route("/api/ekip/isci/al", api_isci_al, methods=["POST"]), Route("/api/ekip/isci/is/{iid:int}", api_isci_is, methods=["GET", "POST"]),
        Route("/api/ekip/isci/onay/{oid:int}", api_isci_onay), Route("/api/ekip/isci/is/{iid:int}/dosya", api_isci_dosya, methods=["POST"]),
        Route("/api/ekip/yapilanlar", api_yapilanlar), Route("/api/ekip/is/{iid:int}/dosya/{ad}", api_ekip_dosya), Route("/api/ekip/is/{iid:int}/site/{ad}", api_ekip_site, methods=["POST"]),
        Route("/api/ekip/is/{iid:int}/ek", api_ekip_ek_yukle, methods=["POST"]), Route("/api/ekip/is/{iid:int}/ek/{ad}", api_ekip_ek_al),
        Route("/api/ekip/isci/is/{iid:int}/ek/{ad}", api_isci_ek), Route("/api/ekip/isci/notlar", api_isci_notlar), Route("/api/ekip/isci/celiski", api_isci_celiski),
        Route("/api/ekip/isci/soz", api_isci_soz, methods=["POST"]),
        Route("/api/fis", api_fisler, methods=["GET", "POST"]), Route("/api/fis/{fid:int}", api_fis, methods=["GET", "POST"]), Route("/fis/{fid:int}/resim", fis_resim),
        Route("/api/uygulama", api_uygulamalar, methods=["GET", "POST"]), Route("/api/uygulama/{uid:int}", api_uygulama, methods=["POST"]),
        Route("/api/uygulama/{uid:int}/veri", api_uygulama_veri, methods=["POST"]), Route("/uygulama/{uid:int}/", uygulama_ic),
        Route("/api/sozler", api_sozler, methods=["GET", "POST"]), Route("/api/dugme", api_dugme, methods=["GET", "POST"]),
        Route("/api/olcer", api_olcer, methods=["GET", "POST"]), Route("/api/asildisk", api_asildisk, methods=["GET", "POST"]), Route("/v1/olcum", v1_olcum, methods=["POST"]),
        Route("/api/ogren", api_ogren, methods=["GET", "POST"]), Route("/api/kisi", api_kisi, methods=["GET", "POST"]), Route("/api/telefon", api_telefon, methods=["GET", "POST"]), Route("/api/guncelle", api_guncelle, methods=["GET", "POST"]),
        Route("/api/ekip/isci/nota-ekle", api_isci_nota_ekle, methods=["POST"]),
        Route("/api/ekip/isci/konus", api_isci_konus, methods=["GET", "POST"]),
        Route("/api/ekip/isci/sozler", api_isci_sozler, methods=["GET"]),
        Route("/api/ekip/isci/yanilgi", api_isci_yanilgi, methods=["GET", "POST"]),
        Route("/api/ekip/isci/is-ekle", api_isci_is_ekle, methods=["POST"]),
        Route("/api/not/{nid:int}", api_not, methods=["GET", "PATCH", "DELETE"]),
        Route("/api/not/{nid:int}/satir", api_satir_ekle, methods=["POST"]),
        Route("/api/satir/{sid:int}", api_satir, methods=["PATCH", "DELETE"]),
        Route("/api/satir/{sid:int}/tasi", api_satir_tasi, methods=["POST"]),
        Route("/api/satir/{sid:int}/kopyala", api_satir_kopyala, methods=["POST"]),
        Route("/api/toplu", api_toplu, methods=["POST"]),
        Route("/api/gecmis", api_gecmis), Route("/api/geri-al/{gid:int}", api_geri_al, methods=["POST"]),
        Route("/api/blog", api_bloglar, methods=["GET", "POST"]),
        Route("/api/blog/{yid:int}", api_blog, methods=["GET", "PATCH", "DELETE"]),
        Route("/api/blok", api_blok, methods=["POST"]), Route("/api/blok/{bid:int}", api_blok, methods=["PATCH", "DELETE"]),
        Route("/api/dosyalar", api_dosyalar), Route("/api/ozellik", api_ozellik), Route("/api/boyutlar", api_boyutlar), Route("/api/klasor", api_klasor, methods=["POST"]),
        Route("/api/tasi", api_tasi, methods=["POST"]), Route("/api/kopyala", api_kopyala, methods=["POST"]),
        Route("/api/sil", api_sil, methods=["POST"]),
        Route("/api/cop", api_cop), Route("/api/cop/{cid:int}", api_cop, methods=["POST"]),
        Route("/api/yukle", api_yukle, methods=["GET", "PUT"]), Route("/api/yukle/bitir", api_yukle_bitir, methods=["POST"]),
        Route("/dosya", dosya_ver), Route("/onizleme", onizleme), Route("/api/ara", api_ara),
        Route("/api/yedek", api_yedek, methods=["GET", "POST"]), Route("/api/ses", api_ses_ayar, methods=["GET", "POST"]),
        Route("/api/cihazlar", api_cihazlar, methods=["GET", "POST"]), Route("/api/parola", api_parola, methods=["POST"]),
        Route("/api/gorunum", api_gorunum, methods=["GET", "POST"]),
        Route("/api/kullanicilar", api_kullanicilar, methods=["GET", "POST"]), Route("/api/kullanici/{kid:int}", api_kullanici, methods=["POST"]),
        Route("/api/kullanici-ayar", api_kullanici_ayar, methods=["POST"]),
        Route("/api/ses/isit", api_ses_isit, methods=["POST"]), Route("/api/disa", api_disa), Route("/yazdir", yazdir),
        Route("/api/bildirim", api_bildirim, methods=["GET", "POST"]), Route("/api/hatirlatma", api_hatirlatmalar, methods=["GET", "POST"]),
        Route("/api/hatirlatma/{hid:int}", api_hatirlatma, methods=["POST"]),
        Route("/api/video/ara", api_video_ara), Route("/api/video/tv", api_video_tv, methods=["GET", "POST"]),
        Route("/api/video/benim", api_video_benim, methods=["GET", "POST"]), Route("/api/video/kesfet", api_video_kesfet), Route("/api/video/muzik-dosya", api_video_muzik_dosya),
        Route("/api/video/coz", api_video_coz), Route("/api/video/bilgi", api_video_bilgi), Route("/api/video/kanal", api_video_kanal), Route("/video/akis", video_akis),
        WebSocketRoute("/ws/ses", ws_ses), Route("/yerel/ses-yazi", yerel_ses.ses_yazi, methods=["POST"]),      # 2.9.0: fırın programının ses kapısı
        Route("/linux", lambda r: RedirectResponse("/linux/linux.html", 303)), Route("/linux/{ad}", linux_dosya),
        Route("/api/arac", api_arac, methods=["GET", "POST"]), Route("/api/kanun", api_kanun, methods=["GET", "POST"]), Route("/api/celiski", api_celiski, methods=["GET", "POST"]), Route("/api/takip", api_takip, methods=["GET", "POST"]), Route("/api/takip/{tid:int}", api_takip_bir, methods=["GET", "POST"]),
        Route("/api/jarvis/durum", api_jarvis_durum), Route("/api/jarvis/sor", api_jarvis_sor, methods=["POST"]),
        Route("/api/jarvis/onay/{oid:int}", api_jarvis_onay, methods=["POST"]), Route("/api/jarvis/ayar", api_jarvis_ayar, methods=["GET", "POST"]),
        Route("/api/jarvis/defter", api_jarvis_defter), Route("/api/egemen/cihaz", api_egemen_cihaz, methods=["GET", "POST"]),
        *TY.YOLLAR, Route("/v1/yap/{b}/linux/", lambda r: HTMLResponse("<meta charset=utf-8><meta name=viewport content='width=device-width'><body style='font:18px system-ui;background:#111;color:#eee;padding:24px'>Linux kaldırıldı. Egemen baştan yapmayı deniyor.</body>")),
        Route("/v1/models", v1_models), Route("/v1/egemen/{ne}", v1_egemen, methods=["GET", "POST"]), Route("/v1/chat/completions", v1_sohbet, methods=["POST"]),
        Mount("/statik", StaticFiles(directory=STATIK), name="statik"),
    ]
    return YerelCors(Basliklar(Starlette(routes=yollar)))       # sıkıştırma yok: video / büyük dosyada «kaldığı yerden» (Range) bozulmasın
