"""2.3 — Anayasal kabiliyet 5: kod haritası («şunu değiştirirsem ne bozulur?»). Modele iş düşmez; program kodu okuyup bağları çıkarır.

  python -m bilgin_ekip.uzman.harita <klasör>                 → projenin özeti: dosyalar, ne tanımlıyorlar, en çok kullanılanlar
  python -m bilgin_ekip.uzman.harita <klasör> <ad ya da dosya> → kim kullanıyor, zincirleme nereler etkilenir, hangi testler koşulmalı

Python dosyaları gerçek sözdizim ağacıyla (ast) okunur: takma adlı içe aktarma, göreli içe aktarma, self.metot, üst sınıf çözülür → «kesin».
JavaScript / TypeScript, C#, C / C++, Java, Go, PHP, PowerShell, HTML için desenle okunur; ad eşleşmesi «olası» diye işaretlenir.
Sonuç asla «hepsi bu» demez: metinle çağrılan (getattr, reflection) yerler görülemez, bu açıkça yazılır."""
import ast
import os
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

ATLA = {".git", "node_modules", "__pycache__", ".venv", "venv", "env", "dist", "build", "bin", "obj", ".pytest_cache", "site-packages", ".idea", ".vs", "coverage", ".next", "vendor"}
DIL = {".py": "py", ".js": "js", ".mjs": "js", ".cjs": "js", ".jsx": "js", ".ts": "js", ".tsx": "js", ".vue": "js", ".html": "js", ".cs": "cs", ".java": "cs", ".kt": "cs",
       ".go": "go", ".php": "php", ".c": "c", ".h": "c", ".cpp": "c", ".hpp": "c", ".cc": "c", ".rs": "rs", ".ps1": "ps"}
TANIM = {
    "js": [r"(?:^|[^\w.])(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(", r"(?:^|[^\w.])class\s+([A-Za-z_$][\w$]*)",
           r"(?:^|\n)\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function|\([^()\n]*\)\s*=>|[\w$]+\s*=>)"],
    "cs": [r"\b(?:class|interface|record|struct|enum|object)\s+([A-Za-z_]\w*)", r"\b(?:public|private|protected|internal|static|async|override|virtual|final|fun|suspend)\s+(?:[\w<>\[\],.?]+\s+)*([A-Za-z_]\w*)\s*\([^;{]*\)\s*(?:throws [\w, ]+)?\s*(?:\{|=>|:)"],
    "go": [r"(?m)^func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)\s*[\(\[]", r"(?m)^type\s+([A-Za-z_]\w*)\s"],
    "php": [r"\bfunction\s+&?([A-Za-z_]\w*)\s*\(", r"\b(?:class|interface|trait)\s+([A-Za-z_]\w*)"],
    "c": [r"(?m)^[A-Za-z_][\w\s\*&:<>,]*?\b([A-Za-z_]\w*)\s*\([^;{)]*\)\s*(?:const\s*)?\{", r"\b(?:class|struct|enum)\s+([A-Za-z_]\w*)\s*[:{]"],
    "rs": [r"\bfn\s+([A-Za-z_]\w*)", r"\b(?:struct|enum|trait)\s+([A-Za-z_]\w*)"],
    "ps": [r"(?im)^\s*function\s+([\w-]+)"],
}
ANAHTAR = set("if for while switch catch return function class new else do try using lock foreach sizeof typeof await yield case default in of not and or get set value var let const".split())
TEST = re.compile(r"(^|[\\/])(test_[^\\/]*\.py|[^\\/]*_test\.(py|go)|[^\\/]*\.(test|spec)\.[jt]sx?|tests?[\\/].*\.\w+)$")
EN_COK_DOSYA, EN_BUYUK = 4000, 1_500_000


def dosyalar(kok):
    kok, l = Path(kok), []
    if kok.is_file():
        return [kok]
    for d, alt, fs in os.walk(kok):
        alt[:] = sorted(a for a in alt if a not in ATLA and not a.startswith("."))
        for f in sorted(fs):
            p = Path(d) / f
            try:
                if p.suffix.lower() in DIL and p.stat().st_size <= EN_BUYUK and not f.endswith((".min.js", ".bundle.js")):
                    l.append(p)
            except OSError:
                pass
            if len(l) >= EN_COK_DOSYA:
                return l
    return l


