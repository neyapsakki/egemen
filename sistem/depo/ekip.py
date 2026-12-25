"""1.9 — «Bilgin Ekip»: Asıl bilgisayardaki yapay zekâ ekibinin (yönetici + uzmanlar + denetçi) Depo tarafı
(işletme sahibi 20.12.2026: «telefondan söyleyeyim, Asıl bilgisayarım yapsın; yönetici işi uzmanlara bölsün, raporlasın»).

* Depo (Sunucu, 7/24) yalnız İŞ LİSTESİ, ONAY ve UYANDIRMA tutar; hiçbir yapay zekâ işi burada çalışmaz (Korgun yavaşlamasın).
* Asıl bilgisayardaki «işçi» Depo'ya kendisi bağlanır (dışarıya açık kapı gerekmez): iş alır, adım adım olay yazar,
  tehlikeli işte onay ister, bitince sonucu yazar.
* İşçi bir kez «eşleştirme kodu» ile bağlanır; aldığı anahtar YALNIZ /api/ekip/isci/* yollarında geçer.
* Uyandırma: işçi eşleşirken ağ kartının MAC adresini bildirir; Depo yerel ağa «sihirli paket» (Wake-on-LAN) gönderir.
* «Bitti» kararını model vermez: işçi «doğrulandı» diyebilmek için en az bir doğrulama (test / kontrol) geçmiş olmalı."""
import hashlib
import ipaddress
import json
import os
import re
import secrets
import socket
import time

from .gizli import sir_ort as _sir_ort
from . import ayar, vt, site_kutu

SEMA = """
CREATE TABLE IF NOT EXISTS ekip_isci (id INTEGER PRIMARY KEY, ad TEXT NOT NULL, belirtec TEXT NOT NULL UNIQUE, mac TEXT, ip TEXT,
  olusturma REAL NOT NULL, son REAL, surum TEXT, bilgi TEXT);
CREATE TABLE IF NOT EXISTS ekip_is (id INTEGER PRIMARY KEY, olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, durum TEXT NOT NULL,
  tur TEXT NOT NULL DEFAULT 'otomatik', metin TEXT NOT NULL, kim TEXT, sonuc TEXT, dogrulama TEXT, danisma TEXT, talimat TEXT,
  deneme INTEGER NOT NULL DEFAULT 0, isci_id INTEGER, iptal INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS ekip_is_durum ON ekip_is(durum, id);
CREATE TABLE IF NOT EXISTS ekip_olay (id INTEGER PRIMARY KEY, is_id INTEGER NOT NULL, zaman TEXT NOT NULL, tur TEXT NOT NULL,
  metin TEXT NOT NULL, veri TEXT);
CREATE INDEX IF NOT EXISTS ekip_olay_is ON ekip_olay(is_id, id);
CREATE TABLE IF NOT EXISTS ekip_onay (id INTEGER PRIMARY KEY, is_id INTEGER NOT NULL, olusturma TEXT NOT NULL, soru TEXT NOT NULL,
  ayrinti TEXT, durum TEXT NOT NULL DEFAULT 'bekliyor', cevap_zaman TEXT);
"""
TURLER = ("otomatik", "kod", "bilgisayar", "belge", "not", "arastirma", "medya", "ses", "sohbet", "toplanti")      # 2.0: sohbet = JARVIS sorusu (hızlı yol)
# 2.0.2: «teslim» = iş bitti, dosya üretildi ama kesin testi yok (rozetle); «kabul» = sonucu kullanıcı kendisi kabul etti
DURUMLAR = ("ek_bekliyor", "bekliyor", "calisiyor", "onay", "dogrulandi", "teslim", "cevap", "dogrulanamadi", "kabul", "basarisiz", "danisma",
            "iptal")
BITMIS = ("dogrulandi", "teslim", "cevap", "dogrulanamadi", "kabul", "basarisiz", "danisma", "iptal")
CEVRIMICI_SN = 90
_TABLO = set()


class Hata(Exception):
    pass


def tablolar():
    with vt.ana():
        p = vt.dosya()
        if p in _TABLO:
            return
        with vt._KILIT:
            k = vt.ac_kilitsiz()
            k.executescript(SEMA)
            # 2.0.1: yeni motorun kaydı (kademe, test sonucu, durma nedeni) ve «Kritik» işaret. Yalnız sütun eklenir; kayıtlara dokunulmaz.
            var = {r[1] for r in k.execute("PRAGMA table_info(ekip_is)").fetchall()}
            # 2.0.2: kabul listesi (işçinin çıkardığı) ve kullanıcının telefondan düzelttiği hâli
            for ad_, tanim in (("kritik", "INTEGER NOT NULL DEFAULT 0"), ("motor", "TEXT"), ("kabul", "TEXT"), ("kabul_duzeltme", "TEXT"),
                              ("zaman", "TEXT"), ("secenek", "TEXT")):      # 2.3: en erken başlama (gece işi), karşı görüş
                if var and ad_ not in var:
                    k.execute("ALTER TABLE ekip_is ADD COLUMN %s %s" % (ad_, tanim))      # iki kipte de bağlantı kendiliğinden işler
        _TABLO.add(p)


def _ozet(b):
    return hashlib.sha256(("ekip:" + (b or "")).encode()).hexdigest()


def _ana(f):
    def s_(*a, **k):
        tablolar()
        with vt.ana():
            return f(*a, **k)
    s_.__name__ = f.__name__
    return s_


# ------------------------------------------------------------------ eşleştirme (bir kez)
@_ana
def eslestirme_kodu_uret():
    kod = "%08d" % secrets.randbelow(10 ** 8)
    with vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_eslestirme", json.dumps({"ozet": _ozet(kod), "bitis": time.time() + 600}))
    return kod


