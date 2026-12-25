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
import re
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
        k = vt.ac_kilitsiz()
        k.executescript(SEMA)
        if "tekrar" not in {r[1] for r in k.execute("PRAGMA table_info(hatirlatma)").fetchall()}:
            k.execute("ALTER TABLE hatirlatma ADD COLUMN tekrar TEXT")      # 2.5.0: «her sabah», «pazartesi günleri» → haftanın günleri «0,1,2»
    _TABLO.add(p)


_GUN_AD = ("pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi", "pazar")


_DK = re.compile(r"^dk:(\d{1,3})@([0-2]\d:[0-5]\d)-([0-2]\d:[0-5]\d)(?:#(\d{4}-\d\d-\d\d))?$")
# «sa:08:00,20:00*2!0,4@2026-12-25>2026-12-30»: günde birkaç saat; *N = N günde bir (@tarihten sayılır), !günler, @ilk gün, >son gün
_SA = re.compile(r"^sa:([0-2]\d:[0-5]\d(?:,[0-2]\d:[0-5]\d){0,11})(?:\*(\d{1,3}))?(?:!([0-6](?:,[0-6]){0,6}))?(?:@(\d{4}-\d\d-\d\d))?(?:>(\d{4}-\d\d-\d\d))?$")


def tekrar_duzelt(t):
    """«0,2,4» (0 = pazartesi) → aynı biçim ya da None. Bozuksa Hata."""
    if not t:
        return None
    if str(t).startswith("ay:"):
        if str(t)[3:].isdigit() and 1 <= int(str(t)[3:]) <= 31:
            return "ay:%d" % int(str(t)[3:])
        raise Hata("Tekrar günü geçersiz.")
    if str(t).startswith("dk:"):      # 2.6.3: «dk:60@08:00-22:00» her gün o saatler arasında; sonda «#2026-12-25» varsa yalnız o gün
        m = _DK.match(str(t))
        if not m or not 5 <= int(m[1]) <= 720 or m[2] > m[3] or max(m[2], m[3]) > "23:59":
            raise Hata("Tekrar aralığı geçersiz.")
        return str(t)
    if str(t).startswith("sa:"):
        from datetime import date
        m = _SA.match(str(t))
        try:
            ok = m and max(m[1].split(",")) < "24:00" and (not m[2] or (1 <= int(m[2]) <= 366 and m[4])) and all(date.fromisoformat(x) for x in (m[4], m[5]) if x) and not (m[4] and m[5] and m[4] > m[5])
        except ValueError:
            ok = False
        if not ok:
            raise Hata("Tekrar saatleri geçersiz.")
        return "sa:" + ",".join(sorted(set(m[1].split(",")))) + str(t)[3 + len(m[1]):]
    try:
        g = sorted({int(x) for x in str(t).split(",")})
    except ValueError:
        raise Hata("Tekrar günleri geçersiz.") from None
    if not g or g[0] < 0 or g[-1] > 6:
        raise Hata("Tekrar günleri geçersiz.")
    return ",".join(map(str, g))


