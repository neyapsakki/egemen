"""Blog: yazılar bloklardan oluşur (yazı, resim, dosya). Nottaki satırlar seçilip bloga gönderilir (dosyalar Blog\\<yazı> klasörüne
KOPYALANIR; not bozulmaz). Siz «Yayımla» demeden yazı dışarıdan görünmez. Yayımlanan yazı blog.bilgin.biz.tr/yazi/<kısa ad>."""
import html
import json
import os
import re
import time
import unicodedata

from . import ayar, dosya as D, vt

TR = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")


class Hata(Exception):
    pass


def kisa_ad(baslik):
    s = unicodedata.normalize("NFC", baslik).translate(TR).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "yazi"
    aday, n = s, 2
    while vt.deger("SELECT 1 FROM yazi WHERE kisa = ?", aday):
        aday = "%s-%d" % (s, n)
        n += 1
    return aday


def liste(yalniz_yayinda=False):
    q = "SELECT y.*, (SELECT COUNT(*) FROM blok b WHERE b.yazi_id = y.id) AS blok_sayisi FROM yazi y WHERE y.silindi IS NULL"
    if yalniz_yayinda:
        q += " AND y.durum = 'yayinda'"
    return vt.oku(q + " ORDER BY COALESCE(y.yayin, y.guncelleme) DESC")


def olustur(baslik, kim):
    baslik = (baslik or "").strip() or time.strftime("Yazı %d.%m.%Y")
    k = kisa_ad(baslik)
    os.makedirs(D.tam(ayar.KLASOR_BLOG + "/" + k), exist_ok=True)
    with vt.Islem() as c:
        c.execute("INSERT INTO yazi (baslik, kisa, olusturma, guncelleme) VALUES (?, ?, ?, ?)", (baslik[:200], k, vt.simdi(), vt.simdi()))
        yid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.ara_guncelle(c, "yazi", yid, baslik)
        vt.gecmis_yaz(c, kim, "yazi_olustur", "yazi:%d" % yid)
    return yid


def al(yid=None, kisa=None):
    y = vt.tek("SELECT * FROM yazi WHERE id = ?", yid) if yid else vt.tek("SELECT * FROM yazi WHERE kisa = ?", kisa)
    if not y or y["silindi"]:
        raise Hata("Yazı bulunamadı.")
    y["bloklar"] = vt.oku("SELECT * FROM blok WHERE yazi_id = ? ORDER BY sira, id", y["id"])
    return y


def guncelle(yid, kim, baslik=None, ozet=None):
    with vt.Islem() as c:
        y = c.execute("SELECT * FROM yazi WHERE id = ?", (yid,)).fetchone()
        if not y:
            raise Hata("Yazı bulunamadı.")
        c.execute("UPDATE yazi SET baslik = COALESCE(?, baslik), ozet = COALESCE(?, ozet), guncelleme = ? WHERE id = ?",
                  (baslik.strip()[:200] if baslik else None, ozet, vt.simdi(), yid))
        vt.gecmis_yaz(c, kim, "yazi_duzelt", "yazi:%d" % yid, onceki={"baslik": y["baslik"], "ozet": y["ozet"]})


