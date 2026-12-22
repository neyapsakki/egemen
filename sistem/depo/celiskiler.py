"""2.2 — Çelişen notlar (anayasal kabiliyet 4; işletme sahibi 22.12.2026: «çelişen notları yakalama … bir notta 12, ötekinde 14 yazıyor diye uyarsın»).

Notlar değişince (son değişiklikten ~1 dk sonra) bütün notlar celiski.py kurallarıyla karşılaştırılır; yazılar dışarı çıkmaz, model kullanılmaz.
Yeni bulunan çelişki için telefona BİR bildirim gider. «Sorun değil» denen çift, satırlardan biri değişene kadar bir daha gösterilmez. Satır düzeltilince
ya da silinince çelişki listeden kendiliğinden düşer. Hiçbir not değiştirilmez: hangisinin doğru olduğuna yalnız kullanıcı karar verir."""
import asyncio
import hashlib
import time

from . import ayar, bildirim as BL, celiski as C, vt

SEMA = """
CREATE TABLE IF NOT EXISTS celiski (id INTEGER PRIMARY KEY, imza TEXT NOT NULL UNIQUE, tur TEXT NOT NULL, a_not INTEGER NOT NULL, a_satir INTEGER NOT NULL, a_metin TEXT NOT NULL,
  a_deger TEXT, a_tarih TEXT, b_not INTEGER NOT NULL, b_satir INTEGER NOT NULL, b_metin TEXT NOT NULL, b_deger TEXT, b_tarih TEXT, durum TEXT NOT NULL DEFAULT 'acik', bulundu TEXT NOT NULL);
"""
_TABLO, _DAMGA, _GORULEN = set(), {}, {}


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


def _damga():
    a = vt.tek("SELECT COUNT(*) AS n, MAX(guncelleme) AS g, COUNT(silindi) AS s FROM satir")
    b = vt.tek("SELECT COUNT(*) AS n, MAX(guncelleme) AS g, COUNT(silindi) AS s FROM not_")
    return tuple((a or {}).values()) + tuple((b or {}).values())


def kayitlar():
    n = {r["id"]: {"id": r["id"], "baslik": r["baslik"], "satirlar": [], "tarih": ""} for r in vt.oku("SELECT id, baslik FROM not_ WHERE silindi IS NULL")}
    for r in vt.oku("SELECT id, not_id, metin, neden, guncelleme FROM satir WHERE silindi IS NULL AND metin <> '' ORDER BY not_id, sira"):
        k = n.get(r["not_id"])
        if k is not None:
            k["satirlar"].append(((r["id"], r["guncelleme"]), r["metin"]))
            k["tarih"] = max(k["tarih"], r["guncelleme"] or "")
    return [k for k in n.values() if k["satirlar"]]


def tara():
    """Bütün notlara bakar, tabloyu günceller. Döner: yeni bulunanlar."""
    tablolar()
    bul = {}
    for x in C.bul(kayitlar()):
        a, b = sorted((x["eski"], x["yeni"]), key=lambda z: z["satir"][1] or "")      # eski / yeni: SATIRIN tarihine göre
        im = hashlib.sha1("\x00".join(sorted("%s|%s" % (z["satir"][0], z["cumle"]) for z in (a, b))).encode("utf-8")).hexdigest()
        bul.setdefault(im, (x["tur"], a, b))
    var = {r["imza"] for r in vt.oku("SELECT imza FROM celiski")}
    yeni = [i for i in bul if i not in var]
    gitti = [i for i in var if i not in bul]
    if yeni or gitti:
        with vt.Islem() as c:
            for i in gitti:
                c.execute("DELETE FROM celiski WHERE imza = ?", (i,))
            for i in yeni:
                t, a, b = bul[i]
                c.execute("INSERT INTO celiski (imza, tur, a_not, a_satir, a_metin, a_deger, a_tarih, b_not, b_satir, b_metin, b_deger, b_tarih, bulundu) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
                          "ON CONFLICT(imza) DO NOTHING", (i, t, a["id"], a["satir"][0], a["cumle"][:400], a["deger"], a["satir"][1], b["id"], b["satir"][0], b["cumle"][:400], b["deger"], b["satir"][1], vt.simdi()))
    return [bul[i] for i in yeni]


def liste():
    tablolar()
    ad = {}
    l = vt.oku("SELECT * FROM celiski WHERE durum = 'acik' ORDER BY id DESC LIMIT 200")
    if l:
        k = sorted({x["a_not"] for x in l} | {x["b_not"] for x in l})
        ad = {r["id"]: r["baslik"] for r in vt.oku("SELECT id, baslik FROM not_ WHERE silindi IS NULL AND id IN (%s)" % ",".join("?" * len(k)), *k)}
    y = lambda x, o: {"id": x[o + "_not"], "baslik": ad[x[o + "_not"]], "satir": x[o + "_satir"], "cumle": x[o + "_metin"], "deger": x[o + "_deger"], "tarih": x[o + "_tarih"] or ""}      # noqa: E731
    return [{"id": x["id"], "tur": x["tur"], "eski": y(x, "a"), "yeni": y(x, "b")} for x in l if x["a_not"] in ad and x["b_not"] in ad]


def say():
    tablolar()
    return vt.deger("SELECT COUNT(*) FROM celiski WHERE durum = 'acik'") or 0


def yoksay(cid):
    tablolar()
    with vt.Islem() as c:
        if not c.execute("UPDATE celiski SET durum = 'yoksay' WHERE id = ?", (int(cid),)).rowcount:
            raise ValueError("Bu kayıt artık yok (not düzeltilmiş olabilir).")


def bildirim_acik():
    return bool(vt.ayar_oku("celiski_bildirim", True))


def bildirim_yaz(acik):
    with vt.Islem() as c:
        vt.ayar_yaz(c, "celiski_bildirim", bool(acik))


def bir_tur(simdi=None):
    """Değişiklik durulunca (iki bakış arası aynı kalınca) tarar."""
    if not vt.var_mi():
        return None
    k, d = vt.dosya(), _damga()
    if _DAMGA.get(k) == d:
        return None
    if _GORULEN.get(k) != d:      # yazma sürüyor: bir tur bekle
        _GORULEN[k] = d
        return None
    yeni = tara()
    _DAMGA[k] = d
    if yeni and bildirim_acik():
        t, a, b = yeni[0]
        try:
            BL.herkese({"baslik": "Notlar birbirini tutmuyor" if len(yeni) == 1 else "%d yerde notlar birbirini tutmuyor" % len(yeni),
                        "metin": "«%s»: %s · «%s»: %s" % (a["baslik"][:40], a["deger"], b["baslik"][:40], b["deger"]), "id": None, "sessiz": bool(vt.ayar_oku("bildirim_sessiz", True)), "adres": "/#celiski", "etiket": "celiski"})
        except Exception:      # noqa: BLE001 — bildirim gitmese de listede durur
            pass
    return yeni


def _uye_turu(u):
    with vt.baglam(u):
        bir_tur()


async def zamanlayici():
    from . import kimlik as K
    while True:
        await asyncio.sleep(40)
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
