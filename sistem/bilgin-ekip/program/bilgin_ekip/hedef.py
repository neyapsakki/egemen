"""2.9: «Geçene kadar» (işletme sahibi 24.12.2026: «42'si de geçene kadar önlem alalım… hatalarından da ders çıkarsın ki bir daha tekrarlamasın»).

Kontrolden kalan her iş listeye girer ve GEÇENE KADAR listeden çıkmaz. Bir el:
  1. İş ayrı klasörde baştan yapılır, kesin sınamalarla bakılır. Geçtiyse biter.
  2. Kaldıysa nedeni bir derse çevrilir ve iş o dersle yeniden yapılır. Geçerse ders KANITLI olur (sonraki benzer işlerde öne alınır); geçmezse ders silinir.
     (Kanıtsız dersler işe yaramıyordu: 24.12'de 148 kez yaradı, 144 kez yaramadı.)
  3. Yine kaldıysa kendi kaynak kodunda düzeltme (gelisim.duzelt), sonra aynı iş yeniden.
Altı elde geçmeyen iş «zor» diye işaretlenir, nedeni öneriye yazılır; program değişince yeniden denenir. Sahibinin işi gelince hemen bırakılır, o el sayılmaz."""
import json
import logging
import os
import re
import time
from pathlib import Path
from types import SimpleNamespace

from . import SURUM, ayar, dersler, gelisim, iyilestir, onar

log = logging.getLogger("ekip.hedef")
TOHUM = Path(__file__).resolve().parent / "veri" / "hedef.json"
EN_COK, SURE = 2, 1500      # 2.9.23: iki elde geçmeyen iş üçüncü kez denenmez; takılan parça hazır örnek olarak sürümle gelir
HAZIR_ORNEK = {}      # iş adı → örneğin geldiği sürüm: listede «usta» bekleyen iş yeniden denenir


def _yer():
    return iyilestir.kl("hedef.json")


def oku():
    d = iyilestir._json(_yer(), {})
    d.setdefault("isler", [])
    return d


def yaz(d):
    iyilestir._yaz(_yer(), d)
    try:
        iyilestir.kl("HEDEF.md").write_text(yazi(d), encoding="utf-8")
    except OSError:
        pass


def yazi(d=None):
    l = (d or oku())["isler"]
    ad = {"gecti": "✔", "bekliyor": "…", "zor": "✘", "usta": "◆ örnek bekliyor:"}
    s = ["# Geçene kadar: %d işin %d tanesi geçti" % (len(l), sum(x["durum"] == "gecti" for x in l)), ""]
    for x in l:
        son = (x.get("sonuclar") or [{}])[-1]
        s.append("- %s %s%s%s" % (ad[x["durum"]], x["ad"], " · %d. elde" % x["deneme"] if x.get("deneme") else "", " · " + son["neden"][:200] if x["durum"] != "gecti" and son.get("neden") else ""))
    return "\n".join(s) + "\n"


def tohum():
    """Programla gelen sınav işleri bir kez listeye eklenir (aynı adlı iş yeniden eklenmez)."""
    d = oku()
    var = {x["ad"] for x in d["isler"]}
    n = 0
    for x in iyilestir._json(TOHUM, []):
        if x["ad"] not in var:
            d["isler"].append(dict(x, kimlik="hedef-%03d" % (len(d["isler"]) + 1), durum=x.get("durum") or "bekliyor", deneme=0, sonuclar=[]))
            n += 1
    n += agza_cevir(d)
    if n:
        yaz(d)
    return n


YOK = {"tur": "cevapta_yok", "ara": "```|M\\d kriter|denetçi|Objective|## ", "ne": "kod dökümü, başlık işaretleri ya da iç denetim sözleri"}


def agza_cevir(d):
    """2.9.30 (işletme sahibi 25.12: «benim seninle konuştuğum gibi talimat veriyorsundur… kolaya kaçmıyorsundur»): listede kalan işler «DS18B20 yerine 10k termistör…» gibi teknik yazılmıştı.
    Artık yalnız günlük konuşma diliyle yazılmış iş denenir (veri/hedef-soz.json); karşılığı olmayan iş bekler."""
    n = 0
    for s in iyilestir._json(TOHUM.with_name("hedef-soz.json"), []):
        for x in d["isler"]:
            if x["durum"] != "gecti" and x["ad"].startswith(s["ad"]) and x["metin"] != s["metin"]:
                x.update(metin=s["metin"], sina=s["sina"] + [YOK], agiz=1, deneme=0, durum="bekliyor", yaramayan=[])
                n += 1
    return n


