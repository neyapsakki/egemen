"""2.6.11 — Gerçek söz havuzu (işletme sahibinin 25.12.2026'da verdiği belge, Yapı Taşı 4).

«Yok, öyle demedim», «yanlış anladın» denince: önceki söz, Egemen'in cevabı ve düzeltme OLDUĞU GİBİ saklanır. En değerli sınav budur.
* Her söz görünür ya da gizli bölüme düşer (sözün kendisinden hesaplanır, sonradan değişmez). Gizli olanlara düzeltme yazarken bakılmaz; ezber böyle anlaşılır.
* Uzun sayılar (şifre, kod, telefon) saklanmaz. Kendi denemelerindeki sözler girmez. En çok 200 söz. Bilgisayardan dışarı çıkmaz."""
import re
import time
import zlib

from . import vt
from .soz_yonu import _DUZELT_BAS, _DUZELT_IC

AD, EN_COK = "egemen_soz_havuzu", 200
_ANLAMA = re.compile(r"\b(?:anlamadin|anlamamissin|yanlis anla\w*|oyle demedim|onu demedim|onu demiyorum|onu mu dedim|oyle demek istemedim|onu sormadim|ne alaka\w*|alakasi yok)\b")


def _ort(m):
    return re.sub(r"\d(?:[\s.-]?\d){3,}", "•••", re.sub(r"\s+", " ", str(m or "")).strip())


def gizli_mi(m):
    return zlib.crc32(m.lower().encode("utf-8")) % 2


def liste():
    with vt.ana():
        l = vt.ayar_oku(AD)
    return [x for x in l if isinstance(x, dict) and x.get("soz")] if isinstance(l, list) else []


def gordu(t, metin, onceki):
    """t: harfsiz söz; onceki: bu konuşmanın son mesajları [{rol, metin}], eskiden yeniye. Döner: eklendi mi."""
    if not (_ANLAMA.search(t) or (_DUZELT_BAS.search(t) and _DUZELT_IC.search(t))):
        return False
    c = next((x for x in reversed(onceki) if x["rol"] == "jarvis"), None)
    s = next((x for x in reversed(onceki) if x["rol"] == "kullanici"), None)
    if not c or not s or len(str(s["metin"]).split()) < 2:
        return False
    k = {"soz": _ort(s["metin"])[:1500], "cevap": _ort(c["metin"])[:700], "duzeltme": _ort(metin)[:800], "t": time.strftime("%d.%m.%Y %H:%M")}
    k["gizli"] = gizli_mi(k["soz"])
    l = [x for x in liste() if (x["soz"], x["duzeltme"]) != (k["soz"], k["duzeltme"])]
    with vt.ana():
        with vt.Islem() as i:
            vt.ayar_yaz(i, AD, (l + [k])[-EN_COK:])
    return True
