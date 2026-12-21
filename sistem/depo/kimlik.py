"""Giriş: kullanıcı adı + parola (scrypt). 1.6: giriş ve kullanıcı kayıtları her zaman ANA veritabanında (vt.ana()). Bir kez girilen cihaz hatırlanır (çerez, 1 yıl); «Cihazlar» sayfasından kaldırılır.
Deneme sınırı: aynı adresten 15 dakikada 10 yanlış denemeden sonra 15 dakika bekletilir. Parola hiçbir yere düz yazılmaz."""
import base64
import os
import hashlib
import hmac
import secrets
import time

from . import vt

CEREZ = "depo_oturum"
OMUR = 365 * 24 * 3600
DENEME_SINIR = 10
DENEME_SURE = 15 * 60


def parola_ozeti(parola):
    tuz = secrets.token_bytes(16)
    o = hashlib.scrypt(parola.encode("utf-8"), salt=tuz, n=2 ** 14, r=8, p=1, dklen=32)
    return "scrypt$%s$%s" % (base64.b64encode(tuz).decode(), base64.b64encode(o).decode())


def parola_dogru(parola, ozet):
    try:
        tur, tuz, o = ozet.split("$")
        if tur != "scrypt":
            return False
        h = hashlib.scrypt(parola.encode("utf-8"), salt=base64.b64decode(tuz), n=2 ** 14, r=8, p=1, dklen=32)
        return hmac.compare_digest(h, base64.b64decode(o))
    except (ValueError, TypeError):
        return False


def _ana(f):
    """1.6: bu işlev hangi kişi adına çağrılırsa çağrılsın ana veritabanında çalışır."""
    def s_(*a, **k):
        with vt.ana():
            return f(*a, **k)
    s_.__name__ = f.__name__
    s_.__doc__ = f.__doc__
    return s_


@_ana
def kullanici_var():
    return bool(vt.deger("SELECT COUNT(*) FROM kullanici"))


@_ana
def kullanici_ekle(ad, parola):
    with vt.Islem() as c:
        c.execute("INSERT INTO kullanici (ad, parola, olusturma) VALUES (?, ?, ?)", (ad.strip(), parola_ozeti(parola), vt.simdi()))
        vt.gecmis_yaz(c, ad.strip(), "kullanici_olustur")


@_ana
def parola_degistir(kid, yeni):
    with vt.Islem() as c:
        c.execute("UPDATE kullanici SET parola = ? WHERE id = ?", (parola_ozeti(yeni), kid))
        c.execute("DELETE FROM oturum WHERE kullanici_id = ?", (kid,))      # bütün cihazlar yeniden girer
        vt.gecmis_yaz(c, str(kid), "parola_degisti")


@_ana
def kullanici_kaydi(kid):
    return vt.tek("SELECT * FROM kullanici WHERE id = ?", kid)


def _belirtec_ozet(b):
    return hashlib.sha256(b.encode()).hexdigest()


@_ana
def engelli_mi(ip):
    sinir = time.time() - DENEME_SURE
    return (vt.deger("SELECT COUNT(*) FROM giris_deneme WHERE ip = ? AND zaman > ?", ip, sinir) or 0) >= DENEME_SINIR


@_ana
def giris(ad, parola, ip, cihaz):
    """(belirteç, kullanıcı) ya da (None, hata yazısı)."""
    if engelli_mi(ip):
        return None, "Çok fazla yanlış deneme. 15 dakika sonra yeniden deneyin."
    k = vt.tek("SELECT * FROM kullanici WHERE ad = ?", (ad or "").strip())
    if not k or not parola_dogru(parola or "", k["parola"]) or (k.get("durum") or "acik") != "acik":
        with vt.Islem() as c:
            c.execute("INSERT INTO giris_deneme (ip, zaman) VALUES (?, ?)", (ip, time.time()))
            c.execute("DELETE FROM giris_deneme WHERE zaman < ?", (time.time() - 86400,))
        return None, "Kullanıcı adı ya da parola yanlış."
    b = secrets.token_urlsafe(32)
    with vt.Islem() as c:
        c.execute("INSERT INTO oturum (belirtec, kullanici_id, cihaz, olusturma, son) VALUES (?, ?, ?, ?, ?)",
                  (_belirtec_ozet(b), k["id"], (cihaz or "")[:200], time.time(), time.time()))
        c.execute("DELETE FROM giris_deneme WHERE ip = ?", (ip,))
        vt.gecmis_yaz(c, k["ad"], "giris", ayrinti={"cihaz": (cihaz or "")[:120]})
    return b, k