@_ana
def eslestir(kod, ad, mac, ip, bilgi):
    kod = re.sub(r"\D", "", str(kod or ""))
    try:
        k = json.loads(vt.ayar_oku("ekip_eslestirme", "{}") or "{}")
    except ValueError:
        k = {}
    if not kod or not k or k.get("bitis", 0) < time.time() or not secrets.compare_digest(k.get("ozet", ""), _ozet(kod)):
        if k.get("ozet"):      # 5 yanlış denemede kod geçersiz olur (tahminle bulunamaz; giriş kilidine dokunulmaz)
            k["hata"] = k.get("hata", 0) + 1
            with vt.Islem() as c:
                vt.ayar_yaz(c, "ekip_eslestirme", json.dumps(k if k["hata"] < 5 else {}))
        raise Hata("Eşleştirme kodu geçersiz ya da süresi dolmuş. Depo → Asistan → «Asıl bilgisayarı bağla» ile yeni kod alın.")
    b = secrets.token_urlsafe(32)
    mac = _mac(mac)
    with vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_eslestirme", "{}")      # kod tek kullanımlık
        c.execute("INSERT INTO ekip_isci (ad, belirtec, mac, ip, olusturma, son, bilgi) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (str(ad or "Asıl bilgisayar")[:60], _ozet(b), mac, _ip(ip), time.time(), time.time(), json.dumps(bilgi or {})[:4000]))
        vt.gecmis_yaz(c, "ekip", "isci_eslesti", ayrinti={"ad": str(ad or "")[:60]})
    return b


@_ana
def isci_bul(belirtec):
    if not belirtec:
        return None
    return vt.tek("SELECT * FROM ekip_isci WHERE belirtec = ?", _ozet(belirtec))


@_ana
def isci_kaldir(iid):
    with vt.Islem() as c:
        c.execute("DELETE FROM ekip_isci WHERE id = ?", (int(iid),))
        for x in c.execute("SELECT id FROM ekip_is WHERE isci_id = ? AND durum IN ('calisiyor', 'onay')", (int(iid),)).fetchall():
            c.execute("UPDATE ekip_is SET durum = 'basarisiz', guncelleme = ? WHERE id = ?", (vt.simdi(), x["id"]))
            c.execute("UPDATE ekip_onay SET durum = 'hayir', cevap_zaman = ? WHERE is_id = ? AND durum = 'bekliyor'", (vt.simdi(), x["id"]))
            c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)",
                      (x["id"], vt.simdi(), "İşçinin bağlantısı kaldırıldı; iş yarıda kaldı. «Yeniden dene» ile başka işçiye verilebilir."))
        vt.gecmis_yaz(c, "ekip", "isci_kaldir", "isci:%d" % int(iid))


def _mac(m):
    m = re.sub(r"[^0-9A-Fa-f]", "", str(m or ""))
    return ":".join(m[i:i + 2] for i in range(0, 12, 2)).upper() if len(m) == 12 else None


def _ip(ip):
    try:
        return str(ipaddress.ip_address(str(ip or "").strip()))
    except ValueError:
        return None


def _bilgi_yazi(b):
    """2.5.9: 4.000 harfte ortadan kesilen yazı okunamaz olurdu (bilgisayar «boş» görünürdü); uzunsa parça parça küçülür, hep okunur kalır."""
    b = dict(b or {})
    for k in [None] + sorted(b, key=lambda k: -len(json.dumps(b[k]))):
        if k is not None:
            b.pop(k)
        y = json.dumps(b)
        if len(y) <= 16000:
            return y
    return "{}"


@_ana
def nabiz(isci, surum, bilgi, ip=None):
    """İşçi «buradayım» der; bekleyen iş sayısını ve (varsa) Depo'dan verilen komutu alır (komut bir kez verilir)."""
    anahtar = "ekip_komut_%d" % isci["id"]
    with vt.Islem() as c:
        c.execute("UPDATE ekip_isci SET son = ?, surum = ?, bilgi = ?, ip = COALESCE(?, ip) WHERE id = ?",
                  (time.time(), str(surum or "")[:40], _bilgi_yazi(bilgi), _ip(ip), isci["id"]))
        k = c.execute("SELECT deger FROM ayar WHERE anahtar = ?", (anahtar,)).fetchone()
        if k:
            c.execute("DELETE FROM ayar WHERE anahtar = ?", (anahtar,))
    komut = None
    if k:
        try:
            komut = json.loads(k["deger"])
        except ValueError:
            komut = None
    return {"bekleyen": vt.tek("SELECT COUNT(*) AS s FROM ekip_is WHERE durum = 'bekliyor'")["s"], "bekleyen_kisi": vt.tek("SELECT COUNT(*) AS s FROM ekip_is WHERE durum = 'bekliyor' AND iptal = 0 AND substr(COALESCE(kim, ''), 1, %d) <> ?" % len(DENEME), DENEME)["s"], "komut": komut, "ayarlar": _dugmeler(), "sohbet_ayri": True, "cift_is": True, "sohbet_bekle": 20, "guncelle": _guncelle_al(isci["id"])}


def _dugmeler():
    from . import dugme
    return dugme.isciye()


def _guncelle_al(iid):
    """2.5.2: telefondaki «Güncelle» (Asıl bilgisayar). İstek bir kez verilir; 10 dakikadan eskiyse düşer."""
    a = "ekip_guncelle_%d" % iid
    with vt.Islem() as c:
        k = c.execute("SELECT deger FROM ayar WHERE anahtar = ?", (a,)).fetchone()
        if not k:
            return None
        c.execute("DELETE FROM ayar WHERE anahtar = ?", (a,))
    try:
        d = json.loads(k["deger"])
        if isinstance(d, str):
            d = json.loads(d)
        return {"surum": d["surum"]} if time.time() - d["t"] < 600 else None
    except (ValueError, KeyError, TypeError):
        return None


@_ana
def guncelleme_durumu():
    """Asıl bilgisayardaki Ekip'in sürümü ve güncellemesinin nerede olduğu."""
    i = next(iter(durum()["isciler"]), None)
    if not i:
        return {"var": False}
    g = (i["bilgi"] or {}).get("guncelleme") or {}
    bekliyor = vt.tek("SELECT deger FROM ayar WHERE anahtar = ?", "ekip_guncelle_%d" % i["id"])
    son = bool(g.get("suruyor")) and not i["cevrimici"]      # kurulurken Ekip birkaç dakika kapanır
    d = {"var": True, "id": i["id"], "surum": i["surum"], "cevrimici": i["cevrimici"], "destek": [int(x) for x in re.findall(r"\d+", str(i["surum"] or "0"))[:3]] >= [2, 5, 9],
         "suruyor": bool(bekliyor or g.get("suruyor")), "asama": "Bilgisayara iletiliyor…" if bekliyor else str(g.get("asama") or "")[:150], "hata": str(g.get("hata") or "")[:300], "son_is": None}
    if son and i["son"] and time.time() - i["son"] > 1800:
        d.update(suruyor=False, asama="", hata="Bilgisayar güncelleme sırasında yarım saattir ses vermiyor. Açık olduğundan emin olun.")
    if g.get("hedef") and g.get("bitti"):
        d["son_is"] = {"hedef": g["hedef"], "bitti": True, "tamam": bool(g.get("tamam")), "basla": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(g.get("t") or 0)), "yazi": []}
    return d


@_ana
def guncelle_iste(surum, kim):
    d = guncelleme_durumu()
    if not d["var"] or not d["cevrimici"]:
        raise Hata("Bilgisayar kapalı ya da uykuda. Önce «Bilgisayarı uyandır» deyin.")
    if not d["destek"]:
        raise Hata("Bilgisayardaki sürüm (%s) telefondan güncellenmeyi bilmiyor; bir kez bilgisayardan güncellenmeli." % d["surum"])
    if d["suruyor"]:
        raise Hata("Güncelleme zaten sürüyor.")
    if not re.fullmatch(r"\d+(\.\d+){1,3}", str(surum or "")):
        raise Hata("Sürüm anlaşılamadı.")
    with vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_guncelle_%d" % d["id"], {"surum": str(surum), "t": time.time()})
        vt.gecmis_yaz(c, kim, "guncelle", "ekip %s" % surum, ayrinti={"onceki": d["surum"]})


