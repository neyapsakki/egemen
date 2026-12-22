"""2.3 — Fiş / fatura hafızası: fotoğrafı çekilir, tutar, tarih, satıcı ve kalemler OKUNUR (OCR), Depo'da saklanır; sonra sorulur («una bu ay ne verdim?»).

* Bu bilgisayarda, işlemcide, internetsiz okunur (RapidOCR); Asıl bilgisayar kapalıyken de çalışır. Yapay zekâ tahmini yok: her rakam fotoğraftan gelir.
* Sağlama: kalemlerin toplamı (gerekirse KDV ile) genel toplama eşit mi? Değilse fiş «bakın» diye işaretlenir; kullanıcı düzeltir.
* Her kullanıcının fişleri kendi veritabanında ve kendi klasöründedir. Silinen fiş 30 gün geri alınabilir."""
import datetime
import json
import os
import re
import threading
import time

from . import ayar, vt

SEMA = """
CREATE TABLE IF NOT EXISTS fis (id INTEGER PRIMARY KEY, dosya TEXT NOT NULL, durum TEXT NOT NULL, satici TEXT NOT NULL DEFAULT '', tarih TEXT, toplam INTEGER, kdv INTEGER, neden TEXT NOT NULL DEFAULT '',
  metin TEXT NOT NULL DEFAULT '', elle INTEGER NOT NULL DEFAULT 0, olusturma TEXT NOT NULL, silindi TEXT);
CREATE TABLE IF NOT EXISTS fis_kalem (id INTEGER PRIMARY KEY, fis_id INTEGER NOT NULL, sira INTEGER NOT NULL, ad TEXT NOT NULL, miktar TEXT, fiyat INTEGER, tutar INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS fis_kalem_fis ON fis_kalem(fis_id, sira);
"""
_TABLO, _OCR, _KILIT = set(), {}, threading.Lock()
TUR = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
SINIR = 25 * 1024 * 1024
PARA = re.compile(r"(?<![\w.,])[*₺]?\s?(-?\d{1,3}(?:[. ]\d{3})+[.,]\d{2}|-?\d+[.,]\d{2})\s*(?:TL|₺|%?[A-Z])?(?![\d.,]|\s*[xX×])")
TARIH = re.compile(r"(?<!\d)([0-3]?\d)\s?[./-]\s?([01]?\d)\s?[./-]\s?(20\d{2}|\d{2})(?!\d)")
GENEL = re.compile(r"genel\s*toplam|öden(?:ecek|mesi)|odenecek|vergiler\s*dahil|toplam\s*tutar|genel\s*top")
TOPLAM = re.compile(r"^\W*(?:top(?:lam)?|tutar)\b|\btoplam\b")
ARA = re.compile(r"ara\s*top|matrah|mal\s*hizmet|hariç|kdv|indirim|iskonto|adet|vergi")
KDV = re.compile(r"kdv|k\.d\.v|topkdv|top\.? ?kdv")
SON = re.compile(r"nakit|kredi|kart|para\s*üst|paraüst|ödeme|banka|eku|z\s*no|mersis|iban|teslim|imza|bakiye|onay|taksit")
ATLA = re.compile(r"fatura\s*no|fiş\s*no|fis\s*no|tarih|saat|vergi\s*(?:no|dairesi)|v\.?d|tel\b|telefon|adres|^ürün|^açıklama|^mal\b|miktar|birim|sicil|ettn|senaryo|müşteri|sayın|plaka")


class Hata(Exception):
    pass


def tablolar():
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


def kurulu():
    import importlib.util
    return bool(importlib.util.find_spec("rapidocr"))


def klasor():
    u = vt.uye()
    return ayar.yol(ayar.KLASOR_SISTEM, "fis", "u%d" % u["id"] if u else "ana")


def kucuk(t):
    return str(t or "").replace("I", "ı").replace("İ", "i").lower()


def kurus(s):
    """«1.250,50», «1250.50», «1 250,50» → kuruş."""
    s = re.sub(r"\s", "", str(s))
    m = re.fullmatch(r"(-?)(\d[\d.,]*?)(?:[.,](\d{2}))?", s)
    if not m:
        raise ValueError(s)
    return (-1 if m[1] else 1) * (int(re.sub(r"\D", "", m[2])) * 100 + int(m[3] or 0))


