"""2.0 — Depo verisinin SQLite'tan Depo'nun KENDİ PostgreSQL'ine taşınması ve gerekirse geri dönüş.

Kural: hiçbir kayıt kaybolmaz.
  * Taşıma önce «<şema>_yeni» adlı geçici şemaya yapılır; her tablonun satır sayısı ve içerik özeti (SHA-256) SQLite ile birebir
    karşılaştırılır. Tek fark bile varsa hiçbir şey açılmaz, program SQLite ile devam eder.
  * Eski SQLite dosyaları SİLİNMEZ ve DEĞİŞTİRİLMEZ (yanlarına «taşındı» notu konur).
  * Geri dönüş (pg-geri): PostgreSQL'deki güncel veri aynı yerlere yeni SQLite dosyası olarak yazılır (eskiler «.once-geri-<tarih>»
    adıyla kenarda kalır), sonra program SQLite ile açılır — PostgreSQL'e geçtikten sonra yazılanlar da kaybolmaz.
Program kapalıyken çalıştırılır (güncelleme betiği programı durdurur)."""
import hashlib
import json
import os
import sqlite3
import time

from . import ayar, pgvt, vt


class Hata(Exception):
    pass


def _kaynaklar():
    """(sqlite yolu, şema adı) listesi: yönetici + her üye."""
    ana = ayar.yol(ayar.KLASOR_SISTEM, "depo.sqlite")
    if not os.path.exists(ana):
        raise Hata("Ana veritabanı bulunamadı: %s" % ana)
    l = [(ana, pgvt.ANA_SEMA)]
    c = sqlite3.connect("file:%s?mode=ro" % ana, uri=True)
    try:
        uyeler = [r[0] for r in c.execute("SELECT id FROM kullanici WHERE COALESCE(rol, 'yonetici') = 'uye'")]
    except sqlite3.OperationalError:
        uyeler = []
    finally:
        c.close()
    for kid in uyeler:
        p = os.path.join(ayar.uye_vt_klasoru(kid), "depo.sqlite")
        if os.path.exists(p):
            l.append((p, pgvt.uye_sema(kid)))
    return l


def _norm(v):
    if isinstance(v, float) and v.is_integer() and abs(v) < 2 ** 53:
        return int(v)
    if isinstance(v, memoryview):
        return bytes(v).hex()
    if isinstance(v, bytes):
        return v.hex()
    return v


def _ozet(satirlar):
    h = hashlib.sha256()
    for r in sorted(json.dumps([_norm(x) for x in r], ensure_ascii=False, default=str) for r in satirlar):
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def _tablolar(s):
    """SQLite'taki gerçek tablolar (FTS5'in iç tabloları hariç) ve dizinler."""
    t = [(r[0], r[1]) for r in s.execute("SELECT name, sql FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
                                         "AND name NOT IN ('ara_data', 'ara_idx', 'ara_content', 'ara_docsize', 'ara_config') ORDER BY name")]
    d = [(r[0], r[1]) for r in s.execute("SELECT name, sql FROM sqlite_master WHERE type = 'index' AND sql IS NOT NULL")]
    return t, d


