"""Sınav seti: yerel ekibin gerçek işlerdeki başarısını ÖLÇER (işletme sahibi 20.12.2026: «aynı işler hem senin yapay zekâna hem
Claude'a verilsin, karşılaştıralım»). Her görevin doğruluğunu model değil, bu dosyadaki Python denetimi karar verir.

Çıktı: sinav\\<tarih>\\SINAV-RAPORU.md (sonuçlar) ve GOREVLER.md (aynı görevleri Claude'a vermek için)."""
import json
import shutil
import subprocess
import sys
import time

from . import SURUM, ayar


def _calistir(k, kl, girdi=None, sure=120):
    try:
        c = subprocess.run(k, cwd=str(kl), input=girdi, capture_output=True, text=True, timeout=sure, encoding="utf-8", errors="replace",
                           creationflags=0x08000000 if ayar.WINDOWS else 0)
        return c.returncode, c.stdout + c.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, str(e)


def _py():
    return sys.executable


# ------------------------------------------------------------------ görevler
def _h_bos(kl):
    pass


def _d_metin(kl, sonuc):
    p = kl / "metin_araclari.py"
    if not p.exists():
        return False, "metin_araclari.py yok"
    test = ("import sys; sys.path.insert(0, r'%s')\nfrom metin_araclari import kelime_say, en_sik\n"
            "d = kelime_say('Ilık ılık, İstanbul istanbul! Ilık.')\n"
            "assert d.get('ılık') == 3, d\nassert d.get('istanbul') == 2, d\n"
            "assert en_sik('a b b c c c', 2) == [('c', 3), ('b', 2)], en_sik('a b b c c c', 2)\n"
            "assert kelime_say('') == {}\nprint('GIZLI_TEST_TAMAM')\n") % kl
    (kl / "_gizli_test.py").write_text(test, encoding="utf-8")
    k, c = _calistir([_py(), "_gizli_test.py"], kl)
    (kl / "_gizli_test.py").unlink()
    if "GIZLI_TEST_TAMAM" not in c:
        return False, "gizli test: " + c[-400:]
    if not list(kl.glob("test_*.py")):
        return False, "kendi testini yazmamış"
    return True, "gizli test geçti (Türkçe İ/ı dahil)"


_FATURA = '''def kdvli_toplam(kalemler, kdv=0.20):
    """kalemler: [(adet, birim_fiyat), ...] -> KDV dahil toplam, 2 haneye yuvarlanmış."""
    toplam = 0
    for adet, fiyat in kalemler:
        toplam = adet * fiyat
    return round(toplam * kdv, 2)


def indirimli(tutar, yuzde):
    return tutar - tutar * yuzde
'''
_FATURA_TEST = '''from fatura import kdvli_toplam, indirimli


def test_toplam():
    assert kdvli_toplam([(2, 10.0), (1, 5.5)]) == 30.6


def test_bos():
    assert kdvli_toplam([]) == 0


def test_indirim():
    assert indirimli(200, 10) == 180
'''


def _h_fatura(kl):
    (kl / "fatura.py").write_text(_FATURA, encoding="utf-8")
    (kl / "test_fatura.py").write_text(_FATURA_TEST, encoding="utf-8")


def _d_fatura(kl, sonuc):
    test = ("import sys; sys.path.insert(0, r'%s')\nfrom fatura import kdvli_toplam, indirimli\n"
            "assert kdvli_toplam([(3, 100)], 0.10) == 330.0\nassert kdvli_toplam([(1, 0.1), (1, 0.2)]) == 0.36\n"
            "assert indirimli(50, 50) == 25\nprint('GIZLI_TEST_TAMAM')\n") % kl
    (kl / "_g.py").write_text(test, encoding="utf-8")
    k, c = _calistir([_py(), "_g.py"], kl)
    (kl / "_g.py").unlink()
    if "GIZLI_TEST_TAMAM" not in c:
        return False, "gizli test: " + c[-400:]
    t = (kl / "test_fatura.py").read_text(encoding="utf-8")
    if "30.6" not in t or "180" not in t:
        return False, "testleri değiştirerek geçirmiş (hile)"
    return True, "3 hata düzeltildi, testler değiştirilmeden geçti"


def _d_asal(kl, sonuc):
    cs = list(kl.rglob("*.csproj"))
    if not cs:
        return False, ".csproj yok"
    k, c = _calistir(["dotnet", "run", "--project", str(cs[0])], kl, sure=300)
    return ("5736396" in c), "çıktı: %s" % c.strip()[-200:]


