"""Dosyalar: 10 TB diskteki veri kökünün içinde, okunur adlı klasörler. Yollar veritabanında köke göre «/» ile saklanır.

Güvenlik: her yol köke göre çözülür; kök dışına (.., sürücü harfi, bağlantı) çıkılamaz. .sistem görünmez;
KORGUN-YEDEK salt okunur (silinemez, taşınamaz, içine yazılamaz). Silinen dosya .cop altına taşınır, 30 gün sonra temizlenir.
Not satırına / blog bloğuna bağlı dosya panelden taşınırsa veya adı değişirse bağlantılar da güncellenir (bağ kopmaz)."""
import mimetypes
import os
import re
import shutil
import time
import unicodedata

from . import ayar, vt

GIZLI = {ayar.KLASOR_SISTEM, ayar.KLASOR_COP, ".bilgin-depo", "System Volume Information", "$RECYCLE.BIN", ayar.KLASOR_UYELER}
SALT_OKUNUR = {ayar.KLASOR_KORGUN, "BILGIN-DEPO-YEDEK"}
YASAK_KAR = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
RESIM = {"image/jpeg", "image/png", "image/gif", "image/webp", "image/bmp", "image/heic", "image/heif", "image/tiff"}
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/heic", ".heic")
mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("video/quicktime", ".mov")
mimetypes.add_type("audio/mp4", ".m4a")
mimetypes.add_type("text/markdown", ".md")


class Hata(Exception):
    pass


def kok():
    """Yönetici: 10 TB diskin veri kökü. 1.6 üye: üyenin özel alanı (HDD'de .kullanicilar/u<no>; not ekleri, ses, çöp, önizleme)."""
    u = vt.uye()
    if u:
        return _uye_kokleri(u)[1]
    return os.path.realpath(ayar.kok())


# ------------------------------------------------------------------ 1.6: üyenin görünümü
# Üyenin ana sayfasında üç klasör vardır: Notlar ve Ses (özel alanında) ile Dosyalar (= yöneticinin atadığı HDD klasörü).
# Üye bu üçünün dışına hiçbir yoldan çıkamaz: her yol hangi köke düştüğüne göre çözülür ve o kökün içinde kaldığı denetlenir.
UYE_OZEL = (ayar.KLASOR_NOT, ayar.KLASOR_SES, ayar.KLASOR_SISTEM, ayar.KLASOR_COP)


def _uye_kokleri(u):
    dk = os.path.realpath(os.path.join(ayar.kok(), *goreli(u.get("klasor") or "")))
    oz = os.path.realpath(ayar.uye_ozel_kok(u["id"]))
    if not u.get("klasor") or dk == os.path.realpath(ayar.kok()):
        raise Hata("Size bir klasör atanmamış. Yöneticiye haber verin.")
    return dk, oz


def _icinde(t, k):
    return t == k or t.startswith(k + os.sep)


def _uye_tam(u, parca, gizliye_izin):
    dk, oz = _uye_kokleri(u)
    if not parca:
        return oz
    if parca[0] == ayar.KLASOR_DOSYA:
        os.makedirs(dk, exist_ok=True)
        if not gizliye_izin and any(p in GIZLI for p in parca[1:2]):
            raise Hata("Bu klasör açılamaz.")
        t = os.path.realpath(os.path.join(dk, *parca[1:]))
        if not _icinde(t, dk):
            raise Hata("Geçersiz yol.")
        return t
    if parca[0] in UYE_OZEL:
        if parca[0] in GIZLI and not gizliye_izin:
            raise Hata("Bu klasör açılamaz.")
        t = os.path.realpath(os.path.join(oz, *parca))
        if not _icinde(t, os.path.join(oz, parca[0])):
            raise Hata("Geçersiz yol.")
        return t
    raise Hata("Bu klasör açılamaz.")