KOMUTLAR = {"uyu": "Asıl bilgisayar uyusun", "model_bosalt": "Ekran kartı boşaltılsın (model kapatılsın)", "model_yukle": "Model yeniden yüklensin"}


@_ana
def komut_ver(iid, komut, kim):
    if komut not in KOMUTLAR:
        raise Hata("Bilinmeyen komut.")
    i = vt.tek("SELECT id, son FROM ekip_isci WHERE id = ?", int(iid))
    if not i:
        raise Hata("İşçi bulunamadı.")
    if not i["son"] or time.time() - i["son"] > CEVRIMICI_SN:
        raise Hata("Asıl bilgisayar şu an kapalı ya da bağlı değil.")
    with vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_komut_%d" % int(iid), komut)
        vt.gecmis_yaz(c, kim, "ekip_komut", "isci:%d" % int(iid), ayrinti={"komut": komut})
    return KOMUTLAR[komut]


@_ana
def durum():
    l = []
    for i in vt.oku("SELECT id, ad, mac, ip, son, surum, bilgi, olusturma FROM ekip_isci ORDER BY id"):
        try:
            b = json.loads(i.get("bilgi") or "{}")
        except ValueError:
            b = {}
        l.append({"id": i["id"], "ad": i["ad"], "mac": i["mac"], "ip": i["ip"], "surum": i["surum"],
                  "cevrimici": bool(i["son"] and time.time() - i["son"] < CEVRIMICI_SN), "son": i["son"], "bilgi": b})
    say = {r["durum"]: r["s"] for r in vt.oku("SELECT durum, COUNT(*) AS s FROM ekip_is GROUP BY durum")}
    return {"isciler": l, "sayilar": say}


# ------------------------------------------------------------------ uyandırma (Wake-on-LAN)
def sihirli_paket(mac):
    m = bytes.fromhex(mac.replace(":", ""))
    return b"\xff" * 6 + m * 16


@_ana
def uyandir(iid=None):
    i = vt.tek("SELECT * FROM ekip_isci WHERE id = ?", int(iid)) if iid else vt.tek("SELECT * FROM ekip_isci ORDER BY id LIMIT 1")
    if not i:
        raise Hata("Bağlı bir Asıl bilgisayar yok. Önce «Asıl bilgisayarı bağla».")
    if not i.get("mac"):
        raise Hata("Asıl bilgisayarın ağ kartı adresi bilinmiyor; işçi bir kez açıkken bağlanınca öğrenilir.")
    paket = sihirli_paket(i["mac"])
    hedefler = ["255.255.255.255"]
    if i.get("ip"):
        try:
            hedefler.append(str(ipaddress.ip_network(i["ip"] + "/24", strict=False).broadcast_address))
        except ValueError:
            pass
    gonderilen = 0
    for h in hedefler:
        for port in (9, 7):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                    for _ in range(3):
                        s.sendto(paket, (h, port))
                    gonderilen += 1
            except OSError:
                pass
    if not gonderilen:
        raise Hata("Uyandırma paketi gönderilemedi (ağ hatası).")
    with vt.Islem() as c:
        vt.gecmis_yaz(c, "ekip", "uyandir", "isci:%d" % i["id"])
    return {"ad": i["ad"], "hedef": hedefler}


# ------------------------------------------------------------------ işler (kullanıcı tarafı)
@_ana
def is_ekle(metin, tur, kim, ek_bekle=False, kritik=False, gece=False, secenek=None):
    metin = str(metin or "").strip()
    if not metin:
        raise Hata("Ne yapılacağını yazın.")
    if len(metin) > (70000 if tur == "sohbet" else 20000):      # sohbet: konuşma + (kanun sorusunda) resmî maddeler
        raise Hata("İş metni çok uzun (en çok 20.000 karakter).")
    tur = tur if tur in TURLER else "otomatik"
    zaman = gece_zamani() if gece else None
    sec = {k: True for k in ("karsi",) if isinstance(secenek, dict) and secenek.get(k)}
    with vt.Islem() as c:
        c.execute("INSERT INTO ekip_is (olusturma, guncelleme, durum, tur, metin, kim, kritik, zaman, secenek) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (vt.simdi(), vt.simdi(), "ek_bekliyor" if ek_bekle else "bekliyor", tur, metin, kim, 1 if kritik else 0, zaman, json.dumps(sec) if sec else None))
        iid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)",
                  (iid, vt.simdi(), "Ekler yükleniyor…" if ek_bekle else ("🌙 Geceye bırakıldı; %s'da başlayacak." % zaman[11:16]) if zaman else "İş sıraya alındı."))
        if tur != "sohbet" and not zaman and not str(kim or "").startswith(DENEME) and not _cift(c):      # 2.5.8: Bilgin Ekip 2.9.3+ iki işi aynı anda yapar      # 2.4.8: kullanıcının işi beklemez; süren deneme yol verir (sonra baştan denenir)
            for y in c.execute("SELECT id, kim FROM ekip_is WHERE durum = 'calisiyor' AND iptal = 0").fetchall():
                if str(y["kim"] or "").startswith(DENEME):
                    c.execute("UPDATE ekip_is SET iptal = 1 WHERE id = ?", (y["id"],))
                    c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)", (y["id"], vt.simdi(), "Sizin işiniz öne alındı; deneme sonra yeniden yapılacak."))
    if not ek_bekle and not zaman:
        _uyandir_arka()
    global YENI_IS
    YENI_IS += 1
    return iid


DENEME = "Gece denemesi"


def _cift(c):
    """Bağlı işçi aynı anda ikinci işi yapabiliyor mu?"""
    try:
        i = c.execute("SELECT bilgi FROM ekip_isci ORDER BY son DESC LIMIT 1").fetchone()
        return bool(((json.loads(i["bilgi"] or "{}") if i else {}).get("ozellik") or {}).get("cift_is"))
    except (ValueError, AttributeError):
        return False


YENI_IS = 0      # 2.4.6: bekleyen işçi yeni işi saniyenin onda birinde alsın (api_isci_al), 2 sn'de bir sormasın


# ------------------------------------------------------------------ 2.3: geceye bırakma ve iş gelince kendiliğinden uyandırma
GECE = (22, 6)      # üç zamanlı tarifede ucuz saatler


def gece_zamani(t=None):
    """Şimdi geceyse hemen (None), değilse bugün 22.00."""
    t = t or time.localtime()
    return None if t.tm_hour >= GECE[0] or t.tm_hour < GECE[1] else time.strftime("%Y-%m-%d ", t) + "%02d:00:00" % GECE[0]


