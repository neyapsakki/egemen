"""Hatırlatma ve telefon bildirimi (1.1 — işletme sahibi 14.12.2026: «hatırlatma / bildirim; titreşim olmasın»).

* Telefon bildirimi standart Web Push ile gider (RFC 8030 / 8291 / 8292): telefonun tarayıcısı bir «abonelik» verir; program bildirim metnini
  o aboneliğin anahtarıyla şifreler, VAPID ile imzalar ve tarayıcı firmasının push sunucusuna (ör. Google FCM) gönderir. Ek paket gerekmez
  (şifreleme `cryptography` ile; gönderme `httpx` ile — ikisi zaten kurulu).
* Uygulama kapalıyken de bildirim gelir (servis çalışanı /sw.js). Titreşim yok: bildirim varsayılan «sessiz» gider (ayardan değişir).
* Bildirimde «10 dk ertele» ve «Tamam» düğmeleri vardır.
* VAPID anahtarı laptopun kendi diskindeki gizli dosyada (C:\\BilginDepo\\gizli\\depo-gizli.json) durur; ekrana / kayda yazılmaz.
* Bildirim metni push sunucusunda okunamaz (uçtan uca şifreli)."""
import asyncio
import base64
import json
import os
import struct
import time

from . import ayar, vt

SEMA = """
CREATE TABLE IF NOT EXISTS abonelik (id INTEGER PRIMARY KEY, uc TEXT NOT NULL UNIQUE, p256dh TEXT NOT NULL, auth TEXT NOT NULL, cihaz TEXT,
  olusturma TEXT NOT NULL, son_hata TEXT);
CREATE TABLE IF NOT EXISTS hatirlatma (id INTEGER PRIMARY KEY, metin TEXT NOT NULL, zaman TEXT NOT NULL, not_id INTEGER, satir_id INTEGER,
  durum TEXT NOT NULL DEFAULT 'bekliyor', olusturma TEXT NOT NULL, gonderim TEXT, kim TEXT);
CREATE INDEX IF NOT EXISTS hatirlatma_zaman ON hatirlatma(durum, zaman);
"""
KONU = "mailto:depo@bilgin.biz.tr"      # VAPID «sub» alanı (push sunucusu sorun olursa yazar diye; gerçek posta gerekmez)


class Hata(Exception):
    pass


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def b64u_coz(s):
    s = str(s or "")
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


_TABLO = set()


def tablolar():
    """Yeni tablolar (1.1) — eski veritabanına eklenir; var olana dokunmaz. 1.6: her kişinin veritabanı için bir kez."""
    p = vt.dosya()
    if p in _TABLO:
        return
    with vt._KILIT:
        vt.ac_kilitsiz().executescript(SEMA)
    _TABLO.add(p)


# ------------------------------------------------------------------ VAPID anahtarı
def _vapid():
    from cryptography.hazmat.primitives.asymmetric import ec
    g = ayar.gizli_oku()
    if g.get("vapid_ozel"):
        d = int.from_bytes(b64u_coz(g["vapid_ozel"]), "big")
        return ec.derive_private_key(d, ec.SECP256R1())
    k = ec.generate_private_key(ec.SECP256R1())
    ayar.gizli_yaz(vapid_ozel=b64u(k.private_numbers().private_value.to_bytes(32, "big")))
    return k


def _acik_bayt(acik):
    from cryptography.hazmat.primitives import serialization
    return acik.public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)


def vapid_acik():
    """Telefonun abone olurken kullanacağı açık anahtar (gizli değildir)."""
    return b64u(_acik_bayt(_vapid().public_key()))


def _vapid_basligi(uc):
    from urllib.parse import urlsplit
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
    k = _vapid()
    p = urlsplit(uc)
    bas = b64u(json.dumps({"typ": "JWT", "alg": "ES256"}, separators=(",", ":")).encode())
    gov = b64u(json.dumps({"aud": "%s://%s" % (p.scheme, p.netloc), "exp": int(time.time()) + 12 * 3600, "sub": KONU}, separators=(",", ":")).encode())
    r, s = decode_dss_signature(k.sign((bas + "." + gov).encode(), ec.ECDSA(hashes.SHA256())))
    imza = b64u(r.to_bytes(32, "big") + s.to_bytes(32, "big"))
    return "vapid t=%s.%s.%s, k=%s" % (bas, gov, imza, b64u(_acik_bayt(k.public_key())))


