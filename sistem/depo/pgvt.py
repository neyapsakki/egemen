"""2.0 — Depo'nun PostgreSQL bağlantısı (işletme sahibi 21.12.2026: «PostgreSQL olsun; sorunsuz, yağ gibi aksın»).

* Fırının (Korgun) PostgreSQL'ine DOKUNULMAZ: Depo için AYRI bir PostgreSQL 18 kurulur (C:\\BilginDepo\\pgsql, yalnız 127.0.0.1:5433,
  «BilginDepoVT» hizmeti). Parolasını yalnız Depo bilir (gizli kasada); kullanıcı hiç görmez.
* Programın geri kalanı değişmesin diye bu katman sqlite3 bağlantısı gibi davranır: «?» yer tutucuları, last_insert_rowid(),
  BEGIN IMMEDIATE, PRAGMA table_info, executescript, FTS5 arama tablosu («ara») burada PostgreSQL karşılığına çevrilir.
* Her üyenin verisi kendi şemasında (uye_<no>); yönetici «depo» şemasında. SQLite'taki «her üyeye ayrı dosya» düzeninin aynısı.
* Gece yedekleri yine SQLite dosyası olarak 10 TB diske yazılır (vt.yedekle): disk başka bilgisayara takılınca tek dosya yeter,
  eski sürüme dönülürse de aynı dosyalar kullanılır."""
import json
import os
import re
import sqlite3
import threading

ANA_SEMA = "depo"
_CEVIRI = {}
_CEVIRI_KILIT = threading.Lock()


class PgYok(Exception):
    pass


def psycopg_():
    try:
        import psycopg      # noqa: PLC0415
        return psycopg
    except ImportError as h:
        raise PgYok("PostgreSQL sürücüsü (psycopg) kurulu değil: %s" % h) from h


# ------------------------------------------------------------------ Türkçe katlama (arama: büyük/küçük harf ve şapka/nokta farkı yok)
_KATLA = str.maketrans({"ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "I": "i", "İ": "i", "ö": "o", "Ö": "o", "ş": "s", "Ş": "s",
                        "ü": "u", "Ü": "u", "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u"})


def katla(t):
    import unicodedata      # noqa: PLC0415
    t = str(t or "").translate(_KATLA).lower()
    t = unicodedata.normalize("NFKD", t)
    return "".join(ch for ch in t if not unicodedata.combining(ch))


def tsquery(q):
    """«un sipariş» → «un:* & siparis:*» (her kelime ön ekle; hepsi geçmeli). Boşsa None."""
    k = [re.sub(r"[^0-9a-z]", "", w) for w in katla(q).split()]
    k = [w for w in k if w][:8]
    return " & ".join(w + ":*" for w in k) or None


# ------------------------------------------------------------------ SQL çevirisi
_TIP = [(re.compile(r"\bINTEGER\s+PRIMARY\s+KEY\b(\s+AUTOINCREMENT)?", re.I), "BIGSERIAL PRIMARY KEY"),
        (re.compile(r"\bINTEGER\b", re.I), "BIGINT"),
        (re.compile(r"\bREAL\b", re.I), "DOUBLE PRECISION"),
        (re.compile(r"\bBLOB\b", re.I), "BYTEA")]
ARA_SEMA = ["CREATE TABLE IF NOT EXISTS ara (tur TEXT, kimlik TEXT, metin TEXT, katlanmis TEXT, "
            "tsv tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(katlanmis, ''))) STORED)",
            "CREATE INDEX IF NOT EXISTS ara_tsv ON ara USING gin (tsv)",
            "CREATE INDEX IF NOT EXISTS ara_tur_kimlik ON ara (tur, kimlik)"]
_PRAGMA_TI = re.compile(r"^\s*PRAGMA\s+table_info\((\w+)\)\s*;?\s*$", re.I)
_PRAGMA = re.compile(r"^\s*PRAGMA\b", re.I)
_SANAL = re.compile(r"^\s*CREATE\s+VIRTUAL\s+TABLE\s+IF\s+NOT\s+EXISTS\s+ara\s+USING\s+fts5", re.I)


def _yer_tutucu(sql):
    """«?» → «%s», «%» → «%%» (tırnak içindeki «?» olduğu gibi kalır)."""
    o = []
    tirnak = None
    for ch in sql:
        if tirnak:
            o.append("%%" if ch == "%" else ch)
            if ch == tirnak:
                tirnak = None
        elif ch in ("'", '"'):
            tirnak = ch
            o.append(ch)
        elif ch == "?":
            o.append("%s")
        elif ch == "%":
            o.append("%%")
        else:
            o.append(ch)
    return "".join(o)