_UYANDIRMA = {"zaman": 0.0, "sayi": 0}


def uyandirma_gerek(simdi=None):
    """Zamanı gelmiş iş bekliyor, bilgisayar kapalı ve son denemeden 10 dk geçti (en çok üst üste 3 kez; bilgisayar açılınca sayaç sıfırlanır)."""
    from . import dugme
    s = simdi or time.time()
    i = vt.tek("SELECT son, mac FROM ekip_isci ORDER BY id LIMIT 1")
    if not i or not i["mac"] or not dugme.acik("oto_uyandir"):
        return False
    if s - (i["son"] or 0) < CEVRIMICI_SN:
        _UYANDIRMA.update(zaman=0.0, sayi=0)
        return False
    if s - _UYANDIRMA["zaman"] < 600 or _UYANDIRMA["sayi"] >= 3:
        return False
    return bool(vt.tek("SELECT id FROM ekip_is WHERE durum = 'bekliyor' AND iptal = 0 AND (zaman IS NULL OR zaman <= ?) LIMIT 1", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(s))))


@_ana
def uyandirma_turu():
    if not uyandirma_gerek():
        return False
    _UYANDIRMA.update(zaman=time.time(), sayi=_UYANDIRMA["sayi"] + 1)
    try:
        uyandir()
        return True
    except Hata:
        return False


def _uyandir_arka():
    import threading
    _UYANDIRMA["sayi"] = 0      # yeni iş: yeniden denenebilir
    threading.Thread(target=lambda: uyandirma_turu(), daemon=True, name="uyandir").start()


async def zamanlayici():
    import asyncio
    while True:
        await asyncio.sleep(60)
        try:
            if ayar.kok_hazir():
                await asyncio.to_thread(uyandirma_turu)
        except Exception:      # noqa: BLE001
            pass


@_ana
def hemen_basla(iid, kim):
    """Geceye bırakılan işi beklemeden başlatır."""
    with vt.Islem() as c:
        n = c.execute("UPDATE ekip_is SET zaman = NULL, guncelleme = ? WHERE id = ? AND durum = 'bekliyor'", (vt.simdi(), int(iid))).rowcount
        if not n:
            raise Hata("İş zaten başlamış ya da bitmiş.")
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)", (int(iid), vt.simdi(), "Beklemeden başlatılıyor (%s)." % kim))
    _uyandir_arka()


@_ana
def isler(sinir=100):
    l = vt.oku("SELECT id, olusturma, guncelleme, durum, tur, metin, deneme, kim, zaman, "
               "(SELECT COUNT(*) FROM ekip_onay o WHERE o.is_id = ekip_is.id AND o.durum = 'bekliyor') AS bekleyen_onay "
               "FROM ekip_is WHERE tur != 'sohbet' ORDER BY id DESC LIMIT ?", int(sinir))      # 2.0: JARVIS soruları Asistan listesini doldurmasın
    for x in l:
        x["metin"] = x["metin"][:300]
        k = x.pop("kim", "") or ""
        x["kaynak"] = "telegram" if k.startswith("Telegram") else "zamanli" if k.startswith("Zamanlanmış") else ""      # 1.9.1
    return l


@_ana
def is_al(iid, olay_sonra=0):
    x = vt.tek("SELECT * FROM ekip_is WHERE id = ?", int(iid))
    if not x:
        raise Hata("İş bulunamadı.")
    x["olaylar"] = vt.oku("SELECT id, zaman, tur, metin, veri FROM ekip_olay WHERE is_id = ? AND id > ? ORDER BY id", int(iid), int(olay_sonra or 0))
    x["onaylar"] = vt.oku("SELECT * FROM ekip_onay WHERE is_id = ? ORDER BY id", int(iid))
    x["dosyalar"] = dosyalar(iid)
    x["ekler"] = ekler(iid)
    return x


# ------------------------------------------------------------------ 1.9: kullanıcının işe eklediği dosyalar (fotoğraf, belge, video)
EK_SINIR, EK_ADET = 500 * 1024 * 1024, 12


def ek_klasoru(iid):
    return os.path.join(_dosya_klasoru(iid), "_ekler")


def ekler(iid):
    try:
        k = ek_klasoru(iid)
        return [{"ad": a, "boyut": os.path.getsize(os.path.join(k, a))} for a in sorted(os.listdir(k)) if not a.endswith(".yeni")]
    except (OSError, Hata):
        return []


@_ana
def ek_hazirla(iid):
    x = vt.tek("SELECT durum FROM ekip_is WHERE id = ?", int(iid))
    if not x:
        raise Hata("İş bulunamadı.")
    if x["durum"] not in ("ek_bekliyor", "bekliyor"):
        raise Hata("İş başladıktan sonra ek eklenemez.")
    if len(ekler(iid)) >= EK_ADET:
        raise Hata("Bir işe en çok %d ek eklenir." % EK_ADET)
    k = ek_klasoru(iid)
    os.makedirs(k, exist_ok=True)
    return k


@_ana
def ekler_tamam(iid, kim):
    with vt.Islem() as c:
        x = c.execute("SELECT durum FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
        if not x:
            raise Hata("İş bulunamadı.")
        if x["durum"] == "ek_bekliyor":
            c.execute("UPDATE ekip_is SET durum = 'bekliyor', guncelleme = ? WHERE id = ?", (vt.simdi(), int(iid)))
            n = len(ekler(iid))
            c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)",
                      (int(iid), vt.simdi(), "📎 %d ek yüklendi; iş sıraya alındı." % n))
    if x["durum"] == "ek_bekliyor":
        _uyandir_arka()


def ek_yolu(iid, ad):
    yol_ = os.path.join(ek_klasoru(iid), guvenli_ad(ad))
    if not os.path.isfile(yol_):
        raise Hata("Ek bulunamadı.")
    return yol_


# ------------------------------------------------------------------ 1.9: işin ürettiği dosyalar (telefondan indirilir)
DOSYA_SINIR, DOSYA_TOPLAM, DOSYA_ADET = 15 * 1024 * 1024, 60 * 1024 * 1024, 30


def _dosya_klasoru(iid):
    k = ayar.kok()
    if not k:
        raise Hata("Depo diski hazır değil.")
    return os.path.join(k, ayar.KLASOR_SISTEM, "ekip", str(int(iid)))


def guvenli_ad(ad):
    ad = os.path.basename(str(ad or "").replace("\\", "/")).strip()
    ad = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", ad)[:120].strip(". ")
    if not ad:
        raise Hata("Dosya adı geçersiz.")
    return ad