def _oku(p):
    ham = p.read_bytes()
    for k in ("utf-8-sig", "cp1254"):
        try:
            return ham.decode(k)
        except UnicodeDecodeError:
            pass
    return ham.decode("latin-1")


class Harita:
    def __init__(self, kok):
        self.kok = Path(kok).resolve()
        self.kokd = self.kok if self.kok.is_dir() else self.kok.parent
        self.tanim = {}                       # tam ad → {dosya, satir, tur, imza, son}
        self.kisa = defaultdict(set)          # kısa ad → {tam ad}
        self.kul = defaultdict(set)           # hedef tam ad → {(dosya, satır, içinde olduğu tam ad, kesinlik)}
        self.ice = defaultdict(set)           # dosya → {içe aktardığı dosya}
        self.dosya = {}                       # göreli yol → satır sayısı
        self.hata = []
        self._py, self._mod, self._ust = {}, {}, {}
        ds = dosyalar(self.kok)
        self.eksik = len(ds) >= EN_COK_DOSYA
        for p in ds:
            if p.suffix.lower() == ".py":
                self._py_tanim(p)
        oteki = []
        for p in ds:
            if p.suffix.lower() != ".py":
                oteki.append(self._genel_tanim(p))
        for r, a in self._py.items():
            _Gez(self, r, a).calis()
        for x in oteki:
            if x:
                self._genel_kul(*x)

    def rel(self, p):
        return str(Path(p).relative_to(self.kokd)).replace("\\", "/")

    def ekle(self, tam, r, satir, tur, imza="", son=0):
        if tam in self.tanim:
            tam = "%s@%d" % (tam, satir)
        self.tanim[tam] = {"dosya": r, "satir": satir, "tur": tur, "imza": imza, "son": son or satir}
        self.kisa[tam.split(":")[-1].split(".")[-1].split("@")[0]].add(tam)
        return tam

    # -------------------------------------------------------------- Python
    def _py_tanim(self, p):
        r, t = self.rel(p), _oku(p)
        self.dosya[r] = t.count("\n") + 1
        try:
            a = ast.parse(t)
        except (SyntaxError, ValueError, RecursionError) as e:
            self.hata.append("%s: %s" % (r, str(e)[:120]))
            return
        self._py[r] = a
        m = r[:-3].replace("/", ".")
        m = m[:-9] if m.endswith(".__init__") else m
        self._mod[m] = r

        def gez(govde, on):
            for x in govde:
                if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    ar = [y.arg for y in x.args.posonlyargs + x.args.args + x.args.kwonlyargs]
                    x._tam = self.ekle("%s:%s%s" % (r, on, x.name), r, x.lineno, "metot" if on else "işlev", "%s(%s)" % (x.name, ", ".join(ar)), x.end_lineno)
                    gez(x.body, on + x.name + ".")
                elif isinstance(x, ast.ClassDef):
                    x._tam = self.ekle("%s:%s%s" % (r, on, x.name), r, x.lineno, "sınıf", x.name, x.end_lineno)
                    self._ust[x._tam] = [ast.unparse(b) for b in x.bases]
                    gez(x.body, on + x.name + ".")
                elif isinstance(x, (ast.Assign, ast.AnnAssign)) and not on:
                    for h in (x.targets if isinstance(x, ast.Assign) else [x.target]):
                        for y in (h.elts if isinstance(h, (ast.Tuple, ast.List)) else [h]):
                            if isinstance(y, ast.Name) and "%s:%s" % (r, y.id) not in self.tanim:
                                self.ekle("%s:%s" % (r, y.id), r, x.lineno, "değişken", y.id)
                elif isinstance(x, (ast.If, ast.Try, ast.With)):
                    gez(x.body + getattr(x, "orelse", []) + [z for h in getattr(x, "handlers", []) for z in h.body] + getattr(x, "finalbody", []), on)
        gez(a.body, "")

    def modul(self, ad):
        """«paket.modul» → dosya. Projenin kökü alt klasörde olabilir: sondan eşleşen tek modül de kabul."""
        if ad in self._mod:
            return self._mod[ad]
        s = [r for m, r in self._mod.items() if m.endswith("." + ad)]
        return s[0] if len(s) == 1 else None

    # -------------------------------------------------------------- öteki diller
    def _genel_tanim(self, p):
        r, t = self.rel(p), _oku(p)
        self.dosya[r] = t.count("\n") + 1
        d = DIL[p.suffix.lower()]
        sade = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t, flags=re.S) if d != "ps" else t
        sade = re.sub(r"(?m)(^|[\s;{}(,])//[^\n]*", r"\1", sade) if d not in ("ps",) else re.sub(r"(?m)^\s*#[^\n]*", "", sade)
        yer = []
        for rx in TANIM[d]:
            for m in re.finditer(rx, sade):
                ad = m.group(1)
                if ad in ANAHTAR or len(ad) < 2:
                    continue
                s = sade.count("\n", 0, m.start(1)) + 1
                if not any(x[1] == ad and x[0] == s for x in yer):
                    yer.append((s, ad, self.ekle("%s:%s" % (r, ad), r, s, "tanım", ad)))
        yer.sort()
        for m in re.finditer(r"""(?:from\s+|require\(\s*|import\(\s*|import\s+|src\s*=\s*|include(?:_once)?\s*\(?\s*|require_once\s*\(?\s*|\#include\s+)["'<]([^"'<>\n]+)["'>]""", t):
            h = (p.parent / m.group(1).split("?")[0]).resolve() if m.group(1).startswith((".", "/")) or "." in m.group(1) else None
            for son in ("", ".js", ".ts", ".tsx", ".jsx", ".mjs", "/index.js", "/index.ts") if h else ():
                q = Path(str(h) + son)
                if q.is_file() and q.is_relative_to(self.kokd):
                    self.ice[r].add(self.rel(q))
                    break
        return r, sade, yer

    def _genel_kul(self, r, t, yer):
        satirlar = [y[0] for y in yer]
        tanimli = {(y[0], y[1]) for y in yer}
        import bisect
        s = 1
        for m in re.finditer(r"\n|[A-Za-z_$][\w$]*(?:-[A-Z]\w*)?", t):
            ad = m.group(0)
            if ad == "\n":
                s += 1
                continue
            h = self.kisa.get(ad)
            if not h or ad in ANAHTAR or (s, ad) in tanimli or len(ad) < 3:
                continue
            i = bisect.bisect_right(satirlar, s) - 1
            ic = yer[i][2] if i >= 0 else r
            ayni = [x for x in h if self.tanim[x]["dosya"] == r]
            ithal = [x for x in h if self.tanim[x]["dosya"] in self.ice[r]]
            hedef = ayni or ithal or (list(h) if len(h) <= 3 else [])
            for x in hedef:
                if DIL.get(Path(self.tanim[x]["dosya"]).suffix) == DIL.get(Path(r).suffix) and x != ic:
                    self.kul[x].add((r, s, ic, "kesin" if ithal and not ayni else "olası"))

    # -------------------------------------------------------------- sorgular
    def bul(self, ad):
        ad = ad.strip().replace("\\", "/")
        if ad in self.tanim:
            return [ad]
        d = [r for r in self.dosya if r == ad or r.endswith("/" + ad)]
        if d:
            return ["#" + x for x in d]
        n = ad.replace("::", ".").split(".")
        l = [t for t in self.kisa.get(n[-1], ()) if len(n) == 1 or
             ("." + re.sub(r"\.\w+:", ".", t).replace("/", ".").split("@")[0]).endswith("." + ".".join(n).replace("/", "."))]
        return sorted(l)

    def etki(self, hedefler, derinlik=3):
        """{tam ad ya da dosya: (derinlik, kaynak, satır, kesinlik)} — genişlik öncelikli."""
        g, k = {}, deque()
        for h in hedefler:
            ic = [t for t, v in self.tanim.items() if v["dosya"] == h[1:]] if h.startswith("#") else \
                [t for t in self.tanim if t == h or t.startswith(h + ".")]
            for t in ic or []:
                k.append((t, 0))
        gor = {t for t, _ in k}
        while k:
            t, d = k.popleft()
            if d >= derinlik:
                continue
            for r, s, ic, kes in sorted(self.kul.get(t, ())):
                if ic in gor:
                    continue
                gor.add(ic)
                g[ic] = (d + 1, t, r, s, kes)
                if ic in self.tanim:
                    k.append((ic, d + 1))
        return g

    def testler(self, hedefler):
        g = self.etki(hedefler, 12)
        t = {(self.tanim[x]["dosya"] if x in self.tanim else x) for x in g}
        t |= {h[1:] for h in hedefler if h.startswith("#")} | {self.tanim[h]["dosya"] for h in hedefler if h in self.tanim}
        return sorted(x for x in t if TEST.search(x))

    def puan(self):
        """Dosyanın önemi: başka dosyalardan kaç ayrı yer onu kullanıyor."""
        p = defaultdict(set)
        for t, l in self.kul.items():
            for r, s, ic, _ in l:
                if r != self.tanim[t]["dosya"]:
                    p[self.tanim[t]["dosya"]].add(ic)
        return {r: len(p.get(r, ())) for r in self.dosya}