# ------------------------------------------------------------------ RFC 8291 şifreleme (aes128gcm)
def _hkdf(tuz, gizli, bilgi, uzunluk):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    return HKDF(algorithm=hashes.SHA256(), length=uzunluk, salt=tuz, info=bilgi).derive(gizli)


def sifrele(veri: bytes, p256dh: str, auth: str, tuz=None, gonderen=None) -> bytes:
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    alici_bayt = b64u_coz(p256dh)
    alici = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), alici_bayt)
    gonderen = gonderen or ec.generate_private_key(ec.SECP256R1())
    gonderen_bayt = _acik_bayt(gonderen.public_key())
    ortak = gonderen.exchange(ec.ECDH(), alici)
    ikm = _hkdf(b64u_coz(auth), ortak, b"WebPush: info\x00" + alici_bayt + gonderen_bayt, 32)
    tuz = tuz or os.urandom(16)
    cek = _hkdf(tuz, ikm, b"Content-Encoding: aes128gcm\x00", 16)
    nonce = _hkdf(tuz, ikm, b"Content-Encoding: nonce\x00", 12)
    sifreli = AESGCM(cek).encrypt(nonce, veri + b"\x02", None)      # tek kayıt; 0x02 = son kayıt ayıracı
    return tuz + struct.pack("!IB", 4096, len(gonderen_bayt)) + gonderen_bayt + sifreli


def gonder_bir(ab, yuk: dict, ttl=3600):
    """Tek aboneliğe gönderir. Dönüş: HTTP durum kodu (404 / 410 = abonelik artık yok)."""
    import httpx
    govde = sifrele(json.dumps(yuk, ensure_ascii=False).encode(), ab["p256dh"], ab["auth"])
    r = httpx.post(ab["uc"], content=govde, timeout=15, headers={
        "Authorization": _vapid_basligi(ab["uc"]), "Content-Encoding": "aes128gcm", "Content-Type": "application/octet-stream",
        "TTL": str(int(ttl)), "Urgency": "high"})
    return r.status_code


def herkese(yuk: dict):
    """Bütün kayıtlı cihazlara gönderir; artık geçersiz aboneliği siler. Dönüş: (gönderilen, hata) sayısı."""
    tablolar()
    n = h = 0
    for ab in vt.oku("SELECT * FROM abonelik"):
        try:
            k = gonder_bir(ab, yuk)
        except Exception as e:      # noqa: BLE001 — ağ yoksa sonra yeniden denenir
            h += 1
            with vt.Islem() as c:
                c.execute("UPDATE abonelik SET son_hata = ? WHERE id = ?", ("%s: %s" % (type(e).__name__, str(e)[:120]), ab["id"]))
            continue
        if k in (404, 410):
            with vt.Islem() as c:
                c.execute("DELETE FROM abonelik WHERE id = ?", (ab["id"],))
        elif 200 <= k < 300:
            n += 1
        else:
            h += 1
            with vt.Islem() as c:
                c.execute("UPDATE abonelik SET son_hata = ? WHERE id = ?", ("HTTP %d" % k, ab["id"]))
    return n, h


# ------------------------------------------------------------------ abonelik ve hatırlatmalar
def abone_ol(uc, p256dh, auth, cihaz):
    if not (isinstance(uc, str) and uc.startswith("https://") and len(uc) < 1000):
        raise Hata("Geçersiz abonelik.")
    if len(b64u_coz(p256dh)) != 65 or not 8 <= len(b64u_coz(auth)) <= 32:
        raise Hata("Geçersiz abonelik anahtarı.")
    tablolar()
    with vt.Islem() as c:
        c.execute("INSERT INTO abonelik (uc, p256dh, auth, cihaz, olusturma) VALUES (?, ?, ?, ?, ?) "
                  "ON CONFLICT(uc) DO UPDATE SET p256dh = excluded.p256dh, auth = excluded.auth, cihaz = excluded.cihaz, son_hata = NULL",
                  (uc, p256dh, auth, (cihaz or "")[:120], vt.simdi()))