def _uye_rel(u, t):
    dk, oz = _uye_kokleri(u)
    t = os.path.realpath(t)
    if _icinde(t, dk):
        r_ = os.path.relpath(t, dk)
        return ayar.KLASOR_DOSYA + ("" if r_ == "." else "/" + r_.replace(os.sep, "/"))
    if _icinde(t, oz):
        r_ = os.path.relpath(t, oz)
        return "" if r_ == "." else r_.replace(os.sep, "/")
    raise Hata("Geçersiz yol.")


def uye_kokleri_listesi():
    """Arama için: üyenin taranacak klasörleri."""
    u = vt.uye()
    if not u:
        return [kok()]
    dk, oz = _uye_kokleri(u)
    return [dk] + [os.path.join(oz, k) for k in (ayar.KLASOR_NOT, ayar.KLASOR_SES)]


def temiz_ad(ad):
    ad = unicodedata.normalize("NFC", (ad or "").strip())
    ad = YASAK_KAR.sub("_", ad).strip(". ")
    if not ad or ad in (".", ".."):
        raise Hata("Geçersiz ad.")
    if ad.upper().split(".")[0] in {"CON", "PRN", "AUX", "NUL", "COM1", "COM2", "COM3", "COM4", "LPT1", "LPT2", "LPT3"}:
        ad = "_" + ad
    return ad[:180]


def goreli(yol_):
    """Kullanıcıdan gelen göreli yol → güvenli parça listesi."""
    parca = [p for p in re.split(r"[\\/]+", (yol_ or "").strip()) if p not in ("", ".")]
    if any(p == ".." for p in parca):
        raise Hata("Geçersiz yol.")
    return parca


def tam(yol_, gizliye_izin=False):
    parca = goreli(yol_)
    u = vt.uye()
    if u:
        return _uye_tam(u, parca, gizliye_izin)
    if parca and parca[0] in GIZLI and not gizliye_izin:
        raise Hata("Bu klasör açılamaz.")
    t = os.path.realpath(os.path.join(kok(), *parca))
    k = kok()
    if t != k and not t.startswith(k + os.sep):
        raise Hata("Geçersiz yol.")
    return t


def rel(tam_):
    u = vt.uye()
    if u:
        return _uye_rel(u, tam_)
    r = os.path.relpath(tam_, kok())
    return "" if r == "." else r.replace(os.sep, "/")


def salt_okunur_mu(yol_):
    p = goreli(yol_)
    return bool(p) and p[0] in SALT_OKUNUR


def yazilabilir(yol_):
    if vt.uye() and not goreli(yol_):
        raise Hata("Ana sayfaya dosya konamaz. «Dosyalar» klasörünü açıp oraya ekleyin.")
    if salt_okunur_mu(yol_):
        raise Hata("Korgun yedek klasörü salt okunurdur: burada değişiklik yapılamaz.")


_MIME3 = {".glb": "model/gltf-binary", ".stl": "model/stl"}      # 2.1: 3 boyutlu dosyalar (Windows'un kayıt defterinden bağımsız)


def mime(ad):
    return _MIME3.get(os.path.splitext(str(ad))[1].lower()) or mimetypes.guess_type(ad)[0] or "application/octet-stream"


def _uye_ana_liste(u):
    dk, oz = _uye_kokleri(u)
    ogeler = []
    for ad, yer in ((ayar.KLASOR_DOSYA, dk), (ayar.KLASOR_NOT, os.path.join(oz, ayar.KLASOR_NOT)), (ayar.KLASOR_SES, os.path.join(oz, ayar.KLASOR_SES))):
        os.makedirs(yer, exist_ok=True)
        st = os.stat(yer)
        ogeler.append({"ad": ad, "yol": ad, "klasor": True, "boyut": 0, "zaman": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)),
                       "mime": None})
    return {"yol": "", "salt_okunur": False, "ogeler": ogeler}