def para(k):
    if k is None:
        return "?"
    s = "%d" % (abs(k) // 100)
    s = re.sub(r"(?<=\d)(?=(\d{3})+$)", ".", s)
    return "%s%s,%02d TL" % ("-" if k < 0 else "", s, abs(k) % 100)


# ------------------------------------------------------------------ okuma
def satirlar(kutular):
    """[(kutu 4 nokta, yazı, güven)] → eğikliği düzeltilmiş satırlar: [[(x, yazı), …], …]"""
    import math
    e, top = 0.0, 0.0
    for k, _, _ in kutular:      # eğiklik: uzun yazıların alt kenarından
        dx, dy = float(k[1][0] - k[0][0]), float(k[1][1] - k[0][1])
        if dx > 40 and abs(dy) < dx * .3:
            e += dy
            top += dx
    e = e / top if top else 0.0
    P = []
    for k, t, g in kutular:
        xo, yo = sum(float(p[0]) for p in k) / 4, sum(float(p[1]) for p in k) / 4
        h = math.dist([float(v) for v in k[0]], [float(v) for v in k[3]])
        P.append((yo - e * xo, float(k[0][0]), h, t.strip(), g))
    P.sort()
    L = []
    for y, x, h, t, g in P:
        if not t or g < .5:
            continue
        if L and abs(y - L[-1]["y"]) < .5 * min(h, L[-1]["h"]):
            s = L[-1]
            s["o"].append((x, t))
            s["y"] += (y - s["y"]) / len(s["o"])
        else:
            L.append({"y": y, "h": h, "o": [(x, t)]})
    return [sorted(s["o"]) for s in L]


def coz(L):
    """Satırlardan fiş bilgisi. Hiçbir rakam üretilmez; hepsi yazıdan alınır."""
    M = [" ".join(t for _, t in s) for s in L]
    K = [kucuk(m) for m in M]
    PR = [[kurus(x) for _, t in s for x in PARA.findall(t)] for s in L]      # kutu kutu: «40» ile «850,00» birleşip 40.850,00 olmasın
    DUZ = ["  ".join(PARA.sub(" ", t) for _, t in s) for s in L]
    tarih = None
    for i in sorted(range(len(M)), key=lambda i: "tarih" not in K[i]):
        m = TARIH.search(M[i])
        if m:
            y = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
            try:
                d = datetime.date(y, int(m[2]), int(m[1]))
            except ValueError:
                continue
            if datetime.date(2015, 1, 1) <= d <= datetime.date.today() + datetime.timedelta(days=2):
                tarih = d.isoformat()
                break
    def tut(i):      # tutar satırın kendisinde ya da (dar fişte) hemen altında
        return PR[i][-1] if PR[i] else (PR[i + 1][-1] if i + 1 < len(M) and PR[i + 1] and re.fullmatch(r"[\W\d]*(?:TL|₺)?\W*", M[i + 1]) else None)
    genel = [(i, tut(i)) for i in range(len(M)) if GENEL.search(K[i]) and not re.search(r"hariç|kdv\s*(?:top|tut)", K[i])]
    top = [(i, tut(i)) for i in range(len(M)) if TOPLAM.search(K[i]) and not ARA.search(K[i])]
    genel, top = [x for x in genel if x[1]], [x for x in top if x[1]]
    toplam = (genel or top or [(None, None)])[-1]
    kdv = [tut(i) for i in range(len(M)) if KDV.search(K[i]) and not GENEL.search(K[i]) and not re.search(r"hariç|dahil", K[i])]
    kdv = [x for x in kdv if x is not None]
    son = min([i for i in range(len(M)) if (GENEL.search(K[i]) or TOPLAM.search(K[i]) or re.search(r"ara\s*top", K[i])) and tut(i)] or [len(M)])
    kalem, atla = [], set()
    # «2 X 8,75» satırı: üstteki ya da alttaki kalemin adedi; çarpımı o kalemin tutarını veriyorsa ona aittir
    carp = {}
    for i in range(min(son + 1, len(M))):
        m = re.search(r"(?<![\w.,])(\d+(?:[.,]\d{1,3})?)\s*(?:kg|lt|l|adet|ad|gr)?\s*[xX×*]\s*[*₺]?\s*(\d{1,3}(?:[.]\d{3})*[.,]\d{2}|\d+[.,]\d{2})(?![\d])", M[i], re.I)
        if m:
            carp[i] = (m[1], kurus(m[2]), round(float(m[1].replace(",", ".")) * kurus(m[2])))
            if len(re.findall(r"[^\W\d_]", re.sub(r"(?i)\b(kg|lt|l|adet|ad|gr|x)\b", " ", M[i][:m.start()] + " " + M[i][m.end():]))) < 3:
                atla.add(i)
    for i in range(son):
        p = PR[i]
        if i in carp and i not in atla:      # ad ve «adet x fiyat» aynı satırda; tutar aynı satırın sonunda ya da hemen altında
            q, f, t = carp[i]
            if (len(p) > 1 and abs(p[-1] - t) <= 2) or (i + 1 < len(M) and PR[i + 1] and abs(PR[i + 1][-1] - t) <= 2 and len(re.findall(r"[^\W\d_]", DUZ[i + 1])) < 3):
                ad = re.split(r"(?<![\w.,])\d+(?:[.,]\d{1,3})?\s*(?:kg|lt|l|adet|ad|gr)?\s*[xX×*]", M[i], maxsplit=1, flags=re.I)[0].strip(" .,:;-*")
                kalem.append({"ad": ad[:120], "miktar": q, "fiyat": f, "tutar": p[-1] if len(p) > 1 and abs(p[-1] - t) <= 2 else PR[i + 1][-1]})
                atla.add(i + 1)
                continue
        if i in atla:
            continue
        if not p or KDV.search(K[i]) or SON.search(K[i]) or (ATLA.search(K[i]) and len(p) < 2) or TARIH.search(M[i]):
            continue
        ad = re.sub(r"%\s?\d{1,2}\b", " ", DUZ[i])
        mk = re.search(r"(?:^|\s{2,})(\d+(?:[.,]\d{1,3})?)\s*(?:adet|ad|kg|lt|x|X|×|\*)?\s*$", ad.rstrip()) if len(p) > 1 else None
        miktar = mk[1] if mk else ""
        if mk:
            ad = ad.rstrip()[:mk.start()]
        for j in (i - 1, i + 1):
            if not mk and j in carp and j in atla and abs(carp[j][2] - p[-1]) <= 2:
                miktar, p = carp[j][0], [carp[j][1], p[-1]]
                break
        ad = re.sub(r"%\s?\d{1,2}\b|[*₺]|\bTL\b", " ", ad)
        ad = re.sub(r"\s{2,}", " ", ad).strip(" .,:;-*xX×")
        if len(re.findall(r"[^\W\d_]", ad)) < 2:      # adı üst satırda olan fişler: «2 x 12,50» altında / üstünde
            if i and not PR[i - 1] and len(re.findall(r"[^\W\d_]", M[i - 1])) >= 3 and not ATLA.search(K[i - 1]):
                ad = M[i - 1].strip()
            else:
                continue
        kalem.append({"ad": ad[:120], "miktar": miktar, "fiyat": p[-2] if len(p) > 1 else None, "tutar": p[-1]})
    M0 = [m.replace("A.$.", "A.Ş.").replace("SANAYI", "SANAYİ") for m in M]
    satici = next((m.strip(" *-") for m, k in zip(M0[:6], K[:6]) if len(re.findall(r"[^\W\d_]", m)) >= 4 and not ATLA.search(k) and not re.search(r"^e-?(arşiv|fatura)|^fatura|bilgi fişi|hoş ?geldiniz|teşekkür|irsaliye|^fiş", k)), "")
    neden = []
    t, s, kd = toplam[1], sum(x["tutar"] for x in kalem), sum(kdv[-1:])
    if t is None:
        neden.append("genel toplam okunamadı")
    if not tarih:
        neden.append("tarih okunamadı")
    if t is not None:
        if not kalem:
            neden.append("kalemler okunamadı; yalnız toplam var")
        elif not any(abs(x - t) <= 1 for x in (s, s + kd, s + sum(set(kdv)))):
            neden.append("kalemlerin toplamı (%s) fiş toplamını (%s) tutmuyor" % (para(s), para(t)))
    return {"satici": satici[:120], "tarih": tarih, "toplam": t, "kdv": kd or None, "kalemler": kalem, "neden": "; ".join(neden), "metin": "\n".join(M)}


def _hazir_resim(yol_):
    """Telefon fotoğrafı: yön bilgisi uygulanır, en uzun kenar 2200 piksele iner."""
    import numpy as np
    from PIL import Image, ImageOps
    if os.path.splitext(yol_)[1].lower() in (".heic", ".heif"):
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
        except ImportError:
            raise Hata("Bu iPhone fotoğraf biçimi (HEIC) açılamadı; JPG olarak çekin.") from None
    with Image.open(yol_) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((2200, 2200))
        return np.asarray(im)[:, :, ::-1]


def oku(yol_):
    if not kurulu():
        raise Hata("Fiş okuma parçası kurulu değil. Sunucu'da EGEMEN-KUR.cmd bir kez daha çalıştırılınca kurulur.")
    im = _hazir_resim(yol_)
    with _KILIT:      # aynı anda tek fiş: Sunucu'da fırın programı yavaşlamasın
        if "e" not in _OCR:
            import logging
            from rapidocr import RapidOCR
            logging.getLogger("RapidOCR").setLevel(logging.WARNING)
            _OCR["e"] = RapidOCR(params={"EngineConfig.onnxruntime.intra_op_num_threads": 2})
        _OCR["son"] = time.time()
        r = _OCR["e"](im)
    if not getattr(r, "txts", None):
        return {"satici": "", "tarih": None, "toplam": None, "kdv": None, "kalemler": [], "neden": "fotoğrafta yazı bulunamadı", "metin": ""}
    return coz(satirlar(list(zip(r.boxes, r.txts, r.scores))))


def bosalt():
    """10 dk kullanılmazsa okuyucu bellekten çıkar (~300 MB)."""
    with _KILIT:
        if "e" in _OCR and time.time() - _OCR.get("son", 0) > 600:
            _OCR.pop("e")


def kendini_dene():
    """Kurulum denetimi: çizilen örnek fiş doğru okunuyor mu?"""
    import tempfile
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (900, 620), "white")
    c = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("arial.ttf" if ayar.WINDOWS else "DejaVuSans.ttf", 34)
    except OSError:
        f = ImageFont.load_default(34)
    for y, (a, b) in enumerate((("ORNEK MARKET", ""), ("Tarih: 05.11.2026", ""), ("EKMEK", "12,50"), ("UN 5 KG", "1.238,00"), ("TOPLAM", "1.250,50"))):
        c.text((60, 40 + y * 105), a, fill="black", font=f)
        c.text((640, 40 + y * 105), b, fill="black", font=f)
    with tempfile.TemporaryDirectory() as g:
        p = os.path.join(g, "f.png")
        im.save(p)
        r = oku(p)
    return r["toplam"] == 125050 and r["tarih"] == "2026-11-05" and [k["tutar"] for k in r["kalemler"]] == [1250, 123800] and not r["neden"]


