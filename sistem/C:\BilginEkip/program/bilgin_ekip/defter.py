"""2.9.68 — HAFIZA: laboratuvar defteri. Kullanıcı 25.12.2026: «Bizim yaptıklarımız bir laboratuvar deneyi gibi tutulacak… eksiksiz, şeffaf… devamlı güncellenecek.»

Defter <EgemenAI-kaynak>/HAFIZA/HAFIZA.md. Elle yazılan bölümler HAFIZA/parca/*.md (1-durum, 3-konusma, 4-islem); iş ve deneme kayıtlarını program kendisi ekler.
Kayıt silinmez: iş klasörü sonradan kalksa da satırı HAFIZA/parca/isler.json ve denemeler.json içinde kalır. Şifre, anahtar, adres maskelenir. Egemen bu klasörü okuyamaz (guvenlik._SINAV_YERI)."""
import json
import logging
import os
import re
import sys
import time
from pathlib import Path

log = logging.getLogger("ekip.defter")
_GIZLI = [(re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "[ağ adresi]"), (re.compile(r"(?i)\b(pin|şifre\w*|parola\w*|kod[ıu]?)(\s*[:=]?\s*)\d{4,8}\b"), r"\1\2[gizli]"),
          (re.compile(r"\b(?:sk-|ghp_|gho_|AIza|tvly-|hf_|xox[bp]-)[\w-]{8,}"), "[anahtar]"), (re.compile(r"\b[0-9a-fA-F]{32,}\b"), "[uzun kod]"),
          (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "[e-posta]"), (re.compile(r"(?<!\d)(?:\+?90[ -]?|0)5\d\d[ -]?\d{3}[ -]?\d\d[ -]?\d\d(?!\d)"), "[telefon]")]
_KAPALI = re.compile(r"(?i)oturum-kendiliğinden|oturum-kendiliginden|autologon|kilit engel|yerel-ozel")
SONUC = {"teslim": "oldu (sistemin kendi denetiminden geçti)", "dogrulanamadi": "OLMADI ya da doğrulanamadı", "iptal": "durduruldu", "danisma": "konuşma / danışma cevabı", "cevap": "cevap verdi"}


def temiz(s, n=0):
    s = str(s or "")
    s = "\n".join("(güvenlik ayrıntısı deftere yazılmaz)" if _KAPALI.search(x) else x for x in s.splitlines())
    for rx, y in _GIZLI:
        s = rx.sub(y, s)
    return s[:n].rstrip() + "…" if n and len(s) > n else s


def tek(s, n=0):
    return re.sub(r"\s+", " ", temiz(s)).strip()[:n] + ("…" if n and len(re.sub(r"\s+", " ", temiz(s)).strip()) > n else "")


def _oku(p, yok=None):
    try:
        return json.loads(Path(p).read_text("utf-8"))
    except (OSError, ValueError):
        return yok


def _sakla(p, d):
    g = Path(str(p) + ".yeni")
    g.write_text(json.dumps(d, ensure_ascii=False, indent=0), "utf-8")
    os.replace(g, p)


def isler(kok, eski):
    """Bütün iş kayıtları; önceden yazılmış olan silinmez."""
    for p in Path(kok, "isler").glob("*/kayit.json"):
        no, z = p.parent.name, int(p.stat().st_mtime)
        if (eski.get(no) or {}).get("z") == z:
            continue
        j = _oku(p, {}) or {}
        i, k, m = j.get("is") or {}, j.get("kapi") or {}, j.get("motor") or {}
        eski[no] = {"z": z, "t": i.get("olusturma") or time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(z)), "kim": tek(i.get("kim"), 60), "istek": tek(i.get("metin") or j.get("metin"), 420), "durum": j.get("durum"),
                    "cevap": tek(j.get("cevap"), 420), "eksik": tek("; ".join(map(str, k.get("eksikler") or [])), 260), "dk": round(float(j.get("sure_sn") or 0) / 60, 1), "tur": len(m.get("denemeler") or [])}
    return eski