def _sema_tasi(dsn, kaynak, sema, gunluk):
    pg = pgvt.psycopg_()
    gec = sema + "_yeni"
    s = sqlite3.connect("file:%s?mode=ro" % kaynak, uri=True)
    cn = pg.connect(dsn, autocommit=True)
    sonuc = {}
    try:
        cur = cn.cursor()
        cur.execute('DROP SCHEMA IF EXISTS "%s" CASCADE' % gec)
        cur.execute('CREATE SCHEMA "%s"' % gec)
        cur.execute('SET search_path TO "%s"' % gec)
        tablolar, dizinler = _tablolar(s)
        for ad, sql in tablolar:
            if ad == "ara":
                for x in pgvt.ARA_SEMA:
                    cur.execute(x)
                l = s.execute("SELECT tur, kimlik, metin FROM ara").fetchall()
                with cn.transaction():
                    cur.executemany("INSERT INTO ara (tur, kimlik, metin, katlanmis) VALUES (%s, %s, %s, %s)",
                                    [(a, b, m, pgvt.katla(m)) for a, b, m in l])
                cur.execute("SELECT tur, kimlik, metin FROM ara")
                o1, o2 = _ozet(l), _ozet(cur.fetchall())
                sonuc[ad] = (len(l), o1 == o2)
                continue
            cur.execute(pgvt.cevir(sql).replace("%%", "%"))
            kol = [r[1] for r in s.execute('PRAGMA table_info("%s")' % ad)]
            l = s.execute('SELECT %s FROM "%s"' % (", ".join('"%s"' % k for k in kol), ad)).fetchall()
            if l:
                with cn.transaction():
                    cur.executemany('INSERT INTO "%s" (%s) VALUES (%s)' % (ad, ", ".join('"%s"' % k for k in kol), ", ".join(["%s"] * len(kol))),
                                    [tuple(_norm_yaz(v) for v in r) for r in l])
            sira = None
            if "id" in kol:
                cur.execute("SELECT pg_get_serial_sequence(%s, 'id')", ('"%s"."%s"' % (gec, ad),))
                sira = cur.fetchone()[0]
            if sira:
                cur.execute("SELECT setval(%s, GREATEST((SELECT COALESCE(MAX(id), 0) FROM \"%s\"), 1), (SELECT COUNT(*) > 0 FROM \"%s\"))"
                            % ("%s", ad, ad), (sira,))
            cur.execute('SELECT %s FROM "%s"' % (", ".join('"%s"' % k for k in kol), ad))
            o1, o2 = _ozet(l), _ozet(cur.fetchall())
            sonuc[ad] = (len(l), o1 == o2)
        for ad, sql in dizinler:
            try:
                cur.execute(pgvt.cevir(sql).replace("%%", "%"))
            except Exception as h:      # noqa: BLE001  dizin yoksa yalnız yavaşlar; veri etkilenmez
                gunluk("  dizin atlandı (%s): %s" % (ad, str(h)[:120]))
        bozuk = [t for t, (n, ok) in sonuc.items() if not ok]
        if bozuk:
            raise Hata("%s: içerik birebir tutmadı (%s). Hiçbir şey açılmadı." % (sema, ", ".join(bozuk)))
        return sonuc
    finally:
        s.close()
        cn.close()


def _norm_yaz(v):
    if isinstance(v, bytes):
        return v
    return v


def _bitir(dsn, semalar):
    """Bütün geçici şemalar doğrulandıktan sonra tek işlemde yerlerine geçer."""
    pg = pgvt.psycopg_()
    cn = pg.connect(dsn, autocommit=True)
    try:
        with cn.transaction():
            cur = cn.cursor()
            for s in semalar:
                cur.execute('DROP SCHEMA IF EXISTS "%s" CASCADE' % s)
                cur.execute('ALTER SCHEMA "%s_yeni" RENAME TO "%s"' % (s, s))
    finally:
        cn.close()


def ayar_yaz(port=5433, veritabani="bilgindepo", kullanici="bilgindepo"):
    p = pgvt.ayar_dosyasi(ayar.PROGRAM)
    gec = p + ".yeni"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump({"tur": "postgres", "adres": "127.0.0.1", "port": int(port), "veritabani": veritabani, "kullanici": kullanici,
                   "tasindi": time.strftime("%Y-%m-%d %H:%M:%S")}, f, ensure_ascii=False, indent=1)
    os.replace(gec, p)


def tasi(dsn=None, gunluk=print):
    """SQLite → PostgreSQL. Döner: {şema: {tablo: (satır, tuttu_mu)}}."""
    if os.path.exists(pgvt.ayar_dosyasi(ayar.PROGRAM)) and not os.environ.get("DEPO_PG_DSN"):
        raise Hata("Depo zaten PostgreSQL ile çalışıyor; yeniden taşınmaz (veri üzerine yazılmasın).")
    dsn = dsn or _dsn_kur()
    t0 = time.time()
    rapor = {}
    kaynaklar = _kaynaklar()
    for kaynak, sema in kaynaklar:
        gunluk("Taşınıyor: %s → %s" % (os.path.basename(os.path.dirname(kaynak)) + "/" + os.path.basename(kaynak), sema))
        rapor[sema] = _sema_tasi(dsn, kaynak, sema, gunluk)
        for t, (n, ok) in sorted(rapor[sema].items()):
            gunluk("  %-22s %7d satır  %s" % (t, n, "birebir" if ok else "FARK VAR"))
    _bitir(dsn, [s for _, s in kaynaklar])
    for kaynak, _ in kaynaklar:
        try:
            with open(kaynak + ".POSTGRESQL-E-TASINDI.txt", "w", encoding="utf-8") as f:
                f.write("Bu dosya %s tarihinde Depo'nun PostgreSQL'ine birebir taşındı. Dosya yedek olarak duruyor; "
                        "program artık PostgreSQL kullanıyor. Geri dönüş: C:\\BilginDepo\\GERI-AL-SQLITE.cmd\n" % time.strftime("%d.%m.%Y %H:%M"))
        except OSError:
            pass
    gunluk("Bitti: %d veritabanı, %.1f sn." % (len(kaynaklar), time.time() - t0))
    return rapor