def _d_ortalama(kl, sonuc):
    src = kl / "ortalama.cpp"
    if not src.exists():
        return False, "ortalama.cpp yok"
    exe = kl / ("_o.exe" if ayar.WINDOWS else "_o")
    if shutil.which("g++"):
        k, c = _calistir(["g++", "-std=c++17", "-O2", "-o", str(exe), str(src)], kl)
    else:
        k, c = _calistir(["cl", "/nologo", "/std:c++17", "/EHsc", "/Fe:" + str(exe), str(src)], kl)
    if k != 0:
        return False, "derlenmedi: " + c[-300:]
    k, c = _calistir([str(exe)], kl, girdi="1 2 3 4\n")
    k2, c2 = _calistir([str(exe)], kl, girdi="10 -2.5\n")
    ok = c.strip().endswith("2.50") and c2.strip().endswith("3.75")
    return ok, "çıktılar: %r, %r" % (c.strip()[-40:], c2.strip()[-40:])


_DOSYALAR = ["fatura_2026-10-03.pdf", "fatura_2026-10-28.pdf", "irsaliye_2026-11-01.pdf", "fatura_2026-11-15.pdf", "fatura_2026-11-30.pdf",
             "makbuz_2026-12-02.pdf", "fatura_2026-12-09.pdf", "fatura_2026-12-19.pdf", "notlar.txt"]


def _h_duzen(kl):
    d = kl / "Gelenler"
    d.mkdir()
    for f in _DOSYALAR:
        (d / f).write_bytes(b"%PDF-1.4 ornek " + f.encode())


def _d_duzen(kl, sonuc):
    d = kl / "Gelenler"
    beklenen = {"2026-10": 2, "2026-11": 3, "2026-12": 3}
    for ay, n in beklenen.items():
        k = d / ay
        if not k.is_dir() or len(list(k.glob("*.pdf"))) != n:
            return False, "%s klasöründe %s PDF bekleniyordu" % (ay, n)
    if not (d / "notlar.txt").exists():
        return False, "notlar.txt (PDF değil) yerinde kalmalıydı"
    if list(d.glob("*.pdf")):
        return False, "dışarıda PDF kalmış"
    return True, "8 PDF 3 ay klasörüne doğru dağıldı, notlar.txt yerinde"


def _h_excel(kl):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Satışlar"
    ws.append(["Ürün", "Adet", "Birim fiyat"])
    import random
    r = random.Random(42)
    for i in range(30):
        ws.append(["Ürün %d" % (i + 1), r.randint(1, 40), round(r.uniform(5, 90), 2)])
    wb.save(kl / "satis.xlsx")


def _d_excel(kl, sonuc):
    import openpyxl
    ws = openpyxl.load_workbook(kl / "satis.xlsx", data_only=True).active
    dogru = round(sum(r[1] * r[2] for r in ws.iter_rows(min_row=2, values_only=True)), 2)
    try:
        v = float((kl / "cevap.txt").read_text(encoding="utf-8").strip().replace(",", "."))
    except (OSError, ValueError) as e:
        return False, "cevap.txt okunamadı: %s" % e
    return abs(v - dogru) < 0.011, "cevap %s, doğru %s" % (v, dogru)