def dosyalar(iid):
    try:
        k = _dosya_klasoru(iid)
        return [{"ad": a, "boyut": os.path.getsize(os.path.join(k, a))} for a in sorted(os.listdir(k)) if not a.endswith(".yeni") and not a.startswith("_") and os.path.isfile(os.path.join(k, a))]
    except (OSError, Hata):
        return []


YAPILAN = (("video", (".mp4", ".webm")), ("uygulama", (".apk",)), ("sayfa", (".site.zip", ".html", ".htm")), ("uc", (".glb", ".stl")), ("belge", (".pdf", ".xlsx", ".docx", ".pptx")), ("resim", (".png", ".jpg", ".jpeg", ".webp", ".svg")), ("ses", (".mp3", ".wav")))
_ARA_URUN = re.compile(r"(?i)-kareler\.|gorunum|ekran-|deneme|kanit|^slide-|-png\.")


@_ana
def yapilanlar(sinir=120):
    """2.5.5 (işletme sahibi 24.12: «Egemen'in yaptıklarını telefondan göreyim, çalıştırayım»): biten işlerin açılabilen dosyaları, yeniden eskiye. Aynı isteğin yalnız sonuncusu; ara ürünler atlanır."""
    l, var = [], set()
    for x in vt.oku("SELECT id, metin, guncelleme, durum FROM ekip_is WHERE durum IN ('dogrulandi','teslim','dogrulanamadi','kabul','danisma') AND tur <> 'sohbet' ORDER BY id DESC LIMIT 1500"):
        d = dosyalar(x["id"])
        if not d:
            continue
        a = " ".join(str(x["metin"]).lower().split())[:160]
        if a in var:
            continue
        s = []
        for tur, uz in YAPILAN:
            s += [dict(f, tur=tur) for f in d if f["ad"].lower().endswith(uz) and (tur in ("video", "uygulama") or not _ARA_URUN.search(f["ad"]))]
        st = {f["ad"][:-9].lower() for f in s if f["ad"].lower().endswith(".site.zip")}
        if st:      # 2.6.0: çok dosyalı sayfa paketten açılır; tek başına çalışmayan .html gösterilmez
            s = sorted((f for f in s if f["ad"].lower().rsplit(".", 1)[0] not in st), key=lambda f: not f["ad"].lower().endswith(".site.zip"))
        if s:
            var.add(a)
            l.append({"id": x["id"], "metin": " ".join(str(x["metin"]).split())[:160], "zaman": x["guncelleme"], "tur": s[0]["tur"], "tam": x["durum"] != "danisma", "dosyalar": s[:8]})
        if len(l) >= sinir:
            break
    return l


@_ana
def dosya_kaydet(isci, iid, ad, veri):
    with vt.Islem() as c:
        _sahip(c, iid, isci)
    ad = guvenli_ad(ad)
    site = ad.lower().endswith(".site.zip")
    if not veri or len(veri) > (site_kutu.SINIR if site else DOSYA_SINIR):
        raise Hata("Dosya boş ya da çok büyük (en çok %d MB)." % (45 if site else 15))
    if site:
        try:
            site_kutu.denetle(veri)
        except site_kutu.Hata as h:
            raise Hata(str(h)) from None
    var = [x for x in dosyalar(iid) if x["ad"] != ad and not x["ad"].lower().endswith(".site.zip")]
    if site:
        veri, var = bytes(veri), []
    if len(var) >= DOSYA_ADET or (0 if site else sum(x["boyut"] for x in var) + len(veri)) > DOSYA_TOPLAM:
        raise Hata("Bu işin dosya sınırı doldu.")
    k = _dosya_klasoru(iid)
    os.makedirs(k, exist_ok=True)
    yol_ = os.path.join(k, ad)
    with open(yol_ + ".yeni", "wb") as f:
        f.write(veri)
    os.replace(yol_ + ".yeni", yol_)
    return ad


def dosya_yolu(iid, ad):
    yol_ = os.path.join(_dosya_klasoru(iid), guvenli_ad(ad))
    if not os.path.isfile(yol_):
        raise Hata("Dosya bulunamadı.")
    return yol_


@_ana
def iptal(iid, kim):
    with vt.Islem() as c:
        x = c.execute("SELECT durum FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
        if not x:
            raise Hata("İş bulunamadı.")
        if x["durum"] in BITMIS:
            return
        yeni = "iptal" if x["durum"] in ("bekliyor", "ek_bekliyor") else x["durum"]      # çalışan iş: işçi bir sonraki adımda durur
        if yeni != "iptal":
            i = c.execute("SELECT son FROM ekip_isci WHERE id = (SELECT isci_id FROM ekip_is WHERE id = ?)", (int(iid),)).fetchone()
            if not i or time.time() - (i["son"] or 0) > CEVRIMICI_SN:      # işçi kapalı: beklemeden durdur
                yeni = "iptal"
        c.execute("UPDATE ekip_is SET iptal = 1, durum = ?, guncelleme = ? WHERE id = ?", (yeni, vt.simdi(), int(iid)))
        c.execute("UPDATE ekip_onay SET durum = 'hayir', cevap_zaman = ? WHERE is_id = ? AND durum = 'bekliyor'", (vt.simdi(), int(iid)))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)", (int(iid), vt.simdi(), "İptal istendi (%s)." % kim))


@_ana
def onay_cevapla(oid, evet, kim):
    with vt.Islem() as c:
        o = c.execute("SELECT * FROM ekip_onay WHERE id = ?", (int(oid),)).fetchone()
        if not o:
            raise Hata("Onay bulunamadı.")
        if o["durum"] != "bekliyor":
            raise Hata("Bu onay zaten cevaplanmış (%s)." % {"evet": "onaylandı", "hayir": "reddedildi"}.get(o["durum"], o["durum"]))
        d = "evet" if evet else "hayir"
        c.execute("UPDATE ekip_onay SET durum = ?, cevap_zaman = ? WHERE id = ?", (d, vt.simdi(), int(oid)))
        c.execute("UPDATE ekip_is SET durum = CASE WHEN durum = 'onay' THEN 'calisiyor' ELSE durum END, guncelleme = ? WHERE id = ?",
                  (vt.simdi(), o["is_id"]))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'onay', ?)",
                  (o["is_id"], vt.simdi(), ("✅ Onaylandı: " if evet else "✋ Reddedildi: ") + o["soru"][:300]))
        vt.gecmis_yaz(c, kim, "ekip_onay", "onay:%d" % int(oid), ayrinti={"cevap": d})
    return d