# ------------------------------------------------------------------ kayıt
def ekle(ad, veri, kim):
    tablolar()
    u = os.path.splitext(str(ad or ""))[1].lower() or ".jpg"
    if u not in TUR:
        raise Hata("Yalnız fotoğraf eklenir (jpg, png, webp, heic).")
    if not veri or len(veri) > SINIR:
        raise Hata("Fotoğraf boş ya da çok büyük (en çok 25 MB).")
    kl = klasor()
    os.makedirs(kl, exist_ok=True)
    with vt.Islem() as c:
        c.execute("INSERT INTO fis (dosya, durum, olusturma) VALUES ('', 'okunuyor', ?)", (vt.simdi(),))
        fid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        dosya = "%s-%d%s" % (time.strftime("%Y%m%d"), fid, u)
        with open(os.path.join(kl, dosya + ".yeni"), "wb") as f:
            f.write(veri)
        os.replace(os.path.join(kl, dosya + ".yeni"), os.path.join(kl, dosya))
        c.execute("UPDATE fis SET dosya = ? WHERE id = ?", (dosya, fid))
        vt.gecmis_yaz(c, kim, "fis_ekle", "fis:%d" % fid)
    return fid


def isle(fid):
    """Fotoğrafı okur, sonucu yazar (arka planda)."""
    x = _al(fid)
    try:
        r = oku(yol(fid))
    except Hata as h:
        r = {"satici": "", "tarih": None, "toplam": None, "kdv": None, "kalemler": [], "neden": str(h), "metin": ""}
    except Exception:      # noqa: BLE001 — bozuk fotoğraf
        r = {"satici": "", "tarih": None, "toplam": None, "kdv": None, "kalemler": [], "neden": "fotoğraf açılamadı; yeniden çekin", "metin": ""}
    if x["elle"]:
        return
    with vt.Islem() as c:
        c.execute("UPDATE fis SET durum = ?, satici = ?, tarih = ?, toplam = ?, kdv = ?, neden = ?, metin = ? WHERE id = ?",
                  ("bak" if r["neden"] else "tamam", r["satici"], r["tarih"], r["toplam"], r["kdv"], r["neden"], r["metin"][:20000], int(fid)))
        _kalem_yaz(c, fid, r["kalemler"])