ONCEKI = re.compile(r"\b(\d{1,6}) numaralı (?:iş|film|video)|\bisler[\\/](\d{1,6})\b")
KENDI_KODU = re.compile(r"(?i)EgemenAI-kaynak|GECE-DENEMESI|«?Egemen Yaz»?")      # kendi programının düzeltme işleri: sonucu ayrıca incelenip alınıyor, baştan yapılmaz


def _zincir(d, metin):
    """2.9.5: başka bir işin devamı olan iş («201 numaralı işte yanlış yaptın…») listeye girmez; devamı istenen eski iş de listeden düşer (aynı uygulamayı baştan yapıp boşa çalışmasın). Döner: devam işi mi"""
    no = {a or b for a, b in ONCEKI.findall(metin or "")}
    if no:
        d["isler"] = [x for x in d["isler"] if x["durum"] == "gecti" or not any(str(x["ad"]).startswith("iş %s:" % n) for n in no)]
    return bool(no or KENDI_KODU.search(metin or ""))


def ayikla():
    """Eski sürümün listeye koyduğu devam işlerini temizler."""
    d = oku()
    n, deg = len(d["isler"]), False
    for x in d["isler"]:
        if x["durum"] == "zor":
            x["durum"], deg = "usta", True
        if x["durum"] == "usta" and HAZIR_ORNEK.get(x["ad"]) and x.get("ornek") != HAZIR_ORNEK[x["ad"]]:
            x.update(durum="bekliyor", deneme=0, ornek=HAZIR_ORNEK[x["ad"]])
            deg = True
    if deg:
        yaz(d)
    for x in list(d["isler"]):
        if x["durum"] != "gecti" and str(x["ad"]).startswith("iş ") and _zincir(d, x["metin"]):
            d["isler"] = [y for y in d["isler"] if y is not x]
    if len(d["isler"]) != n:
        yaz(d)
    return n - len(d["isler"])


def ekle(k, no):
    """Gerçek bir iş kontrolden kaldı: listeye girer."""
    metin = onar.metin_al(k)
    d = oku()
    if _zincir(d, metin):
        yaz(d)
        return False
    if not gelisim._tekrarlanir(k) or gelisim.KENDINI.search(metin) or any(x["metin"] == metin for x in d["isler"]):
        return False
    d["isler"].append({"ad": "iş %s: %s" % (no, re.sub(r"\s+", " ", metin)[:70]), "metin": metin, "tur": ((k.get("is") or {}) if isinstance(k.get("is"), dict) else {}).get("tur") or "otomatik", "sina": [], "kimlik": "hedef-%03d" % (len(d["isler"]) + 1),
                       "durum": "bekliyor", "deneme": 0, "sonuclar": [], "agiz": int(not re.match(r"Gece denemesi|Kendini", str(((k.get("is") or {}) if isinstance(k.get("is"), dict) else {}).get("kim") or "")))})
    d["isler"] = d["isler"][-300:]
    yaz(d)
    return True


# ------------------------------------------------------------------ kesin sınama
def _bul(kl, ad):
    l = [p for p in Path(kl).rglob(ad) if p.is_file() and p.name != "kayit.json" and not re.search(r"[\\/](node_modules|obj|\.git|\.pio|__pycache__)[\\/]", str(p))]
    return sorted(l, key=lambda p: (len(p.parts), -p.stat().st_size))


def _sina(s, kl, cevap):
    """Kaldıysa nedeni (düz söz), geçtiyse ''."""
    t, ne = s["tur"], s.get("ne") or ""
    if t == "cevapta":
        return "" if re.search(s["ara"], cevap, re.I | re.S) else "cevapta eksik: %s" % (ne or s["ara"])
    if t == "cevapta_yok":
        return "cevapta olmaması gereken var: %s" % (ne or s["ara"]) if re.search(s["ara"], cevap, re.I | re.S) else ""
    l = _bul(kl, s["dosya"])
    if not l:
        return "istenen dosya yok: %s" % s["dosya"]
    p = l[0]
    if t == "dosya":
        return "" if p.stat().st_size >= int(s.get("en_az", 1)) else "%s çok küçük (%d bayt)" % (p.name, p.stat().st_size)
    if t == "icinde":
        # 2.9.30: yalnız ilk dosyaya bakılıyordu; ESP32 programı doğruyken «uygulama.html içinde yok» deyip geçerli iş kaldı sayılmıştı
        return "" if any(re.search(s["ara"], q.read_text(encoding="utf-8", errors="replace"), re.I | re.S) for q in l[:60] if q.stat().st_size < 2_000_000) else "dosyaların içinde yok: %s" % (ne or s["ara"])
    if t == "denetle":
        from . import uzman
        g, _m, y = uzman.denetle(p, sure=600)
        return "" if g is True else "%s denetimden geçmedi: %s" % (p.name, (y or "denetlenemedi")[:300])
    return "bilinmeyen sınama: %s" % t