def tekrar_yazi(t, kisa=False):
    m = _DK.match(str(t or ""))
    if m:
        n = int(m[1])
        a = "saat başı" if n == 60 and m[2].endswith(":00") else "%s saatte bir" % ("%g" % (n / 60)).replace(".", ",") if n % 60 == 0 or n == 90 else "%d dakikada bir" % n
        return a if kisa else "%s%s (%s–%s)" % ("" if m[4] else "her gün ", a, m[2], m[3])
    m = _SA.match(str(t or ""))
    if m:
        tek = m[4] and m[4] == m[5]
        n = int(m[2] or 1)
        g = "" if tek else ("%d haftada bir" % (n // 7) if n % 7 == 0 else "%d günde bir" % n) if n > 1 else tekrar_yazi(m[3]) if m[3] else "her gün"
        son = "" if tek or not m[5] else " (son gün %s.%s)" % (m[5][8:], m[5][5:7])
        return (g + " " + " ve ".join(m[1].replace(",", ", ").rsplit(", ", 1)) + son).strip()
    if str(t or "").startswith("ay:"):
        return "her ayın son günü" if t == "ay:31" else "her ayın %s. günü" % t[3:]
    g = [int(x) for x in str(t or "").split(",") if x != ""]
    return "" if not g else "her gün" if len(g) == 7 else "hafta içi her gün" if g == [0, 1, 2, 3, 4] else "hafta sonu" if g == [5, 6] else "her " + ", ".join(_GUN_AD[x] for x in g)


def sonraki(zaman, tekrar, simdi=None):
    """Tekrarlayan hatırlatmanın sıradaki zamanı (geçmişte kalmaz; bilgisayar bir hafta kapalı kalsa da tek bildirim gelir)."""
    from datetime import datetime, timedelta
    z, simdi = datetime.strptime(zaman, "%Y-%m-%d %H:%M"), simdi or datetime.now()
    m = _DK.match(tekrar)
    if m:      # aralık bittiyse None
        gun = datetime.strptime(m[4], "%Y-%m-%d").date() if m[4] else max(z, simdi).date()
        for i in range(2 if not m[4] else 1):
            g = gun + timedelta(days=i)
            b, s = (datetime.combine(g, datetime.strptime(x, "%H:%M").time()) for x in (m[2], m[3]))
            while b <= s:
                if b > z and b > simdi:
                    return b.strftime("%Y-%m-%d %H:%M")
                b += timedelta(minutes=int(m[1]))
        return None
    m = _SA.match(tekrar)
    if m:
        from datetime import date
        bas, son, n = m[4] and date.fromisoformat(m[4]), m[5] and date.fromisoformat(m[5]), int(m[2] or 1)
        gunler = {int(x) for x in m[3].split(",")} if m[3] else set(range(7))
        g = max(x for x in (z.date(), simdi.date(), bas) if x)
        for _ in range(800):
            if son and g > son:
                return None
            if g.weekday() in gunler and (n == 1 or (g - bas).days % n == 0):
                for s in m[1].split(","):
                    k = datetime.combine(g, datetime.strptime(s, "%H:%M").time())
                    if k > z and k > simdi:
                        return k.strftime("%Y-%m-%d %H:%M")
            g += timedelta(days=1)
        return None
    if tekrar.startswith("ay:"):      # «31» = ayın son günü; kısa aylarda son güne düşer
        import calendar
        y, a = simdi.year, simdi.month
        while True:
            k = datetime(y, a, min(int(tekrar[3:]), calendar.monthrange(y, a)[1]), z.hour, z.minute)
            if k > simdi and k > z:
                return k.strftime("%Y-%m-%d %H:%M")
            y, a = (y + 1, 1) if a == 12 else (y, a + 1)
    g = {int(x) for x in tekrar.split(",")}
    if z.date() < simdi.date():
        z = datetime.combine(simdi.date() - timedelta(days=1), z.time())
    while True:
        z += timedelta(days=1)
        if z.weekday() in g and z > simdi:
            return z.strftime("%Y-%m-%d %H:%M")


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


def kur(metin, zaman, kim, not_id=None, satir_id=None, tekrar=None):
    metin = (metin or "").strip()[:500]
    if not metin:
        raise Hata("Hatırlatma metni boş.")
    tablolar()
    tekrar = tekrar_duzelt(tekrar)
    if tekrar:      # aynı tekrar ikinci kez kurulmasın (her sabah iki bildirim gelirdi)
        x = vt.tek("SELECT id FROM hatirlatma WHERE metin = ? AND tekrar = ? AND durum = 'bekliyor' AND SUBSTR(zaman, 12) = ?", metin, tekrar, _zaman(zaman)[11:])
        if x:
            return x["id"]
    with vt.Islem() as c:
        c.execute("INSERT INTO hatirlatma (metin, zaman, not_id, satir_id, olusturma, kim, tekrar) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (metin, _zaman(zaman), not_id, satir_id, vt.simdi(), kim, tekrar))
        hid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        vt.gecmis_yaz(c, kim, "hatirlatma", "hatirlatma:%d" % hid, None, {"zaman": _zaman(zaman)})
    return hid


def liste(hepsi=False):
    tablolar()
    if hepsi:
        l = vt.oku("SELECT * FROM hatirlatma ORDER BY zaman DESC LIMIT 200")
    else:
        l = vt.oku("SELECT * FROM hatirlatma WHERE durum IN ('bekliyor', 'gonderildi') ORDER BY zaman")
    return [dict(x, tekrar_yazi=tekrar_yazi(x.get("tekrar"))) for x in l]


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
    x = vt.tek("SELECT * FROM hatirlatma WHERE id = ?", int(hid))
    if x and x.get("tekrar"):      # tekrarlayanda dizi kendi saatinde kalır: bu seferlik ayrı kurulur, dizi sıradakine geçer
        kur(x["metin"], z, kim, x.get("not_id"), x.get("satir_id"))
        s = sonraki(x["zaman"], x["tekrar"])
        durum_yaz(hid, "bekliyor" if s else "tamam", kim, s)
    else:
        durum_yaz(hid, "bekliyor", kim, z)
    return z


def yuk(h_):
    sessiz = bool(vt.ayar_oku("bildirim_sessiz", True))
    return {"baslik": "⏰ Hatırlatma", "metin": h_["metin"], "id": h_["id"], "etiket": "hatirlatma-%d" % h_["id"], "sessiz": sessiz,
            "adres": "/#not/%d" % h_["not_id"] if h_.get("not_id") else "/#hatirlatmalar"}


# ------------------------------------------------------------------ 2.6.3: telefonun kendi içinde çalan hatırlatmalar
# İşletme sahibi 25.12.2026: «İnternet kapalı olsa da hatırlatsın, bilgisayardan bağımsız olsun.» Telefon önümüzdeki günlerin listesini alır, alarmı kendisi kurar ve çalar.
def telefon_listesi(cihaz, gun=30, en_cok=400, simdi=None):
    """[{id, metin, ms, tekrar}] — tekrarlar tek tek açılmış olarak. Hangi telefonun hangi listeyi aldığı yazılır."""
    from datetime import datetime, timedelta
    tablolar()
    simdi = simdi or datetime.now()
    sinir, l = simdi + timedelta(days=gun), []
    for h_ in vt.oku("SELECT * FROM hatirlatma WHERE durum = 'bekliyor' ORDER BY zaman"):
        z, i = h_["zaman"], 0
        while z and (i == 0 or datetime.strptime(z, "%Y-%m-%d %H:%M") <= sinir) and i < 200:
            l.append({"id": h_["id"], "metin": h_["metin"], "ms": int(datetime.strptime(z, "%Y-%m-%d %H:%M").timestamp() * 1000), "tekrar": tekrar_yazi(h_.get("tekrar"))})
            z, i = sonraki(z, h_["tekrar"], datetime.strptime(z, "%Y-%m-%d %H:%M")) if h_.get("tekrar") else None, i + 1
    l = sorted(l, key=lambda x: x["ms"])[:en_cok]
    with vt.Islem() as c:
        vt.ayar_yaz(c, "hatirlat_telefon", {"t": time.time(), "cihaz": str(cihaz)[:80], "idler": sorted({x["id"] for x in l})})
    return l


def telefonda_mi(h_):
    """Son 3 günde liste almış ve bu hatırlatmayı (ya da tekrarının bir öncekini) içinde görmüş bir telefon varsa o çalar."""
    d = vt.ayar_oku("hatirlat_telefon") or {}
    return isinstance(d, dict) and time.time() - float(d.get("t") or 0) < 3 * 86400 and (h_["id"] in (d.get("idler") or []) or bool(h_.get("tekrar")) and h_["id"] > max(d.get("idler") or [0]) and h_.get("kim") is not None and _dizi_onceki(h_, d))


def _dizi_onceki(h_, d):
    return any(x["id"] in (d.get("idler") or []) for x in vt.oku("SELECT id FROM hatirlatma WHERE metin = ? AND id < ? ORDER BY id DESC LIMIT 60", h_["metin"], h_["id"]))


def telefondan(isler, kim):
    """Telefonda basılan düğmeler: [{id, metin, ms, ne: tamam|ertele|bitir}]. İnternet yokken basılanlar sonradan gelir; aynı iş iki kez gelse de zararsızdır. Döner: işlenen sayısı."""
    from datetime import datetime
    tablolar()
    n = 0
    for x in (isler if isinstance(isler, list) else [])[:200]:
        try:
            hid, metin, ne, z = int(x["id"]), str(x["metin"])[:500], x["ne"], datetime.fromtimestamp(int(x["ms"]) / 1000).strftime("%Y-%m-%d %H:%M")
        except (KeyError, TypeError, ValueError, OverflowError, OSError):
            continue
        n += 1
        dizi = vt.oku("SELECT * FROM hatirlatma WHERE metin = ? AND id >= ? AND durum IN ('bekliyor', 'gonderildi')", metin, hid)
        for h_ in dizi:
            if ne == "bitir" and h_.get("tekrar") and h_["durum"] == "bekliyor":      # «Bugünlük yeter»
                s = sonraki(z[:10] + " 23:59", h_["tekrar"], datetime.strptime(z[:10] + " 23:59", "%Y-%m-%d %H:%M"))
                durum_yaz(h_["id"], "bekliyor" if s else "iptal", kim, s)
            elif h_["zaman"] <= z and (h_["durum"] == "gonderildi" or not h_.get("tekrar")):
                durum_yaz(h_["id"], "tamam", kim)
    return n


def sirasi_gelenler():
    tablolar()
    return vt.oku("SELECT * FROM hatirlatma WHERE durum = 'bekliyor' AND zaman <= ? ORDER BY zaman LIMIT 20", time.strftime("%Y-%m-%d %H:%M"))


def bir_tur():
    """Zamanı gelen hatırlatmaları gönderir. Hiç cihaz kayıtlı değilse de «gönderildi» olur (uygulamada listede kırmızı görünür)."""
    for h_ in sirasi_gelenler():
        if not telefonda_mi(h_):      # telefon kendi içindeki alarmla çalıyor; aynı şey iki kez gelmesin
            herkese(yuk(h_))
        son = str(vt.ayar_oku("jarvis_son_hatirlatma") or "")      # işlemden ÖNCE: veritabanı kilidi içten içe alınamaz
        with vt.Islem() as c:
            t = h_.get("tekrar")
            c.execute("UPDATE hatirlatma SET durum = 'gonderildi', gonderim = ?, tekrar = NULL WHERE id = ? AND durum = 'bekliyor'", (vt.simdi(), h_["id"]))
            s = sonraki(h_["zaman"], t) if t else None
            if t:      # sıradaki kurulur; önceki tekrarın «gönderildi» satırı listede birikmesin
                if t.startswith(("dk:", "sa:")):
                    c.execute("UPDATE hatirlatma SET durum = 'tamam' WHERE metin = ? AND durum = 'gonderildi' AND id < ?", (h_["metin"], h_["id"]))
                else:
                    c.execute("UPDATE hatirlatma SET durum = 'tamam' WHERE metin = ? AND durum = 'gonderildi' AND id < ? AND SUBSTR(zaman, 12) = ?", (h_["metin"], h_["id"], h_["zaman"][11:]))
            if s:
                c.execute("INSERT INTO hatirlatma (metin, zaman, not_id, satir_id, olusturma, kim, tekrar) VALUES (?, ?, ?, ?, ?, ?, ?)",
                          (h_["metin"], s, h_.get("not_id"), h_.get("satir_id"), vt.simdi(), h_.get("kim"), t))
                yeni = c.execute("SELECT last_insert_rowid()").fetchone()[0]
                if son == str(h_["id"]):      # «hatırlatmayı sil» sıradakini silsin
                    vt.ayar_yaz(c, "jarvis_son_hatirlatma", yeni)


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