class _Gez(ast.NodeVisitor):
    """Bir Python dosyasındaki kullanımlar. Kapsam: yerel adlar dıştaki adı gölgeler."""

    def __init__(self, h, r, agac):
        self.h, self.r, self.agac = h, r, agac
        self.ad = {}          # ad → ("mod", dosya) | ("tan", tam ad)
        self.yig, self.sinif, self.golge = [], [], []

    def calis(self):
        m = self.r[:-3].replace("/", ".")
        paket = m[:-9] if m.endswith(".__init__") else m.rpartition(".")[0]
        for t, v in self.h.tanim.items():
            if v["dosya"] == self.r and "." not in t.split(":")[1]:
                self.ad[t.split(":")[1].split("@")[0]] = ("tan", t)
        for x in ast.walk(self.agac):
            if isinstance(x, ast.Import):
                for a in x.names:
                    d = self.h.modul(a.name)
                    if d:
                        self.h.ice[self.r].add(d)
                        self.ad[a.asname or a.name] = ("mod", d)
            elif isinstance(x, ast.ImportFrom):
                kok = x.module or ""
                if x.level:
                    p = paket.split(".") if paket else []
                    p = p[: len(p) - (x.level - 1)] if x.level > 1 else p
                    kok = ".".join([y for y in p if y] + ([x.module] if x.module else []))
                d = self.h.modul(kok) if kok else None
                for a in x.names:
                    alt = self.h.modul((kok + "." if kok else "") + a.name)
                    if alt:
                        self.h.ice[self.r].add(alt)
                        self.ad[a.asname or a.name] = ("mod", alt)
                    elif d:
                        self.h.ice[self.r].add(d)
                        if a.name == "*":
                            for t, v in self.h.tanim.items():
                                if v["dosya"] == d and "." not in t.split(":")[1]:
                                    self.ad.setdefault(t.split(":")[1], ("tan", t))
                        else:
                            t = "%s:%s" % (d, a.name)
                            if t in self.h.tanim:
                                self.ad[a.asname or a.name] = ("tan", t)
                                self.kul(t, x.lineno, "kesin")
        self.visit(self.agac)

    def ic(self):
        return self.yig[-1] if self.yig else self.r

    def kul(self, t, satir, kes):
        if t != self.ic():
            self.h.kul[t].add((self.r, satir, self.ic(), kes))

    def _islev(self, n):
        for d in n.decorator_list + n.args.defaults + [x for x in n.args.kw_defaults if x]:
            self.visit(d)
        y = {a.arg for a in n.args.posonlyargs + n.args.args + n.args.kwonlyargs}
        y |= {a.arg for a in (n.args.vararg, n.args.kwarg) if a}
        genel = {g for x in ast.walk(n) if isinstance(x, ast.Global) for g in x.names}
        for x in ast.walk(n):
            if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) and x.id not in genel:
                y.add(x.id)
        self.golge.append(y)
        self.yig.append(getattr(n, "_tam", self.ic()))
        for x in n.body:
            self.visit(x)
        self.yig.pop()
        self.golge.pop()

    visit_FunctionDef = visit_AsyncFunctionDef = _islev

    def visit_ClassDef(self, n):
        for x in n.bases + n.decorator_list:
            self.visit(x)
        t = getattr(n, "_tam", None)
        self.yig.append(t or self.ic())
        self.sinif.append(t)
        for x in n.body:
            self.visit(x)
        self.sinif.pop()
        self.yig.pop()

    def coz(self, ad):
        return None if any(ad in g for g in self.golge) else self.ad.get(ad)

    def visit_Name(self, n):
        if isinstance(n.ctx, ast.Load):
            c = self.coz(n.id)
            if c and c[0] == "tan":
                self.kul(c[1], n.lineno, "kesin")

    def _metot(self, sinif, ad, gor=()):
        t = "%s.%s" % (sinif, ad)
        if t in self.h.tanim:
            return t
        for u in self.h._ust.get(sinif, []):
            for a in self.h.kisa.get(u.split(".")[-1], ()):
                if self.h.tanim[a]["tur"] == "sınıf" and a not in gor and a != sinif:
                    b = self._metot(a, ad, tuple(gor) + (sinif,))
                    if b:
                        return b
        return None

    def visit_Attribute(self, n):
        v = n.value
        if isinstance(v, ast.Name):
            c = self.coz(v.id)
            if c and c[0] == "mod":
                t = "%s:%s" % (c[1], n.attr)
                if t in self.h.tanim:
                    self.kul(t, n.lineno, "kesin")
                    return
            elif c and c[0] == "tan" and self.h.tanim[c[1]]["tur"] == "sınıf":
                self.kul(c[1], n.lineno, "kesin")
                t = self._metot(c[1], n.attr)
                if t:
                    self.kul(t, n.lineno, "kesin")
                return
            elif v.id in ("self", "cls") and self.sinif and self.sinif[-1]:
                t = self._metot(self.sinif[-1], n.attr)
                if t:
                    self.kul(t, n.lineno, "kesin")
                return
        else:
            tam = ast.unparse(v) if isinstance(v, ast.Attribute) else ""
            c = self.ad.get(tam)
            if c and c[0] == "mod" and "%s:%s" % (c[1], n.attr) in self.h.tanim:
                self.kul("%s:%s" % (c[1], n.attr), n.lineno, "kesin")
                return
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "super" and self.sinif and self.sinif[-1]:
                for u in self.h._ust.get(self.sinif[-1], []):
                    for a in self.h.kisa.get(u.split(".")[-1], ()):
                        t = self._metot(a, n.attr)
                        if t:
                            self.kul(t, n.lineno, "kesin")
        l = [t for t in self.h.kisa.get(n.attr, ()) if self.h.tanim[t]["tur"] == "metot" and t.endswith("." + n.attr)]
        if 0 < len(l) <= 3 and len(n.attr) > 2:      # nesnenin türü bilinmiyor: ad tutuyorsa «olası»
            for t in l:
                self.kul(t, n.lineno, "olası")
        self.generic_visit(n)