def _kalem_yaz(c, fid, kalemler):
    c.execute("DELETE FROM fis_kalem WHERE fis_id = ?", (int(fid),))
    for i, k in enumerate(kalemler[:200]):
        c.execute("INSERT INTO fis_kalem (fis_id, sira, ad, miktar, fiyat, tutar) VALUES (?, ?, ?, ?, ?, ?)", (int(fid), i, k["ad"], str(k.get("miktar") or "")[:20], k.get("fiyat"), k["tutar"]))


def _al(fid):
    tablolar()
    x = vt.tek("SELECT * FROM fis WHERE id = ?", int(fid))
    if not x:
        raise Hata("Fiş bulunamadı.")
    return x


def yol(fid):
    p = os.path.join(klasor(), os.path.basename(_al(fid)["dosya"]))
    if not os.path.isfile(p):
        raise Hata("Fişin fotoğrafı bulunamadı.")
    return p


def al(fid):
    x = _al(fid)
    x["kalemler"] = vt.oku("SELECT ad, miktar, fiyat, tutar FROM fis_kalem WHERE fis_id = ? ORDER BY sira", int(fid))
    return x


def liste(ara="", sinir=200):
    tablolar()
    l = vt.oku("SELECT id, durum, satici, tarih, toplam, neden, olusturma FROM fis WHERE silindi IS NULL ORDER BY COALESCE(tarih, substr(olusturma, 1, 10)) DESC, id DESC LIMIT ?", int(sinir))
    if ara.strip():
        k = kucuk(ara).split()
        ek = {}
        for r in vt.oku("SELECT fis_id, ad FROM fis_kalem"):
            ek.setdefault(r["fis_id"], []).append(r["ad"])
        l = [x for x in l if all(w in kucuk(x["satici"] + " " + " ".join(ek.get(x["id"], []))) for w in k)]
    return l