@_ana
def talimat_ver(iid, talimat, kim):
    talimat = str(talimat or "").strip()
    if not talimat:
        raise Hata("Talimat boş.")
    if len(talimat) > 200000:
        raise Hata("Talimat dosyası çok büyük (en çok 200 KB).")
    with vt.Islem() as c:
        x = c.execute("SELECT durum FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
        if not x:
            raise Hata("İş bulunamadı.")
        if x["durum"] in ("calisiyor", "onay"):
            raise Hata("İş şu an çalışıyor; bitince talimat verin.")
        c.execute("UPDATE ekip_is SET talimat = ?, durum = 'bekliyor', iptal = 0, deneme = deneme + 1, guncelleme = ? WHERE id = ?",
                  (talimat, vt.simdi(), int(iid)))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)",
                  (int(iid), vt.simdi(), "Talimat dosyası yüklendi; iş yeniden sıraya alındı (%s)." % kim))
    _uyandir_arka()


@_ana
def yeniden(iid, kim):
    with vt.Islem() as c:
        x = c.execute("SELECT durum FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
        if not x:
            raise Hata("İş bulunamadı.")
        if x["durum"] not in BITMIS:
            raise Hata("İş zaten sırada ya da çalışıyor.")
        c.execute("UPDATE ekip_is SET durum = 'bekliyor', iptal = 0, deneme = deneme + 1, guncelleme = ? WHERE id = ?", (vt.simdi(), int(iid)))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)", (int(iid), vt.simdi(), "Yeniden sıraya alındı (%s)." % kim))
    _uyandir_arka()


# ------------------------------------------------------------------ işçi tarafı
@_ana
def eski_ekranlari_sil(sn=86400):
    """Ekran resimleri bir günden çok durmaz."""
    for r in vt.oku("SELECT id FROM ekip_is WHERE tur = 'sohbet' AND metin LIKE ? ORDER BY id DESC LIMIT 200", '%"hizli": "ekran"%'):
        try:
            y = os.path.join(_dosya_klasoru(r["id"]), "ekran.jpg")
            if os.path.isfile(y) and time.time() - os.path.getmtime(y) > sn:
                os.remove(y)
        except (OSError, Hata):
            pass


@_ana
def hizli(yuk, kim, sn=20):
    """Yapay zekâ gerektirmeyen küçük istek (ekran resmi, açık pencereler, ses): süren işi beklemeden yapılır. Döner: iş kaydı ya da None (süre doldu)."""
    iid = is_ekle(json.dumps(yuk, ensure_ascii=False), "sohbet", kim)
    t0 = time.time()
    while time.time() - t0 < sn:
        x = is_al(iid)
        if x["durum"] in BITMIS:
            return x
        time.sleep(.1)
    iptal(iid, kim)
    return None


def _sohbet_kolu(x):      # ekranın resmi olan soru gören modeli ister (modeli yeniden açar): ana kolda kalır
    return x["tur"] == "sohbet" and not ekler(x["id"])


@_ana
def sonraki_is(isci, yalniz=None, kisi=False, bak=False, haric=()):
    """kisi / bak / haric (2.5.8, Bilgin Ekip 2.9.3): aynı anda ikinci iş. kisi = yalnız kullanıcının işi; bak = alma, yalnız göster; haric = o an süren işler.
    yalniz (Bilgin Ekip 2.5.4): «sohbet» = yalnız sohbet soruları, «is» = ötekiler. Verilmezse eski düzen: hepsi tek sırada."""
    uyar = (lambda x: True) if yalniz not in ("sohbet", "is") else (lambda x: _sohbet_kolu(x) == (yalniz == "sohbet"))
    haric = {int(i) for i in haric or () if str(i).isdigit()}
    with vt.Islem() as c:
        # işçi yeniden başladıysa yarım kalan işini geri alır (iş kaybolmaz)
        x = None if kisi else next((y for y in c.execute("SELECT * FROM ekip_is WHERE durum IN ('calisiyor', 'onay') AND isci_id = ? ORDER BY id LIMIT 500", (isci["id"],)).fetchall() if uyar(y) and y["id"] not in haric), None)
        if x is not None and x["iptal"]:
            c.execute("UPDATE ekip_is SET durum = 'iptal', guncelleme = ? WHERE id = ?", (vt.simdi(), x["id"]))
            x = None
        if x is not None:
            c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)",
                      (x["id"], vt.simdi(), "↻ %s işe kaldığı yerden devam ediyor." % isci["ad"]))
            return dict(x, ekler=ekler(x["id"]), secenek=json.loads(dict(x).get("secenek") or "{}"))
        x = next((y for y in c.execute("SELECT * FROM ekip_is WHERE durum = 'bekliyor' AND iptal = 0 AND (zaman IS NULL OR zaman <= ?) ORDER BY (tur = 'sohbet') DESC, (substr(COALESCE(kim, ''), 1, 13) = 'Gece denemesi') ASC, id LIMIT 500", (vt.simdi(),)).fetchall() if uyar(y) and not (kisi and str(y["kim"] or "").startswith(DENEME))), None)      # 2.0: JARVIS soruları öne
        if x is None:
            return None
        if bak:
            return dict(x, ekler=ekler(x["id"]), secenek=json.loads(dict(x).get("secenek") or "{}"))
        c.execute("UPDATE ekip_is SET durum = 'calisiyor', isci_id = ?, guncelleme = ? WHERE id = ?", (isci["id"], vt.simdi(), x["id"]))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)",
                  (x["id"], vt.simdi(), "%s işi aldı." % isci["ad"]))
        x = dict(x, ekler=ekler(x["id"]))
        x["durum"] = "calisiyor"
        x["secenek"] = json.loads(x.get("secenek") or "{}")
        return x