def cevir(sql):
    with _CEVIRI_KILIT:
        s = _CEVIRI.get(sql)
    if s is not None:
        return s
    t = sql.strip()
    if re.match(r"^BEGIN\s+IMMEDIATE\b", t, re.I):
        s = "BEGIN"
    elif re.match(r"^SELECT\s+last_insert_rowid\(\)\s*$", t, re.I):
        s = "SELECT lastval()"
    else:
        t = re.sub(r"\bINSERT\s+OR\s+IGNORE\s+INTO\b(.*)$", r"INSERT INTO\1 ON CONFLICT DO NOTHING", t, flags=re.I | re.S)
        t = re.sub(r"(?<![\w!])LIKE\b", "ILIKE", t)      # SQLite'ta LIKE büyük/küçük harf ayırmaz
        if re.match(r"^\s*(CREATE|ALTER)\b", t, re.I):
            for d, y in _TIP:
                t = d.sub(y, t)
        s = _yer_tutucu(t)
    with _CEVIRI_KILIT:
        if len(_CEVIRI) > 5000:
            _CEVIRI.clear()
        _CEVIRI[sql] = s
    return s


def ifadeler(betik):
    """executescript için: «;» ile ayrılmış ifadeler (tırnak içindeki «;» bölmez)."""
    l, o, tirnak = [], [], None
    for ch in betik:
        if tirnak:
            if ch == tirnak:
                tirnak = None
        elif ch in ("'", '"'):
            tirnak = ch
        elif ch == ";":
            x = "".join(o).strip()
            if x:
                l.append(x)
            o = []
            continue
        o.append(ch)
    x = "".join(o).strip()
    if x:
        l.append(x)
    return l


# ------------------------------------------------------------------ sqlite3 benzeri satır / imleç / bağlantı
class Satir:
    """sqlite3.Row gibi: r[0], r["ad"], dict(r), keys()."""
    __slots__ = ("_a", "_d")

    def __init__(self, adlar, degerler):
        self._a = adlar
        self._d = degerler

    def __getitem__(self, k):
        if isinstance(k, (int, slice)):
            return self._d[k]
        return self._d[self._a.index(k)]

    def keys(self):
        return list(self._a)

    def __iter__(self):
        return iter(self._d)

    def __len__(self):
        return len(self._d)

    def __repr__(self):
        return "Satir(%r)" % dict(zip(self._a, self._d))


class _Imlec:
    def __init__(self, cur=None, satirlar=None, adlar=None):
        self.cur = cur
        self._s = satirlar
        self._a = adlar

    @property
    def rowcount(self):
        return self.cur.rowcount if self.cur is not None else 0

    def _adlar(self):
        if self._a is None:
            self._a = tuple(d.name for d in (self.cur.description or ())) if self.cur is not None else ()
        return self._a

    def fetchone(self):
        if self._s is not None:
            return self._s.pop(0) if self._s else None
        if self.cur is None or self.cur.description is None:
            return None
        r = self.cur.fetchone()
        return Satir(self._adlar(), r) if r is not None else None

    def fetchall(self):
        if self._s is not None:
            l, self._s = self._s, []
            return l
        if self.cur is None or self.cur.description is None:
            return []
        a = self._adlar()
        return [Satir(a, r) for r in self.cur.fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


def _deger(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (bytes, bytearray, memoryview)):
        return bytes(v)
    if isinstance(v, str):      # 2.5.0 (iş 82): yazının içindeki tek NUL harfi bütün kaydı düşürüyordu (PostgreSQL kabul etmez); yarım harf de öyle
        if "\x00" in v:
            v = v.replace("\x00", "")
        try:
            v.encode("utf-8")
        except UnicodeEncodeError:
            v = v.encode("utf-8", "replace").decode("utf-8")
    return v


class PgBag:
    """Tek PostgreSQL bağlantısı; sqlite3.Connection'ın Depo'da kullanılan kadarı. Erişim vt._KILIT ile sıraya girer (SQLite'taki gibi)."""

    def __init__(self, dsn, sema):
        self.dsn = dsn
        self.sema = sema
        self.cn = None
        self.islemde = False
        self._ac()

    def _ac(self):
        pg = psycopg_()
        self.cn = pg.connect(self.dsn, autocommit=True)
        from psycopg.adapt import Loader      # noqa: PLC0415

        class Sayi(Loader):      # SUM() PostgreSQL'de Decimal döner; Depo SQLite'taki gibi düz sayı bekler (JSON'a yazılamıyordu)
            def load(self, data):
                s = bytes(data).decode()
                return int(s) if s.lstrip("-").isdigit() else float(s)

        self.cn.adapters.register_loader("numeric", Sayi)
        with self.cn.cursor() as c:
            c.execute('CREATE SCHEMA IF NOT EXISTS "%s"' % self.sema)
            c.execute('SET search_path TO "%s"' % self.sema)
            c.execute("SET TIME ZONE 'Europe/Istanbul'")

    def _hazir(self):
        if self.cn is None or self.cn.closed or self.cn.broken:
            if self.islemde:
                raise psycopg_().OperationalError("PostgreSQL bağlantısı işlem ortasında koptu.")
            self._ac()

    def execute(self, sql, params=()):
        m = _PRAGMA_TI.match(sql)
        if m:
            return self._pragma_ti(m.group(1))
        if _PRAGMA.match(sql):
            return _Imlec(satirlar=[])
        if _SANAL.match(sql):
            for x in ARA_SEMA:
                self.execute(x)
            return _Imlec(satirlar=[])
        s = cevir(sql)
        self._hazir()
        if s == "BEGIN":
            self.islemde = True
        cur = self.cn.cursor()
        try:
            cur.execute(s, tuple(_deger(v) for v in params) if params else None)
        except Exception:
            if not self.islemde:
                try:
                    if self.cn.info.transaction_status != 0:
                        self.cn.rollback()
                except Exception:      # noqa: BLE001
                    pass
            raise
        if s in ("COMMIT", "ROLLBACK"):
            self.islemde = False
        return _Imlec(cur)

    def executemany(self, sql, l):
        s = cevir(sql)
        self._hazir()
        with self.cn.cursor() as cur:
            cur.executemany(s, [tuple(_deger(v) for v in p) for p in l])

    def executescript(self, betik):
        for x in ifadeler(betik):
            self.execute(x)

    def _pragma_ti(self, tablo):
        self._hazir()
        cur = self.cn.cursor()
        cur.execute("SELECT ordinal_position - 1, column_name, data_type, CASE WHEN is_nullable = 'NO' THEN 1 ELSE 0 END, column_default, 0 "
                    "FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = %s ORDER BY ordinal_position",
                    (tablo.lower(),))
        a = ("cid", "name", "type", "notnull", "dflt_value", "pk")
        return _Imlec(satirlar=[Satir(a, r) for r in cur.fetchall()], adlar=a)

    def tablolar(self):
        self._hazir()
        with self.cn.cursor() as c:
            c.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = %s AND table_type = 'BASE TABLE' ORDER BY 1",
                      (self.sema,))
            return [r[0] for r in c.fetchall()]

    def close(self):
        try:
            if self.cn is not None:
                self.cn.close()
        except Exception:      # noqa: BLE001
            pass