def karar(e, k, kl):
    """Kalan her şey ([] = geçti)."""
    l = []
    if (k.get("kapi") or {}).get("gecti") is False or k.get("durum") in ("danisma", "hata", None):
        l += [str(x)[:400] for x in (k.get("kapi") or {}).get("eksikler") or ["iş kontrolden geçmedi"]]
    for s in e.get("sina") or []:
        try:
            n = _sina(s, kl, k.get("cevap") or "")
        except Exception as h:      # noqa: BLE001
            n = "sınama hatası: %s" % str(h)[:200]
        if n:
            l.append(n)
    return l


# ------------------------------------------------------------------ ders
DERS = """Bir işi yaptın, kontrol aşağıdaki eksikleri buldu. Aynı türden işlerde bu eksik bir daha OLMASIN diye kendine TEK cümlelik, uygulanabilir bir kural yaz.
«… istenen işte … yap; … yapma» biçiminde olsun. Bu işe özel sayı, dosya adı, kişi adı geçmesin. Eksiğin doğrudan karşılığı olsun; genel öğüt («dikkatli ol», «kontrol et») yazma.

İŞ: %s

EKSİKLER:
%s
%s
VERDİĞİN CEVABIN SONU: %s

Yalnız kuralı yaz."""


def _ders_yaz(isci, e, eksik, k):
    once = "\nDAHA ÖNCE DENENEN VE İŞE YARAMAYAN KURALLAR (aynısını yazma):\n" + "\n".join("- " + x for x in e.get("yaramayan", [])[-4:]) + "\n" if e.get("yaramayan") else ""
    c = onar._sor(isci.model, [{"role": "user", "content": DERS % (e["metin"][:900], "\n".join("- " + x for x in eksik[:6]), once, (k.get("cevap") or "")[-900:])}], 1024, 2048)
    m = re.sub(r"\s+", " ", re.sub(r"(?s)<think>.*?</think>", "", c or "")).strip(" -•\"«»*")
    return m[:380]


# ------------------------------------------------------------------ bir el
def _hazir(e):
    g = e.get("gerek")
    if g == "oyun_sablon":
        from .uzman import sablon
        return sablon.hazir()
    if g == "video":
        from .uzman import canli
        return canli.kurulu()
    return True


def onayli():
    """2.9.31 (işletme sahibi 25.12: «işleri ben vereyim… ben kendim öğreteyim»): kendi listesinden iş, yalnız sahibinin seçtiği adlarla çalışır (<EgemenAI-kaynak>/ham-soz/is-onay.json → ["F20", …]). Dosya yoksa hiçbiri."""
    from . import ham
    l = next((x for x in (iyilestir._json(p.with_name("is-onay.json"), None) for p in ham.YER) if isinstance(x, list)), [])
    return tuple(str(x) for x in l if str(x).strip())


def siradaki(d=None):
    o = onayli()
    l = [x for x in (d or oku())["isler"] if _hazir(x) and x["durum"] == "bekliyor" and x.get("agiz") and o and x["ad"].startswith(o)]
    return min(l, key=lambda x: x["deneme"]) if l else None