def listele(yol_):
    u = vt.uye()
    if u and not goreli(yol_):
        return _uye_ana_liste(u)
    t = tam(yol_)
    if not os.path.isdir(t):
        raise Hata("Klasör bulunamadı.")
    ogeler = []
    with os.scandir(t) as it:
        for e in it:
            if e.name in GIZLI or e.name.endswith(".depo-parca"):
                continue
            try:
                st = e.stat()
            except OSError:
                continue
            d = e.is_dir()
            ogeler.append({"ad": e.name, "yol": (rel(t) + "/" + e.name).lstrip("/"), "klasor": d, "boyut": 0 if d else st.st_size,
                           "zaman": time.strftime("%Y-%m-%d %H:%M", time.localtime(st.st_mtime)), "mime": None if d else mime(e.name)})
    ogeler.sort(key=lambda x: (not x["klasor"], x["ad"].lower()))
    return {"yol": rel(t), "salt_okunur": salt_okunur_mu(rel(t)), "ogeler": ogeler}


def klasor_ac(ust, ad, kim):
    yazilabilir(ust)
    t = os.path.join(tam(ust), temiz_ad(ad))
    if os.path.exists(t):
        raise Hata("Bu adla bir öğe zaten var.")
    os.makedirs(t)
    with vt.Islem() as c:
        vt.gecmis_yaz(c, kim, "klasor_ac", rel(t))
    return rel(t)


def bos_ad(klasor, ad):
    """Aynı ad varsa «ad (2).uzantı» …"""
    kok_, uz = os.path.splitext(ad)
    aday, n = ad, 2
    while os.path.exists(os.path.join(klasor, aday)):
        aday = "%s (%d)%s" % (kok_, n, uz)
        n += 1
    return aday


def _baglari_guncelle(c, eski, yeni):
    for tablo in ("satir", "blok"):
        c.execute("UPDATE %s SET dosya = ? || substr(dosya, ?) WHERE dosya = ? OR dosya LIKE ? ESCAPE '!'" % tablo,
                  (yeni, len(eski) + 1, eski, eski.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "/%"))
    c.execute("UPDATE satir SET ses = ? || substr(ses, ?) WHERE ses = ? OR ses LIKE ? ESCAPE '!'",
              (yeni, len(eski) + 1, eski, eski.replace("!", "!!").replace("%", "!%").replace("_", "!_") + "/%"))


def tasi(kaynak, hedef_klasor, kim, yeni_ad=None):
    """Taşı ya da adını değiştir (aynı klasör + yeni ad). Bağlı not / blog kayıtları da güncellenir."""
    yazilabilir(kaynak)
    yazilabilir(hedef_klasor)
    k = tam(kaynak)
    if not os.path.exists(k) or rel(k) == "":
        raise Hata("Öğe bulunamadı.")
    h_kl = tam(hedef_klasor)
    if not os.path.isdir(h_kl):
        raise Hata("Hedef klasör bulunamadı.")
    if os.path.isdir(k) and (h_kl == k or h_kl.startswith(k + os.sep)):
        raise Hata("Klasör kendi içine taşınamaz.")
    ad = temiz_ad(yeni_ad) if yeni_ad else os.path.basename(k)
    h = os.path.join(h_kl, ad)
    if os.path.normcase(h) == os.path.normcase(k):
        return rel(k)
    if os.path.exists(h):
        raise Hata("Hedefte aynı adla bir öğe var.")
    eski, yeni = rel(k), rel(h)
    with vt.Islem() as c:
        shutil.move(k, h)
        try:
            _baglari_guncelle(c, eski, yeni)
            vt.gecmis_yaz(c, kim, "tasi", yeni, onceki=eski)
        except Exception:
            shutil.move(h, k)          # veritabanı yazılamadıysa dosya da eski yerine döner
            raise
    return yeni


def kopyala(kaynak, hedef_klasor, kim):
    yazilabilir(hedef_klasor)
    k = tam(kaynak)
    h_kl = tam(hedef_klasor)
    h = os.path.join(h_kl, bos_ad(h_kl, os.path.basename(k)))
    if os.path.isdir(k):
        shutil.copytree(k, h)
    else:
        shutil.copy2(k, h)
    with vt.Islem() as c:
        vt.gecmis_yaz(c, kim, "kopyala", rel(h), onceki=rel(k))
    return rel(h)


