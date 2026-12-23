"""2.5 — İnternetsiz Türkçe Vikipedi (Kiwix ZIM, CC BY-SA). «vikipedi» stüdyo paketiyle gelir; arama ve okuma o paketin kendi ortamında koşar.

  python -m bilgin_ekip.uzman.vikipedi ara maya | oku "Ekmek"        (paketin ortamı kurulu olmalı)"""
import json
import sys
from pathlib import Path

DOSYA = "wikipedia_tr_all_nopic_2026-09.zim"
KOKLER = ("https://dumps.wikimedia.your.org/other/kiwix/zim/wikipedia/", "https://download.kiwix.org/zim/wikipedia/")


def _zim():
    from . import studyo
    return next(iter(sorted((studyo.klasor("vikipedi")).glob("*.zim"), reverse=True)), None)


def var():
    from . import studyo
    return studyo.hazir("vikipedi") and _zim() is not None


def _kos(*a, zim=None):
    from . import studyo
    kd, o = studyo.kos([studyo.py("vikipedi"), "-W", "ignore", Path(__file__).resolve(), "--ic", zim or _zim(), *a], sure=120)
    try:
        return json.loads(o[o.index("\x02") + 1:o.rindex("\x03")])
    except ValueError:
        raise RuntimeError("Vikipedi okunamadı: " + o[-200:]) from None


def ara(sorgu, adet=5, zim=None):
    """[(başlık, ilk cümleler)]"""
    return _kos("ara", str(sorgu)[:200], str(adet), zim=zim)


def oku(baslik, zim=None):
    return _kos("oku", str(baslik)[:200], zim=zim)


# ------------------------------------------------------------------ paketin kendi ortamında (libzim) koşan bölüm
def _yazi(h):
    import re
    from html import unescape
    h = re.sub(r"(?is)<(script|style|nav|noscript|svg|figure|table)\b.*?</\1>|<sup\b[^>]*reference[^>]*>.*?</sup>|<(?:div|span)[^>]*class=\"[^\"]*(?:navbox|hatnote|mw-editsection)[^\"]*\".*?</(?:div|span)>", " ", h)
    h = re.sub(r"(?is)<h([1-6])[^>]*>(.*?)</h\1>", lambda m: "\n\n## " + re.sub(r"<[^>]+>", "", m[2]).strip() + "\n", h)
    h = re.sub(r"(?i)<li[^>]*>", "\n- ", h)
    h = re.sub(r"(?i)</?(p|div|br|ul|ol|summary|details|section)\b[^>]*>", "\n", h)
    h = unescape(re.sub(r"<[^>]+>", "", h))
    return re.sub(r"\n\s*\n\s*(\n\s*)*", "\n\n", re.sub(r"[ \t\u00a0]+", " ", h)).strip()


def _ic(zim, islem, *a):
    from libzim.reader import Archive
    from libzim.search import Query, Searcher
    from libzim.suggestion import SuggestionSearcher
    z = Archive(Path(zim))

    def girdi(yol):
        e = z.get_entry_by_path(getattr(yol, "path", yol))
        for _ in range(4):
            if not e.is_redirect:
                break
            e = e.get_redirect_entry()
        return e

    def metin(e):
        return _yazi(bytes(e.get_item().content).decode("utf-8", "replace"))
    if islem == "denetle":
        return {"saglam": bool(z.check()), "madde": z.article_count, "arama": z.has_fulltext_index}
    if islem == "ara":
        n, l, gor = max(1, min(int(a[1]), 10)), [], set()
        s = SuggestionSearcher(z).suggest(a[0])
        yol = list(s.get_results(0, 3))
        if z.has_fulltext_index:
            def tam(x, k):
                return list(Searcher(z).search(Query().set_query(x)).get_results(0, k))
            r = tam(a[0], n * 2)
            if len(r) < 2:      # cümle hâlinde soru: her sözcük geçmek zorunda olduğundan sonuç çıkmaz → anlam taşıyanlar; olmazsa ikişer ikişer aranıp en çok oy alan maddeler
                import re
                from collections import Counter
                from itertools import combinations
                bos = set("nedir ne nasıl neden niçin niye kaç kim kimdir hangi nerede ve ile için mi mı mu mü bir bu şu o da de ki en çok daha gibi olan olarak var yok hakkında bilgi ver anlat acaba kadar sonra önce olur eder yapılır".split())
                s = [x for x in re.findall(r"\w+", a[0].replace("İ", "i").replace("I", "ı").lower()) if x not in bos and len(x) > 1]
                s = list(dict.fromkeys(s))[:6]
                r += tam(" ".join(s), n * 2)
                if len(r) < 3 and len(s) > 2:
                    oy = Counter()
                    for c in combinations(s, 2):
                        for i, y in enumerate(tam(" ".join(c), 6)):
                            oy[getattr(y, "path", y)] += 1 / (i + 2)
                    r += [y for y, _ in oy.most_common(n * 2)]
            yol += r
        for y in yol:
            try:
                e = girdi(y)
            except (KeyError, RuntimeError):
                continue
            if e.path in gor or len(l) >= n:
                continue
            gor.add(e.path)
            l.append([e.title, " ".join(x for x in metin(e).split("\n") if len(x) > 40 and not x.startswith("##"))[:500]])
        return l
    if islem == "oku":
        try:
            e = z.get_entry_by_title(a[0])
        except (KeyError, RuntimeError):
            y = list(SuggestionSearcher(z).suggest(a[0]).get_results(0, 1))
            if not y:
                return {"baslik": a[0], "metin": ""}
            e = girdi(y[0])
        e = girdi(e.path)
        return {"baslik": e.title, "metin": metin(e)[:60000]}


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:2] == ["--ic"]:
        sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != Path(__file__).resolve().parent]      # yandaki html.py standart modülü ezmesin
        print("\x02" + json.dumps(_ic(*sys.argv[2:]), ensure_ascii=False) + "\x03")
    elif len(sys.argv) > 2:
        print(json.dumps((ara if sys.argv[1] == "ara" else oku)(" ".join(sys.argv[2:])), ensure_ascii=False, indent=1)[:4000])
    else:
        print(__doc__)