@_ana
def oturum_ac(kid, cihaz):
    """Doğrulanmış bir oturumdan (tünel) ev ağı adresine geçişte yeni çerez."""
    b = secrets.token_urlsafe(32)
    with vt.Islem() as c:
        c.execute("INSERT INTO oturum (belirtec, kullanici_id, cihaz, olusturma, son) VALUES (?, ?, ?, ?, ?)",
                  (_belirtec_ozet(b), kid, (cihaz or "")[:200], time.time(), time.time()))
    return b


@_ana
def oturum(b):
    if not b:
        return None
    o = vt.tek("SELECT o.belirtec, o.son, o.olusturma, k.id, k.ad, k.rol, k.klasor, k.kota_gb, k.durum FROM oturum o "
               "JOIN kullanici k ON k.id = o.kullanici_id WHERE o.belirtec = ?", _belirtec_ozet(b))
    if not o or o["olusturma"] + OMUR < time.time() or (o.get("durum") or "acik") != "acik":
        return None
    if time.time() - o["son"] > 3600:          # saatte bir «son görülme» yazılır (her istekte yazma yapılmaz)
        with vt.Islem() as c:
            c.execute("UPDATE oturum SET son = ? WHERE belirtec = ?", (time.time(), o["belirtec"]))
    return {"id": o["id"], "ad": o["ad"], "oturum": o["belirtec"], "rol": o.get("rol") or "yonetici", "klasor": o.get("klasor") or "",
            "kota_gb": o.get("kota_gb")}


# ------------------------------------------------------------------ 1.6: kullanıcı yönetimi (yalnız yönetici)
class Hata(Exception):
    pass


AD_DESEN = __import__("re").compile(r"^[A-Za-z0-9ÇĞİÖŞÜçğıöşü._-]{3,32}$")


def _klasor_denetle(klasor):
    from . import dosya as D
    parca = D.goreli(klasor)
    if not parca:
        raise Hata("Klasör seçin.")
    if parca[0] in D.GIZLI or parca[0] in D.SALT_OKUNUR or parca[0] in ("Notlar", "Blog", "Ses", vt.ayar.KLASOR_UYELER) or \
            any(p.startswith(".") for p in parca):
        raise Hata("Bu klasör kullanıcıya verilemez. Dosyalar altında bir klasör seçin.")
    D_ = vt.ayar.yol(*parca)
    os.makedirs(D_, exist_ok=True)
    return "/".join(parca)


@_ana
def uyeler():
    l = vt.oku("SELECT id, ad, rol, klasor, kota_gb, durum, olusturma FROM kullanici ORDER BY rol DESC, ad")
    for u in l:
        n = vt.oku("SELECT cihaz, son FROM oturum WHERE kullanici_id = ? ORDER BY son DESC", u["id"])
        u["cihaz_n"] = len(n)
        u["son"] = time.strftime("%d.%m.%Y %H:%M", time.localtime(n[0]["son"])) if n else ""
    return l


@_ana
def uye_ekle(ad, parola, klasor, kota_gb, kim):
    ad = (ad or "").strip()
    if not AD_DESEN.match(ad):
        raise Hata("Kullanıcı adı 3–32 harf / rakam olmalı (boşluk olmadan).")
    if len(parola or "") < 8:
        raise Hata("Parola en az 8 karakter olmalı.")
    if vt.tek("SELECT 1 FROM kullanici WHERE ad = ?", ad):
        raise Hata("Bu kullanıcı adı zaten var.")
    kl = _klasor_denetle(klasor)
    kota = _kota(kota_gb)
    sonraki = (vt.deger("SELECT MAX(id) FROM kullanici") or 0) + 1
    _kenara_al(sonraki, "eski")      # aynı numarada eski bir klasör kaldıysa yeni kişiye görünmesin
    with vt.Islem() as c:
        c.execute("INSERT INTO kullanici (ad, parola, olusturma, rol, klasor, kota_gb, durum) VALUES (?, ?, ?, 'uye', ?, ?, 'acik')",
                  (ad, parola_ozeti(parola), vt.simdi(), kl, kota))
        kid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.gecmis_yaz(c, kim, "uye_ekle", ad, ayrinti={"klasor": kl, "kota_gb": kota})
    return kid