def blok_ekle(yid, kim, tur, metin="", dosya_=None, dosya_ad=None, mime=None, kaynak_satir=None):
    with vt.Islem() as c:
        if not c.execute("SELECT 1 FROM yazi WHERE id = ?", (yid,)).fetchone():
            raise Hata("Yazı bulunamadı.")
        s = (c.execute("SELECT MAX(sira) FROM blok WHERE yazi_id = ?", (yid,)).fetchone()[0] or 0) + 1024
        c.execute("INSERT INTO blok (yazi_id, sira, tur, metin, dosya, dosya_ad, mime, kaynak_satir, olusturma) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (yid, s, tur, metin or "", dosya_, dosya_ad, mime, kaynak_satir, vt.simdi()))
        bid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        c.execute("UPDATE yazi SET guncelleme = ? WHERE id = ?", (vt.simdi(), yid))
        vt.gecmis_yaz(c, kim, "blok_ekle", "yazi:%d" % yid, ayrinti={"blok": bid})
    return bid


def blok_guncelle(bid, kim, metin):
    with vt.Islem() as c:
        b = c.execute("SELECT * FROM blok WHERE id = ?", (bid,)).fetchone()
        if not b:
            raise Hata("Blok bulunamadı.")
        c.execute("UPDATE blok SET metin = ? WHERE id = ?", (metin or "", bid))
        vt.gecmis_yaz(c, kim, "blok_duzelt", "yazi:%d" % b["yazi_id"], onceki={"blok": bid, "metin": b["metin"]})


def blok_sil(bid, kim):
    with vt.Islem() as c:
        b = c.execute("SELECT * FROM blok WHERE id = ?", (bid,)).fetchone()
        if not b:
            raise Hata("Blok bulunamadı.")
        c.execute("DELETE FROM blok WHERE id = ?", (bid,))
        vt.gecmis_yaz(c, kim, "blok_sil", "yazi:%d" % b["yazi_id"], onceki=dict(b))


def blok_kaydir(bid, kim, yon):
    with vt.Islem() as c:
        b = c.execute("SELECT * FROM blok WHERE id = ?", (bid,)).fetchone()
        if not b:
            raise Hata("Blok bulunamadı.")
        op, sira = ("<", "DESC") if yon < 0 else (">", "ASC")
        k = c.execute("SELECT id, sira FROM blok WHERE yazi_id = ? AND sira %s ? ORDER BY sira %s LIMIT 1" % (op, sira), (b["yazi_id"], b["sira"])).fetchone()
        if k:
            c.execute("UPDATE blok SET sira = ? WHERE id = ?", (k["sira"], bid))
            c.execute("UPDATE blok SET sira = ? WHERE id = ?", (b["sira"], k["id"]))


def satirlardan(yid, satir_idler, kim):
    """Not satırlarını bloga gönder: yazı aynen, dosya / resim Blog\\<yazı>\\ klasörüne kopyalanır (not bozulmaz)."""
    y = al(yid)
    hedef_kl = ayar.KLASOR_BLOG + "/" + y["kisa"]
    os.makedirs(D.tam(hedef_kl), exist_ok=True)
    n = 0
    for sid in satir_idler:
        s = vt.tek("SELECT * FROM satir WHERE id = ? AND silindi IS NULL", int(sid))
        if not s:
            continue
        if s["tur"] == "dosya" and s["dosya"]:
            yeni = D.kopyala(s["dosya"], hedef_kl, kim)
            tur = "resim" if (s["mime"] or "") in D.RESIM else ("video" if (s["mime"] or "").startswith("video/") else "dosya")
            blok_ekle(yid, kim, tur, metin=s["neden"] or "", dosya_=yeni, dosya_ad=s["dosya_ad"], mime=s["mime"], kaynak_satir=s["id"])
        else:
            blok_ekle(yid, kim, "yazi", metin=s["metin"], kaynak_satir=s["id"])
        n += 1
    return n


def yayimla(yid, kim, acik=True):
    with vt.Islem() as c:
        # 2.9.1: «CASE WHEN ?» PostgreSQL'de sayıyı kabul etmiyordu, yazı yayımlanamıyordu
        c.execute("UPDATE yazi SET durum = ?, yayin = COALESCE(yayin, ?), guncelleme = ? WHERE id = ?",
                  ("yayinda" if acik else "taslak", vt.simdi() if acik else None, vt.simdi(), yid))
        vt.gecmis_yaz(c, kim, "yayimla" if acik else "yayindan_kaldir", "yazi:%d" % yid)


def sil(yid, kim):
    with vt.Islem() as c:
        y = c.execute("SELECT * FROM yazi WHERE id = ?", (yid,)).fetchone()
        if not y:
            raise Hata("Yazı bulunamadı.")
        c.execute("UPDATE yazi SET silindi = ?, durum = 'taslak' WHERE id = ?", (vt.simdi(), yid))
        c.execute("INSERT INTO cop (zaman, tur, ad, kayit) VALUES (?, 'yazi', ?, ?)", (vt.simdi(), y["baslik"], json.dumps({"yazi_id": yid})))
        vt.gecmis_yaz(c, kim, "yazi_sil", "yazi:%d" % yid)


def yayindaki_dosya_mi(yol_):
    """Dışarıdan (girişsiz) yalnız YAYINDAKİ yazının blok dosyası açılabilir."""
    return bool(vt.deger("SELECT 1 FROM blok b JOIN yazi y ON y.id = b.yazi_id WHERE b.dosya = ? AND y.durum = 'yayinda' AND y.silindi IS NULL", yol_))


# ------------------------------------------------------------------ herkese açık sayfa (sunucuda çizilir; betik yok)
def _paragraf(m):
    return "".join("<p>%s</p>" % html.escape(p).replace("\n", "<br>") for p in re.split(r"\n\s*\n", m.strip()) if p.strip())


def sayfa(baslik, govde, site_ad):
    return """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><link rel="stylesheet" href="/statik/blog.css"></head><body><header class="b-ust"><a href="/">%s</a></header>
<main class="b-ana">%s</main><footer class="b-alt">%s<a href="/giris" style="float:right;color:inherit;text-decoration:none;opacity:.55">Giriş</a></footer></body></html>""" % (html.escape(baslik), html.escape(site_ad), govde, html.escape(site_ad))


def acik_liste_html(site_ad):
    y = liste(yalniz_yayinda=True)
    if not y:
        return sayfa(site_ad, "<p class='b-bos'>Henüz yayımlanmış yazı yok.</p>", site_ad)
    g = "".join("<article class='b-kart'><a href='/yazi/%s'><h2>%s</h2></a><time>%s</time>%s</article>" % (
        html.escape(x["kisa"]), html.escape(x["baslik"]), html.escape((x["yayin"] or "")[:10]),
        ("<p>%s</p>" % html.escape(x["ozet"])) if x["ozet"] else "") for x in y)
    return sayfa(site_ad, g, site_ad)


def acik_yazi_html(kisa, site_ad):
    y = al(kisa=kisa)
    if y["durum"] != "yayinda":
        raise Hata("Yazı bulunamadı.")
    p = ["<article class='b-yazi'><h1>%s</h1><time>%s</time>" % (html.escape(y["baslik"]), html.escape((y["yayin"] or "")[:10]))]
    for b in y["bloklar"]:
        u = "/acik/dosya?yol=" + html.escape(b["dosya"] or "", quote=True)
        if b["tur"] == "yazi":
            p.append(_paragraf(b["metin"]))
        elif b["tur"] == "resim":
            p.append("<figure><img src='%s' alt='%s' loading='lazy'>%s</figure>" % (u, html.escape(b["dosya_ad"] or ""),
                     ("<figcaption>%s</figcaption>" % html.escape(b["metin"])) if b["metin"] else ""))
        elif b["tur"] == "video":
            p.append("<figure><video src='%s' controls preload='metadata'></video>%s</figure>" % (u, ("<figcaption>%s</figcaption>" % html.escape(b["metin"])) if b["metin"] else ""))
        else:
            p.append("<p class='b-dosya'><a href='%s'>📎 %s</a>%s</p>" % (u, html.escape(b["dosya_ad"] or "dosya"), (" — " + html.escape(b["metin"])) if b["metin"] else ""))
    p.append("</article>")
    return sayfa(y["baslik"], "".join(p), site_ad)