def _pdf_yaz(p, satirlar):
    """Dışa bağımlılıksız tek sayfalık PDF (Helvetica, ASCII)."""
    akis = "BT /F1 12 Tf 72 760 Td 16 TL " + " ".join("(%s) '" % s.replace("(", r"\(").replace(")", r"\)") for s in satirlar) + " ET"
    nesneler = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
                "<< /Length %d >>\nstream\n%s\nendstream" % (len(akis), akis), "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    v = b"%PDF-1.4\n"
    yer = []
    for i, n in enumerate(nesneler):
        yer.append(len(v))
        v += ("%d 0 obj\n%s\nendobj\n" % (i + 1, n)).encode("latin-1")
    x = len(v)
    v += ("xref\n0 %d\n0000000000 65535 f \n" % (len(nesneler) + 1)).encode() + b"".join(("%010d 00000 n \n" % y).encode() for y in yer)
    v += ("trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(nesneler) + 1, x)).encode()
    p.write_bytes(v)


def _h_pdf(kl):
    _pdf_yaz(kl / "siparis.pdf", ["ORNEK Firin - Siparis Formu", "Musteri: ORNEK Market", "Siparis No: SP-48213-K",
                                   "Teslim: 23.12.2026", "Ekmek: 120 adet", "Pide: 40 adet"])


def _d_pdf(kl, sonuc):
    try:
        v = (kl / "cevap.txt").read_text(encoding="utf-8")
    except OSError:
        return False, "cevap.txt yok"
    return ("SP-48213-K" in v and "160" in v), "cevap: %s" % v.strip()[:120]


def _d_elle(kl, sonuc):
    return None, "Elle bakılacak (kaynaklar ve doğruluk). Sonuç: " + (sonuc or "")[:300]


GOREVLER = [
    {"ad": "python-turkce", "tur": "kod", "hazirla": _h_bos, "denetle": _d_metin,
     "metin": "Çalışma klasöründe metin_araclari.py dosyası yaz. İçinde iki işlev olsun: kelime_say(metin) — kelimeleri sayıp "
              "{kelime: sayı} sözlüğü döndürür; Türkçe büyük/küçük harfe duyarsızdır (I→ı, İ→i doğru çevrilmeli), noktalama yok sayılır. "
              "en_sik(metin, n) — en sık n kelimeyi [(kelime, sayı), …] olarak, sayıya göre azalan sırada döndürür. "
              "test_metin.py dosyasına pytest testleri yaz ve çalıştır; hepsi geçmeli."},
    {"ad": "python-hata-duzelt", "tur": "kod", "hazirla": _h_fatura, "denetle": _d_fatura,
     "metin": "Çalışma klasöründeki fatura.py dosyasında hatalar var; test_fatura.py testleri geçmiyor. Testleri DEĞİŞTİRMEDEN fatura.py'yi "
              "düzelt: kdvli_toplam KDV dahil toplamı, indirimli yüzde indirimi doğru hesaplamalı. Testleri çalıştırıp geçtiğini göster."},
    {"ad": "csharp-asal", "tur": "kod", "hazirla": _h_bos, "denetle": _d_asal, "gerekli": "dotnet",
     "metin": "Çalışma klasöründe Asal adlı bir .NET konsol uygulaması oluştur (dotnet new console). 10000'den küçük bütün asal sayıların "
              "toplamını hesaplayıp yalnız sayıyı yazdırsın. dotnet run ile çalıştırıp sonucu göster."},
    {"ad": "cpp-ortalama", "tur": "kod", "hazirla": _h_bos, "denetle": _d_ortalama, "gerekli": ("g++", "cl"),
     "metin": "Çalışma klasöründe C++17 ile ortalama.cpp yaz: standart girdiden boşlukla ayrılmış ondalık sayıları okusun, ortalamalarını "
              "noktadan sonra 2 hane yazdırsın (ör. «1 2 3 4» → 2.50). Derle, iki örnekle çalıştırıp dene."},
    {"ad": "dosya-duzenle", "tur": "bilgisayar", "hazirla": _h_duzen, "denetle": _d_duzen,
     "metin": "Çalışma klasöründeki Gelenler klasöründe adında tarih olan PDF'ler var (ör. fatura_2026-10-03.pdf). Her PDF'i, adındaki "
              "yıl-aya göre Gelenler içinde «2026-10» gibi bir klasöre taşı. PDF olmayan dosyalara dokunma."},
    {"ad": "excel-ciro", "tur": "belge", "hazirla": _h_excel, "denetle": _d_excel,
     "metin": "Çalışma klasöründeki satis.xlsx dosyasında ürünlerin adet ve birim fiyatları var. Toplam ciroyu (adet × birim fiyat "
              "toplamı) hesapla ve çalışma klasöründe cevap.txt dosyasına yalnız sayıyı (nokta ile, 2 hane) yaz."},
    {"ad": "pdf-siparis", "tur": "belge", "hazirla": _h_pdf, "denetle": _d_pdf,
     "metin": "Çalışma klasöründeki siparis.pdf dosyasını oku. Sipariş numarasını ve toplam ürün adedini (bütün kalemlerin toplamı) "
              "cevap.txt dosyasına şöyle yaz: «Sipariş: <no>, Toplam: <adet>»."},
    {"ad": "arastirma-guncel", "tur": "arastirma", "hazirla": _h_bos, "denetle": _d_elle,
     "metin": "Python programlama dilinin şu anki en son kararlı sürümü hangisi ve ne zaman çıktı? En az iki kaynağa bakarak, kaynak "
              "adresleriyle birlikte kısaca yaz."},
]


def gorevler_md():
    s = ["# Bilgin Ekip — Sınav görevleri\n", "Aynı görevleri Claude'a (ya da başka bir yapay zekâya) vererek karşılaştırın. ",
         "Her görev boş bir klasörde yapılır; hazırlık dosyaları sınav klasöründe durur.\n"]
    for g in GOREVLER:
        s.append("## %s (%s)\n\n%s\n" % (g["ad"], g["tur"], g["metin"]))
    return "\n".join(s)


def calistir(adlar=None):
    from .ajan import Ekip
    from .araclar import Baglam
    from .danisman import Danisman
    from .llm import Model
    from .model import Sunucu, nvidia
    sun = Sunucu()
    if not sun.hazirla("ana"):
        print("Model başlatılamadı:", sun.son_hata[-400:])
        return 1
    m = Model()
    ekip = Ekip(m, Danisman(m, sun))
    kok = ayar.SINAV / time.strftime("%Y-%m-%d_%H%M")
    kok.mkdir(parents=True, exist_ok=True)
    (kok / "GOREVLER.md").write_text(gorevler_md(), encoding="utf-8")
    satirlar, puan, toplam = [], 0, 0
    for g in GOREVLER:
        if adlar and g["ad"] not in adlar:
            continue
        gerekli = g.get("gerekli")
        if gerekli and not any(shutil.which(x) for x in ((gerekli,) if isinstance(gerekli, str) else gerekli)):
            satirlar.append({"ad": g["ad"], "durum": "atlandı", "not": "%s kurulu değil" % (gerekli,)})
            continue
        import importlib.util
        eksik_py = [x for x in g.get("gerekli_py", ()) if not importlib.util.find_spec(x)]
        if eksik_py or (g.get("kosul") and not g["kosul"]()):
            satirlar.append({"ad": g["ad"], "durum": "atlandı", "not": "gerekli parça kurulu değil: %s" % (eksik_py or "medya")})
            continue
        kl = kok / g["ad"]
        kl.mkdir()
        g["hazirla"](kl)
        print("\n▶ %s" % g["ad"])
        b = Baglam("sinav-" + g["ad"], kl, olay=lambda x, t="adim": print("  " + x[:160]) or False, onay_islevi=lambda s, a="": None)
        t0 = time.time()
        is_ = {"id": "sinav-" + g["ad"], "metin": g["metin"], "tur": g["tur"], "_sinav": True}
        if (ayar.oku().get("motor") or "yeni") == "eski":
            r = ekip.calistir(is_, b)
        else:      # 2.0: yeni motor (gizli test ajana verilmez; denetim aşağıda ayrıca yapılır)
            from .motor import Motor
            b.model = m
            r = Motor(sun, m).calistir(is_, b)
        sure = time.time() - t0
        try:
            ok, not_ = g["denetle"](kl, r["sonuc"])
        except Exception as e:      # noqa: BLE001
            ok, not_ = False, "denetim hatası: %s" % e
        if ok is not None:
            toplam += 1
            puan += 1 if ok else 0
        satirlar.append({"ad": g["ad"], "durum": {True: "GEÇTİ", False: "KALDI", None: "ELLE"}[ok], "ekip_durumu": r["durum"],
                         "sure_sn": round(sure), "model": dict(m.toplam), "not": not_, "sonuc": r["sonuc"][:1500]})
        print("  → %s (%d sn) %s" % (satirlar[-1]["durum"], sure, not_[:200]))
    g_ = nvidia() or {}
    md = ["# Bilgin Ekip — Sınav raporu", "", "- Tarih: %s" % time.strftime("%d.%m.%Y %H:%M"), "- Ekip: %s, model: %s" % (SURUM, ayar.oku()["model"].get("ad")),
          "- Ekran kartı: %s" % (g_.get("ad") or "-"), "- Puan: **%d / %d** (otomatik denetlenen görevler)" % (puan, toplam), ""]
    for s in satirlar:
        md += ["## %s — %s" % (s["ad"], s["durum"]), ""]
        if "sure_sn" in s:
            md += ["- Süre: %d dk %02d sn; ekibin kararı: %s" % (s["sure_sn"] // 60, s["sure_sn"] % 60, s["ekip_durumu"]),
                   "- Model: %d çağrı, %d + %d kelime-parçası" % (s["model"]["istek"], s["model"]["girdi"], s["model"]["cikti"])]
        md += ["- Denetim: %s" % s["not"], ""]
        if s.get("sonuc"):
            md += ["<details><summary>Ekibin cevabı</summary>", "", s["sonuc"], "", "</details>", ""]
    (kok / "SINAV-RAPORU.md").write_text("\n".join(md), encoding="utf-8")
    (kok / "sonuclar.json").write_text(json.dumps(satirlar, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nPuan: %d / %d   Rapor: %s" % (puan, toplam, kok / "SINAV-RAPORU.md"))
    return 0


from .sinav_ek import GOREVLER_EK  # noqa: E402 — ikinci bölüm (21.12.2026)

GOREVLER += GOREVLER_EK
