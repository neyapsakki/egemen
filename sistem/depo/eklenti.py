"""1.8.5 — «Bilgin Kaydet» (Firefox / Android eklentisi) için Depo tarafı (işletme sahibi 19.12.2026 13:56 kararı, 20.12.2026 «başla»).

* Eklenti, Depo'ya bir kez «bağlanır»: girişli telefonda /eklenti-bagla sayfasında iki dokunuşla onay → o cihaza özel bir anahtar
  (oturum tablosunda, «Bilgin Kaydet» adıyla) üretilir. Ayarlar → Cihazlar'dan her zaman kaldırılabilir.
* Anahtar YALNIZ /api/eklenti/* yollarında geçer (notları listeleme, not açma, nota kaydetme). Dosyalara, ayarlara, kullanıcılara erişemez.
* Kayıt: sayfadan seçilen parçalar (paragraf / başlık / madde / resim) seçildikleri sırayla nota eklenir; en altta «kaynak» satırı
  (sayfanın adı + adresi + saat) durur. Aynı nota aynı anda iki kayıt gelirse karışmaz (not başına kilit); bir parça hatalıysa
  hiçbiri yazılmaz (önce hepsi denetlenir, yazılırken hata olursa yazılanlar geri alınır)."""
import base64
import os
import re
import threading

from . import dosya as D, notlar as N, vt

EKLENTI_KIMLIK = "bilgin-kaydet@bilgin.biz.tr"
YOLLAR = ("/api/eklenti/durum", "/api/eklenti/notlar", "/api/eklenti/kaydet")      # anahtarın geçtiği yollar (yalnız bunlar)
EN_COK_PARCA = 300
EN_COK_YAZI = 400_000                # bir kayıttaki toplam yazı (karakter)
EN_COK_RESIM = 30
EN_COK_RESIM_BAYT = 10 * 1024 * 1024
EN_COK_TOPLAM_BAYT = 30 * 1024 * 1024
RESIM_TURLERI = {"image/jpeg": "jpg", "image/png": "png", "image/gif": "gif", "image/webp": "webp", "image/avif": "avif", "image/bmp": "bmp"}
_KILITLER = {}
_KILIT = threading.Lock()


class Hata(Exception):
    pass


def _kilit(anahtar):
    with _KILIT:
        k = _KILITLER.get(anahtar)
        if k is None:
            k = _KILITLER[anahtar] = threading.Lock()
        return k


def anahtar_gecer_mi(yol_):
    return yol_ in YOLLAR


def notlar():
    l = N.not_listesi()
    return [{"id": n["id"], "baslik": n["baslik"], "sabit": n["sabit"], "guncelleme": n["guncelleme"], "satir_sayisi": n["satir_sayisi"]}
            for n in l[:500]]


def _resim_coz(p):
    r = p.get("resim") or {}
    mime = str(r.get("mime") or "").split(";")[0].strip().lower()
    if mime not in RESIM_TURLERI:
        raise Hata("Desteklenmeyen resim türü: %s" % (mime or "bilinmiyor"))
    try:
        veri = base64.b64decode(str(r.get("veri") or ""), validate=True)
    except (ValueError, TypeError):
        raise Hata("Resim bozuk geldi.")
    if not veri:
        raise Hata("Resim boş geldi.")
    if len(veri) > EN_COK_RESIM_BAYT:
        raise Hata("Bir resim çok büyük (en çok 10 MB).")
    ad = re.sub(r"\.[A-Za-z0-9]{1,5}$", "", os.path.basename(str(r.get("ad") or "resim")))[:60] or "resim"
    return {"tur": "resim", "veri": veri, "mime": mime, "ad": "%s.%s" % (ad, RESIM_TURLERI[mime])}


def _adres(u):
    u = str(u or "").strip()[:2000]
    return u if re.match(r"^https?://", u, re.I) else ""


