"""2.7 — Telefondaki notlarla Depo'daki notların eşitlenmesi.

Telefon notları kendi içinde tutar; bağlanınca değiştirdiklerini yollar, Depo'da değişenleri alır.
* Telefon her satırın en son gördüğü hâlini («taban») de yollar. Depo'daki satır o hâldeyse düzeltilir; bu arada Depo'da da değiştiyse
  ikisi de saklanır (telefonunki altına ayrı satır olur). Hiçbir yazı sessizce ezilmez.
* Telefonda silinen satır / not çöpe gider (30 gün); Depo'da sonradan değişmiş satır silinmez.
* Yeni not ve satırın telefondaki kimliği saklanır: cevap yolda kaybolup aynı istek yeniden gelse de iki kez eklenmez.
* Dosya / resim satırlarının kendisine telefondan dokunulmaz; yalnız görülür."""
import hashlib
import io
import json
import os

from . import dosya as D, jarvis as J, notlar as N, vt

EN_COK_SATIR = 5000
YAZI = 60000
METINLI = ("yazi", "ses")      # sesle yazılmış satırın yazısı da telefondan düzeltilir; ses kaydı yerinde kalır


class Hata(Exception):
    pass


def _tablo():
    with vt.Islem() as c:
        c.execute("CREATE TABLE IF NOT EXISTS esitle_kimlik (k TEXT PRIMARY KEY, sid INTEGER NOT NULL, zaman TEXT NOT NULL)")


def _y(v, n=YAZI):
    return str(v or "").replace("\x00", "")[:n]


def _bul(k):
    r = vt.tek("SELECT sid FROM esitle_kimlik WHERE k = ?", k) if k else None
    return r["sid"] if r else 0


def _yaz(k, sid):
    with vt.Islem() as c:
        c.execute("DELETE FROM esitle_kimlik WHERE k = ?", (k,))
        c.execute("INSERT INTO esitle_kimlik (k, sid, zaman) VALUES (?, ?, ?)", (k, sid, vt.simdi()))


def _canlandir(nid):
    """Depo'da silinmiş ama telefonda değiştirilmiş not geri gelir."""
    with vt.Islem() as c:
        c.execute("UPDATE not_ SET silindi = NULL WHERE id = ?", (nid,))
        for r in c.execute("SELECT id, kayit FROM cop WHERE tur = 'not'").fetchall():
            if json.loads(r["kayit"] or "{}").get("not_id") == nid:
                c.execute("DELETE FROM cop WHERE id = ?", (r["id"],))


def _not_isle(g, kim, es):
    k, nid, baslik = _y(g.get("k"), 80), int(g.get("id") or 0), _y(g.get("baslik"), 200).strip()
    nid = nid or _bul(k)
    n = vt.tek("SELECT * FROM not_ WHERE id = ?", nid) if nid else None
    if g.get("silindi"):
        if n and not n["silindi"]:
            N.not_sil(nid, kim)
        return
    if not n:
        nid = N.not_olustur(baslik, kim)
        _yaz(k, nid)
        n = vt.tek("SELECT * FROM not_ WHERE id = ?", nid)
    es[k] = nid
    if n["silindi"]:
        _canlandir(nid)
    if baslik and "taban_baslik" in g and baslik != n["baslik"] and _y(g.get("taban_baslik"), 200).strip() != baslik:
        N.not_guncelle(nid, kim, baslik=baslik)      # ad iki yerde de değiştiyse son yazan (telefon) geçer; eskisi geçmişte durur
    if "sabit" in g and bool(g["sabit"]) != bool(n["sabit"]):
        N.not_guncelle(nid, kim, sabit=bool(g["sabit"]))
    once = 0
    for s in list(g.get("satirlar") or [])[:EN_COK_SATIR]:
        sk, sid = _y(s.get("k"), 80), int(s.get("id") or 0)
        sid = sid or _bul(sk)
        r = vt.tek("SELECT * FROM satir WHERE id = ? AND not_id = ?", sid, nid) if sid else None
        metin, bicim, tamam = _y(s.get("metin")), s.get("bicim") if s.get("bicim") in N.BICIMLER else "p", bool(s.get("tamam"))
        if r and not r["silindi"]:
            if r["tur"] not in METINLI or not s.get("d"):
                once = sid
                continue
            if r["metin"] == _y(s.get("taban")) or r["metin"] == metin or "taban" not in s:
                N.satir_guncelle(sid, kim, metin=metin, bicim=bicim, tamam=tamam)
                once = sid
                continue
            once = sid      # iki yerde de değişmiş: Depo'daki kalır, telefonunki altına eklenir
        elif r and not s.get("d"):
            continue      # Depo'da silinmiş, telefonda dokunulmamış
        elif not r and sid and not s.get("d"):
            continue
        y = N.satir_ekle(nid, kim, "yazi", metin, "", once or None, bicim=bicim)
        if not once:
            N.satir_tasi(y, kim, en_uste=True)
        if tamam:
            N.satir_guncelle(y, kim, tamam=True)
        _yaz(sk, y)
        es[sk] = y
        once = y
    for s in list(g.get("silinen") or [])[:EN_COK_SATIR]:
        r = vt.tek("SELECT * FROM satir WHERE id = ? AND not_id = ? AND silindi IS NULL", int(s.get("id") or 0), nid)
        if r and (s.get("dosya") is True and r["tur"] == "dosya" or r["tur"] in METINLI and r["metin"] == _y(s.get("taban"))):
            N.satir_sil(r["id"], kim)