def duzelt(fid, g, kim):
    """Kullanıcının elle düzeltmesi: satıcı, tarih, toplam, kalemler. Sağlama yeniden yapılır; tutmasa da kullanıcının dediği kalır."""
    x = al(fid)
    try:
        toplam = kurus(g["toplam"]) if g.get("toplam") not in (None, "") else None
        kalem = [{"ad": str(k.get("ad") or "").strip()[:120], "miktar": k.get("miktar"), "fiyat": kurus(k["fiyat"]) if k.get("fiyat") not in (None, "") else None, "tutar": kurus(k["tutar"])}
                 for k in g.get("kalemler") or [] if str(k.get("ad") or "").strip()]
    except (ValueError, KeyError, TypeError):
        raise Hata("Tutarlar «1.250,50» gibi yazılmalı.") from None
    t = str(g.get("tarih") or "") or None
    if t:
        try:
            datetime.date.fromisoformat(t)
        except ValueError:
            raise Hata("Tarih geçersiz.") from None
    with vt.Islem() as c:
        c.execute("UPDATE fis SET satici = ?, tarih = ?, toplam = ?, durum = 'tamam', neden = '', elle = 1 WHERE id = ?", (str(g.get("satici") or "")[:120], t, toplam, int(fid)))
        _kalem_yaz(c, fid, kalem)
        vt.gecmis_yaz(c, kim, "fis_duzelt", "fis:%d" % int(fid), {k: x[k] for k in ("satici", "tarih", "toplam", "kalemler")})


