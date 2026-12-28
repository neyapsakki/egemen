"""2.3 — Anayasal kabiliyet 6: büyük tabloda KESİN hesap. Model toplamı tahmin etmez; soruyu SQL'e çevirir, hesabı veritabanı motoru (DuckDB) yapar.

  python -m bilgin_ekip.uzman.tablo bilgi satis.csv [stok.xlsx …]           → tablolar, sütun türleri, satır sayısı, örnek, uyarılar
  python -m bilgin_ekip.uzman.tablo sor "SELECT …" satis.csv [stok.xlsx …] [--kaydet sonuc.xlsx]

* Para / sayı ondalık (DECIMAL) tutulur: 0,1 + 0,2 = 0,3 olur, kuruş kaymaz. Milyonlarca satır belleği doldurmaz.
* Türkçe yazım tanınır: 1.234,56 · 12.01.2026 · noktalı virgülle ayrılmış, Windows-1254 kodlu CSV. Belirsiz sütun (1.234 bin mi, bir virgül mü?)
  tahmin edilmez, uyarı olarak yazılır.
* Sayıya dönmeyen hücre SESSİZCE atlanmaz: sütun yazı kalır ve kaç hücrenin neden dönmediği söylenir.
* Yalnız okur: dosyalar yüklendikten sonra dış erişim kapatılır, yalnız tek bir SELECT çalışır."""
import csv
import decimal
import io
import os
import re
import sys
import tempfile
import threading
from pathlib import Path

UZANTI = {".csv", ".tsv", ".txt", ".xlsx", ".xlsm", ".json", ".jsonl", ".parquet"}
SURE_SN = 180
TR_SAYI = r"^\s*[-+]?(\d{1,3}(\.\d{3})+|\d+)(,\d+)?\s*(₺|TL|TRY|%)?\s*$"
EN_SAYI = r"^\s*[-+]?(\d{1,3}(,\d{3})+|\d+)(\.\d+)?\s*(₺|TL|TRY|\$|€|%)?\s*$"
TARIH = [(r"^\s*\d{1,2}\.\d{1,2}\.\d{4}\s*$", "%d.%m.%Y", "DATE"), (r"^\s*\d{1,2}/\d{1,2}/\d{4}\s*$", "%d/%m/%Y", "DATE"), (r"^\s*\d{4}-\d{2}-\d{2}\s*$", "%Y-%m-%d", "DATE"),
         (r"^\s*\d{1,2}\.\d{1,2}\.\d{4} \d{1,2}:\d{2}\s*$", "%d.%m.%Y %H:%M", "TIMESTAMP"), (r"^\s*\d{1,2}\.\d{1,2}\.\d{4} \d{1,2}:\d{2}:\d{2}\s*$", "%d.%m.%Y %H:%M:%S", "TIMESTAMP"),
         (r"^\s*\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}\s*$", "%Y-%m-%d %H:%M:%S", "TIMESTAMP")]


class Hata(ValueError):
    pass


def _t(s):
    return '"%s"' % str(s).replace('"', '""')


def _sade(s, var):
    s = str(s if s is not None else "").strip().replace("İ", "I").replace("ı", "i").lower().replace("i̇", "i")
    s = s.translate(str.maketrans("şğüöçâîû", "sguocaiu"))
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:50] or "sutun"
    s = "s_" + s if s[0].isdigit() else s
    a, i = s, 2
    while a in var:
        a, i = "%s_%d" % (s, i), i + 1
    var.add(a)
    return a