def denemeler(kok, eski):
    """Konuşma denemeleri (anlama sınavı) ve ham sözle verilen işler."""
    for y in (_oku(Path(kok, "iyilestirme", "ANLAMA-SINAVI.json"), {}) or {}).get("l") or []:
        a = "A|%s|%s" % (y.get("tur"), y.get("ad"))
        eski.setdefault(a, {}).update(tur=y.get("tur"), ad=y.get("ad"), surum=y.get("surum"), hakem=[y.get("dogru"), y.get("ikinci")], cevap=tek(y.get("cevap"), 600), sn=y.get("sn"))
    for y in (_oku(Path(kok, "iyilestirme", "HAM-SOZ.json"), {}) or {}).get("sonuclar") or []:
        a = "H|%s|%s" % (y.get("surum"), y.get("ad"))
        eski.setdefault(a, {}).update(tur=y.get("surum"), ad=y.get("ad"), sozler=[tek(x, 700) for x in y.get("sozler") or []], durum=y.get("durum"), t=time.strftime("%d.%m %H:%M", time.localtime(y.get("basla") or 0)),
                                      cevap="\n".join("- " + tek((c or {}).get("cevap") if isinstance(c, dict) else c, 600) for c in y.get("cevaplar") or []), sn=y.get("sn"))
    return eski


def sozleri_ekle(kaynak, d):
    """Deneme sözleri ve Claude'un elle verdiği karar (ham-soz/anlama*.json, parca/elle.json) kayda işlenir."""
    for p in Path(kaynak, "ham-soz").glob("anlama*.json"):
        j = _oku(p, {}) or {}
        for x in j.get("l") or []:
            k = d.get("A|%s|%s" % (j.get("tur"), x.get("ad")))
            if k is not None and x.get("sozler"):
                k["sozler"] = [tek(s, 500) for s in x["sozler"]]
    ad = {}
    for a, k in d.items():      # aynı söz her turda aynı adla sorulur
        if a.startswith("A|") and k.get("sozler"):
            ad.setdefault(k["ad"], k["sozler"])
    for a, k in d.items():
        if a.startswith("A|") and not k.get("sozler") and k.get("ad") in ad:
            k["sozler"] = ad[k["ad"]]
    for a, v in (_oku(Path(kaynak, "HAFIZA", "parca", "elle.json"), {}) or {}).items():
        if a in d:
            d[a]["elle"] = v
    return d


def _yaz_is(no, k):
    s = ["**İş %s** · %s · %s" % (no, k["t"][:16], SONUC.get(k["durum"], k["durum"] or "kaydı yok")), "- İstenen: " + (k["istek"] or "kaydı yok")]
    if k.get("kim"):
        s.append("- Veren: " + k["kim"])
    if k.get("cevap"):
        s.append("- Egemen: " + k["cevap"])
    if k.get("eksik"):
        s.append("- Eksik kalan: " + k["eksik"])
    s.append("- Süre: %s dakika · %d deneme" % (k["dk"], k["tur"]))
    return "\n".join(s)


def _yaz_deneme(a, k):
    s = ["**%s / %s**%s" % (k.get("tur"), k.get("ad"), " · " + k["t"] if k.get("t") else "")]
    s += ["- Söylenen: «%s»" % x for x in k.get("sozler") or ["kaydı yok"]]
    s.append("- Egemen: " + (k.get("cevap") or "cevap kaydı yok").replace("\n- ", "\n  - ").lstrip("- "))
    if "hakem" in k:
        h = k["hakem"]
        s.append("- Sonuç: %s%s" % ({True: "doğru", False: "YANLIŞ", None: "karar yok"}[h[0]] + (" (ikinci bakış: %s)" % {True: "doğru", False: "yanlış"}[h[1]] if h[1] is not None and h[1] != h[0] else ""), " · Claude'un kararı: " + k["elle"] if k.get("elle") else ""))
    elif k.get("durum"):
        s.append("- Durum: %s%s" % (k["durum"], " · Claude'un kararı: " + k["elle"] if k.get("elle") else ""))
    return "\n".join(s)


def _tur_sira(t):
    m = re.fullmatch(r"(B?)(\d+)", str(t))
    return (0 if m and not m[1] else 1 if m else 2, int(m[2]) if m else 0, str(t))