def sil(fid, kim, geri=False):
    _al(fid)
    with vt.Islem() as c:
        c.execute("UPDATE fis SET silindi = ? WHERE id = ?", (None if geri else vt.simdi(), int(fid)))
        vt.gecmis_yaz(c, kim, "fis_geri" if geri else "fis_sil", "fis:%d" % int(fid))


def temizle():
    """30 günden eski silinmiş fişler fotoğrafıyla birlikte kalkar."""
    tablolar()
    e = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 30 * 86400))
    for x in vt.oku("SELECT id, dosya FROM fis WHERE silindi IS NOT NULL AND silindi < ?", e):
        try:
            os.remove(os.path.join(klasor(), os.path.basename(x["dosya"])))
        except OSError:
            pass
        with vt.Islem() as c:
            c.execute("DELETE FROM fis_kalem WHERE fis_id = ?", (x["id"],))
            c.execute("DELETE FROM fis WHERE id = ?", (x["id"],))


# ------------------------------------------------------------------ soru: «una bu ay ne verdim?»
AYLAR = "ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split()
_SORU = re.compile(r"(?:ne kadar|kaç\s*(?:lira|para|tl)|ne)\s*(?:para\s*)?(?:verdi[mk]|öde(?:di[mk]|miş\w*)|harcadı[mk]|gitti|tuttu|aldı[mk]|vermişi[mz]|harcamışı[mz])\b|\btoplam\w*\s+(?:gider|harcama)\w*\s*(?:ne|kaç)")
_DUR = set("bu geçen ay ayda ayın hafta haftada yıl yılda gün bugün dün ne kadar kaç lira para tl için bana toplam toplamda ben biz şu son içinde fişlerde fişlere göre fiş ve ile ki acaba söyle egemen gider harcama".split()) | set(AYLAR)