class Tablolar:
    def __init__(self, yollar):
        import duckdb
        self.d = duckdb
        self.gec = tempfile.TemporaryDirectory(prefix="bilgin-tablo-")
        self.c = duckdb.connect(os.path.join(self.gec.name, "t.duckdb"), config={"memory_limit": "4GB", "threads": min(4, os.cpu_count() or 2),
                                                                                 "temp_directory": self.gec.name, "autoinstall_known_extensions": False})
        self.bilgi, self._ad = [], set()
        for y in yollar:
            p = Path(y)
            if not p.is_file():
                raise Hata("Dosya yok: %s" % p)
            u = p.suffix.lower()
            if u in (".xlsx", ".xlsm"):
                self._excel(p)
            elif u in (".csv", ".tsv", ".txt"):
                self._csv(p)
            elif u in (".json", ".jsonl"):
                self._dogrudan(p, "read_json_auto(?)")
            elif u == ".parquet":
                self._dogrudan(p, "read_parquet(?)")
            elif u == ".xls":
                raise Hata("Eski .xls biçimi: önce Excel / LibreOffice ile .xlsx olarak kaydet.")
            else:
                raise Hata("Bu tür okunamaz: %s (olur: %s)" % (p.name, ", ".join(sorted(UZANTI))))
        self.c.execute("SET enable_external_access=false")
        self.c.execute("SET lock_configuration=true")

    def kapat(self):
        self.c.close()
        self.gec.cleanup()

    # ---------------------------------------------------------- yükleme (önce her şey yazı olarak girer, sonra sütun sütun kesin dönüştürülür)
    def _csv(self, p):
        with open(p, "rb") as f:
            ham = f.read(400_000)
            boy = os.path.getsize(p)
        kod = "utf-8-sig"
        try:
            ham[: ham.rfind(b"\n") + 1 if boy > len(ham) else len(ham)].decode("utf-8")
            if boy > len(ham):      # bozuk harf ileride olabilir: akış olarak bak
                with open(p, encoding="utf-8") as f:
                    while f.read(1 << 22):
                        pass
        except UnicodeDecodeError:
            kod = "cp1254"
        ornek = ham.decode(kod, "replace")
        bas = [x for x in ornek.splitlines()[:30] if x.strip()]
        if not bas:
            raise Hata("%s boş." % p.name)

        def duzen(a):
            n = [len(x) for x in csv.reader(io.StringIO("\n".join(bas[:-1] or bas)), delimiter=a)]
            return (min(n) if min(n) > 1 and len(set(n)) == 1 else 0, sum(n) / len(n))
        ayr = max(";\t,|", key=duzen)
        uyari, yol = [], str(p)
        if kod != "utf-8-sig" or ham.startswith(b"\xef\xbb\xbf"):
            yol = os.path.join(self.gec.name, "%d.csv" % len(self.bilgi))
            with open(p, encoding=kod, newline="") as f, open(yol, "w", encoding="utf-8", newline="") as g:
                while True:
                    x = f.read(1 << 22)
                    if not x:
                        break
                    g.write(x)
            if kod == "cp1254":
                uyari.append("dosya Windows-1254 (eski Türkçe) kodluydu, çevrildi")
        basliklar = next(csv.reader(io.StringIO(bas[0]), delimiter=ayr))
        if sum(1 for x in basliklar if re.fullmatch(TR_SAYI, x) or re.fullmatch(EN_SAYI, x)) > len(basliklar) / 2:
            basliklar, basli = ["sütun %d" % (i + 1) for i in range(len(basliklar))], False
            uyari.append("ilk satır başlığa benzemiyor; sütunlar numaralandı")
        else:
            basli = True
        var = set()
        ad = [_sade(x, var) for x in basliklar]
        t = _sade(p.stem, self._ad)
        try:
            self.c.execute("CREATE TABLE ham AS SELECT * FROM read_csv(?, delim=?, header=?, all_varchar=true, quote='\"', escape='\"', columns={%s}, strict_mode=true, null_padding=true, "
                           "auto_detect=false, max_line_size=4000000)" % ", ".join("'%s': 'VARCHAR'" % a for a in ad), [yol, ayr, basli])
        except self.d.Error as e:
            raise Hata("%s okunamadı: %s" % (p.name, str(e).split("\n")[0][:300]))
        self._donustur(t, p.name, dict(zip(ad, basliklar)), uyari)

    def _excel(self, p):
        import openpyxl
        w = openpyxl.load_workbook(p, read_only=True, data_only=True)
        f = openpyxl.load_workbook(p, read_only=True, data_only=False)
        for ws in w.worksheets:
            if ws.sheet_state != "visible" or not hasattr(ws, "iter_rows"):
                continue
            uyari = []
            it = ws.iter_rows(values_only=True)
            atla, bas = 0, None
            for r in it:      # başlık: en az iki dolu hücreli ilk satır
                if sum(1 for x in r if x not in (None, "")) >= 2 or (bas is None and atla > 20):
                    bas = r
                    break
                atla += 1
            if bas is None:
                continue
            n = max(i for i, x in enumerate(bas) if x not in (None, "")) + 1
            var = set()
            basliklar = [str(x) if x not in (None, "") else "sütun %d" % (i + 1) for i, x in enumerate(bas[:n])]
            ad = [_sade(x, var) for x in basliklar]
            t = _sade(p.stem if len(w.worksheets) == 1 else "%s_%s" % (p.stem, ws.title), self._ad)
            y = os.path.join(self.gec.name, "%d.csv" % len(self.bilgi))
            bos_formul = tasan = 0
            fi = f[ws.title].iter_rows(values_only=True)
            for _ in range(atla + 1):
                next(fi, None)
            with open(y, "w", encoding="utf-8", newline="") as g:
                yz = csv.writer(g, quoting=csv.QUOTE_ALL)
                for r in it:
                    fr = next(fi, ()) or ()
                    if all(x in (None, "") for x in r):
                        continue
                    tasan += sum(1 for x in r[n:] if x not in (None, ""))
                    for i, x in enumerate(r[:n]):
                        if x is None and i < len(fr) and isinstance(fr[i], str) and fr[i].startswith("="):
                            bos_formul += 1
                    yz.writerow([self._hucre(x) for x in (list(r) + [None] * n)[:n]])
            if bos_formul:
                uyari.append("DİKKAT: %d hücrede formül var ama hesaplanmış değeri kayıtlı değil (boş sayıldı). Önce dosyayı LibreOffice / Excel'de açıp kaydet" % bos_formul)
            if tasan:
                uyari.append("başlığı olmayan sütunlardaki %d hücre alınmadı" % tasan)
            if atla:
                uyari.append("başlık %d. satırda" % (atla + 1))
            self.c.execute("CREATE TABLE ham AS SELECT * FROM read_csv(?, delim=',', header=false, all_varchar=true, quote='\"', escape='\"', columns={%s}, auto_detect=false, "
                           "max_line_size=4000000)" % ", ".join("'%s': 'VARCHAR'" % a for a in ad), [y])
            self._donustur(t, "%s › %s" % (p.name, ws.title), dict(zip(ad, basliklar)), uyari, excel=True)
        w.close()
        f.close()

    @staticmethod
    def _hucre(x):
        import datetime
        if x is None:
            return ""
        if isinstance(x, bool):
            return "evet" if x else "hayır"
        if isinstance(x, float):
            return format(decimal.Decimal(repr(x)), "f") if abs(x) < 1e300 else ""
        if isinstance(x, datetime.datetime):
            return x.strftime("%Y-%m-%d") if (x.hour, x.minute, x.second) == (0, 0, 0) else x.strftime("%Y-%m-%d %H:%M:%S")
        if isinstance(x, datetime.date):
            return x.isoformat()
        return str(x)

    def _dogrudan(self, p, ifade):
        t = _sade(p.stem, self._ad)
        self.c.execute("CREATE TABLE %s AS SELECT * FROM %s" % (_t(t), ifade), [str(p)])
        self._kaydet(t, p.name, {}, [])

    def _donustur(self, t, kaynak, basliklar, uyari, excel=False):
        c, sec = self.c, []
        for a in basliklar:
            s = _t(a)
            dolu = "coalesce(trim(%s), '') <> ''" % s
            top = c.execute("SELECT count(*) FILTER (WHERE %s) FROM ham" % dolu).fetchone()[0]
            if not top:
                sec.append("NULLIF(trim(%s), '') AS %s" % (s, s))
                continue
            tr, en, vir, nok, uclu, sifir, en_tam = c.execute(
                ("SELECT count(*) FILTER (WHERE regexp_matches({0}, ?)), count(*) FILTER (WHERE regexp_matches({0}, ?)), count(*) FILTER (WHERE contains({0}, ',')), "
                 "count(*) FILTER (WHERE contains({0}, '.')), count(*) FILTER (WHERE regexp_matches({0}, '^\\s*[-+]?\\d{{1,3}}[.,]\\d{{3}}\\s*$')), "
                 "count(*) FILTER (WHERE regexp_matches({0}, '^\\s*0\\d+\\s*$')), max(length(regexp_replace({0}, '\\D', '', 'g'))) FROM ham WHERE {1}").format(s, dolu), [TR_SAYI, EN_SAYI]).fetchone()
            ad = basliklar[a]
            kimlik = sifir or (en_tam or 0) > 18 or (re.search(r"(?i)\b(tel|telefon|gsm|tc|kimlik|iban|barkod|posta kodu|kod|no|numara)\b", ad) and not vir and not nok and (en_tam or 0) > 6)
            bic = "en" if excel else None
            if not excel and not kimlik:
                if tr == top and (vir or not nok):
                    bic = "tr"
                    if vir and vir == uclu and not nok:
                        uyari.append("«%s»: 1,234 gibi değerler ondalık sayıldı (bin ayırıcı ise sonuç yanlış olur)" % ad)
                elif en == top and not (nok and nok == uclu and not vir):
                    bic = "en"
                elif tr == top:
                    bic = "tr"
                    uyari.append("«%s»: 1.234 gibi değerler BİN ayırıcı sayıldı (1.234 → 1234). Ondalıksa sonuç yanlış olur" % ad)
            if bic and not kimlik and (en if bic == "en" else tr) == top:
                x = "regexp_replace(%s, '[^0-9.,+-]', '', 'g')" % s
                x = "replace(replace(%s, '.', ''), ',', '.')" % x if bic == "tr" else "replace(%s, ',', '')" % x
                ond, tam = c.execute("SELECT max(CASE WHEN contains(x, '.') THEN length(split_part(x, '.', 2)) ELSE 0 END), max(length(split_part(ltrim(x, '+-'), '.', 1))) FROM "
                                     "(SELECT %s AS x FROM ham WHERE %s)" % (x, dolu)).fetchone()
                tur = "BIGINT" if not ond and tam <= 18 else "DECIMAL(38,%d)" % ond if ond + tam <= 38 and ond <= 18 else "DOUBLE"
                if tur == "DOUBLE":
                    uyari.append("«%s»: çok uzun ondalık; yaklaşık (DOUBLE) tutuldu" % ad)
                sec.append("CASE WHEN %s THEN CAST(%s AS %s) END AS %s" % (dolu, x, tur, s))
                continue
            for rx, b, tur in TARIH:
                if c.execute("SELECT count(*) FILTER (WHERE regexp_matches(%s, ?)) FROM ham WHERE %s" % (s, dolu), [rx]).fetchone()[0] == top:
                    ifade = "try_strptime(replace(trim(%s), 'T', ' '), '%s')" % (s, b)
                    kotu = c.execute("SELECT count(*) FROM ham WHERE %s AND %s IS NULL" % (dolu, ifade)).fetchone()[0]
                    if kotu:
                        uyari.append("«%s»: %d hücre geçersiz tarih; sütun yazı bırakıldı" % (ad, kotu))
                        break
                    sec.append("CAST(%s AS %s) AS %s" % (ifade, tur, s))
                    break
            else:
                b_ = None
            if len(sec) and sec[-1].endswith(" AS " + s):
                continue
            iyi = max(tr, en)
            if iyi >= top * 0.7 and iyi < top and not kimlik:
                orn = [r[0] for r in c.execute("SELECT DISTINCT %s FROM ham WHERE %s AND NOT regexp_matches(%s, ?) AND NOT regexp_matches(%s, ?) LIMIT 4" % (s, dolu, s, s), [TR_SAYI, EN_SAYI]).fetchall()]
                uyari.append("DİKKAT «%s»: %d hücre sayı değil (%s); sütun YAZI bırakıldı, toplanamaz. Bunları dışlayacaksan sorguda açıkça süz ve söyle" % (
                    ad, top - iyi, ", ".join("«%s»" % str(x)[:30] for x in orn)))
            sec.append("NULLIF(trim(%s), '') AS %s" % (s, s))
        c.execute("CREATE TABLE %s AS SELECT %s FROM ham" % (_t(t), ", ".join(sec)))
        c.execute("DROP TABLE ham")
        self._kaydet(t, kaynak, basliklar, uyari)

    def _kaydet(self, t, kaynak, basliklar, uyari):
        n = self.c.execute("SELECT count(*) FROM %s" % _t(t)).fetchone()[0]
        yin = self.c.execute("SELECT count(*) FROM (SELECT DISTINCT * FROM %s)" % _t(t)).fetchone()[0]
        if yin < n:
            uyari.append("%d satır birebir yineleniyor (aynı satır iki kez girilmiş olabilir)" % (n - yin))
        self.bilgi.append({"tablo": t, "kaynak": kaynak, "satir": n, "basliklar": basliklar, "uyari": uyari,
                           "sutun": [(r[0], r[1]) for r in self.c.execute("DESCRIBE %s" % _t(t)).fetchall()]})

    # ---------------------------------------------------------- soru
    def sor(self, sql):
        try:
            l = self.d.extract_statements(sql)
        except self.d.Error as e:
            raise Hata("SQL yazım hatası: %s" % str(e).split("\n\n")[0][:400])
        if len(l) != 1 or l[0].type != self.d.StatementType.SELECT:
            raise Hata("Yalnız tek bir SELECT sorgusu çalışır (dosyalar değiştirilmez).")
        z = threading.Timer(SURE_SN, self.c.interrupt)
        z.start()
        try:
            r = self.c.execute(l[0])
            return [d[0] for d in r.description], r
        except self.d.InterruptException:
            raise Hata("Sorgu %d saniyede bitmedi; sadeleştir." % SURE_SN)
        except self.d.Error as e:
            raise Hata("%s\nTablolar:\n%s" % (str(e).split("\n\n")[0][:500], self.sema(False)))
        finally:
            z.cancel()

    def sema(self, ornek=True):
        s = []
        for b in self.bilgi:
            s.append("TABLO %s  ← %s · %s satır" % (b["tablo"], b["kaynak"], "{:,}".format(b["satir"]).replace(",", ".")))
            s.append("  sütunlar: " + ", ".join("%s %s%s" % (a, t, " («%s»)" % b["basliklar"][a] if b["basliklar"].get(a) and _sade(b["basliklar"][a], set()) != b["basliklar"][a] else "")
                                                for a, t in b["sutun"]))
            if ornek:
                for r in self.c.execute("SELECT * FROM %s LIMIT 3" % _t(b["tablo"])).fetchall():
                    s.append("  örnek: " + " | ".join(deger(x)[:40] for x in r))
            for u in b["uyari"]:
                s.append("  ⚠ " + u)
        return "\n".join(s)