def _kota(v):
    if v in (None, "", 0, "0"):
        return None
    try:
        k = float(str(v).replace(",", "."))
    except ValueError:
        raise Hata("Alan sınırı sayı olmalı (GB). Sınırsız için boş bırakın.")
    if k <= 0:
        return None
    return k


@_ana
def uye_guncelle(kid, kim, parola=None, klasor=None, kota_gb="__yok__", durum=None):
    u = vt.tek("SELECT * FROM kullanici WHERE id = ?", int(kid))
    if not u or (u.get("rol") or "yonetici") != "uye":
        raise Hata("Kullanıcı bulunamadı.")
    with vt.Islem() as c:
        if parola:
            if len(parola) < 8:
                raise Hata("Parola en az 8 karakter olmalı.")
            c.execute("UPDATE kullanici SET parola = ? WHERE id = ?", (parola_ozeti(parola), u["id"]))
            c.execute("DELETE FROM oturum WHERE kullanici_id = ?", (u["id"],))
        if klasor is not None:
            c.execute("UPDATE kullanici SET klasor = ? WHERE id = ?", (_klasor_denetle(klasor), u["id"]))
        if kota_gb != "__yok__":
            c.execute("UPDATE kullanici SET kota_gb = ? WHERE id = ?", (_kota(kota_gb), u["id"]))
        if durum in ("acik", "durduruldu"):
            c.execute("UPDATE kullanici SET durum = ? WHERE id = ?", (durum, u["id"]))
            if durum == "durduruldu":
                c.execute("DELETE FROM oturum WHERE kullanici_id = ?", (u["id"],))      # bütün cihazlarından anında çıkar
        vt.gecmis_yaz(c, kim, "uye_degistir", u["ad"], ayrinti={"parola": bool(parola), "klasor": klasor, "durum": durum,
                                                                "kota_gb": None if kota_gb == "__yok__" else kota_gb})


@_ana
def uye_sil(kid, kim):
    """Yalnız giriş kaldırılır. Klasörü, dosyaları ve notları (kendi veritabanı) SİLİNMEZ."""
    u = vt.tek("SELECT * FROM kullanici WHERE id = ?", int(kid))
    if not u or (u.get("rol") or "yonetici") != "uye":
        raise Hata("Kullanıcı bulunamadı.")
    with vt.Islem() as c:
        c.execute("DELETE FROM oturum WHERE kullanici_id = ?", (u["id"],))
        c.execute("DELETE FROM kullanici WHERE id = ?", (u["id"],))
        vt.gecmis_yaz(c, kim, "uye_sil", u["ad"], ayrinti={"klasor": u.get("klasor"), "no": u["id"]})
    _kenara_al(u["id"], u["ad"])


def _kenara_al(kid, ad=""):
    """Silinen üyenin notları / ekleri silinmez, «-silindi» adıyla kenara alınır. Aynı numara yeni birine verilirse eskisi ona görünmez."""
    ek = "-silindi-%s-%s" % (time.strftime("%Y%m%d-%H%M%S"), "".join(ch for ch in ad if ch.isalnum())[:20])
    vt.uye_kenara_al(kid, ek)      # 2.0: PostgreSQL'de üyenin şeması yeniden adlandırılır
    for p in (vt.ayar.uye_vt_klasoru(kid), vt.ayar.uye_ozel_kok(kid)):
        try:
            if os.path.isdir(p):
                os.rename(p, p + ek)
        except OSError:
            pass


@_ana
def acik_uyeler():
    """Arka plan işleri (hatırlatma, yedek, çöp temizliği) için: girişi açık / durdurulmuş bütün üyeler."""
    return [dict(u, rol="uye") for u in vt.oku("SELECT id, ad, rol, klasor, kota_gb FROM kullanici WHERE rol = 'uye'")]


@_ana
def cikis(b):
    with vt.Islem() as c:
        c.execute("DELETE FROM oturum WHERE belirtec = ?", (_belirtec_ozet(b),))


@_ana
def cihazlar(kid):
    return vt.oku("SELECT belirtec, cihaz, olusturma, son FROM oturum WHERE kullanici_id = ? ORDER BY son DESC", kid)


@_ana
def cihaz_kaldir(kid, belirtec):
    with vt.Islem() as c:
        c.execute("DELETE FROM oturum WHERE kullanici_id = ? AND belirtec = ?", (kid, belirtec))
        vt.gecmis_yaz(c, str(kid), "cihaz_kaldir")