def donem(t, gun=None):
    """Sorudaki dönem → (başlangıç, bitiş, adı)."""
    g = gun or datetime.date.today()
    ayb = g.replace(day=1)
    if "geçen ay" in t:
        s = ayb - datetime.timedelta(days=1)
        return s.replace(day=1), s, "geçen ay"
    if re.search(r"\bbu yıl", t):
        return g.replace(month=1, day=1), g, "bu yıl"
    if "geçen yıl" in t:
        return datetime.date(g.year - 1, 1, 1), datetime.date(g.year - 1, 12, 31), "geçen yıl"
    if "geçen hafta" in t:
        b = g - datetime.timedelta(days=g.weekday() + 7)
        return b, b + datetime.timedelta(days=6), "geçen hafta"
    if "bu hafta" in t:
        return g - datetime.timedelta(days=g.weekday()), g, "bu hafta"
    if "bugün" in t:
        return g, g, "bugün"
    if re.search(r"\bdün\b", t):
        d = g - datetime.timedelta(days=1)
        return d, d, "dün"
    m = re.search(r"son (\d{1,3}) gün", t)
    if m:
        return g - datetime.timedelta(days=int(m[1])), g, "son %s gün" % m[1]
    for i, a in enumerate(AYLAR, 1):
        if re.search(r"\b" + a, t):
            y = g.year if i <= g.month else g.year - 1
            b = datetime.date(y, i, 1)
            return b, (datetime.date(y + i // 12, i % 12 + 1, 1) - datetime.timedelta(days=1)), "%s %d" % (a, y)
    if re.search(r"\bbu ay", t):
        return ayb, g, "bu ay"
    return datetime.date(2000, 1, 1), g, "bütün fişlerde"


def soru_mu(metin):
    """Fiş sorusuysa aranan söz ('' = hepsi), değilse None."""
    t = kucuk(metin).strip(" ?.!")
    if not _SORU.search(t):
        return None
    t = re.sub(r"son \d+ gün\w*", " ", _SORU.sub(" ", t))
    k = [w for w in re.findall(r"[a-zçğıöşü]{2,}", t) if w not in _DUR and not any(w.startswith(a) for a in AYLAR)]
    return " ".join(k) if len(k) <= 3 else None


def _kokleri(w):
    """«una» → {una, un}; «elektriğe» → elektrik…"""
    s = {w}
    for e in ("lara", "lere", "larına", "lerine", "sına", "sine", "ına", "ine", "una", "üne", "ya", "ye", "na", "ne", "a", "e", "dan", "den", "tan", "ten", "ı", "i", "u", "ü"):
        if w.endswith(e) and len(w) - len(e) >= 2:
            s.add(w[:-len(e)])
    for x in list(s):
        if x[-1] in "ğbcd":
            s.add(x[:-1] + {"ğ": "k", "b": "p", "c": "ç", "d": "t"}[x[-1]])
    return s


def _gecer(soz, ad):
    A = re.findall(r"[a-zçğıöşü]+", kucuk(ad))
    return all(any(a == k or (len(k) >= 3 and a.startswith(k)) or (len(k) == 2 and a in (k, k + "u", k + "ü", k + "ı", k + "i")) for a in A for k in _kokleri(w)) for w in soz.split())


def cevapla(metin, gun=None):
    """{"cevap", "fisler"} ya da None (fiş sorusu değil / hiç fiş yok)."""
    soz = soru_mu(metin)
    if soz is None:
        return None
    tablolar()
    b, s, ad = donem(kucuk(metin), gun)
    F = vt.oku("SELECT id, satici, tarih, toplam, durum, olusturma FROM fis WHERE silindi IS NULL AND durum <> 'okunuyor'")
    if not F:
        return None
    F = [f for f in F if b.isoformat() <= (f["tarih"] or f["olusturma"][:10]) <= s.isoformat()]
    top, bul, bak, haric = 0, [], 0, False
    for f in F:
        k = [x for x in vt.oku("SELECT ad, tutar FROM fis_kalem WHERE fis_id = ?", f["id"]) if _gecer(soz, x["ad"])] if soz else []
        if not k:      # önce kalemlerde (un, motorin), yoksa satıcıda (Migros) aranır
            if soz and not _gecer(soz, f["satici"]):
                continue
            if f["toplam"] is None:
                bak += 1
                continue
            t = f["toplam"]
        else:
            t = sum(x["tutar"] for x in k)
            tum = vt.deger("SELECT SUM(tutar) FROM fis_kalem WHERE fis_id = ?", f["id"]) or 0
            haric = haric or bool(f["toplam"] and f["toplam"] - tum > 1)
        top += t
        bul.append(dict(id=f["id"], satici=f["satici"], tarih=f["tarih"], tutar=t))
        bak += f["durum"] == "bak"
    kim = ("«%s» için " % soz) if soz else ""
    if not bul:
        return {"cevap": "%s fişlerinizde %skayıt yok." % (ad[0].upper().replace("I", "I") + ad[1:], kim), "fisler": []}
    bas = "%s %s%s%s, %d fişten." % (ad[0].upper() + ad[1:], kim, para(top), " (KDV hariç kalem toplamı)" if haric else "", len(bul))
    if bak:
        bas += " Bunların %d'i tam okunamadı, bir bakın." % bak
    return {"cevap": bas, "fisler": sorted(bul, key=lambda x: x["tarih"] or "", reverse=True)[:12]}


def ozet_json(x):
    return json.dumps(x, ensure_ascii=False)
