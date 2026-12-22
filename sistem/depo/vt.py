"""Veritabanı: SQLite (tek dosya, 10 TB diskte .sistem\\depo.sqlite). WAL kipi; her yazma tek kilitle sıraya girer.

Neden SQLite: tek kullanıcı; Korgun'un PostgreSQL'ine hiç dokunmamak; disk başka bilgisayara takılınca tek dosya yeter.
Her değişiklik «gecmis» tablosuna yazılır (kim, ne zaman, ne yaptı, önceki hâli) — yanlışlıkla silinen / değişen geri alınır."""
import asyncio
import contextvars
import json
import os
import re
import sqlite3
import threading
import time

from . import ayar, pgvt

SEMA = """
CREATE TABLE IF NOT EXISTS kullanici (id INTEGER PRIMARY KEY, ad TEXT UNIQUE NOT NULL, parola TEXT NOT NULL, olusturma TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS oturum (belirtec TEXT PRIMARY KEY, kullanici_id INTEGER NOT NULL, cihaz TEXT, olusturma REAL NOT NULL,
  son REAL NOT NULL, kalici INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS giris_deneme (ip TEXT NOT NULL, zaman REAL NOT NULL);
CREATE TABLE IF NOT EXISTS not_ (id INTEGER PRIMARY KEY, baslik TEXT NOT NULL, klasor TEXT NOT NULL, sabit INTEGER NOT NULL DEFAULT 0,
  olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, silindi TEXT);
CREATE TABLE IF NOT EXISTS satir (id INTEGER PRIMARY KEY, not_id INTEGER NOT NULL, sira REAL NOT NULL, tur TEXT NOT NULL,
  metin TEXT NOT NULL DEFAULT '', neden TEXT NOT NULL DEFAULT '', dosya TEXT, dosya_ad TEXT, boyut INTEGER, mime TEXT, ses TEXT,
  olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, silindi TEXT);
CREATE INDEX IF NOT EXISTS satir_not ON satir(not_id, sira);
CREATE TABLE IF NOT EXISTS yazi (id INTEGER PRIMARY KEY, baslik TEXT NOT NULL, kisa TEXT NOT NULL UNIQUE, ozet TEXT NOT NULL DEFAULT '',
  durum TEXT NOT NULL DEFAULT 'taslak', olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL, yayin TEXT, silindi TEXT);
CREATE TABLE IF NOT EXISTS blok (id INTEGER PRIMARY KEY, yazi_id INTEGER NOT NULL, sira REAL NOT NULL, tur TEXT NOT NULL,
  metin TEXT NOT NULL DEFAULT '', dosya TEXT, dosya_ad TEXT, mime TEXT, kaynak_satir INTEGER, olusturma TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS blok_yazi ON blok(yazi_id, sira);
CREATE TABLE IF NOT EXISTS gecmis (id INTEGER PRIMARY KEY, zaman TEXT NOT NULL, kim TEXT NOT NULL, islem TEXT NOT NULL, hedef TEXT,
  onceki TEXT, ayrinti TEXT);
CREATE TABLE IF NOT EXISTS cop (id INTEGER PRIMARY KEY, zaman TEXT NOT NULL, tur TEXT NOT NULL, ad TEXT NOT NULL, eski_yol TEXT,
  cop_yol TEXT, kayit TEXT);
CREATE TABLE IF NOT EXISTS ayar (anahtar TEXT PRIMARY KEY, deger TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS yedek_kayit (id INTEGER PRIMARY KEY, tur TEXT NOT NULL, basla TEXT NOT NULL, bit TEXT, durum TEXT NOT NULL,
  boyut INTEGER, ayrinti TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS ara USING fts5(tur UNINDEXED, kimlik UNINDEXED, metin, tokenize='unicode61 remove_diacritics 2');
"""

_KILIT = threading.Lock()
_BAG = None