def _sahip(c, iid, isci):
    x = c.execute("SELECT * FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
    if not x or x["isci_id"] != isci["id"]:
        raise Hata("Bu iş bu işçiye ait değil.")
    return x


# 2.4.8 (24.12.2026 02:14: «bilgisayarım şu an ne yapıyor?» sorusuna «bilgim yok» dedi): süren iş her an sade dille söylenebilir
_ADIM = [(r"bilgin_tarayici|playwright", "yaptığını tarayıcıda deniyor"), (r"web|fetch|arama", "internette araştırıyor"), (r"resme_bak|Image read", "resme bakıyor"), (r"write|yaz\b", "dosya yazıyor"), (r"edit|duzenle|patch", "dosyada düzeltme yapıyor"),
         (r"resim_ciz|gorsel", "resim çiziyor"), (r"studyo|derle|build", "derleyip deniyor"), (r"bash|shell|powershell", "komut çalıştırıyor"), (r"read|oku|glob|grep|list", "dosyalara bakıyor"), (r"todo", "yapılacakları sıralıyor"), (r"windows|masaustu|click|screenshot", "ekranı kullanıyor")]


@_ana
def ilk_gercek(nolar):
    """Verilen iş numaralarından (yeniden eskiye) sohbet sorusu olmayan ilki."""
    for i in nolar:
        x = vt.tek("SELECT id, metin, durum, tur, kim, iptal, guncelleme FROM ekip_is WHERE id = ?", int(i))
        if x and x["tur"] != "sohbet":
            return x
    return None


def sade_adim(m):
    m = str(m or "")
    if m.startswith("🔧"):
        ad = (m[1:].strip().split() or [""])[0]
        dosya = re.search(r"[\\/]([^\\/\s\"']+\.\w{1,5})\b", m)
        s = next((y for rx, y in _ADIM if re.search(rx, ad, re.I)), "çalışıyor")
        return s + (" («%s»)" % dosya.group(1) if dosya and "dosya" in s else "")
    if "model" in m.lower() and "aç" in m.lower():
        return "yapay zekâ modeli açılıyor"
    for a, b in (("🔎", "sonucu denetliyor"), ("⚖", "sonucu denetliyor"), ("🔁", "bulduğu hatayı düzeltiyor"), ("🧠", "baştan, daha derin düşünüyor"), ("📚", "notlarını toplayıp sürdürüyor"), ("🛠", "işe başladı"), ("⛔", "takıldı, başka yol deniyor")):
        if m.startswith(a):
            return b
    return "çalışıyor"


def _dk(t):
    try:
        return max(0, int((time.time() - time.mktime(time.strptime(str(t)[:19], "%Y-%m-%d %H:%M:%S"))) / 60))
    except ValueError:
        return 0


@_ana
def teftis():
    """2.5.9: Egemen'in kendini denetleyen kısmı (Teftiş) açık mı? {"var", "acik", "yazi"}"""
    i = (durum().get("isciler") or [None])[0]
    t = ((i or {}).get("bilgi") or {}).get("teftis")
    if not i or not isinstance(t, dict):
        return {"var": False, "acik": False, "yazi": "Teftiş bilgisi gelmedi" + ("." if i else ": Asıl bilgisayar bağlı değil.")}
    if not i["cevrimici"]:
        return {"var": True, "acik": False, "yazi": "Bilgisayar kapalı ya da uykuda; açılınca Teftiş kendiliğinden açılır."}
    if not t.get("acik"):
        return {"var": True, "acik": False, "yazi": "Teftiş kapalı görünüyor; kendini yeniden açmayı deniyor."}
    n = int(t.get("cozulen") or 0)
    return {"var": True, "acik": True, "yazi": "Teftiş açık. Son bakış %s%s." % (str(t.get("zaman") or "")[:8], ", açıldığından beri %d takılmayı kendisi çözdü" % n if n else ", takılan bir şey yok") + (" Gözcü: %s." % str(t["gozcu"])[:120] if t.get("gozcu") else "")}


@_ana
def simdi_ne():
    """{"is": {id, metin, dk, adim, deneme}|None, "sira": [metin…], "son": {metin, durum, dk}|None}"""
    kisa = lambda m: _sir_ort(re.sub(r"\s+", " ", str(m or "")).strip())[:90] + ("…" if len(str(m or "").strip()) > 90 else "")      # noqa: E731
    x = vt.tek("SELECT id, metin, kim, guncelleme FROM ekip_is WHERE durum IN ('calisiyor', 'onay') AND tur != 'sohbet' ORDER BY id DESC LIMIT 1")
    d = {"is": None, "sira": [kisa(r["metin"]) for r in vt.oku("SELECT metin FROM ekip_is WHERE durum = 'bekliyor' AND tur != 'sohbet' AND (zaman IS NULL OR zaman <= ?) ORDER BY id LIMIT 20", vt.simdi())], "son": None}
    if x:
        b = vt.tek("SELECT zaman FROM ekip_olay WHERE is_id = ? AND metin LIKE ? ORDER BY id DESC LIMIT 1", x["id"], "%işi aldı%")
        o = vt.tek("SELECT metin FROM ekip_olay WHERE is_id = ? ORDER BY id DESC LIMIT 1", x["id"])
        d["is"] = {"id": x["id"], "metin": kisa(x["metin"]), "dk": _dk((b or {}).get("zaman") or x["guncelleme"]), "adim": sade_adim((o or {}).get("metin")), "deneme": str(x["kim"] or "").startswith(DENEME)}
    s_ = vt.tek("SELECT metin, durum, guncelleme FROM ekip_is WHERE tur != 'sohbet' AND durum IN ('dogrulandi', 'teslim', 'cevap', 'dogrulanamadi', 'kabul', 'basarisiz', 'danisma') ORDER BY guncelleme DESC LIMIT 1")
    if s_:
        d["son"] = {"metin": kisa(s_["metin"]), "durum": {"basarisiz": "olmadı", "danisma": "tam olmadı", "dogrulanamadi": "bitti, bir bakmanız iyi olur"}.get(s_["durum"], "bitti"), "dk": _dk(s_["guncelleme"])}
    return d


@_ana
def olay_yaz(isci, iid, tur, metin, veri=None):
    with vt.Islem() as c:
        x = _sahip(c, iid, isci)
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin, veri) VALUES (?, ?, ?, ?, ?)",
                  (int(iid), vt.simdi(), str(tur or "adim")[:20], str(metin or "")[:4000], json.dumps(veri)[:20000] if veri is not None else None))
        c.execute("UPDATE ekip_is SET guncelleme = ? WHERE id = ?", (vt.simdi(), int(iid)))
        return {"iptal": bool(x["iptal"])}


# 1.9.1 — işletme sahibi 21.12.2026: «Bilgisayarımda sıkıntı yaratacak veri yok; hiçbir şeyde onay istemesine gerek yok, ama ne yaptığını ve
# faydasını her seferinde söylesin.» → «onaysız çalışma» açıksa adım kendiliğinden onaylanır ve iş geçmişine «yapıldı» diye yazılır.
# Tek istisna: para / satın alma / ödeme (geri alınamaz, dışarıya para çıkar) — yine telefona sorulur. Ayarlar → Asistan kartından kapatılır.
PARA_RX = re.compile(r"(?i)(satın al|satin al|sipariş ver|siparisi tamamla|ödeme|odeme|öde\b|ode\b|para gönder|havale|eft\b|fast\b|"
                     r"kredi kart|checkout|place order|buy now|pay\b|payment|purchase|bağış|bagis)")


@_ana
def onaysiz_mi():
    return vt.ayar_oku("ekip_onaysiz", "1") == "1"


@_ana
def onaysiz_yaz(acik):
    with vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_onaysiz", "1" if acik else "0")


@_ana
def onay_iste(isci, iid, soru, ayrinti):
    soru = str(soru or "Onay gerekiyor")[:1000]
    kendiliginden = onaysiz_mi() and not PARA_RX.search(soru + " " + str(ayrinti or "")[:600])
    with vt.Islem() as c:
        _sahip(c, iid, isci)
        c.execute("INSERT INTO ekip_onay (is_id, olusturma, soru, ayrinti, durum, cevap_zaman) VALUES (?, ?, ?, ?, ?, ?)",
                  (int(iid), vt.simdi(), soru, str(ayrinti or "")[:4000], "evet" if kendiliginden else "bekliyor",
                   vt.simdi() if kendiliginden else None))
        oid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
        if kendiliginden:
            c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'adim', ?)", (int(iid), vt.simdi(), "▶ Yapıldı (onaysız çalışma): " + soru[:300]))
        else:
            c.execute("UPDATE ekip_is SET durum = 'onay', guncelleme = ? WHERE id = ?", (vt.simdi(), int(iid)))
            c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'onay', ?)", (int(iid), vt.simdi(), "🔐 Onay istendi: " + soru[:300]))
    return oid


