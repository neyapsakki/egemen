"""Araştırmada kanıt denetimi: her önemli iddianın yanında kaynak adresi ve o sayfadan KELİMESİ KELİMESİNE bir alıntı durur; bu denetçi sayfayı
yeniden açıp alıntının gerçekten orada olduğuna bakar. Olmayan iddia rapora giremez.

  python -m bilgin_ekip.uzman.alinti denetle kanit.json
kanit.json: [{"iddia": "…", "adres": "https://…", "alinti": "sayfadaki cümle (en az 4 sözcük)"}]"""
import json
import re
import sys
import unicodedata
from pathlib import Path


def sade(s):
    s = re.sub(r"\[\d{1,3}\]", " ", unicodedata.normalize("NFKC", s or "")).replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    return re.sub(r"[^\w%₺$€]+", " ", s).strip()


def var_mi(alinti, sayfa):
    """Birebir ya da en az %90'ı aynı sırada (araya giren dipnot / satır bölünmesi için)."""
    a, s = sade(alinti), sade(sayfa)
    if len(a.split()) < 4:
        return False, "alıntı çok kısa (en az 4 sözcük)"
    if a in s:
        return True, "birebir"
    k = a.split()
    parca = [" ".join(k[i:i + 3]) for i in range(len(k) - 2)]
    tutan = [p in s for p in parca]
    if sum(tutan) >= 0.8 * len(parca) and all(t for p, t in zip(parca, tutan) if any(c.isdigit() for c in p)):      # sayı geçen yer birebir olmalı
        return True, "küçük farkla"
    return False, "alıntı bu sayfada yok"


def denetle(yol, oku=None):
    if oku is None:
        from .. import araclar
        oku = araclar.sayfa_metni
    try:
        l = json.loads(Path(yol).read_text(encoding="utf-8-sig"))
        assert isinstance(l, list) and l
    except (ValueError, AssertionError, OSError) as e:
        return False, ["kanit.json okunamadı ya da boş: %s" % e], []
    on, sorun, iyi, alan = {}, [], 0, set()
    for i, k in enumerate(l, 1):
        u, a = str(k.get("adres") or ""), str(k.get("alinti") or "")
        if not re.match(r"https?://", u) or not k.get("iddia"):
            sorun.append("%d. kayıtta iddia ya da adres yok" % i)
            continue
        if u not in on:
            try:
                on[u] = str(oku(u) or "")
            except Exception as e:      # noqa: BLE001
                on[u] = None
                sorun.append("%d. %s açılamadı (%s); başka kaynak bul ya da iddiayı çıkar" % (i, u, str(e)[:80]))
                continue
        if on[u] is None:
            continue
        ok, n = var_mi(a, on[u])
        if ok:
            iyi += 1
            alan.add(re.sub(r"^www\.", "", u.split("/")[2]))
        else:
            sorun.append("%d. «%s» — %s: %s" % (i, str(k["iddia"])[:90], n, u))
    return not sorun, sorun, ["%d / %d iddia kaynağında doğrulandı, %d ayrı site" % (iyi, len(l), len(alan))]


def main(a):
    if len(a) != 2 or a[0] != "denetle":
        print(__doc__)
        return 2
    ok, s, b = denetle(a[1])
    print("\n".join(["✔ SORUN YOK" if ok else "✘ SORUN VAR"] + ["- " + x for x in s] + ["· " + x for x in b]))
    return 0 if ok else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