# 1.6 (işletme sahibi 16.12.2026): Depo'ya kalıcı kullanıcılar. Yönetici (siz) ana veritabanını kullanır (yeri değişmedi).
# Her üyenin notları, ayarları, geçmişi, çöp kutusu KENDİ veritabanında: C:\BilginDepo\kullanicilar\u<no>\depo.sqlite (hız için C'de).
# Hangi veritabanının kullanılacağını istek başına AKTIF belirler (girişte atanır). Giriş / kullanıcı tabloları her zaman ana veritabanında.
AKTIF = contextvars.ContextVar("depo_aktif_uye", default=None)
_BAGLAR = {}


def uye():
    """Şu anki istek bir üyeninse üye kaydı (id, ad, rol, klasor, kota_gb), yöneticiyse / arka plansa None."""
    return AKTIF.get()


class baglam:
    """with vt.baglam(uye_ya_da_None): ... — o blok o kişinin veritabanıyla çalışır (None = ana / yönetici)."""

    def __init__(self, u):
        self.u = u if (u and u.get("rol") == "uye") else None

    def __enter__(self):
        self.t = AKTIF.set(self.u)
        return self.u

    def __exit__(self, *a):
        AKTIF.reset(self.t)
        return False


def ana():
    """Ana veritabanı (giriş, kullanıcılar, genel ayarlar) — hangi kişi adına çalışılırsa çalışılsın."""
    return baglam(None)


_PG = {"dsn": None, "bakildi": False}


def pg():
    """PostgreSQL açıksa bağlantı bilgisi, değilse None (SQLite). Bir kez okunur; pg_tazele() ile yeniden."""
    if not _PG["bakildi"]:
        _PG["dsn"] = pgvt.ayar_oku(ayar.PROGRAM, ayar.gizli_oku)
        _PG["bakildi"] = True
    return _PG["dsn"]


def pg_tazele():
    _PG["bakildi"] = False
    kapat()


def dosya():
    u = AKTIF.get()
    if pg():
        return "pg:" + (pgvt.uye_sema(u["id"]) if u else pgvt.ANA_SEMA)
    if u:
        return os.path.join(ayar.uye_vt_klasoru(u["id"]), "depo.sqlite")
    return ayar.yol(ayar.KLASOR_SISTEM, "depo.sqlite")


def ac():
    with _KILIT:
        return ac_kilitsiz()


def kapat():
    global _BAG
    with _KILIT:
        for c in list(_BAGLAR.values()):
            try:
                c.close()
            except Exception:      # noqa: BLE001
                pass
        _BAGLAR.clear()
        _BAG = None


def kapat_yol(p):
    with _KILIT:
        c = _BAGLAR.pop(p, None)
        if c is not None:
            try:
                c.close()
            except Exception:      # noqa: BLE001
                pass


def simdi():
    return time.strftime("%Y-%m-%d %H:%M:%S")


class Islem:
    """with Islem() as c: ... — tek yazma işlemi (BEGIN IMMEDIATE … COMMIT); hata olursa hiçbiri yazılmaz."""

    def __enter__(self):
        _KILIT.acquire()
        try:
            self.c = ac_kilitsiz()
            self.c.execute("BEGIN IMMEDIATE")
        except Exception:
            _KILIT.release()
            raise
        return self.c

    def __exit__(self, t, v, tb):
        try:
            self.c.execute("ROLLBACK" if t else "COMMIT")
        finally:
            _KILIT.release()
        return False


_BAG_YOL = [None]


def ac_kilitsiz():
    global _BAG
    if AKTIF.get():                     # 1.6: üyenin kendi veritabanı (C'de)
        p = dosya()
        c = _BAGLAR.get(p)
        if c is None:
            c = _BAGLAR[p] = _yeni_bag(p)
        return c
    if _BAG is not None and _BAG_YOL[0] != dosya():      # disk başka harfle takıldı: yeni yoldan aç
        try:
            _BAG.close()
        except Exception:      # noqa: BLE001
            pass
        _BAG = None
    if _BAG is None:
        _BAG_YOL[0] = dosya()
        _BAG = _yeni_bag(dosya())
    return _BAG