# ------------------------------------------------------------------ ayar
def ayar_dosyasi(program):
    return os.environ.get("DEPO_PG_AYAR") or os.path.join(program, "veritabani.json")


def ayar_oku(program, gizli_oku):
    """PostgreSQL açıksa bağlantı bilgisi (dsn), değilse None. Ortam: DEPO_PG_DSN (yalnız deneme)."""
    if os.environ.get("DEPO_PG_DSN"):
        return os.environ["DEPO_PG_DSN"]
    try:
        with open(ayar_dosyasi(program), encoding="utf-8") as f:
            j = json.load(f)
    except (OSError, ValueError):
        return None
    if j.get("tur") != "postgres":
        return None
    parola = (gizli_oku() or {}).get("pg_parola") or ""
    return "host=%s port=%d dbname=%s user=%s password=%s connect_timeout=5 application_name=bilgin-depo" % (
        j.get("adres", "127.0.0.1"), int(j.get("port", 5433)), j.get("veritabani", "bilgindepo"), j.get("kullanici", "bilgindepo"), parola)


def uye_sema(kid):
    return "uye_%d" % int(kid)


# ------------------------------------------------------------------ PostgreSQL → SQLite (gece yedeği ve geri dönüş)
def sqlite_disa(bag, hedef, semalar):
    """Bu şemanın bütün tablolarını, Depo'nun açabileceği bir SQLite dosyasına yazar (tablo yapıları Depo'nun kendi SEMA'larından)."""
    gec = hedef + ".yeni"
    if os.path.exists(gec):
        os.remove(gec)
    d = sqlite3.connect(gec)
    try:
        for s in semalar:
            d.executescript(s)
        var = {r[0] for r in d.execute("SELECT name FROM sqlite_master WHERE type IN ('table')")}
        for t in bag.tablolar():
            cur = bag.cn.cursor()
            cur.execute('SELECT * FROM "%s"' % t)
            adlar = [x.name for x in cur.description]
            if t == "ara":
                adlar = ["tur", "kimlik", "metin"]
                cur.execute("SELECT tur, kimlik, metin FROM ara")
            elif t not in var:
                d.execute('CREATE TABLE "%s" (%s)' % (t, ", ".join('"%s"' % a for a in adlar)))
            else:
                hedef_kol = {r[1] for r in d.execute('PRAGMA table_info("%s")' % t)}
                for a in adlar:
                    if a not in hedef_kol:
                        d.execute('ALTER TABLE "%s" ADD COLUMN "%s"' % (t, a))
            sql = 'INSERT INTO "%s" (%s) VALUES (%s)' % (t, ", ".join('"%s"' % a for a in adlar), ", ".join("?" * len(adlar)))
            while True:
                l = cur.fetchmany(2000)
                if not l:
                    break
                d.executemany(sql, l)
        d.commit()
        if d.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise sqlite3.DatabaseError("Yedek dosyası denetimden geçmedi.")
    finally:
        d.close()
    os.replace(gec, hedef)