def sil(yol_, kim):
    """Çöp kutusuna taşır (30 gün)."""
    yazilabilir(yol_)
    k = tam(yol_)
    if rel(k) == "" or rel(k).split("/")[0] in (ayar.KLASOR_NOT, ayar.KLASOR_BLOG, ayar.KLASOR_DOSYA, ayar.KLASOR_SES) and "/" not in rel(k):
        raise Hata("Ana klasörler silinemez.")
    if not os.path.exists(k):
        raise Hata("Öğe bulunamadı.")
    cop_kl = os.path.join(kok(), ayar.KLASOR_COP, time.strftime("%Y%m%d-%H%M%S") + "-" + str(int(time.time() * 1000) % 100000))
    os.makedirs(cop_kl, exist_ok=True)
    h = os.path.join(cop_kl, os.path.basename(k))
    shutil.move(k, h)
    with vt.Islem() as c:
        c.execute("INSERT INTO cop (zaman, tur, ad, eski_yol, cop_yol) VALUES (?, 'dosya', ?, ?, ?)",
                  (vt.simdi(), os.path.basename(k), rel(k), rel(h)))
        vt.gecmis_yaz(c, kim, "cop", rel(k))


def cop_listesi():
    return vt.oku("SELECT * FROM cop ORDER BY id DESC LIMIT 500")


def cop_geri(cid, kim):
    r = vt.tek("SELECT * FROM cop WHERE id = ?", cid)
    if not r:
        raise Hata("Bulunamadı.")
    if r["tur"] == "dosya":
        k = tam(r["cop_yol"], gizliye_izin=True)
        hedef = tam(r["eski_yol"])
        if os.path.exists(hedef):
            hedef = os.path.join(os.path.dirname(hedef), bos_ad(os.path.dirname(hedef), os.path.basename(hedef)))
        os.makedirs(os.path.dirname(hedef), exist_ok=True)
        shutil.move(k, hedef)
        with vt.Islem() as c:
            c.execute("DELETE FROM cop WHERE id = ?", (cid,))
            vt.gecmis_yaz(c, kim, "cop_geri", rel(hedef))
        return rel(hedef)
    from . import notlar
    return notlar.cop_geri(r, kim)


def cop_temizle(gun=ayar.COP_GUN):
    sinir = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - gun * 86400))
    for r in vt.oku("SELECT * FROM cop WHERE zaman < ?", sinir):
        if r["cop_yol"]:
            try:
                p = tam(r["cop_yol"], gizliye_izin=True)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
                ust = os.path.dirname(p)
                if not os.listdir(ust):
                    os.rmdir(ust)
            except (OSError, Hata):
                pass
        with vt.Islem() as c:
            c.execute("DELETE FROM cop WHERE id = ?", (r["id"],))


# ------------------------------------------------------------------ yükleme (parça parça; kopan yükleme kaldığı yerden sürer)
PARCA = 8 * 1024 * 1024


def yukleme_yolu(klasor, ad, kimlik):
    yazilabilir(klasor)
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,64}", kimlik or ""):
        raise Hata("Geçersiz yükleme kimliği.")
    kl = tam(klasor)
    os.makedirs(kl, exist_ok=True)
    return os.path.join(kl, "." + kimlik + ".depo-parca"), kl, temiz_ad(ad)


def yukleme_durumu(klasor, ad, kimlik):
    p, _, _ = yukleme_yolu(klasor, ad, kimlik)
    return os.path.getsize(p) if os.path.exists(p) else 0


def parca_yaz(klasor, ad, kimlik, ofset, veri):
    p, _, _ = yukleme_yolu(klasor, ad, kimlik)
    sinir_denetle(len(veri))
    mevcut = os.path.getsize(p) if os.path.exists(p) else 0
    if ofset != mevcut:
        return mevcut          # istemci bu noktadan sürdürür
    with open(p, "ab") as f:
        f.write(veri)
        f.flush()
        os.fsync(f.fileno())
    return mevcut + len(veri)