def ad_yaz(h, t):
    if t not in h.tanim:
        return t + " (dosyanın kendisi)"
    v = h.tanim[t]
    return "%s:%d %s" % (v["dosya"], v["satir"], v["imza"] if v["tur"] in ("işlev", "metot") and "." not in t.split(":")[1] else t.split(":")[1])


def ozet(h, sinir=6000):
    p = h.puan()
    sira = sorted(h.dosya, key=lambda r: (-p[r], r))
    t = defaultdict(list)
    for a, v in h.tanim.items():
        if v["tur"] in ("işlev", "sınıf", "tanım") and "." not in a.split(":")[1]:
            t[v["dosya"]].append((v["satir"], v["imza"]))
    s = ["KOD HARİTASI — %d dosya, %d satır, %d tanım. (En çok kullanılan dosya üstte; parantez: başka dosyalardan kaç yer kullanıyor.)" % (
        len(h.dosya), sum(h.dosya.values()), len(h.tanim))]
    n = len(s[0])
    for i, r in enumerate(sira):
        x = "%s (%d) · %d satır%s%s" % (r, p[r], h.dosya[r], " · " + ", ".join("%s:%d" % (a, l) for l, a in sorted(t[r])[:25]) if t[r] else "",
                                       " · içe aktarır: " + ", ".join(sorted(h.ice[r])[:8]) if h.ice[r] else "")
        x = x[:700]
        if n + len(x) > sinir:
            s.append("… %d dosya daha (adını vererek sorabilirsin)" % (len(sira) - i))
            break
        s.append(x)
        n += len(x) + 1
    if h.hata:
        s.append("Okunamayan: " + "; ".join(h.hata[:5]))
    if h.eksik:
        s.append("UYARI: çok büyük proje; yalnız ilk %d dosya okundu." % EN_COK_DOSYA)
    return "\n".join(s)