def _dsn_kur():
    """Kurulum betiğinin oluşturduğu kullanıcı / parola ile bağlantı bilgisi."""
    parola = (ayar.gizli_oku() or {}).get("pg_parola")
    if not parola:
        raise Hata("PostgreSQL parolası gizli kasada yok (kurulum tamamlanmamış).")
    return "host=127.0.0.1 port=5433 dbname=bilgindepo user=bilgindepo password=%s connect_timeout=5" % parola


def geri_don(gunluk=print):
    """PostgreSQL → SQLite (aynı yerlere). PostgreSQL'deki veri silinmez."""
    dsn = vt.pg()
    if not dsn:
        raise Hata("Depo zaten SQLite ile çalışıyor.")
    ek = ".once-geri-" + time.strftime("%Y%m%d-%H%M%S")
    hedefler = [(ayar.yol(ayar.KLASOR_SISTEM, "depo.sqlite"), None)]
    for u in vt.oku("SELECT id FROM kullanici WHERE rol = 'uye'"):
        hedefler.append((os.path.join(ayar.uye_vt_klasoru(u["id"]), "depo.sqlite"), {"id": u["id"], "rol": "uye"}))
    yazilan = []
    for yol_, kisi in hedefler:
        with vt.baglam(kisi):
            if not vt.var_mi():
                continue
            gec = yol_ + ".pg-disa"
            vt.yedekle(gec)
            yazilan.append((yol_, gec))
            gunluk("Yazıldı: %s" % yol_)
    for yol_, gec in yazilan:
        for son in ("", "-wal", "-shm"):
            if os.path.exists(yol_ + son):
                os.replace(yol_ + son, yol_ + son + ek)
        os.replace(gec, yol_)
    os.replace(pgvt.ayar_dosyasi(ayar.PROGRAM), pgvt.ayar_dosyasi(ayar.PROGRAM) + ek)
    vt.pg_tazele()
    gunluk("Tamam: program bir sonraki açılışta SQLite ile çalışır. Eski dosyalar «%s» ekiyle kenarda." % ek)


# ------------------------------------------------------------------ açılışta (program dinlemeye başlamadan, hiçbir yazma yokken)
def _sonuc_yaz(metin):
    kl = os.path.join(ayar.PROGRAM, "sunucu-denetim")
    try:
        os.makedirs(kl, exist_ok=True)
        with open(os.path.join(kl, "VERITABANI-SONUC.txt"), "w", encoding="utf-8") as f:
            f.write(time.strftime("%d.%m.%Y %H:%M:%S") + "\n" + metin + "\n")
    except OSError:
        pass


def acilis_isleri():
    """Güncelleme betiği «pg-tasi.istek» ya da «pg-geri.istek» bıraktıysa işi program açılırken yapar (o anda kimse yazmıyor)."""
    satirlar = []
    g = satirlar.append
    for ad, islev in (("pg-tasi.istek", "tasi"), ("pg-geri.istek", "geri")):
        istek = os.path.join(ayar.PROGRAM, ad)
        if not os.path.exists(istek):
            continue
        try:
            if islev == "tasi":
                if not ayar.kok_hazir():
                    g("10 TB disk bağlı değil; taşıma disk takılınca yapılacak (program SQLite ile çalışıyor).")
                    _sonuc_yaz("\n".join(satirlar))
                    continue
                tasi(gunluk=g)
                ayar_yaz()
                vt.pg_tazele()
                g("SONUC: TAMAM — Depo artık kendi PostgreSQL'inde (127.0.0.1:5433). SQLite dosyaları yedek olarak duruyor.")
            else:
                geri_don(gunluk=g)
                g("SONUC: TAMAM — Depo yeniden SQLite ile çalışıyor; PostgreSQL'deki son veri SQLite'a yazıldı.")
            os.replace(istek, istek + ".yapildi-" + time.strftime("%Y%m%d-%H%M%S"))
        except Exception as h:      # noqa: BLE001
            g("SONUC: YAPILMADI — %s: %s" % (type(h).__name__, h))
            g("Program eski düzenle (değişiklik olmadan) çalışmaya devam ediyor.")
            try:
                os.replace(istek, istek + ".hata-" + time.strftime("%Y%m%d-%H%M%S"))
            except OSError:
                pass
        _sonuc_yaz("\n".join(satirlar))
        print("\n".join(satirlar), flush=True)