def hazirla(g):
    """Gelen isteği denetler; yazmadan önce her şey burada doğrulanır (yarım kayıt olmasın)."""
    parcalar = g.get("parcalar") or []
    if not isinstance(parcalar, list) or len(parcalar) > EN_COK_PARCA:
        raise Hata("Çok fazla parça seçildi (en çok %d)." % EN_COK_PARCA)
    k = g.get("kaynak") or {}
    kaynak = {"baslik": " ".join(str(k.get("baslik") or "").split())[:300], "adres": _adres(k.get("adres"))}
    if not kaynak["adres"] and not kaynak["baslik"]:
        raise Hata("Sayfanın adresi gelmedi.")
    l, yazi, resim, bayt = [], 0, 0, 0
    for p in parcalar:
        if not isinstance(p, dict):
            raise Hata("Parça geçersiz.")
        if p.get("resim"):
            x = _resim_coz(p)
            resim += 1
            bayt += len(x["veri"])
            if resim > EN_COK_RESIM:
                raise Hata("Çok fazla resim (en çok %d)." % EN_COK_RESIM)
            if bayt > EN_COK_TOPLAM_BAYT:
                raise Hata("Resimlerin toplamı çok büyük (en çok 30 MB). Daha az resim seçin.")
            alt = " ".join(str(p.get("aciklama") or "").split())[:300]
            x["aciklama"] = alt
            l.append(x)
            continue
        m = str(p.get("metin") or "").replace("\r", "").strip()
        m = re.sub(r"\n{3,}", "\n\n", m)
        if not m:
            continue
        b = p.get("bicim") if p.get("bicim") in ("p", "h", "li") else "p"
        yazi += len(m)
        if yazi > EN_COK_YAZI:
            raise Hata("Seçilen yazı çok uzun. Daha küçük parçalar seçin.")
        l.append({"tur": "yazi", "metin": m[:20000], "bicim": b})
    return l, kaynak


def kaydet(nid, kim, g):
    parcalar, kaynak = hazirla(g)
    n = vt.tek("SELECT * FROM not_ WHERE id = ? AND silindi IS NULL", int(nid))
    if not n:
        raise Hata("Not bulunamadı (silinmiş olabilir). Eklentide başka bir not seçin.")
    D.sinir_denetle(sum(len(p["veri"]) for p in parcalar if p["tur"] == "resim"))
    yazilan_satir, yazilan_dosya = [], []
    with _kilit(("not", vt.uye()["id"] if vt.uye() else 0, n["id"])):
        try:
            klasor = D.tam(n["klasor"])
            os.makedirs(klasor, exist_ok=True)
            for p in parcalar:
                if p["tur"] == "resim":
                    ad = N.not_dosya_adi(p["ad"])
                    yol_, i = os.path.join(klasor, ad), 2
                    while os.path.exists(yol_):
                        kok, uz = os.path.splitext(ad)
                        yol_ = os.path.join(klasor, "%s (%d)%s" % (kok, i, uz))
                        i += 1
                    with open(yol_, "xb") as f:
                        f.write(p["veri"])
                    yazilan_dosya.append(yol_)
                    sid = N.satir_ekle(n["id"], kim, "dosya", "", p.get("aciklama") or "", None, D.rel(yol_), os.path.basename(yol_),
                                       len(p["veri"]), p["mime"])
                else:
                    sid = N.satir_ekle(n["id"], kim, "yazi", p["metin"], "", None, bicim=p["bicim"])
                yazilan_satir.append(sid)
            sid = N.satir_ekle(n["id"], kim, "yazi", kaynak["baslik"] or kaynak["adres"], kaynak["adres"], None, bicim="kaynak")
            yazilan_satir.append(sid)
        except Exception:
            for s in reversed(yazilan_satir):        # yarım kayıt kalmasın
                try:
                    with vt.Islem() as c:
                        c.execute("DELETE FROM satir WHERE id = ?", (s,))
                        c.execute("DELETE FROM ara WHERE tur = 'satir' AND kimlik = ?", ("s%d" % s,))
                except Exception:
                    pass
            for y in yazilan_dosya:
                try:
                    os.remove(y)
                except OSError:
                    pass
            raise
        kayit_no = vt.tek("SELECT COUNT(*) AS s FROM satir WHERE not_id = ? AND bicim = 'kaynak' AND silindi IS NULL", n["id"])["s"]
    return {"eklenen": len(yazilan_satir) - 1, "not": n["baslik"], "kayit_no": kayit_no}
