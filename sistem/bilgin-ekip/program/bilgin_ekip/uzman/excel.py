"""Excel ustası — yeniden hesaplama, hata taraması, davranış denemesi, makro denemesi, sayfayı görme. Microsoft Excel GEREKMEZ.

Komutla:
  python -m bilgin_ekip.uzman.excel denetle  dosya.xlsx
  python -m bilgin_ekip.uzman.excel dene     dosya.xlsx "Kasa!B2=100" "Kasa!B3=20" --bekle "Kasa!B4=120"
  python -m bilgin_ekip.uzman.excel makro    dosya.xlsm Modul1.SelfTest
  python -m bilgin_ekip.uzman.excel makro-ekle  taban.xlsx kodlar\\ cikti.xlsm     (klasördeki her .bas dosyası bir modül olur)
  python -m bilgin_ekip.uzman.excel resim    dosya.xlsx        (sayfaların PNG görüntüsü; resme_bak ile bakılır)
  python -m bilgin_ekip.uzman.excel hesapla  dosya.xlsx cikti.xlsx   (hesaplanmış değerler dosyaya yazılır)"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from . import vba

# Dosyada İngilizce ad + virgül saklanır (Türkçe Excel kendisi çevirir). Bu Türkçe adlardan biri formülde görünürse Excel #AD? verir.
TURKCE = ("TOPLA|ETOPLA|ÇOKETOPLA|EĞER|EĞERHATA|EĞERSAY|ÇOKEĞERSAY|DÜŞEYARA|YATAYARA|ÇAPRAZARA|İNDİS|KAÇINCI|ORTALAMA|EĞERORTALAMA|BAĞ_DEĞ_SAY|"
          "BAĞ_DEĞ_DOLU_SAY|YUVARLA|BUGÜN|ŞİMDİ|METNEÇEVİR|BİRLEŞTİR|SOLDAN|SAĞDAN|PARÇAAL|UZUNLUK|BÜYÜKHARF|KÜÇÜKHARF|YILA|GÜN|AY|YIL|"
          "MAK|MİN|VE|YADA|DEĞİL|KAYDIR|DOLAYLI|TOPLA.ÇARPIM|FİLTRE|SIRALA|BENZERSİZ|SERİAY|HAFTANINGÜNÜ|TAMSAYI|MOD|KIRP")
TURKCE_RX = re.compile(r"(?<![A-ZÇĞİÖŞÜa-zçğıöşü_.\"'!])(%s)\(" % TURKCE.replace(".", r"\."))
TURKCE_AYNI = {"MOD"}      # iki dilde aynı
YENI = {"CONCAT", "TEXTJOIN", "IFS", "SWITCH", "MAXIFS", "MINIFS", "XLOOKUP", "XMATCH", "FILTER", "SORT", "SORTBY", "UNIQUE", "SEQUENCE", "RANDARRAY",
        "LET", "LAMBDA", "TEXTSPLIT", "TEXTBEFORE", "TEXTAFTER", "VSTACK", "HSTACK", "TAKE", "DROP", "CHOOSECOLS", "CHOOSEROWS", "TOCOL", "TOROW",
        "WRAPROWS", "WRAPCOLS", "MAP", "REDUCE", "SCAN", "BYROW", "BYCOL", "MAKEARRAY", "GROUPBY", "PIVOTBY"}
# Hesap motoru (LibreOffice) bunları eksik destekler: hatası dosyanın hatası sayılmaz, «denenemedi» denir
DENENEMEZ = {"LAMBDA", "FILTER", "TEXTBEFORE", "TEXTAFTER", "MAP", "REDUCE", "SCAN", "BYROW", "BYCOL", "MAKEARRAY", "GROUPBY", "PIVOTBY", "TEXTSPLIT",
             "VSTACK", "HSTACK", "TAKE", "DROP", "CHOOSECOLS", "CHOOSEROWS", "TOCOL", "TOROW", "WRAPROWS", "WRAPCOLS", "ANCHORARRAY", "LET",
             "XLOOKUP", "XMATCH", "SORT", "SORTBY", "UNIQUE", "SEQUENCE", "RANDARRAY", "WEBSERVICE", "STOCKHISTORY"}
SAYFA_YASAK = set("[]:*?/\\")
PENCERESIZ = 0x08000000 if os.name == "nt" else 0


def soffice():
    if os.name == "nt":
        for k in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")):
            p = Path(k) / "LibreOffice" / "program" / "soffice.exe"
            if p.is_file():
                return str(p), str(p.with_name("python.exe"))
        return None, None
    s = shutil.which("soffice") or shutil.which("libreoffice")
    return (s, "/usr/bin/python3") if s else (None, None)


def calistir(dosya, adimlar, makro=False, sure=180):
    """Dosyayı gizli LibreOffice'te açıp adımları yapar (asıl dosya DEĞİŞMEZ; kopyasıyla çalışılır). LibreOffice yoksa None.
    2.4: LibreOffice kendiliğinden kapanırsa (ekran kartı sürücüsü vb.) başka açılış biçimleriyle yeniden dener."""
    r, h = None, []
    for bicim in ("kartsiz", "gorunmez", "kartsiz", "eski"):      # 22.12: yeni kurulan LibreOffice ilk açılışta kendini yeniden başlatabiliyor (temiz Windows'ta görüldü)
        r = _calistir(dosya, adimlar, makro, sure, bicim)
        if not (r and r.get("coktu")):
            break
        h.append(r["hata"])
    if r and r.get("coktu"):
        r["hata"] = "; ".join(h)
    return r


def _calistir(dosya, adimlar, makro, sure, bicim):
    s, py = soffice()
    if not s or not Path(py).is_file():
        return None
    with tempfile.TemporaryDirectory(prefix="bilgin_xl_") as g:
        k = Path(g) / ("d" + Path(dosya).suffix.lower())
        shutil.copy2(dosya, k)
        env = {a: v for a, v in os.environ.items() if a not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV")}
        env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        try:
            r = subprocess.run([py, str(Path(__file__).with_name("_lo.py"))], input=json.dumps({"soffice": s, "dosya": str(k), "adimlar": adimlar,
                               "makro_izni": makro, "bicim": bicim}).encode(), capture_output=True, timeout=sure, env=env, creationflags=PENCERESIZ)
        except subprocess.TimeoutExpired:
            return {"tamam": False, "hata": "hesaplama %d saniyede bitmedi (sonsuz döngü ya da MsgBox / InputBox bekliyor olabilir)" % sure, "adimlar": []}
        satir = [x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("{")]
        return json.loads(satir[-1]) if satir else {"tamam": False, "hata": r.stderr.decode("utf-8", "replace")[-400:], "adimlar": []}


def _adlar(f):
    return {x.upper() for x in re.findall(r"([A-Za-z][A-Za-z0-9.]*)\(", re.sub(r'"[^"]*"', '""', f.replace("_xlfn.", "").replace("_xlws.", "")))}


def _formuller(p):
    """[(sayfa, hücre, formül, dinamik mi)] — ham XML'den (openpyxl'in göstermediği şeyler de görünsün)."""
    import openpyxl
    wb = openpyxl.load_workbook(str(p))
    l = []
    for ws in wb.worksheets:
        for sat in ws.iter_rows():
            for c in sat:
                v = c.value
                if c.data_type == "f" or (isinstance(v, str) and v.startswith("=")):
                    l.append((ws.title, c.coordinate, v if isinstance(v, str) else "=" + str(getattr(v, "text", "") or "").lstrip("="), not isinstance(v, str)))
    return wb, l


def durgun(p):
    """Açmadan bakılan kesin kurallar. Döner: (sorunlar, bilgi)."""
    sorun, bilgi = [], {}
    try:
        with zipfile.ZipFile(p) as z:
            adlar = z.namelist()
            bozuk = z.testzip()
            if bozuk:
                return ["dosya bozuk: %s" % bozuk], bilgi
            tur = z.read("[Content_Types].xml").decode("utf-8", "replace")
    except (OSError, zipfile.BadZipFile, KeyError) as e:
        return ["Excel dosyası değil / açılmıyor: %s" % e], bilgi
    makrolu = any(x.lower().endswith("vbaproject.bin") for x in adlar)
    u = Path(p).suffix.lower()
    if u == ".xlsm" and "macroEnabled" not in tur:
        sorun.append("uzantı .xlsm ama içerik makrosuz çalışma kitabı; Excel açmayı reddeder")
    if u == ".xlsx" and ("macroEnabled" in tur or makrolu):
        sorun.append("uzantı .xlsx ama içinde makro var; .xlsm olmalı")
    wb, fl = _formuller(p)
    bilgi.update(formul=len(fl), sayfa=[w.title for w in wb.worksheets], makro=makrolu)
    _enb = max((x.max_row for x in wb.worksheets), default=0)
    bilgi.update(enb_buyuk_satir=_enb)
    if len(fl) > 100000 or _enb > 50000:      # 1 milyon satırlık ham veri + satır başına formül: dosya şişer, hesap motoru dakikalarca hesaplar
        sorun.append("kitap şişkin: %d formül, en büyük sayfa %d satır (sınır 100000 formül / 50000 satır). "
                     "Ham veri Excel'e yazılmaz; gruplama DuckDB'de (bilgin_tablo_hesapla) yapılır, kitabı yalnız özet sürer" % (len(fl), _enb))
    for w in wb.worksheets:
        if len(w.title) > 31 or set(w.title) & SAYFA_YASAK:
            sorun.append("sayfa adı geçersiz: %s" % w.title)
        for t in w.tables.values():
            b = [c.name for c in t.tableColumns]
            if len({(x or "").lower() for x in b}) != len(b) or any(not (x or "").strip() for x in b):
                sorun.append("tablo «%s»: başlıklar boş ya da yinelenmiş" % t.name)
    for s, h, f, _ in fl:
        ciplak = re.sub(r'"[^"]*"', '""', f)
        yer = "%s!%s" % (s, h)
        if ";" in re.sub(r"\{[^}]*\}", "", ciplak):
            sorun.append("%s: formülde «;» var; dosyada ayırıcı virgül olmalı (Türkçe Excel kendisi çevirir): %s" % (yer, f[:80]))
        m = [x for x in TURKCE_RX.findall(ciplak) if x not in TURKCE_AYNI]
        if m:
            sorun.append("%s: Türkçe işlev adı «%s»; dosyaya İngilizcesi yazılmalı (Excel Türkçe gösterir)" % (yer, m[0]))
        eksik = [x for x in re.findall(r"(?<![\w.])([A-Z][A-Z0-9]+)\(", ciplak) if x in YENI]
        if eksik:
            sorun.append("%s: «%s» için _xlfn. öneki yok; Excel #AD? gösterir (XlsxWriter use_future_functions ya da _xlfn.%s)" % (yer, eksik[0], eksik[0]))
        if len(sorun) > 12:
            break
    if makrolu:
        try:
            md = vba.moduller(p)
            bilgi["modul"] = {k: v.count("\n") + 1 for k, v in md.items() if v.strip()}
            for ad, kod in md.items():
                sorun += vba.denetle(kod, ad)[:5]
        except Exception as e:      # noqa: BLE001
            sorun.append("makro bölümü okunamadı: %s" % e)
    return sorun, bilgi


def _yana_tasan(p):
    """Yazdırınca yana ikinci sayfaya taşan sayfalar (iş 58: «Notlar» sütunu ayrı kâğıda düşüyordu)."""
    try:
        import openpyxl
        l = []
        for s in openpyxl.load_workbook(p).worksheets:
            if s.sheet_state != "visible" or (s.sheet_properties.pageSetUpPr and s.sheet_properties.pageSetUpPr.fitToPage) or (s.page_setup.scale or 100) < 100:
                continue
            g = 0
            for i in range(1, s.max_column + 1):
                d = next((x for x in s.column_dimensions.values() if x.min and x.min <= i <= (x.max or x.min)), None)
                g += 0 if d and d.hidden else (d.width if d and d.width else 8.43)
            if g > (135 if s.page_setup.orientation == "landscape" else 90):
                l.append(s.title)
        return l
    except Exception:      # noqa: BLE001
        return []


KALAN_RX = re.compile(r"kalan|bakiye|devir|devreden|mevcut|güncel stok|stok durumu|eldeki", re.I)
CIKAN_RX = re.compile(r"kullan|çıkan|çıkış|satılan|gider|ödeme|ödenen|fire|harcanan|verilen", re.I)


def _devir_sorusu(p):
    """2.5.8 (iş 99): un takibinde «kalan» üçüncü haftadan sonra yanlıştı (SUM(E$4:E5) bütün eski kalanları üst üste topluyordu); formül hatasız göründüğü için «SORUN YOK» denmişti.
    Satırdan satıra devreden sütunları bulur, ilk yedi satıra deneme sayısı yazdırır. Döner: [{"yer", "satir", "yaz", "oku", "x"}]."""
    import openpyxl
    from openpyxl.utils import get_column_letter as H
    l = []
    for s in openpyxl.load_workbook(p).worksheets:
        for su in range(1, min(s.max_column, 40) + 1):
            k = H(su)
            fr = [c.row for c in s[k] if isinstance(c.value, str) and c.value.startswith("=")]
            if len(fr) < 7 or fr[6] != fr[0] + 6:
                continue
            bas = next((str(s.cell(r, su).value) for r in range(fr[0] - 1, max(0, fr[0] - 4), -1) if isinstance(s.cell(r, su).value, str)), "")
            f = str(s.cell(fr[2], su).value).upper()
            r3 = fr[2]
            if not KALAN_RX.search(bas) or re.search(r"SUMIF|LOOKUP|INDEX|FILTER|OFFSET|INDIRECT", f) or not re.search(r"\$?[A-Z]{1,2}\$?(?:%s)(?!\d)" % "|".join(str(x) for x in range(fr[0], r3)), f):
                continue      # her satırı kendi başına hesaplanan (sipariş − ödenen gibi) sütun devretmez
            gir = [g for g in dict.fromkeys(re.findall(r"(?<![A-Z!'$])\$?([A-Z]{1,2})\$?%d(?!\d)" % r3, f)) if g != k and not str(s["%s%d" % (g, r3)].value or "").startswith("=")]
            if not 1 <= len(gir) <= 3:
                continue
            yaz, x = {}, []
            for i, r in enumerate(fr[:7]):
                y = []
                for j, g in enumerate(gir):
                    b = next((str(s["%s%d" % (g, q)].value) for q in range(fr[0] - 1, max(0, fr[0] - 4), -1) if isinstance(s["%s%d" % (g, q)].value, str)), "")
                    v = [7, 3, 11, 5, 2, 13, 4][(i * (j + 2) + j) % 7] + (0 if CIKAN_RX.search(b) else 40)
                    yaz["%s!%s%d" % (s.title, g, r)] = v
                    y.append(v)
                x.append(y)
            l.append({"yer": "%s!%s" % (s.title, k), "baslik": bas, "satir": fr[0], "formul": str(s.cell(r3, su).value), "yaz": yaz, "oku": ["%s!%s%d" % (s.title, k, r) for r in fr[:7]], "x": x})
    return l[:4]


def _devretmeyen(p):
    """Haftalık / günlük takipte her satırı yalnız «gelen − kullanılan» yazan kalan sütunu (iş 58): geçen haftadan kalan kayboluyor. Ürün ürün tutulan listede doğrudur, karışılmaz."""
    import openpyxl
    l = []
    for s in openpyxl.load_workbook(p).worksheets:
        for r in range(1, min(s.max_row, 12)):
            b = {c.column_letter: str(c.value) for c in s[r] if isinstance(c.value, str)}
            z = next(iter(b.values()), "")
            k = next((h for h, v in b.items() if KALAN_RX.search(v)), None)
            if not k or not re.search(r"hafta|gün|tarih|\bay\b", z, re.I) or not any(re.search(r"gelen|giren|alınan", v, re.I) for v in b.values()) or not any(re.search(r"kullanılan|çıkan|satılan", v, re.I) for v in b.values()):
                continue
            f = [(q, str(s["%s%d" % (k, q)].value or "").upper().replace("$", "")) for q in range(r + 2, r + 8)]
            if all(re.fullmatch(r"=(?:IF\(.*,)?\(?[A-Z]{1,2}%d-[A-Z]{1,2}%d\)*" % (q, q), x) for q, x in f):
                l.append("%s!%s «%s»: her satır yalnız kendi gelen − kullanılanını yazıyor, önceki haftadan kalan devretmiyor. Doğrusu: =Baslangic+SUM(B$%d:B%d)-SUM(C$%d:C%d) gibi" % (s.title, k, b[k], r + 1, r + 2, r + 1, r + 2))
            break
    return l


def _devir_tutarli(k, x):
    """Kalan her satırda yalnız o satırın girdisi kadar değişiyor mu (oranı ne olursa olsun)? Küçük doğrusal çözüm; numpy gerekmez."""
    try:
        d = [float(k[i]) - float(k[i - 1]) for i in range(1, len(k))]
    except (TypeError, ValueError):
        return None
    x, n = x[1:], len(x[0])
    a = [[sum(r[i] * r[j] for r in x) for j in range(n)] + [sum(r[i] * y for r, y in zip(x, d))] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda q: abs(a[q][i]))
        if abs(a[p][i]) < 1e-9:
            return None
        a[i], a[p] = a[p], a[i]
        a[i] = [v / a[i][i] for v in a[i]]
        for q in range(n):
            if q != i:
                a[q] = [v - a[q][i] * w for v, w in zip(a[q], a[i])]
    return all(abs(sum(r[j] * a[j][n] for j in range(n)) - y) < 0.05 for r, y in zip(x, d))


ONEBELLEK = Path(tempfile.gettempdir()) / "bilgin_xl_onebellek.json"   # adım sonuçları: aynı dosya aynı adımı bir daha koşmasın
GECICI = ("~$", "bilgin_xl_", "bilgin_mk_", ".tmp", ".part", "-gorunum-")


def _iz(p):
    s = Path(p).stat()
    return "%s|%d|%d" % (Path(p).resolve(), s.st_size, s.st_mtime_ns)


def _oku():
    try:
        return json.loads(ONEBELLEK.read_text(encoding="utf-8"))
    except Exception:      # noqa: BLE001 — bozuk önbellek: yok sayılır
        return {}


def _onebellek(p, anahtar):
    return _oku().get("%s#%s" % (_iz(p), anahtar))


def _kaydet(p, anahtar, deger):
    d = _oku()
    d["%s#%s" % (_iz(p), anahtar)] = deger
    try:
        ONEBELLEK.write_text(json.dumps(d), encoding="utf-8")
    except OSError:
        pass


def _gecici_temiz(p, klasor=None):
    """Klasörde deneme artığı kalıyorsa uyarır, sayar (ajan «dosyayı ben mi yazmadım» sanıp aynı denetimi tekrar koşmasın)."""
    try:
        l = sorted(x.name for x in Path(klasor or Path(p).parent).iterdir() if any(t in x.name.lower() for t in GECICI))
    except OSError:
        return []
    return l


def denetle(p, sure=180):
    """Kesin denetim: (geçti mi, [sorun], [bilgi]). Hesap motoru yoksa yalnız durgun kurallar. Aynı dosya değişmeden tekrar istenirse yeniden koşmaz."""
    t = _onebellek(p, "denetle|%s" % sure)
    if t and t.get("adimlar") is not None:
        return t["ok"], list(t["sorun"]), list(t["bilgi"]) + ["«denetle» zaten geçti (%s); dosya değişmedi, yeniden koşulmadı" % " · ".join(t["adimlar"])]
    ok, sorun, bilgi, adimlar = _denetle(p, sure)
    t = _yana_tasan(p)
    if t:
        sorun = sorun + ["UYARI: «%s» yazdırınca yana ikinci kâğıda taşıyor; sayfa.set_landscape() / fit_to_pages(1, 0) ekle" % "», «".join(t)]
    g = _gecici_temiz(p)
    if g:
        sorun = sorun + ["UYARI: klasörde %d deneme artığı var (%s); bunlar çalıştırma kopyaları, asıl dosya değil" % (len(g), ", ".join(g[:6]))]
    bilgi = bilgi + ["adım listesi (tümü): %s" % " · ".join(adimlar)]
    _kaydet(p, "denetle|%s" % sure, {"ok": ok, "sorun": sorun, "bilgi": bilgi, "adimlar": adimlar})
    return ok, sorun, bilgi


def _denetle(p, sure=180):
    sorun, b = durgun(p)
    bilgi = ["%d formül, %d sayfa%s" % (b.get("formul", 0), len(b.get("sayfa", [])), ", makrolu" if b.get("makro") else "")]
    adim = ["durgun kurallar"]
    if sorun or not (b.get("formul") or b.get("makro")):
        return not sorun, sorun, bilgi, adim
    makrolar = []
    if b.get("makro"):
        md = vba.moduller(p)
        makrolar = ["%s.SelfTest" % a for a, k in md.items() if re.search(r"(?im)^\s*(public\s+)?function\s+selftest\s*\(\s*\)", k)]
        if not makrolar and any(v.strip() for v in md.values()):
            bilgi.append("makrolarda SelfTest yok; makro denenmedi")
    try:
        devir = _devir_sorusu(p)
        sorun += _devretmeyen(p)
    except Exception:      # noqa: BLE001 — ek denetim; okunamayan yapı işi düşürmez
        devir = []
    adim = ["durgun kurallar"]
    r = calistir(p, [{"tara": 1}] + [y for x in devir for y in ({"yaz": x["yaz"]}, {"oku": x["oku"]})], sure=sure)
    if r is None:
        return True, [], bilgi + ["LibreOffice yok; formüller yeniden hesaplanamadı"], ["durgun kurallar"]
    if not r["tamam"]:
        return False, ["açılıp hesaplanamadı: %s" % r.get("hata", "?")], bilgi, adim
    adim = ["durgun kurallar", "yeniden hesaplama"]
    t = r["adimlar"][0]["tara"]
    atlanan = 0
    for h in t["hatalar"]:
        if _adlar(h["formul"]) & DENENEMEZ:
            atlanan += 1
            continue
        ipucu = " — dosyada tablo başvurusu tam yazılmalı: Tablo[[#This Row],[Sütun]]" if re.search(r"#this row", h["formul"], re.I) and "507" in str(h["hata"]) else ""
        sorun.append("%s!%s %s ← %s" % (h["sayfa"], h["hucre"], h["hata"], h["formul"][:100]) + ipucu)
    bilgi.append("%d formül yeniden hesaplandı" % t["formul"])
    for i, x in enumerate(devir):
        try:
            o = r["adimlar"][2 + 2 * i]["oku"]
            u = _devir_tutarli([o[a] for a in x["oku"]], x["x"])
        except (KeyError, IndexError, TypeError):
            continue
        if u is False:
            sorun.append("%s «%s» satırdan satıra yanlış devrediyor: ilk yedi satıra deneme sayısı yazılınca kalan %s çıktı; her satır yalnız kendi gelen / kullanılanı kadar değişmeli. "
                         "Formül: %s. Doğrusu: =IF(AND(B5=\"\",C5=\"\"),\"\",Baslangic+SUM(B$4:B5)-SUM(C$4:C5)) (kalan sütununu TOPLAMA)" % (x["yer"], x["baslik"], ", ".join("%g" % float(o[a]) for a in x["oku"]), x["formul"][:90]))
        elif u:
            bilgi.append("«%s» yedi satır doldurularak denendi, doğru devrediyor" % x["baslik"])
    if atlanan:
        bilgi.append("%d formül yalnız yeni Excel'de çalışır (365 / 2021+); burada denenemedi" % atlanan)
    for a in (makro_dene(p, makrolar, sure) or []) if makrolar else []:
        if a.get("hata"):
            sorun.append("makro %s çalışmadı: %s" % (a["makro"], a["hata"][:200]))
        elif not a.get("sonuc"):
            sorun.append("makro %s «doğru» dönmedi (sonuç: %s)" % (a["makro"], a.get("sonuc")))
        else:
            bilgi.append("makro denemesi geçti: %s" % a["makro"])
    if makrolar:
        adim = adim + ["makro denemesi"]
    return not sorun, sorun, bilgi, adim


def _esit(a, b):
    if isinstance(b, (int, float)) and not isinstance(b, bool):
        try:
            return abs(float(a) - float(b)) <= max(0.005, abs(float(b)) * 1e-9)
        except (TypeError, ValueError):
            return False
    return str(a if a is not None else "").strip() == str(b).strip()


def _girdi_ayir(l):
    """["S!B4=50; S!C4=20", "--bekle", "S!D4=30"] → (girdiler, beklenen). Ajan ayrı ayrı da, noktalı virgülle de yazıyor; ikisi de olur."""
    l = [y for x in l for y in (re.split(r"\s*;\s*(?=[^;=]*!\$?[A-Z]{1,3}\$?\d+\s*=)", x) if x != "--bekle" else [x]) if y.strip()]
    i = l.index("--bekle") if "--bekle" in l else len(l)
    return dict(_deg(x) for x in l[:i]), dict(_deg(x) for x in l[i + 1:])


def _yakin_formul(p, ad):
    """«D4 boş» yerine nerede olduğu: aynı sütundaki formüller (ajan satırı bir kaydırınca dakikalarca aramasın)."""
    try:
        import openpyxl
        s, h = ad.rsplit("!", 1)
        sf = openpyxl.load_workbook(p)[s.strip("'")]
        su = re.match(r"\$?([A-Z]+)", h)[1]
        f = [(c.row, c.value) for c in sf[su] if isinstance(c.value, str) and c.value.startswith("=")]
        return " · hücrede: %s · %s sütunundaki formüller: %s" % (sf[h.replace("$", "")].value, su, "%s%d (%s) … %s%d" % (su, f[0][0], f[0][1][:40], su, f[-1][0]) if f else "yok")
    except Exception:      # noqa: BLE001
        return ""


def dene(p, girdiler, *ek, sure=120):
    """Girdileri yazar, yeniden hesaplar, beklenenle karşılaştırır. Döner: (geçti, [satır]).
    dene(p, {"S!B4": 50}, {"S!D4": 50}) ya da komut satırındaki gibi dene(p, "S!B4=50", "--bekle", "S!D4=50")."""
    if isinstance(girdiler, dict):
        beklenen = ek[0] if ek else {}
    else:
        girdiler, beklenen = _girdi_ayir(([girdiler] if isinstance(girdiler, str) else list(girdiler)) + list(ek))
    if not beklenen:
        return False, ["beklenen değer verilmedi: dene dosya.xlsx \"Sayfa!B4=50\" \"Sayfa!C4=20\" --bekle \"Sayfa!D4=30\""]
    anahtar = "dene|%s|%s|%s" % (sure, json.dumps(girdiler, sort_keys=True, default=str), json.dumps(beklenen, sort_keys=True, default=str))
    t = _onebellek(p, anahtar)
    if t is not None:
        return t["ok"], list(t["satir"]) + ["«dene» zaten geçti (%s); dosya değişmedi, yeniden koşulmadı" % ", ".join(list(beklenen)[:3])]
    r = calistir(p, [{"yaz": girdiler}, {"oku": list(beklenen)}], sure=sure)
    if r is None:
        return None, ["LibreOffice yok"]
    if not r["tamam"]:
        return False, [r.get("hata", "?")]
    o = r["adimlar"][1]["oku"]
    l = [("✔" if _esit(o[a], b) else "✘") + " %s = %s (beklenen %s)" % (a, o[a], b) + ("" if _esit(o[a], b) else _yakin_formul(p, a)) for a, b in beklenen.items()]
    _kaydet(p, anahtar, {"ok": all(x[0] == "✔" for x in l), "satir": l})
    return all(x[0] == "✔" for x in l), l


SARGI = "BilginDeneme"


def _sargili(p, g, adlar):
    """Denenecek işlevleri hatayı YAKALAYAN bir sargıyla çağıran deneme kopyası (LibreOffice çalışma hatasını sessizce yutar; bizimki söylesin).
    Asıl dosyaya dokunulmaz."""
    md = vba.moduller(p)
    with zipfile.ZipFile(p) as z:
        ham = z.read(next(x for x in z.namelist() if x.lower().endswith("vbaproject.bin")))
    pr = vba.cfb_oku(ham)["PROJECT"].decode(vba.KODLAMA, "replace")
    belge = re.findall(r"(?m)^Document=([^/\r\n]+)/", pr)
    if not belge or re.search(r"(?m)^BaseClass=", pr):      # form içeren proje: yeniden kurulmaz, doğrudan çağrılır
        return p, {a: a for a in adlar}
    sinif = set(re.findall(r"(?m)^Class=([^\r\n]+)", pr))
    if sinif:
        return p, {a: a for a in adlar}
    ad = {a: "%s.D%d" % (SARGI, i) for i, a in enumerate(adlar)}
    md[SARGI] = "\n".join("Public Function D%d()\n    On Error GoTo yakala\n    D%d = %s()\n    Exit Function\nyakala:\n    D%d = \"HATA: \" & Err.Description\n"
                          "End Function" % (i, i, a, i) for i, a in enumerate(adlar))
    k = Path(g) / "sargili.xlsm"
    kitap = next((b for b in belge if b.lower() in ("thisworkbook", "buçalışmakitabı")), belge[0])
    v = vba.proje({a: b for a, b in md.items() if a not in belge}, sayfalar=[b for b in belge if b != kitap], kitap=kitap, kitap_kodu=md.get(kitap, ""),
                  sayfa_kodu={b: md.get(b, "") for b in belge if b != kitap})
    with zipfile.ZipFile(p) as z, zipfile.ZipFile(k, "w", zipfile.ZIP_DEFLATED) as y:
        for n in z.namelist():
            y.writestr(n, v if n.lower().endswith("vbaproject.bin") else z.read(n))
    return k, ad


def makro_dene(p, adlar, sure=180, once=()):
    """[{"makro","sonuc"|"hata"}] ya da None (LibreOffice yok). Aynı makro aynı dosyada bir daha koşmaz."""
    anahtar = "makro|%s|%s|%s" % (sure, ",".join(adlar), ",".join(once))
    t = _onebellek(p, anahtar)
    if t is not None:
        return list(t)
    with tempfile.TemporaryDirectory(prefix="bilgin_mk_") as g:
        try:
            k, es = _sargili(p, g, adlar)
        except Exception:      # noqa: BLE001 — alışılmadık proje: olduğu gibi dene
            k, es = p, {a: a for a in adlar}
        r = calistir(k, list(once) + [{"makro": es[a]} for a in adlar], makro=True, sure=sure)
    if r is None:
        return None
    if not r["tamam"]:
        l = [{"makro": a, "hata": r.get("hata", "?")} for a in adlar]
        _kaydet(p, anahtar, l)
        return l
    l = []
    for a, x in zip(adlar, r["adimlar"][len(once):]):
        x = dict(x, makro=a)
        if isinstance(x.get("sonuc"), str) and x["sonuc"].startswith("HATA: "):
            x = {"makro": a, "hata": re.sub(r"\s+", " ", x["sonuc"][6:])[:400]}
        l.append(x)
    _kaydet(p, anahtar, l)
    return l


def makro_ekle(taban, moduller_, cikti, kitap_kodu="", sayfa_kodu=None):
    """Var olan .xlsx / .xlsm'e makro ekler (başka hiçbir şeyi bozmadan, dosyanın XML'ine dokunarak). sayfa_kodu: {sayfa ADI: kod}."""
    with zipfile.ZipFile(taban) as z:
        d = {n: z.read(n) for n in z.namelist()}
        sira = z.namelist()
    kitap = d["xl/workbook.xml"].decode("utf-8")
    ilk = {}
    for r in re.findall(r"<Relationship\b[^>]*>", d["xl/_rels/workbook.xml.rels"].decode("utf-8")):
        i, h = re.search(r'\bId="([^"]+)"', r), re.search(r'\bTarget="([^"]+)"', r)
        if i and h:
            ilk[i.group(1)] = h.group(1)
    kodlar, sayfa_kod = [], {}
    for n, s in enumerate(re.findall(r"<sheet\b[^>]*>", kitap), 1):
        ad = re.search(r'\bname="([^"]+)"', s).group(1)
        hedef = ilk[re.search(r'\br:id="([^"]+)"', s).group(1)].lstrip("/")
        yol = hedef if hedef.startswith("xl/") else "xl/" + hedef
        x = d[yol].decode("utf-8")
        m = re.search(r'<sheetPr\b[^>]*\bcodeName="([^"]+)"', x)
        kod = m.group(1) if m else "Sheet%d" % n
        if not m:
            if "<sheetPr" in x:
                x = re.sub(r"<sheetPr\b", '<sheetPr codeName="%s"' % kod, x, count=1)
            else:
                x = re.sub(r"(<worksheet\b[^>]*>)", r'\1<sheetPr codeName="%s"/>' % kod, x, count=1)
            d[yol] = x.encode("utf-8")
        kodlar.append(kod)
        if sayfa_kodu and ad in sayfa_kodu:
            sayfa_kod[kod] = sayfa_kodu[ad]
    if "<workbookPr" in kitap:
        kitap = re.sub(r'(<workbookPr\b[^>]*?)\s+codeName="[^"]*"', r"\1", kitap, count=1)
        kitap = re.sub(r"<workbookPr\b", '<workbookPr codeName="ThisWorkbook"', kitap, count=1)
    else:
        kitap = re.sub(r"(<workbook\b[^>]*>(?:\s*<fileVersion\b[^>]*/>)?)", r'\1<workbookPr codeName="ThisWorkbook"/>', kitap, count=1)
    d["xl/workbook.xml"] = kitap.encode("utf-8")
    d["xl/vbaProject.bin"] = vba.proje(moduller_, sayfalar=kodlar, kitap_kodu=kitap_kodu, sayfa_kodu=sayfa_kod)
    t = d["[Content_Types].xml"].decode("utf-8")
    t = t.replace("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml", "application/vnd.ms-excel.sheet.macroEnabled.main+xml")
    if 'Extension="bin"' not in t and "vbaProject" not in t:
        t = re.sub(r"(<Types\b[^>]*>)", r'\1<Default Extension="bin" ContentType="application/vnd.ms-office.vbaProject"/>', t, count=1)
    elif "vbaProject" not in t:
        t = t.replace("</Types>", '<Override PartName="/xl/vbaProject.bin" ContentType="application/vnd.ms-office.vbaProject"/></Types>')
    d["[Content_Types].xml"] = t.encode("utf-8")
    r = d["xl/_rels/workbook.xml.rels"].decode("utf-8")
    if "vbaProject" not in r:
        r = r.replace("</Relationships>", '<Relationship Id="rIdVba1" Type="http://schemas.microsoft.com/office/2006/relationships/vbaProject" '
                      'Target="vbaProject.bin"/></Relationships>')
        d["xl/_rels/workbook.xml.rels"] = r.encode("utf-8")
    cikti = Path(cikti)
    if cikti.suffix.lower() != ".xlsm":
        raise ValueError("makrolu dosyanın adı .xlsm ile bitmeli")
    with zipfile.ZipFile(cikti, "w", zipfile.ZIP_DEFLATED) as z:
        for n in sira + [x for x in d if x not in sira]:
            z.writestr(n, d[n])
    return str(cikti)


def resim(p, klasor=None, sayfa=4):
    """Sayfaların PNG görüntüsü (gözle bakmak için)."""
    kl = Path(klasor or Path(p).parent)
    pdf = kl / (Path(p).stem + "-gorunum.pdf")
    r = calistir(p, [{"pdf": str(pdf)}])
    if not r or not r["tamam"]:
        return []
    import pypdfium2
    l, d = [], pypdfium2.PdfDocument(str(pdf))
    for i in range(min(len(d), sayfa)):
        y = kl / ("%s-gorunum-%d.png" % (Path(p).stem, i + 1))
        d[i].render(scale=1.6).to_pil().save(y)
        l.append(str(y))
    d.close()
    pdf.unlink()
    return l


def _deg(x):
    a, d = x.split("=", 1)
    d = d.strip()
    try:
        return a.strip(), float(d)
    except ValueError:
        return a.strip(), d


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    k, p = a[0], a[1]
    if k == "denetle":
        ok, s, b = denetle(p)
        print("\n".join(["✔ SORUN YOK" if ok else "✘ SORUN VAR"] + ["- " + x for x in s] + ["· " + x for x in b]))
        return 0 if ok else 1
    if k == "dene":
        ok, l = dene(p, *(a[2:] or [""]))
        print("\n".join(l))
        return 0 if ok else 1
    if k == "makro":
        r = makro_dene(p, a[2:])
        print("LibreOffice yok" if r is None else "\n".join("%s %s → %s" % ("✘" if x.get("hata") else "✔", x["makro"], x.get("hata") or x.get("sonuc")) for x in r))
        return 0 if r and all(not x.get("hata") for x in r) else 1
    if k == "makro-ekle":
        md = {x.stem: x.read_text(encoding="utf-8-sig") for x in sorted(Path(a[2]).glob("*.bas"))}
        ek = {x.stem: x.read_text(encoding="utf-8-sig") for x in sorted(Path(a[2]).glob("*.sayfa"))}
        kk = Path(a[2]) / "ThisWorkbook.cls"
        print("yazıldı:", makro_ekle(p, md, a[3], kk.read_text(encoding="utf-8-sig") if kk.is_file() else "", ek))
        return 0
    if k == "resim":
        print("\n".join(resim(p)) or "görüntü alınamadı")
        return 0
    if k == "hesapla":
        r = calistir(p, [{"kaydet": str(Path(a[2]).resolve())}])
        print("yazıldı: " + a[2] if r and r["tamam"] else "olmadı: %s" % r)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