def derle(kok, kaynak):
    """Defteri baştan kurar. Döner: (yol, özet)."""
    h = Path(kaynak, "HAFIZA")
    p = h / "parca"
    p.mkdir(parents=True, exist_ok=True)
    i = isler(kok, _oku(p / "isler.json", {}) or {})
    d = sozleri_ekle(kaynak, denemeler(kok, _oku(p / "denemeler.json", {}) or {}))
    _sakla(p / "isler.json", i)
    _sakla(p / "denemeler.json", d)
    say = {}
    for k in i.values():
        say[k["durum"]] = say.get(k["durum"], 0) + 1
    yap = say.get("teslim", 0) + say.get("dogrulanamadi", 0) + say.get("iptal", 0)
    tur = {}
    for a, k in d.items():
        if a.startswith("A|"):
            x = tur.setdefault(str(k["tur"]), [0, 0])
            x[0] += k["hakem"][0] is True
            x[1] += 1
    oz = ["## 2. Program kayıtlarından sayılan başarı", "", "Bu bölümü program kendisi sayar. «Oldu» yazan iş, sistemin kendi denetiminden geçendir; hepsine insan gözüyle bakılmamıştır.", "",
          "- Yapılması istenen iş: **%d**" % yap, "- Denetimden geçen: **%d** (%%%d)" % (say.get("teslim", 0), round(100 * say.get("teslim", 0) / max(1, yap))), "- Olmayan ya da doğrulanamayan: **%d**" % say.get("dogrulanamadi", 0),
          "- Durdurulan: **%d**" % say.get("iptal", 0), "- Ayrıca yalnız konuşma / cevap: %d" % (say.get("danisma", 0) + say.get("cevap", 0)), "", "**Günlük konuşmayı anlama, tur tur** (otomatik sayım; Claude'un elle düzeltmesi 6. bölümde):", ""]
    oz += ["- Tur %s: %d sözün %d'i doğru" % (t, x[1], x[0]) for t, x in sorted(tur.items(), key=lambda z: _tur_sira(z[0]))]

    def parca(ad):
        try:
            return temiz((p / ad).read_text("utf-8")).strip()
        except OSError:
            return "(daha yazılmadı)"
    bol = [parca("1-durum.md"), "\n".join(oz), parca("3-konusma.md"), parca("4-islem.md"),
           "## 5. Egemen'e verilen işler, tek tek\n\nEn yeni en üstte.\n\n" + "\n\n".join(_yaz_is(n, k) for n, k in sorted(i.items(), key=lambda z: z[1]["t"], reverse=True)),
           "## 6. Konuşma denemeleri, tek tek\n\nEn yeni tur en üstte.\n\n" + "\n\n".join(_yaz_deneme(a, k) for a, k in sorted(d.items(), key=lambda z: (z[0][0] == "H", _tur_sira(z[1]["tur"]), str(z[1]["ad"])), reverse=True))]
    s = "\n\n---\n\n".join(bol).replace("@@SAAT@@", time.strftime("%d.%m.%Y %H:%M")) + "\n"
    y = h / "HAFIZA.md"
    if not y.exists() or y.read_text("utf-8") != s:
        g = h / "HAFIZA.md.yeni"
        g.write_text(s, "utf-8")
        os.replace(g, y)
    return y, {"is": len(i), "deneme": len(d), "bayt": len(s.encode())}


def izi(kok, kaynak):
    """Bir şey değişti mi? (dosya saatleri)"""
    r = []
    for p in [Path(kok, "iyilestirme", x) for x in ("ANLAMA-SINAVI.json", "HAM-SOZ.json")] + [Path(kaynak, "HAFIZA", "parca", x) for x in ("1-durum.md", "3-konusma.md", "4-islem.md", "elle.json")]:
        try:
            r.append(int(p.stat().st_mtime))
        except OSError:
            r.append(0)
    try:
        r.append(int(max((x.stat().st_mtime for x in Path(kok, "isler").glob("*/kayit.json")), default=0)))
    except OSError:
        r.append(0)
    return r


def surdur(dur):
    """Ekip açık oldukça: değişiklik olunca en geç 1 dakikada deftere işler."""
    from . import ayar
    kok, kaynak, son = Path(str(ayar.KOK)), Path(str(ayar.KOK)).parent / "EgemenAI-kaynak", None
    while not dur.wait(60):
        try:
            if kaynak.is_dir() and izi(kok, kaynak) != son:
                y, o = derle(kok, kaynak)
                son = izi(kok, kaynak)
                log.info("defter: %s iş, %s deneme", o["is"], o["deneme"])
        except Exception:      # noqa: BLE001 — defter yazılamadı diye iş durmaz
            log.warning("defter", exc_info=True)


if __name__ == "__main__":
    print(derle(sys.argv[1], sys.argv[2]))