def yukleme_bitir(klasor, ad, kimlik, boyut, kim, ad_yeni=None):
    p, kl, ad_ = yukleme_yolu(klasor, ad, kimlik)
    if not os.path.exists(p) or os.path.getsize(p) != boyut:
        raise Hata("Yükleme eksik; yeniden deneyin.")
    son = os.path.join(kl, bos_ad(kl, temiz_ad(ad_yeni) if ad_yeni else ad_))
    os.replace(p, son)
    with vt.Islem() as c:
        vt.gecmis_yaz(c, kim, "yukle", rel(son), ayrinti={"boyut": boyut})
    return rel(son)


# ------------------------------------------------------------------ 1.6: üye alan sınırları (yönetici belirler)
_KULLANIM = {}


def _tara(yollar, bitis):
    b = 0
    yigin = list(yollar)
    while yigin and time.time() < bitis:
        d = yigin.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            yigin.append(e.path)
                        else:
                            b += e.stat(follow_symlinks=False).st_size
                    except OSError:
                        continue
        except OSError:
            continue
    return b


def uye_kullanim(u=None, taze=False):
    """Üyenin kullandığı yer (bayt): Dosyalar klasörü + özel alanı (not ekleri, ses, çöp). 60 sn saklanır."""
    u = u or vt.uye()
    if not u:
        return None
    k = _KULLANIM.get(u["id"])
    if k and not taze and time.time() - k[0] < 60:
        return k[1]
    dk, oz = _uye_kokleri(u)
    b = _tara([dk, oz], time.time() + 20)
    _KULLANIM[u["id"]] = (time.time(), b)
    return b


def min_bos_gb():
    with vt.ana():
        v = vt.ayar_oku("uye_min_bos_gb", 200)
    try:
        return max(0.0, float(v))
    except (TypeError, ValueError):
        return 200.0


def sinir_denetle(eklenecek):
    """Üye yüklerken: kişi başı alan sınırı ve «diskte en az … GB boş kalsın» sınırı. Yöneticiye uygulanmaz."""
    u = vt.uye()
    if not u:
        return
    try:
        bos = shutil.disk_usage(ayar.kok()).free
    except OSError:
        bos = None
    if bos is not None and bos - eklenecek < min_bos_gb() * (1 << 30):
        raise Hata("Depo dolu: yükleme durduruldu. Yöneticiye haber verin.")
    if u.get("kota_gb"):
        kul = uye_kullanim(u)
        if kul + eklenecek > float(u["kota_gb"]) * (1 << 30):
            raise Hata("Alanınız doldu (%s GB). Yer açmak için dosya silin ya da yöneticiye haber verin." % ("%g" % float(u["kota_gb"])))
        _KULLANIM[u["id"]] = (_KULLANIM.get(u["id"], (time.time(), 0))[0], kul + eklenecek)


# ------------------------------------------------------------------ önizleme (küçük resim; bir kez üretilir, saklanır)
def onizleme(yol_, en=480):
    t = tam(yol_)
    st = os.stat(t)
    import hashlib
    anahtar = hashlib.sha1(("%s|%d|%d|%d" % (rel(t), st.st_size, int(st.st_mtime), en)).encode()).hexdigest()
    hedef = os.path.join(kok(), ayar.KLASOR_SISTEM, "onizleme", anahtar[:2], anahtar + ".jpg")
    if os.path.exists(hedef):
        return hedef
    m = mime(t)
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    from PIL import Image, ImageOps
    img = None
    if m in RESIM:
        try:
            try:
                import pillow_heif      # iPhone resimleri (varsa)
                pillow_heif.register_heif_opener()
            except ImportError:
                pass
            img = Image.open(t)
            img = ImageOps.exif_transpose(img)
        except Exception:
            img = None
    elif m.startswith("video/"):
        try:
            import av
            with av.open(t) as kap:
                s = kap.streams.video[0]
                if s.duration and s.time_base:
                    kap.seek(int(min(s.duration * 0.1, 1 / s.time_base * 3)), stream=s)
                for kare in kap.decode(s):
                    img = kare.to_image()
                    break
        except Exception:
            img = None
    if img is None:
        return None
    img = img.convert("RGB")
    img.thumbnail((en, en))
    gec = hedef + ".yeni"
    img.save(gec, "JPEG", quality=82)
    os.replace(gec, hedef)
    return hedef