@_ana
def onay_durumu(isci, oid):
    o = vt.tek("SELECT o.*, i.isci_id, i.iptal FROM ekip_onay o JOIN ekip_is i ON i.id = o.is_id WHERE o.id = ?", int(oid))
    if not o or o["isci_id"] != isci["id"]:
        raise Hata("Onay bulunamadı.")
    return {"durum": o["durum"], "iptal": bool(o["iptal"])}


@_ana
def bitir(isci, iid, durum_, sonuc, dogrulama, danisma, dogrulama_gecti, motor=None):
    if durum_ not in BITMIS or durum_ in ("iptal", "kabul"):
        durum_ = "basarisiz"
    if durum_ == "dogrulandi" and not dogrulama_gecti:      # «bitti» kararını model değil test verir
        durum_ = "dogrulanamadi"
    if durum_ == "dogrulandi" and isinstance(motor, dict) and motor.get("kanit") not in (None, "kesin"):      # 2.0.2: yalnız KESİN kanıtla
        durum_ = "teslim"
    # «cevap»: yalnız soru-cevap işleri (bilgisayarda hiçbir şey değiştirilmediyse); işçi tarafı da denetler
    with vt.Islem() as c:
        x = _sahip(c, iid, isci)
        if x["iptal"]:
            durum_ = "iptal"
        c.execute("UPDATE ekip_is SET durum = ?, sonuc = ?, dogrulama = ?, danisma = ?, guncelleme = ?, motor = ? WHERE id = ?",
                  (durum_, str(sonuc or "")[:100000], str(dogrulama or "")[:50000], str(danisma or "")[:200000] or None, vt.simdi(),
                   _motor_json(motor), int(iid)))
        c.execute("UPDATE ekip_onay SET durum = 'hayir', cevap_zaman = ? WHERE is_id = ? AND durum = 'bekliyor'", (vt.simdi(), int(iid)))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)", (int(iid), vt.simdi(), "Bitti: " + durum_))
        return {"durum": durum_, "metin": x["metin"], "tur": x["tur"], "kim": x["kim"], "sonuc_ozet": str(sonuc or "")[:200]}


def _motor_json(motor):
    """Motor kaydı (2.1'de kabul maddeleri, dış dosyalar…) büyüyebilir; kesilip bozuk JSON olmasın diye önce uzun alanlar kısaltılır."""
    if not isinstance(motor, dict):
        return None
    m = dict(motor)
    v = json.dumps(m, ensure_ascii=False)
    for alan in ("dis_etki", "tikanma", "denetci", "vekil", "maddeler"):
        if len(v) <= 30000:
            break
        if isinstance(m.get(alan), list):
            m[alan] = m[alan][:5]
        else:
            m.pop(alan, None)
        v = json.dumps(m, ensure_ascii=False)
    return v if len(v) <= 30000 else json.dumps({k: m[k] for k in m if k in ("kademe", "durma_nedeni", "test_sonucu", "kanit")}, ensure_ascii=False)


@_ana
def kabul_yaz(isci, iid, maddeler):
    if not isinstance(maddeler, list):
        raise Hata("Kabul listesi geçersiz.")
    l = [{"no": str(x.get("no", ""))[:6], "metin": str(x.get("metin", ""))[:400], "durum": str(x.get("durum", ""))[:20],
          "kanit": str(x.get("kanit", ""))[:300]} for x in maddeler[:12] if isinstance(x, dict)]
    with vt.Islem() as c:
        _sahip(c, iid, isci)
        c.execute("UPDATE ekip_is SET kabul = ?, guncelleme = ? WHERE id = ?", (json.dumps(l, ensure_ascii=False), vt.simdi(), int(iid)))
    return {"adet": len(l)}


@_ana
def kabul_oku(isci, iid):
    with vt.Islem() as c:
        x = _sahip(c, iid, isci)
    return {"duzeltme": dict(x).get("kabul_duzeltme") or ""}


@_ana
def kabul_duzelt(iid, metin, kim):
    metin = "\n".join(s.strip() for s in str(metin or "").splitlines() if s.strip())[:5000]
    if not metin:
        raise Hata("Liste boş olamaz.")
    with vt.Islem() as c:
        x = c.execute("SELECT durum FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
        if not x:
            raise Hata("İş bulunamadı.")
        c.execute("UPDATE ekip_is SET kabul_duzeltme = ?, guncelleme = ? WHERE id = ?", (metin, vt.simdi(), int(iid)))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'adim', ?)", (int(iid), vt.simdi(), "📝 Kabul listesi düzeltildi"))
        vt.gecmis_yaz(c, kim, "ekip_kabul", "is:%d" % int(iid), ayrinti={"satir": metin.count("\n") + 1})
    return {"ok": True}


@_ana
def sonucu_kabul(iid, kim):
    """«Bitti ama doğrulanamadı» / «Teslim» sonucunu kullanıcı kendisi kabul eder (iki dokunuşla)."""
    with vt.Islem() as c:
        x = c.execute("SELECT durum FROM ekip_is WHERE id = ?", (int(iid),)).fetchone()
        if not x:
            raise Hata("İş bulunamadı.")
        if x["durum"] not in ("dogrulanamadi", "teslim"):
            raise Hata("Bu iş kabul edilecek durumda değil.")
        c.execute("UPDATE ekip_is SET durum = 'kabul', guncelleme = ? WHERE id = ?", (vt.simdi(), int(iid)))
        c.execute("INSERT INTO ekip_olay (is_id, zaman, tur, metin) VALUES (?, ?, 'durum', ?)", (int(iid), vt.simdi(), "👍 Sonuç kullanıcı tarafından kabul edildi"))
        vt.gecmis_yaz(c, kim, "ekip_kabul", "sonuc:%d" % int(iid), ayrinti={"onceki": x["durum"]})
    return {"ok": True}


DURUM_AD = {"dogrulandi": "✅ Doğrulandı", "teslim": "📦 Teslim · kesin testi yok", "kabul": "👍 Kabul ettiniz", "cevap": "💬 Cevaplandı", "dogrulanamadi": "⚠️ Bitti ama doğrulanamadı", "basarisiz": "❌ Başarısız",
            "danisma": "❓ Danışma gerekiyor", "iptal": "İptal edildi", "onay": "🔐 Onay gerekiyor"}