def _yeni_bag(p):
    if p.startswith("pg:"):
        c = pgvt.PgBag(pg(), p[3:])
        c.executescript(SEMA)
        _ek_alanlar(c)
        return c
    os.makedirs(os.path.dirname(p), exist_ok=True)
    c = sqlite3.connect(p, check_same_thread=False, isolation_level=None, timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=FULL")
    c.executescript(SEMA)
    _ek_alanlar(c)
    return c


def _ek_alanlar(c):
    """1.4: satır = notun bir paragrafı. «bicim»: p (yazı), h (başlık), li (madde), todo (✓ kutusu); «tamam»: ✓ işaretli mi. Eski satırlar «p»."""
    var = {r[1] for r in c.execute("PRAGMA table_info(satir)").fetchall()}
    if var and ("bicim" not in var or "tamam" not in var) and not isinstance(c, pgvt.PgBag):      # değiştirmeden önce tam kopya (SQLite)
        try:
            hedef = dosya() + ".once-1.4"
            if not os.path.exists(hedef):
                k = sqlite3.connect(hedef)
                c.backup(k)
                k.close()
        except Exception:      # noqa: BLE001  kopya alınamazsa alan ekleme yine güvenli (yalnız yeni sütun)
            pass
    if "bicim" not in var:
        c.execute("ALTER TABLE satir ADD COLUMN bicim TEXT NOT NULL DEFAULT 'p'")
    if "tamam" not in var:
        c.execute("ALTER TABLE satir ADD COLUMN tamam INTEGER NOT NULL DEFAULT 0")
    # 1.6: kullanıcı türü. Var olan kullanıcılar «yonetici» (siz); eklenenler «uye». klasor: HDD'de atanan klasör (köke göre).
    # kota_gb: boş = sınırsız. durum: acik / durduruldu. Yalnız sütun eklenir; var olan kayıtlara dokunulmaz.
    kv = {r[1] for r in c.execute("PRAGMA table_info(kullanici)").fetchall()}
    for ad_, tanim in (("rol", "TEXT NOT NULL DEFAULT 'yonetici'"), ("klasor", "TEXT"), ("kota_gb", "REAL"),
                       ("durum", "TEXT NOT NULL DEFAULT 'acik'")):
        if kv and ad_ not in kv:
            c.execute("ALTER TABLE kullanici ADD COLUMN %s %s" % (ad_, tanim))
    # 1.6: GERI-AL-1.5.1.cmd eski sürüme dönerken üyelerin parolasını «kapali-» ile kapatır (eski sürüm üyeyi yönetici sanmasın).
    # 1.6 yeniden konunca parolalar olduğu gibi geri açılır.
    if kv:
        c.execute("UPDATE kullanici SET parola = substr(parola, 8) WHERE rol = 'uye' AND parola LIKE 'kapali-scrypt$%'")


def oku(sql, *a):
    with _KILIT:
        c = ac_kilitsiz()
        return [dict(r) for r in c.execute(sql, a).fetchall()]


def tek(sql, *a):
    r = oku(sql, *a)
    return r[0] if r else None


def deger(sql, *a):
    with _KILIT:
        c = ac_kilitsiz()
        r = c.execute(sql, a).fetchone()
        return r[0] if r else None


async def aoku(sql, *a):
    return await asyncio.to_thread(oku, sql, *a)


def gecmis_yaz(c, kim, islem, hedef=None, onceki=None, ayrinti=None):
    c.execute("INSERT INTO gecmis (zaman, kim, islem, hedef, onceki, ayrinti) VALUES (?, ?, ?, ?, ?, ?)",
              (simdi(), kim, islem, hedef, json.dumps(onceki, ensure_ascii=False) if onceki is not None else None,
               json.dumps(ayrinti, ensure_ascii=False) if ayrinti is not None else None))


def ayar_oku(anahtar, varsayilan=None):
    v = deger("SELECT deger FROM ayar WHERE anahtar = ?", anahtar)
    if v is None:
        return varsayilan
    try:
        return json.loads(v)
    except ValueError:
        return varsayilan


def ayar_yaz(c, anahtar, deger_):
    c.execute("INSERT INTO ayar (anahtar, deger) VALUES (?, ?) ON CONFLICT(anahtar) DO UPDATE SET deger = excluded.deger",
              (anahtar, json.dumps(deger_, ensure_ascii=False)))


def ara_guncelle(c, tur, kimlik, metin):
    c.execute("DELETE FROM ara WHERE tur = ? AND kimlik = ?", (tur, str(kimlik)))
    if metin and metin.strip():
        if isinstance(c, pgvt.PgBag):
            c.execute("INSERT INTO ara (tur, kimlik, metin, katlanmis) VALUES (?, ?, ?, ?)", (tur, str(kimlik), metin, pgvt.katla(metin)))
        else:
            c.execute("INSERT INTO ara (tur, kimlik, metin) VALUES (?, ?, ?)", (tur, str(kimlik), metin))


def ara_kosulu(q):
    """Tam metin araması: (SQL koşulu, parametre). SQLite: FTS5 MATCH; PostgreSQL: tsvector @@ tsquery. Boş sorguda (None, None)."""
    if pg():
        t = pgvt.tsquery(q)
        return ("tsv @@ to_tsquery('simple', ?)", t) if t else (None, None)
    kel = [k.replace('"', "") for k in str(q or "").split() if k.strip()]
    return ("ara MATCH ?", " ".join('"%s"*' % k for k in kel[:8])) if kel else (None, None)


def var_mi():
    """Şu anki kişinin (yönetici / üye) veritabanı var mı (yedek, temizlik için)."""
    p = dosya()
    if p.startswith("pg:"):
        with _KILIT:
            c = ac_kilitsiz()
            return bool(c.execute("SELECT 1 FROM information_schema.schemata WHERE schema_name = ?", (p[3:],)).fetchone())
    return os.path.exists(p)


def uye_kenara_al(kid, ek):
    """Silinen üyenin verisi silinmez, adı değişir (SQLite: dosya klasörü; PostgreSQL: şema)."""
    if not pg():
        kapat_yol(os.path.join(ayar.uye_vt_klasoru(kid), "depo.sqlite"))
        return
    s = pgvt.uye_sema(kid)
    kapat_yol("pg:" + s)
    with _KILIT:
        c = ac_kilitsiz()
        if c.execute("SELECT 1 FROM information_schema.schemata WHERE schema_name = ?", (s,)).fetchone():
            c.execute('ALTER SCHEMA "%s" RENAME TO "%s"' % (s, (s + re.sub(r"[^0-9a-z_]", "_", ek.lower()))[:60]))


def tum_semalar():
    """SQLite yedeğinde tabloların kurulacağı SEMA'lar (Depo'nun bütün modülleri)."""
    l = [SEMA]
    import importlib
    for m in ("bildirim", "ekip", "jarvis", "eklenti", "video", "kimlik", "yedek", "takip", "anlam", "celiskiler", "fis", "uygulamacik", "sozler"):
        try:
            x = importlib.import_module("." + m, __package__)
        except Exception:      # noqa: BLE001
            continue
        for ad in ("SEMA", "CIHAZ_SEMA"):
            if isinstance(getattr(x, ad, None), str):
                l.append(getattr(x, ad))
    return l


def yedekle(hedef):
    """Çalışırken tutarlı kopya (SQLite çevrimiçi yedekleme). Şu anki bağlamın (yönetici / üye) veritabanı.
    2.0: PostgreSQL'de de yedek SQLite dosyasıdır (aynı yer, aynı ad) — eski sürüme dönüşte ve başka bilgisayarda doğrudan açılır."""
    with _KILIT:
        c = ac_kilitsiz()
        os.makedirs(os.path.dirname(hedef), exist_ok=True)
        if isinstance(c, pgvt.PgBag):
            c.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
            try:
                pgvt.sqlite_disa(c, hedef, tum_semalar())
            finally:
                c.execute("COMMIT")
            return
        gec = hedef + ".yeni"
        d = sqlite3.connect(gec)
        try:
            c.backup(d)
        finally:
            d.close()
        os.replace(gec, hedef)
