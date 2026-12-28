"""2.5 — Kaynak kapısı: yazıda geçen PubMed numarası (PMID) ve DOI gerçekten var mı, geri çekilmiş mi? Model kaynak uydurabilir; bu denetçi resmî kayıtlara sorar.

  python -m bilgin_ekip.uzman.kaynak denetle rapor.md        (✔ / ✘ / denenemedi)
Resmî ücretsiz adresler: NCBI E-utilities (PMID, geri çekilme), doi.org (DOI var mı), Crossref (DOI geri çekilmiş mi; Retraction Watch verisi)."""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "BilginEkip/2.5 (kisisel kullanim; kaynak denetimi)"}
PMID_RX = re.compile(r"(?i)\bPMID\s*[:#]?\s*(\d{4,9})\b|pubmed(?:\.ncbi\.nlm\.nih\.gov|\.gov)/(\d{4,9})|ncbi\.nlm\.nih\.gov/pubmed/(\d{4,9})")
DOI_RX = re.compile(r"\b(10\.\d{4,9}/[^\s\"'<>«»|]+)", re.I)
GERI = re.compile(r"(?i)geri\s+çek|retract")
_ON = {}


def bul(yazi):
    """(PMID'ler, DOI'ler) — sondaki noktalama ve kapanmamış ayraç DOI'ye dâhil değildir."""
    p = list(dict.fromkeys(next(x for x in m.groups() if x) for m in PMID_RX.finditer(yazi or "")))
    d = []
    for m in DOI_RX.finditer(yazi or ""):
        x = m[1].rstrip(".,;:*_`\\")
        while x and (x[-1] in ")]}" and x.count(x[-1]) > x.count({")": "(", "]": "[", "}": "{"}[x[-1]])):
            x = x[:-1].rstrip(".,;:*_`")
        d.append(x)
    return p, list(dict.fromkeys(x.lower() for x in d))


def _al(u):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as c:
                return json.loads(c.read())
        except urllib.error.HTTPError as h:
            if h.code == 404:
                try:
                    return json.loads(h.read())
                except ValueError:
                    return {}
            if h.code not in (429, 500, 502, 503) or n == 2:
                raise
            time.sleep(1.5 * (n + 1))


def pmid(l):
    """{numara: {"var", "baslik", "geri"}}"""
    y, yeni = {}, [x for x in l if ("p", x) not in _ON]
    for i in range(0, len(yeni), 50):
        r = (_al("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "id": ",".join(yeni[i:i + 50]), "retmode": "json"})) or {}).get("result")
        if not isinstance(r, dict):
            raise OSError("PubMed cevap vermedi")
        for x in yeni[i:i + 50]:
            k = r.get(x) or {}
            _ON["p", x] = {"var": bool(k) and not k.get("error"), "baslik": k.get("title") or "", "geri": any("retracted" in str(t).lower() for t in k.get("pubtype") or [])}
        time.sleep(.4)      # anahtarsız sınır: saniyede 3 istek
    for x in l:
        y[x] = _ON["p", x]
    return y


def doi(x):
    if ("d", x) not in _ON:
        k = _al("https://doi.org/api/handles/" + urllib.parse.quote(x, safe="/")) or {}
        if k.get("responseCode") not in (1, 100):
            raise OSError("doi.org cevap vermedi")
        s = {"var": k["responseCode"] == 1, "baslik": "", "geri": False}
        if s["var"]:
            try:      # DataCite DOI'leri Crossref'te olmaz: bu, DOI'nin sahte olduğunu göstermez
                m = (_al("https://api.crossref.org/works/" + urllib.parse.quote(x, safe="")) or {}).get("message") or {}
                s.update(baslik=(m.get("title") or [""])[0], geri=any("retract" in str(u.get("type", "")).lower() for u in m.get("updated-by") or []))
            except (OSError, ValueError):
                pass
        _ON["d", x] = s
    return _ON["d", x]


def denetle_yazi(yazi, serbest="", en_cok=40):
    """(geçti | None denenemedi | "" kaynak yok, sorunlar, bilgi). serbest: kullanıcının kendi verdiği yazı (oradaki kaynaklar denetlenmez)."""
    p, d = bul(yazi)
    sp, sd = bul(serbest)
    p, d = [x for x in p if x not in sp][:en_cok], [x for x in d if x not in sd][:en_cok]
    if not p and not d:
        return "", [], []
    sorun, bilgi, olmadi = [], [], 0

    def bak(ad, k, anahtar):
        if not k["var"]:
            sorun.append("%s resmî kayıtta YOK; uydurma olabilir. Gerçek kaynağı bul ya da iddiayı çıkar" % ad)
        elif k["geri"] and not any(GERI.search(s) for s in yazi.splitlines() if anahtar.lower() in s.lower()):
            sorun.append("%s GERİ ÇEKİLMİŞ bir makale («%s»); çıkar ya da yanında geri çekildiğini yaz" % (ad, k["baslik"][:80]))
        else:
            bilgi.append("%s = «%s»" % (ad, k["baslik"][:90]) if k["baslik"] else ad + " var")
    try:
        for x, k in (pmid(p) if p else {}).items():
            bak("PMID " + x, k, x)
    except (OSError, ValueError):
        olmadi += len(p)
    for x in d:
        try:
            bak("DOI " + x, doi(x), x)
        except (OSError, ValueError):
            olmadi += 1
    if olmadi:
        bilgi.append("%d kaynak şu an denetlenemedi (internet / kayıt cevap vermedi)" % olmadi)
    return (False if sorun else None if olmadi == len(p) + len(d) else True), sorun, bilgi


def main(a):
    if len(a) != 2 or a[0] != "denetle":
        print(__doc__)
        return 2
    ok, s, b = denetle_yazi(Path(a[1]).read_text(encoding="utf-8", errors="replace"))
    print("\n".join(["✔ SORUN YOK" if ok else "Yazıda PMID / DOI yok" if ok == "" else "denenemedi" if ok is None else "✘ SORUN VAR"] + ["- " + x for x in s] + ["· " + x for x in b]))
    return 0 if ok in (True, "") else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