def el(isci, e, b):
    """Döner: (geçti mi | None (yarıda kaldı), yol, kalanlar, saniye)"""
    t = time.time()
    k = {"is": {"metin": e["metin"], "tur": e.get("tur") or "otomatik"}, "metin": e["metin"]}

    def yap():
        y, kl, kesildi = gelisim._yeniden_yap(isci, e["kimlik"], k, b, SURE)
        if b.iptal or kesildi and time.time() - t < SURE:
            return None, y, kl
        return (["süre yetmedi (%d dakika)" % (SURE / 60)] if kesildi or not y else karar(e, y, kl)), y, kl
    eksik, y, kl = yap()
    if eksik is None:
        return None, "", [], 0
    if not eksik:
        return True, "doğrudan", [], time.time() - t
    if gelisim._ortam_sorunu({"kapi": {"eksikler": eksik}}):
        return False, "bilgisayar aksaklığı", eksik, time.time() - t
    log.info("hedef «%s» kaldı: %s", e["ad"], "; ".join(eksik)[:400])
    # 1) dersle
    m = _ders_yaz(isci, e, eksik, y)
    no = dersler.ekle(m, e.get("tur") or "", e["kimlik"], konu=e["metin"]) if len(m) > 24 else None
    if no:
        log.info("hedef: ders deneniyor: %s", m[:300])
        eksik2, y2, kl = yap()
        if eksik2 is None:
            dersler.dene_bitti(no, None)
            return None, "", [], 0
        dersler.dene_bitti(no, not eksik2)
        if not eksik2:
            return True, "dersle: " + m, [], time.time() - t
        e.setdefault("yaramayan", []).append(m)
        eksik, y = eksik2, y2
    if not ayar.kendi_kodu():
        gelisim.bildir("tekrar-" + e["kimlik"], "Kontrolde şunlar kaldı: " + "; ".join(eksik)[:900])
        return False, "ders yetmedi", eksik, time.time() - t
    # 2) kendi kodunu düzelterek
    ok, soz = gelisim.duzelt(isci, "tekrar-" + e["kimlik"], "Kontrolde şunlar kaldı: " + "; ".join(eksik)[:1200], b=b)
    if b.iptal:
        return None, "", [], 0
    if ok:
        k3 = ayar.ISLER / ("tekrar-tekrar-" + e["kimlik"])
        y3 = gelisim._kayit(k3.name)
        eksik3 = karar(e, y3, k3) if y3 else eksik
        if not eksik3:
            return True, "kendi kodunu düzelterek: " + soz[:300], [], time.time() - t
        eksik = eksik3
    return False, "ders ve kod düzeltmesi yetmedi", eksik, time.time() - t


def sira(isci):
    """İş döngüsünde, her işten sonra bir el. Döner: çalıştı mı."""
    from . import uyku
    if not ayar.telefon("kendini_gelistir") or uyku.moonlight() or gelisim._D["suruyor"] or iyilestir.bekleyen_var():
        return False
    e = siradaki()
    from . import ham
    if not e or ham.bekleyen():
        return False
    b = SimpleNamespace(iptal=False)
    ham.gozle()
    gelisim._D.update(suruyor=True, b=b, birak=False, hemen=True)
    eski = os.environ.get("BILGIN_GECE")
    os.environ["BILGIN_GECE"] = "1"
    try:
        if not isci.model_ac():
            return False
        log.info("hedef: «%s», %d. el", e["ad"], e["deneme"] + 1)
        gecti, yol, eksik, sn = el(isci, e, b)
    except Exception:      # noqa: BLE001
        log.warning("hedef", exc_info=True)
        gecti, yol, eksik, sn = False, "program hatası", ["denenirken program hatası"], 0
    finally:
        gelisim._D.update(suruyor=False, b=None, hemen=False)
        os.environ.pop("BILGIN_GECE", None) if eski is None else os.environ.__setitem__("BILGIN_GECE", eski)
    d = oku()
    x = next((z for z in d["isler"] if z["kimlik"] == e["kimlik"]), None)
    if gecti is None or x is None:
        log.info("hedef: yarıda bırakıldı")
        return True
    x["yaramayan"] = e.get("yaramayan", [])[-6:]
    x["deneme"] += 1
    x["surum"] = SURUM
    x["sonuclar"] = (x.get("sonuclar") or [])[-9:] + [{"t": time.strftime("%d.%m %H:%M"), "gecti": gecti, "yol": yol[:400], "neden": "; ".join(eksik)[:600], "sn": round(sn), "surum": SURUM}]
    x["durum"] = "gecti" if gecti else "usta" if x["deneme"] >= EN_COK else "bekliyor"
    yaz(d)
    s = "%d / %d" % (sum(z["durum"] == "gecti" for z in d["isler"]), len(d["isler"]))
    log.info("hedef %s «%s» (%.0f sn): %s · %s", "GEÇTİ" if gecti else "KALDI", x["ad"], sn, yol[:300] if gecti else "; ".join(eksik)[:300], s)
    iyilestir.gunluk("HEDEF %s %s · %s · toplam %s" % ("GEÇTİ" if gecti else "KALDI", x["ad"], yol[:200], s))
    if x["durum"] == "usta":
        iyilestir.oneri("«%s» %d elde geçmedi: %s" % (x["ad"], x["deneme"], "; ".join(eksik)[:600]))
    return True