ALAN = ("id", "tur", "metin", "neden", "bicim", "tamam", "dosya_ad", "boyut", "mime")


def _hepsi():
    st = {}
    for s in vt.oku("SELECT id, not_id, tur, metin, neden, bicim, tamam, dosya_ad, boyut, mime FROM satir WHERE silindi IS NULL ORDER BY not_id, sira, id"):
        st.setdefault(s["not_id"], []).append({a: s[a] for a in ALAN if s[a] not in (None, "", 0)})
    for n in vt.oku("SELECT id, baslik, sabit, olusturma, guncelleme FROM not_ WHERE silindi IS NULL ORDER BY id"):
        n = dict(n, satirlar=st.get(n["id"], []))
        n["iz"] = hashlib.sha1(json.dumps([n["baslik"], n["sabit"], n["satirlar"]], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
        yield n


@J._ana
def esitle(g, kim):
    """g: {notlar: [değişenler], bilinen: {id: iz}} → {eslesme, notlar: [Depo'da değişmiş olanlar], idler, hatalar}"""
    _tablo()
    es, hata = {}, []
    for n in list(g.get("notlar") or [])[:500]:
        try:
            _not_isle(n, kim, es)
        except (N.Hata, D.Hata, ValueError, TypeError, AttributeError, OSError) as h:
            hata.append({"k": _y(n.get("k") if isinstance(n, dict) else "", 80), "hata": str(h)[:200]})
    b = g.get("bilinen") if isinstance(g.get("bilinen"), dict) else {}
    idler, l = [], []
    for n in _hepsi():
        idler.append(n["id"])
        if b.get(str(n["id"])) != n["iz"]:
            l.append(n)
    return {"eslesme": es, "notlar": l, "idler": idler, "hatalar": hata}


@J._ana
def ek(nid, k, ad, veri, kim):
    """Telefonda nota eklenen resim ya da PDF: notun klasörüne konur, notun sonuna satır olur. Aynı kimlik iki kez gelirse iki kez eklenmez."""
    _tablo()
    k, nid = _y(k, 80), int(nid or 0)
    pdf = veri.startswith(b"%PDF")
    if not k or not (pdf or veri.startswith(b"\xff\xd8\xff")):
        raise Hata("Dosya anlaşılmadı.")
    sid = _bul(k)
    if sid and vt.tek("SELECT 1 FROM satir WHERE id = ?", sid):
        return sid
    n = vt.tek("SELECT * FROM not_ WHERE id = ? AND silindi IS NULL", nid)
    if not n:
        raise Hata("Not bulunamadı.")
    kl = D.tam(n["klasor"])
    os.makedirs(kl, exist_ok=True)
    ad = D.temiz_ad(_y(ad, 80).strip() or ("Belge.pdf" if pdf else "Fotoğraf.jpg"))
    p = os.path.join(kl, D.bos_ad(kl, N.not_dosya_adi(ad)))
    with open(p + ".yaz", "wb") as f:
        f.write(veri)
        f.flush()
        os.fsync(f.fileno())
    os.replace(p + ".yaz", p)
    son = vt.tek("SELECT id FROM satir WHERE not_id = ? AND silindi IS NULL ORDER BY sira DESC, id DESC LIMIT 1", nid)
    sid = N.satir_ekle(nid, kim, "dosya", "", "", son["id"] if son else None, D.rel(p), ad, len(veri), "application/pdf" if pdf else "image/jpeg")
    _yaz(k, sid)
    return sid


TABLO_KLASOR = "Dosyalar/Tablolar"


@J._ana
def tablo(k, ad, veri, kim):
    """Telefondaki tablonun Excel kopyası. Bizim yazdığımız dosya yenilenir; o dosya bilgisayarda değiştirildiyse ona dokunulmaz, yanına ayrı kopya konur."""
    k, ad = _y(k, 80), D.temiz_ad(_y(ad, 80).strip() or "Tablo")
    if not k or not veri.startswith(b"PK"):
        raise Hata("Tablo anlaşılmadı.")
    with vt.Islem() as c:
        c.execute("CREATE TABLE IF NOT EXISTS esitle_tablo (k TEXT PRIMARY KEY, ad TEXT NOT NULL, yol TEXT NOT NULL, iz TEXT NOT NULL, zaman TEXT NOT NULL)")
    iz = hashlib.sha256(veri).hexdigest()
    r = vt.tek("SELECT * FROM esitle_tablo WHERE k = ?", k)
    kl = D.tam(TABLO_KLASOR)
    os.makedirs(kl, exist_ok=True)
    yol, p = "", ""
    if r:
        p = D.tam(r["yol"])
        if os.path.isfile(p):
            with open(p, "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() == r["iz"]:
                    yol = r["yol"]
    yeni = ad + ".xlsx"
    if yol and r["ad"] != ad:      # telefonda adı değişti: bizim dosyamız yeni adı alır
        h = os.path.join(os.path.dirname(p), D.bos_ad(os.path.dirname(p), yeni))
        os.replace(p, h)
        p, yol = h, D.rel(h)
    if not yol:
        p = os.path.join(kl, D.bos_ad(kl, yeni))
        yol = D.rel(p)
    g = p + ".yaz"
    with open(g, "wb") as f:
        f.write(veri)
        f.flush()
        os.fsync(f.fileno())
    os.replace(g, p)
    with vt.Islem() as c:
        c.execute("DELETE FROM esitle_tablo WHERE k = ?", (k,))
        c.execute("INSERT INTO esitle_tablo (k, ad, yol, iz, zaman) VALUES (?, ?, ?, ?, ?)", (k, ad, yol, iz, vt.simdi()))
    return yol


@J._ana
def resim(sid, en=1200):
    """Not içindeki resmin telefona göre küçültülmüşü (JPEG)."""
    s = vt.tek("SELECT * FROM satir WHERE id = ? AND silindi IS NULL", int(sid))
    if not s or not s["dosya"] or not (s["mime"] or "").startswith("image/"):
        raise Hata("Resim bulunamadı.")
    p = D.tam(s["dosya"])
    if not os.path.isfile(p) or os.path.getsize(p) > 60 << 20:
        raise Hata("Resim açılamadı.")
    from PIL import Image, ImageOps
    try:
        with Image.open(p) as im:
            im = ImageOps.exif_transpose(im)
            im.thumbnail((max(200, min(int(en), 2000)),) * 2)
            if im.mode != "RGB":
                a = im.convert("RGBA")
                im = Image.new("RGB", a.size, "white")
                im.paste(a, mask=a.split()[3])
            b = io.BytesIO()
            im.save(b, "JPEG", quality=84)
            return b.getvalue()
    except (OSError, ValueError) as h:
        raise Hata("Resim açılamadı.") from h