def abonelikten_cik(uc):
    tablolar()
    with vt.Islem() as c:
        c.execute("DELETE FROM abonelik WHERE uc = ?", (uc,))


def abonelikler():
    tablolar()
    return vt.oku("SELECT id, cihaz, olusturma, son_hata FROM abonelik ORDER BY id")


def _zaman(z):
    z = str(z or "").replace("T", " ").strip()[:16]
    try:
        time.strptime(z, "%Y-%m-%d %H:%M")
    except ValueError:
        raise Hata("Tarih / saat geçersiz.")
    return z


def kur(metin, zaman, kim, not_id=None, satir_id=None):
    metin = (metin or "").strip()[:500]
    if not metin:
        raise Hata("Hatırlatma metni boş.")
    tablolar()
    with vt.Islem() as c:
        c.execute("INSERT INTO hatirlatma (metin, zaman, not_id, satir_id, olusturma, kim) VALUES (?, ?, ?, ?, ?, ?)",
                  (metin, _zaman(zaman), not_id, satir_id, vt.simdi(), kim))
        hid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.gecmis_yaz(c, kim, "hatirlatma", "hatirlatma:%d" % hid, None, {"zaman": _zaman(zaman)})
    return hid


def liste(hepsi=False):
    tablolar()
    if hepsi:
        return vt.oku("SELECT * FROM hatirlatma ORDER BY zaman DESC LIMIT 200")
    return vt.oku("SELECT * FROM hatirlatma WHERE durum IN ('bekliyor', 'gonderildi') ORDER BY zaman")


def durum_yaz(hid, durum, kim, zaman=None):
    if durum not in ("tamam", "iptal", "bekliyor"):
        raise Hata("Geçersiz durum.")
    tablolar()
    with vt.Islem() as c:
        if zaman:
            c.execute("UPDATE hatirlatma SET durum = ?, zaman = ? WHERE id = ?", (durum, _zaman(zaman), int(hid)))
        else:
            c.execute("UPDATE hatirlatma SET durum = ? WHERE id = ?", (durum, int(hid)))
        vt.gecmis_yaz(c, kim, "hatirlatma_" + durum, "hatirlatma:%d" % int(hid))


def ertele(hid, kim, dakika=10):
    z = time.strftime("%Y-%m-%d %H:%M", time.localtime(time.time() + int(dakika) * 60))
    durum_yaz(hid, "bekliyor", kim, z)
    return z


def yuk(h_):
    sessiz = bool(vt.ayar_oku("bildirim_sessiz", True))
    return {"baslik": "⏰ Hatırlatma", "metin": h_["metin"], "id": h_["id"], "etiket": "hatirlatma-%d" % h_["id"], "sessiz": sessiz,
            "adres": "/#not/%d" % h_["not_id"] if h_.get("not_id") else "/#hatirlatmalar"}


def sirasi_gelenler():
    tablolar()
    return vt.oku("SELECT * FROM hatirlatma WHERE durum = 'bekliyor' AND zaman <= ? ORDER BY zaman LIMIT 20", time.strftime("%Y-%m-%d %H:%M"))


def bir_tur():
    """Zamanı gelen hatırlatmaları gönderir. Hiç cihaz kayıtlı değilse de «gönderildi» olur (uygulamada listede kırmızı görünür)."""
    for h_ in sirasi_gelenler():
        n, _ = herkese(yuk(h_))
        with vt.Islem() as c:
            c.execute("UPDATE hatirlatma SET durum = 'gonderildi', gonderim = ? WHERE id = ? AND durum = 'bekliyor'", (vt.simdi(), h_["id"]))


def _uye_turu(u):
    with vt.baglam(u):
        if os.path.exists(vt.dosya()):
            bir_tur()


async def zamanlayici():
    while True:
        await asyncio.sleep(20)
        try:
            if ayar.kok_hazir():
                await asyncio.to_thread(bir_tur)
                from . import kimlik as K      # 1.6: her üyenin kendi hatırlatmaları, kendi cihazlarına
                for u in await asyncio.to_thread(K.acik_uyeler):
                    try:
                        await asyncio.to_thread(_uye_turu, u)
                    except Exception:      # noqa: BLE001
                        pass
        except Exception:      # noqa: BLE001 — bir sonraki turda yeniden denenir
            pass