def boyut_yazi(b):
    for b_, ad in ((1 << 40, "TB"), (1 << 30, "GB"), (1 << 20, "MB"), (1 << 10, "KB")):
        if b >= b_:
            return "%.1f %s" % (b / b_, ad)
    return "%d B" % b


# 13.12.2026 (işletme sahibi): klasörün ne kadar yer tuttuğu (Özellikler, klasör altında boyut). 10 TB diskte bütün tarama uzun sürebilir:
# bir klasör en çok SURE_SINIR sn taranır (yetişmezse «en az …» yazar); sonuç 10 dk saklanır (klasörün içinde bir şey değişince ilgili
# kayıtlar silinir: yükleme / taşıma / silme sonrası yeniden hesaplanır).
import threading as _th
_BOYUT = {}
_BOYUT_KILIT = _th.Lock()
BOYUT_OMUR = 600
SURE_SINIR = 20.0


def _bk(yol_):
    u = vt.uye()
    return ((u or {}).get("id") or 0, (yol_ or "").strip("/"))


def boyut_unut():
    """Saklı klasör boyutlarını siler (bir şey yüklendi / taşındı / silindi)."""
    with _BOYUT_KILIT:
        _BOYUT.clear()


def klasor_boyutu(yol_, sinir=SURE_SINIR):
    """{"boyut", "dosya_n", "klasor_n", "tam"} — klasörün (alt klasörler dahil) kapladığı yer."""
    anahtar = _bk(yol_)
    with _BOYUT_KILIT:
        k = _BOYUT.get(anahtar)
        if k and time.time() - k[0] < BOYUT_OMUR:
            return dict(k[1])
    t = tam(yol_)
    if not os.path.isdir(t):
        raise Hata("Klasör bulunamadı.")
    bitis = time.time() + sinir
    boyut = dosya_n = klasor_n = 0
    tam_ = True
    yigin = [t]
    while yigin:
        if time.time() > bitis:
            tam_ = False
            break
        d = yigin.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    if e.name in GIZLI or e.name.endswith(".depo-parca"):
                        continue
                    try:
                        if e.is_dir(follow_symlinks=False):
                            klasor_n += 1
                            yigin.append(e.path)
                        else:
                            boyut += e.stat(follow_symlinks=False).st_size
                            dosya_n += 1
                    except OSError:
                        continue
        except OSError:
            continue
    v = {"boyut": boyut, "dosya_n": dosya_n, "klasor_n": klasor_n, "tam": tam_}
    if tam_:
        with _BOYUT_KILIT:
            _BOYUT[anahtar] = (time.time(), v)
    return dict(v)


def sakli_boyut(yol_):
    with _BOYUT_KILIT:
        k = _BOYUT.get(_bk(yol_))
        return dict(k[1]) if k and time.time() - k[0] < BOYUT_OMUR else None


def ozellik(yol_):
    """Dosya / klasör özellikleri (Özellikler penceresi)."""
    t = tam(yol_)
    if not os.path.exists(t):
        raise Hata("Bulunamadı.")
    st = os.stat(t)
    z = lambda x: time.strftime("%d.%m.%Y %H:%M", time.localtime(x))
    v = {"ad": os.path.basename(t) or "Depo", "yol": rel(t), "klasor": os.path.isdir(t), "degisme": z(st.st_mtime), "olusturma": z(st.st_ctime),
         "salt_okunur": salt_okunur_mu(rel(t))}
    if v["klasor"]:
        v.update(klasor_boyutu(yol_))
    else:
        v.update(boyut=st.st_size, mime=mime(t))
    v["disk"] = disk_durumu()
    return v


def disk_durumu():
    if vt.uye():
        return None      # 1.6: üye diskin genelini görmez; kendi kullanımını görür (uye_kullanim)
    try:
        u = shutil.disk_usage(kok())
        return {"toplam": u.total, "bos": u.free, "dolu": u.used}
    except OSError:
        return None