def deger(x):
    if x is None:
        return ""
    if isinstance(x, decimal.Decimal):
        return format(x, "f")
    return str(x)


def cizelge(ad, satirlar):
    s = ["| " + " | ".join(ad) + " |", "|" + "---|" * len(ad)]
    return "\n".join(s + ["| " + " | ".join(deger(x).replace("|", "¦").replace("\n", " ")[:200] for x in r) + " |" for r in satirlar])


def _yaz(yol, ad, r):
    n = 0
    if Path(yol).suffix.lower() == ".xlsx":
        import xlsxwriter
        w = xlsxwriter.Workbook(str(yol), {"constant_memory": True, "default_date_format": "dd.mm.yyyy"})
        ws, kal = w.add_worksheet("Sonuç"), w.add_format({"bold": True, "bg_color": "#E8EDF2", "bottom": 1})
        para = w.add_format({"num_format": "#,##0.00"})
        for i, a in enumerate(ad):
            ws.write(0, i, a, kal)
        ws.set_column(0, max(0, len(ad) - 1), 18)
        ws.freeze_panes(1, 0)
        while True:
            l = r.fetchmany(5000)
            if not l:
                break
            for x in l:
                n += 1
                if n >= 1048576:
                    raise Hata("Sonuç Excel'e sığmaz (1 milyon satır sınırı); .csv olarak kaydet.")
                for i, v in enumerate(x):
                    if isinstance(v, decimal.Decimal):
                        ws.write_number(n, i, float(v), para)
                    elif hasattr(v, "year"):
                        ws.write_datetime(n, i, v)
                    elif isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) < 1e15:
                        ws.write_number(n, i, v)
                    elif v is not None:
                        ws.write_string(n, i, deger(v))
        w.close()
    else:
        with open(yol, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(ad)
            while True:
                l = r.fetchmany(5000)
                if not l:
                    break
                n += len(l)
                w.writerows([deger(v) for v in x] for x in l)
    return n


def calis(yollar, sorgu="", kaydet=None):
    t = Tablolar(yollar)
    try:
        if not (sorgu or "").strip():
            return t.sema() + "\n\nŞimdi soruyu DuckDB SQL ile sor (sorgu parametresi)."
        ad, r = t.sor(sorgu)
        uy = [u for b in t.bilgi for u in b["uyari"] if u.startswith("DİKKAT") or "ayırıcı" in u or "ondalık" in u or "yineleniyor" in u]
        if kaydet:
            n = _yaz(kaydet, ad, r)
            s = "Kaydedildi: %s (%d satır)" % (kaydet, n)
        else:
            l = r.fetchmany(201)
            s = "SONUÇ (%s satır)\n%s%s" % ("200+" if len(l) > 200 else len(l), cizelge(ad, l[:200]), "\n… devamı için «kaydet» ile dosyaya yaz." if len(l) > 200 else "")
        s += "\n\nOkunan: " + "; ".join("%s %d satır" % (b["kaynak"], b["satir"]) for b in t.bilgi)
        return s + ("\n⚠ Sonuçla birlikte söyle: " + "\n⚠ ".join(uy) if uy else "")
    finally:
        t.kapat()


def arac(b, dosyalar, sorgu="", kaydet=""):
    from ..araclar import _yol
    dosyalar = [dosyalar] if isinstance(dosyalar, str) else list(dosyalar or [])
    if not dosyalar:
        return "Hangi dosya? (dosyalar listesi boş)"
    k = None
    if kaydet:
        k = _yol(b, kaydet)
        if k.suffix.lower() not in (".xlsx", ".csv"):
            return "kaydet .xlsx ya da .csv olmalı."
        if any(_yol(b, x).resolve() == k.resolve() for x in dosyalar):
            return "Kaynak dosyanın üstüne yazılmaz; başka ad ver."
        b.yaz_izni(k, "Sonuç tablosu yazılacak")
    try:
        s = calis([_yol(b, x) for x in dosyalar], sorgu, k)
    except Hata as e:
        return "YAPILMADI: %s" % e
    if k:
        b.degisiklik.append("yazıldı: %s" % k)
    return s


if __name__ == "__main__":
    a = sys.argv[1:]
    k = None
    if "--kaydet" in a:
        i = a.index("--kaydet")
        k = a[i + 1]
        del a[i: i + 2]
    if len(a) < 2 or a[0] not in ("bilgi", "sor"):
        sys.exit(__doc__)
    try:
        print(calis(a[1:]) if a[0] == "bilgi" else calis(a[2:], a[1], k))
    except Hata as e:
        sys.exit("YAPILMADI: %s" % e)