def etki_yazisi(h, ad, derinlik=3):
    hd = h.bul(ad)
    if not hd:
        import difflib
        y = difflib.get_close_matches(ad.split(".")[-1], list(h.kisa), 6, 0.6)
        return "«%s» bulunamadı.%s" % (ad, " Yakın adlar: " + ", ".join(y) if y else "")
    if len(hd) > 6:
        return "«%s» adında %d tanım var; hangisi? Örn: %s" % (ad, len(hd), "; ".join(ad_yaz(h, x) for x in hd[:12]))
    s = ["DEĞİŞECEK: " + "; ".join(x[1:] if x.startswith("#") else ad_yaz(h, x) for x in hd)]
    g = h.etki(hd, derinlik)
    for d in range(1, derinlik + 1):
        l = sorted((v[4] != "kesin", v[2], v[3], k, v[4], v[1]) for k, v in g.items() if v[0] == d)
        if not l:
            break
        s.append("\n%s (%d yer):" % ("DOĞRUDAN KULLANAN" if d == 1 else "%d. HALKA — onları kullananlar" % d, len(l)))
        for _, r, st, k, kes, kay in l[:60 if d == 1 else 25]:
            s.append("- %s:%d  %s%s%s" % (r, st, k.split(":")[-1] if k in h.tanim else "(dosya düzeyi)", "" if d == 1 and len(hd) == 1 and "#" not in hd[0] else " → " + kay.split(":")[-1],
                                         "" if kes == "kesin" else "  [olası]"))
        if len(l) > (60 if d == 1 else 25):
            s.append("  … %d yer daha" % (len(l) - (60 if d == 1 else 25)))
    if not g:
        s.append("\nBu projede başka yerden kullanıldığı görülmedi.")
    t = h.testler(hd)
    s.append("\nKOŞULMASI GEREKEN TESTLER: " + (", ".join(t) if t else "bu parçaya dokunan test yok → değiştirmeden önce bir tane yaz."))
    s.append("Not: metinle çağrılan yerler (getattr, eval, HTML içi olay, ayar dosyası) burada görünmez; adı düz arama ile de bir kez ara.")
    return "\n".join(s)


def arac(b, klasor=".", ad="", derinlik=3):
    from ..araclar import _yol
    k = _yol(b, klasor)
    if not k.exists():
        return "Klasör yok: %s" % k
    h = Harita(k)
    if not h.dosya:
        return "Bu klasörde tanıdığım kod dosyası yok."
    return etki_yazisi(h, ad, max(1, min(6, int(derinlik or 3)))) if ad else ozet(h)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    H = Harita(sys.argv[1])
    print(etki_yazisi(H, sys.argv[2]) if len(sys.argv) > 2 else ozet(H, 20000))
