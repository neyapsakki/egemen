"""2.3 — Kesin hesap (Kişisel Üniversite'nin temeli). Matematik ve birim denetimini model değil SymPy yapar.

Hem Depo (öğrenme sayfası: cevabı notlar) hem Bilgin Ekip (hoca araçları) AYNI dosyayı kullanır.
Yazılan ifade Python olarak ÇALIŞTIRILMAZ: önce yalnız izin verilen işlem ve adlardan oluşan ağaca çevrilir. Hesap ayrı süreçte, süre sınırıyla koşar."""
import ast
import json
import math
import os
import re
import subprocess
import sys

SURE = 15
HARF = "abcdefghijklmnopqrstuvwxyzABCDFGHJKLMNOPQRTUVWXYZ"
YUNAN = ("alpha", "beta", "gamma", "delta", "theta", "lam", "mu", "omega", "phi", "rho", "sigma", "tau", "epsilon")
ISLEV = ("sin cos tan cot sec csc asin acos atan atan2 sinh cosh tanh asinh acosh atanh exp log ln sqrt cbrt root Abs sign floor ceiling factorial binomial gamma erf re im conjugate arg "
         "diff integrate limit series summation product solve solveset nsolve simplify expand factor cancel apart together trigsimp N Matrix det Rational Eq Lt Gt Le Ge Piecewise Max Min gcd lcm isprime factorint "
         "dsolve Function Derivative Integral Sum laplace_transform fourier_transform Heaviside DiracDelta eigenvals inv transpose rank dot cross norm mod").split()
SABIT = ("pi", "E", "I", "oo", "inf", "true", "false")
YONTEM = {"subs", "det", "inv", "T", "eigenvals", "eigenvects", "rank", "doit", "evalf", "dot", "cross", "norm", "rref", "transpose", "simplify", "diff", "trace", "removeO", "rhs", "lhs", "limit", "series", "as_real_imag"}


class Hata(Exception):
    pass


def duzle(s):
    """İnsanın yazdığı → işlenebilir yazı: ^, ×, ÷, √, 2x, )(, x², π, ∞…"""
    s = str(s or "").strip().strip("$").strip()
    if len(s) > 2000:
        raise Hata("İfade çok uzun.")
    ust = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda m: "**(" + m[0].translate(ust) + ")", s)
    for a, b in (("^", "**"), ("×", "*"), ("·", "*"), ("⋅", "*"), ("÷", "/"), ("−", "-"), ("–", "-"), ("π", "pi"), ("∞", "oo"), ("√", "sqrt"), ("≤", "<="), ("≥", ">="), ("∫", "integrate"), ("θ", "theta"), ("λ", "lam"), ("lambda", "lam"), ("[", "["), ("{", "("), ("}", ")")):
        s = s.replace(a, b)
    s = re.sub(r"sqrt\s*(\d+(?:\.\d+)?|[a-zA-Z])(?![\w(])", r"sqrt(\1)", s)
    s = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?)(?![eE][+-]?\d)\s*(?=[a-zA-Z(])", r"\1*", s)      # 2x, 3(x+1), 2 pi
    s = re.sub(r"\)\s*(?=[\w(])", ")*", s)
    s = re.sub(r"\b(sin|cos|tan|ln|log|exp|cot)\s+([a-zA-Z0-9]+)\b(?!\s*\()", r"\1(\2)", s)      # sin x
    s = re.sub(r"\b(%s)\s+\(" % "|".join(ISLEV), r"\1(", s)
    s = re.sub(r"(?<=[\w)])\s+(?=[a-zA-Z0-9(])", "*", s)      # x cos(x)
    s = re.sub(r"(?<![\w.])e(?=\s*\*\*)", "E", s)      # e^x
    return s


class _Cevir(ast.NodeVisitor):
    """İzinli ağaç → SymPy. İzin listesi dışındaki her şey reddedilir."""
    def __init__(self, sp):
        self.sp, self.ad = sp, {}

    def generic_visit(self, n):
        raise Hata("Bu yazım kullanılamaz: %s" % type(n).__name__)

    def visit_Expression(self, n):
        return self.visit(n.body)

    def visit_Constant(self, n):
        if isinstance(n.value, bool) or not isinstance(n.value, (int, float)):
            raise Hata("Yalnız sayı yazılabilir.")
        if isinstance(n.value, int) and abs(n.value) > 10 ** 60:
            raise Hata("Sayı çok büyük.")
        return self.sp.Integer(n.value) if isinstance(n.value, int) else self.sp.Rational(repr(n.value)) if abs(n.value) < 1e15 and abs(n.value) > 1e-15 or n.value == 0 else self.sp.Float(n.value)

    def visit_Name(self, n):
        a, sp = n.id, self.sp
        if a in SABIT:
            return {"pi": sp.pi, "E": sp.E, "I": sp.I, "oo": sp.oo, "inf": sp.oo, "true": sp.true, "false": sp.false}[a]
        if (len(a) == 1 and a in HARF) or a in YUNAN or re.fullmatch(r"[a-zA-Z](_?\w{1,3})", a) and a not in ISLEV:
            if a not in self.ad:
                self.ad[a] = sp.Symbol(a, integer=True) if a in ("n", "k", "m") else sp.Symbol(a)
            return self.ad[a]
        raise Hata("Bilinmeyen ad: %s" % a)

    def visit_UnaryOp(self, n):
        v = self.visit(n.operand)
        if isinstance(n.op, ast.USub):
            return -v
        if isinstance(n.op, ast.UAdd):
            return v
        return self.generic_visit(n.op)

    def visit_BinOp(self, n):
        a, b = self.visit(n.left), self.visit(n.right)
        if isinstance(n.op, ast.Add):
            return a + b
        if isinstance(n.op, ast.Sub):
            return a - b
        if isinstance(n.op, (ast.Mult, ast.MatMult)):
            return a * b
        if isinstance(n.op, ast.Div):
            return a / b
        if isinstance(n.op, ast.Mod):
            return self.sp.Mod(a, b)
        if isinstance(n.op, ast.Pow):
            if getattr(b, "is_number", False) and getattr(b, "is_real", False) and abs(float(b)) > 2000 or getattr(b, "is_Pow", False) and getattr(b, "is_number", False):
                raise Hata("Üs çok büyük.")
            return a ** b
        return self.generic_visit(n.op)

    def visit_Compare(self, n):
        if len(n.ops) != 1:
            raise Hata("Tek karşılaştırma yazın.")
        a, b, sp = self.visit(n.left), self.visit(n.comparators[0]), self.sp
        f = {ast.Eq: sp.Eq, ast.Lt: sp.Lt, ast.Gt: sp.Gt, ast.LtE: sp.Le, ast.GtE: sp.Ge, ast.NotEq: sp.Ne}.get(type(n.ops[0]))
        return f(a, b) if f else self.generic_visit(n)

    def visit_Tuple(self, n):
        return self.sp.Tuple(*[self.visit(x) for x in n.elts])

    def visit_List(self, n):
        return [self.visit(x) for x in n.elts]

    def visit_Attribute(self, n):
        if n.attr != "T":
            raise Hata("Kullanılamaz: .%s" % n.attr[:20])
        return self.visit(n.value).T

    def visit_Call(self, n):
        sp = self.sp
        ar = [self.visit(x) for x in n.args]
        if n.keywords:
            raise Hata("Adlı ek değer kullanılamaz.")
        if isinstance(n.func, ast.Attribute):
            if n.func.attr not in YONTEM:
                raise Hata("Kullanılamaz: .%s" % n.func.attr[:20])
            v = self.visit(n.func.value)
            y = getattr(v, n.func.attr, None)
            if y is None:
                raise Hata("Bu nesnede .%s yok." % n.func.attr)
            return y(*[tuple(a) if isinstance(a, sp.Tuple) and n.func.attr != "subs" else a for a in ar])
        if not isinstance(n.func, ast.Name) or n.func.id not in ISLEV:
            if isinstance(n.func, ast.Name) and len(n.func.id) == 1 and n.func.id in "fgyuh":      # dsolve için f(x)
                return sp.Function(n.func.id)(*ar)
            raise Hata("Bilinmeyen işlev: %s" % (n.func.id if isinstance(n.func, ast.Name) else "?"))
        a = n.func.id
        if a in ("factorial", "binomial", "gamma") and ar and getattr(ar[0], "is_number", False) and abs(float(ar[0])) > 3000:
            raise Hata("Sayı çok büyük.")
        ozel = {"ln": sp.log, "det": lambda m: sp.Matrix(m).det(), "inv": lambda m: sp.Matrix(m).inv(), "transpose": lambda m: sp.Matrix(m).T, "rank": lambda m: sp.Matrix(m).rank(), "eigenvals": lambda m: sp.Matrix(m).eigenvals(),
                "dot": lambda p, q: sp.Matrix(p).dot(sp.Matrix(q)), "cross": lambda p, q: sp.Matrix(p).cross(sp.Matrix(q)), "norm": lambda p: sp.Matrix(p).norm(), "mod": sp.Mod, "log": (lambda x, t=None: sp.log(x) if t is None else sp.log(x, t)),
                "laplace_transform": lambda f, t, s: sp.laplace_transform(f, t, s, noconds=True), "fourier_transform": sp.fourier_transform, "Function": None, "isprime": sp.isprime, "factorint": lambda x: sp.factorint(x)}
        f = ozel.get(a, getattr(sp, a, None))
        if f is None:
            raise Hata("Kullanılamaz: %s" % a)
        return f(*ar)


def oku(s, sp=None):
    sp = sp or __import__("sympy")
    try:
        t = ast.parse(duzle(s), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise Hata("İfade anlaşılamadı: %s" % str(s)[:80]) from None
    if sum(1 for _ in ast.walk(t)) > 600:
        raise Hata("İfade çok uzun.")
    return _Cevir(sp).visit(t)


# ------------------------------------------------------------------ birimler (SI tabanı: m kg s A K mol)
_B = {"m": (1, "m"), "km": (1e3, "m"), "cm": (1e-2, "m"), "mm": (1e-3, "m"), "um": (1e-6, "m"), "µm": (1e-6, "m"), "nm": (1e-9, "m"), "kg": (1, "kg"), "g": (1e-3, "kg"), "mg": (1e-6, "kg"), "t": (1e3, "kg"), "ton": (1e3, "kg"),
      "s": (1, "s"), "sn": (1, "s"), "ms": (1e-3, "s"), "dk": (60, "s"), "min": (60, "s"), "sa": (3600, "s"), "saat": (3600, "s"), "h": (3600, "s"), "gün": (86400, "s"), "A": (1, "A"), "mA": (1e-3, "A"), "K": (1, "K"), "mol": (1, "mol"), "mmol": (1e-3, "mol"),
      "N": (1, "kg*m/s^2"), "kN": (1e3, "kg*m/s^2"), "J": (1, "kg*m^2/s^2"), "kJ": (1e3, "kg*m^2/s^2"), "MJ": (1e6, "kg*m^2/s^2"), "cal": (4.184, "kg*m^2/s^2"), "kcal": (4184, "kg*m^2/s^2"), "eV": (1.602176634e-19, "kg*m^2/s^2"), "kWh": (3.6e6, "kg*m^2/s^2"),
      "W": (1, "kg*m^2/s^3"), "kW": (1e3, "kg*m^2/s^3"), "mW": (1e-3, "kg*m^2/s^3"), "Pa": (1, "kg/m/s^2"), "kPa": (1e3, "kg/m/s^2"), "MPa": (1e6, "kg/m/s^2"), "GPa": (1e9, "kg/m/s^2"), "bar": (1e5, "kg/m/s^2"), "atm": (101325, "kg/m/s^2"),
      "C": (1, "A*s"), "mC": (1e-3, "A*s"), "uC": (1e-6, "A*s"), "V": (1, "kg*m^2/s^3/A"), "mV": (1e-3, "kg*m^2/s^3/A"), "kV": (1e3, "kg*m^2/s^3/A"), "ohm": (1, "kg*m^2/s^3/A^2"), "Ω": (1, "kg*m^2/s^3/A^2"), "kohm": (1e3, "kg*m^2/s^3/A^2"), "kΩ": (1e3, "kg*m^2/s^3/A^2"),
      "F": (1, "A^2*s^4/kg/m^2"), "uF": (1e-6, "A^2*s^4/kg/m^2"), "µF": (1e-6, "A^2*s^4/kg/m^2"), "nF": (1e-9, "A^2*s^4/kg/m^2"), "H": (1, "kg*m^2/s^2/A^2"), "mH": (1e-3, "kg*m^2/s^2/A^2"), "T": (1, "kg/s^2/A"), "Wb": (1, "kg*m^2/s^2/A"), "Hz": (1, "1/s"), "kHz": (1e3, "1/s"), "MHz": (1e6, "1/s"),
      "L": (1e-3, "m^3"), "l": (1e-3, "m^3"), "mL": (1e-6, "m^3"), "ml": (1e-6, "m^3"), "M": (1e3, "mol/m^3"), "rad": (1, ""), "derece": (math.pi / 180, ""), "°": (math.pi / 180, ""), "%": (0.01, "")}


def birim(b):
    """«km/sa» → (katsayı, {m:1, s:-1})"""
    b = str(b or "").strip().replace(" ", "").replace("·", "*").replace("²", "^2").replace("³", "^3").replace("⁻¹", "^-1").replace("**", "^")
    k, d, isr = 1.0, {}, 1
    for op, ad, us in re.findall(r"([*/]?)([^*/^0-9]+|1)(?:\^?(-?\d+))?", b):
        isr = -1 if op == "/" else 1
        if ad == "1":
            continue
        if ad not in _B:
            raise Hata("Bilinmeyen birim: %s" % ad[:15])
        u = isr * int(us or 1)
        kk, t = _B[ad]
        k *= kk ** u
        if t == ad:
            d[ad] = d.get(ad, 0) + u
        elif t:
            _, dd = birim(t)
            for a, v in dd.items():
                d[a] = d.get(a, 0) + v * u
    return k, {a: v for a, v in d.items() if v}


def _sayi_ayir(c):
    """«3,5 km/sa» → ("3.5", "km/sa")"""
    c = str(c).strip().replace("−", "-").replace("×10^", "e").replace("*10^", "e").replace("x10^", "e")
    m = re.match(r"^(?:[a-zA-Zα-ω]\w?\s*[=≈]\s*)?(-?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)\s*(.*)$", c)
    if not m:
        return None, ""
    s = m[1]
    s = s.replace(".", "").replace(",", ".") if "," in s and "." in s or re.fullmatch(r"-?\d{1,3}(\.\d{3}){2,}", s) else s.replace(",", ".")
    return s, m[2].strip()


# ------------------------------------------------------------------ işlemler
def _yaz(sp, v):
    if isinstance(v, dict):
        return ", ".join("%s: %s" % (a, b) for a, b in v.items())
    return str(v).replace("**", "^")


def _sayisal(sp, v):
    try:
        x = complex(sp.N(v, 20))
        return x.real if abs(x.imag) < 1e-12 * max(1, abs(x.real)) and math.isfinite(x.real) else None
    except (TypeError, ValueError, AttributeError, OverflowError):
        return None


def _ayni(sp, a, b):
    """İki ifade aynı mı? Önce cebirle, olmazsa rastgele 12 noktada sayıyla."""
    if isinstance(a, (list, tuple, sp.Tuple, set)) or isinstance(b, (list, tuple, sp.Tuple, set)):
        a, b = list(a) if isinstance(a, (list, tuple, sp.Tuple, set)) else [a], list(b) if isinstance(b, (list, tuple, sp.Tuple, set)) else [b]
        return len(a) == len(b) and all(any(_ayni(sp, x, y) for y in b) for x in a) and all(any(_ayni(sp, x, y) for x in a) for y in b)
    if isinstance(a, sp.MatrixBase) or isinstance(b, sp.MatrixBase):
        return isinstance(a, sp.MatrixBase) and isinstance(b, sp.MatrixBase) and a.shape == b.shape and all(_ayni(sp, x, y) for x, y in zip(a, b))
    if isinstance(a, sp.Equality) and isinstance(b, sp.Equality):
        return _ayni(sp, a.lhs - a.rhs, b.lhs - b.rhs) or _ayni(sp, a.lhs - a.rhs, b.rhs - b.lhs)
    if isinstance(a, sp.Equality) != isinstance(b, sp.Equality):
        a, b = (a.rhs if isinstance(a, sp.Equality) else a), (b.rhs if isinstance(b, sp.Equality) else b)
    try:
        f = a - b
    except TypeError:
        return a == b
    if f == 0 or sp.simplify(f) == 0:
        return True
    import random
    r, d, iyi = random.Random(7), sorted(f.free_symbols, key=str), 0
    for _ in range(40):
        y = {s: sp.Integer(r.randint(1, 9)) if s.is_integer else sp.Float(r.uniform(.2, 3.2)) for s in d}
        try:
            p, q = complex(sp.N(a.subs(y))), complex(sp.N(b.subs(y)))
        except (TypeError, ValueError, OverflowError, ZeroDivisionError):
            continue
        if not all(map(math.isfinite, (p.real, p.imag, q.real, q.imag))):
            continue
        if abs(p - q) > 1e-9 * max(1, abs(p), abs(q)):
            return False
        iyi += 1
        if iyi >= 12 or not d:
            return True
    return iyi >= 5


def _isle(g):
    import sympy as sp
    i = g["islem"]
    if i == "hesapla":
        v = oku(g["ifade"], sp)
        if hasattr(v, "doit"):
            v = v.doit()
        return {"yazi": _yaz(sp, v), "sayi": _sayisal(sp, v), "latex": sp.latex(v)}
    if i == "ayni":
        a, b = oku(g["a"], sp), oku(g["b"], sp)
        a, b = (a.doit() if hasattr(a, "doit") else a), (b.doit() if hasattr(b, "doit") else b)
        if g.get("sabit_farki"):      # belirsiz integral: +C farkı sayılmaz
            x = sp.Symbol(g.get("degisken") or "x")
            for h in ("C", "c"):
                b, a = b.subs(sp.Symbol(h), 0), a.subs(sp.Symbol(h), 0)
            a, b = sp.diff(a, x), sp.diff(b, x)
        return {"ayni": bool(_ayni(sp, a, b)), "a": _yaz(sp, a), "b": _yaz(sp, b)}
    if i == "notla":
        return _notla(sp, g)
    if i == "sizinti":      # sorular: [{"soru": spec, "metin": …}] → cevabı yazıda geçenlerin sırası
        l = []
        for k, q in enumerate(g["sorular"][:8]):
            try:
                if _sizinti(sp, q["soru"], q.get("metin") or "", g["yazi"]):
                    l.append(k)
            except Hata:
                continue
        return {"sizan": l}
    if i == "yanilgi_ele":
        return _yanilgi_ele(sp, g)
    if i == "cizim":
        v = oku(g["ifade"], sp)
        v = v.doit() if hasattr(v, "doit") else v
        x = sp.Symbol(g.get("degisken") or "x")
        for a, d in (g.get("deger") or {}).items():
            v = v.subs(sp.Symbol(str(a)[:5]), sp.Float(float(d)))
        eks = v.free_symbols - {x}
        if eks:
            raise Hata("Değeri verilmeyen harf: %s" % ", ".join(sorted(map(str, eks))))
        f = sp.lambdify(x, v, "math")
        lo, hi = float(g.get("bas", -10)), float(g.get("bit", 10))
        if not (math.isfinite(lo) and math.isfinite(hi) and lo < hi):
            raise Hata("Aralık yanlış.")
        n, l = 400, []
        for k in range(n + 1):
            t = lo + (hi - lo) * k / n
            try:
                y = f(t)
                l.append([round(t, 6), float("%.8g" % y)] if isinstance(y, (int, float)) and math.isfinite(y) else [round(t, 6), None])
            except (ValueError, ZeroDivisionError, OverflowError, TypeError):
                l.append([round(t, 6), None])
        if not any(p[1] is not None for p in l):
            raise Hata("Bu aralıkta çizilecek değer yok.")
        return {"nokta": l, "yazi": _yaz(sp, v)}
    raise Hata("Bilinmeyen işlem.")


_KELIME = r"cevap|sonuç|sonuc|eder|çıkar|bulursun|bulunur|yani|eşittir|olur|doğrusu"


_SAYI_AD = {"sıfır": 0, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50, "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90, "yüz": 100, "bin": 1000, "milyon": 10 ** 6, "milyar": 10 ** 9}


def _yaziyla(t):
    """«üç yüz yetmiş beş bin» → (375000, öncesi, sonrası); tek başına «bir» sayılmaz."""
    ad = "|".join(sorted(_SAYI_AD, key=len, reverse=True))
    for m in re.finditer(r"(?i)(?<!\w)(?:(?:%s)[ -]?)+(?!\w)" % ad, t):
        p, top, ara = re.findall(ad, m[0].lower()), 0, 0
        for a in p:
            v = _SAYI_AD[a]
            if v == 100:
                ara = (ara or 1) * 100
            elif v >= 1000:
                top, ara = top + (ara or 1) * v, 0
            else:
                ara += v
        if p != ["bir"]:
            yield float(top + ara), t[max(0, m.start() - 24):m.start()], t[m.end():m.end() + 14]


def _metin_sayilari(t):
    """Yazıdaki sayılar (Türkçe yazımla): [(değer, öncesi, sonrası)]"""
    l = list(_yaziyla(t))
    t = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))", "", t)      # 375 000
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*[·x×*]\s*10\s*(?:\^|\*\*)?\s*\(?([-−]?\d+|[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", t):      # 3,75·10^5
        us = m[2].translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻−", "0123456789--"))
        if abs(int(us)) < 60:
            l.append((float(m[1].replace(",", ".")) * 10.0 ** int(us), t[max(0, m.start() - 24):m.start()], t[m.end():m.end() + 14]))
    for m in re.finditer(r"(?<![\w.,])[-−]?\d+(?:\.\d{3})*(?:[.,]\d+)?(?:\s*/\s*\d+(?![.,]?\d))?", t):
        s, d = m[0].replace("−", "-").replace(" ", ""), []
        for y in {s.replace(",", "."), s.replace(".", "").replace(",", "."), s.replace(",", "") if re.search(r",\d{3}$", s) else s.replace(",", ".")}:
            try:
                a = y.split("/")
                d.append(float(a[0]) / float(a[1]) if len(a) == 2 else float(y))
            except (ValueError, ZeroDivisionError):
                pass
        l += [(v, t[max(0, m.start() - 24):m.start()], t[m.end():m.end() + 14]) for v in d]
    return l


def _sizinti(sp, s, metin, yazi):
    """Hocanın yazısında bu sorunun CEVABI geçiyor mu? Sözcük aramaz: sayıyı değerce, formülü cebirce karşılaştırır."""
    if s["tur"] == "secim":
        k = lambda x: re.sub(r"[^\wğüşöçı]+", " ", x.replace("İ", "i").replace("I", "ı").lower()).strip()      # noqa: E731
        y, S = " %s " % k(yazi), [k(x) for x in s["secenekler"]]
        var = [i for i, x in enumerate(S) if x and " %s " % x in y]
        if re.search(r"(?i)(doğru|cevap)\w*\s+(şık|seçenek|cevap)?\w*\s*[:=]?\s*(%s\b|%d\s*\.)" % ("ABCDEF"[s["dogru"]], s["dogru"] + 1), yazi):
            return True
        return s["dogru"] in var and (len(var) == 1 and len(S[s["dogru"]]) > 3 or bool(re.search(r"\b(cevap|doğru\w*)\b.{0,30}%s" % re.escape(S[s["dogru"]]), y)))
    if s["tur"] == "sayi":
        ref = _sayisal(sp, oku(s["cevap"], sp))
        if ref is None:
            return False
        soruda = {round(v, 9) for v, _, _ in _metin_sayilari(metin)}
        kucuk = abs(ref) <= 12 and abs(ref - round(ref)) < 1e-9
        for v, on, son in _metin_sayilari(yazi):
            if abs(v - ref) > max(abs(ref) * .004, 1e-9) or round(v, 9) in soruda and not re.search(r"(?i)(cevap|sonuç)\w*\W{0,12}$", on):
                continue
            if not kucuk or re.search(r"(?i)([=≈]\s*\**|(%s)\w*\W{0,12})$" % _KELIME, on) or s.get("birim") and son.strip(" *").startswith(s["birim"]):
                return True
        return False
    ref = oku(s["cevap"], sp)
    ref = ref.doit() if hasattr(ref, "doit") else ref
    if not getattr(ref, "free_symbols", None):
        return _sizinti(sp, {"tur": "sayi", "cevap": s["cevap"]}, metin, yazi)
    if ref.is_Symbol:
        return False
    x = sp.Symbol(s.get("degisken") or "x")

    def adaylar(t):
        for p in re.split(r"[=≈,;:?!\n«»\"“”]|\*\*(?=\D)|\.(?!\d)", t):
            for m in re.finditer(r"(?:(?<![A-Za-zçğıöşüÇĞİÖŞÜ])(?:%s|[a-zA-Z])(?![A-Za-zçğıöşüÇĞİÖŞÜ])|[\d+\-−*/^().²³⁴⁵⁶⁷⁸⁹⁻√π·× ])+" % "|".join(ISLEV[:26] + ["pi"]), p):
                a = m[0].strip(" +*/^·×")
                if re.search(r"[a-zA-Z]", a) and re.search(r"[\d+\-*/^²³√(]", a):
                    yield a

    def coz(a):
        v = oku(a, sp)
        return v.doit() if hasattr(v, "doit") else v
    soruda = []
    for a in list(adaylar(metin))[:12]:
        try:
            soruda.append(coz(a))
        except Exception:      # noqa: BLE001
            pass
    for a in list(dict.fromkeys(adaylar(yazi)))[:40]:
        try:
            v = coz(a)
            if any(v == q for q in soruda):
                continue
            if s.get("sabit_farki"):
                if v.free_symbols and _ayni(sp, sp.diff(v, x), sp.diff(ref, x)):
                    return True
            elif _ayni(sp, v, ref):
                return True
        except Exception:      # noqa: BLE001
            continue
    return False


def _yanilgi_ele(sp, g):
    """Tipik yanlışlar: hesaplanamayan ya da aslında DOĞRU olan atılır. Cevabı söyleyen ipucu da atılır."""
    s, l = g["soru"], []
    for y in (g.get("yanilgi") or [])[:4]:
        try:
            n = str(y["neden"]).strip()[:300]
            if s["tur"] == "secim":
                c = int(y["cevap"])
                if n and 0 <= c < len(s["secenekler"]) and c != s["dogru"]:
                    l.append({"cevap": c, "neden": n})
                continue
            c = str(y["cevap"])[:300]
            a, b = oku(c, sp), oku(s["cevap"], sp)
            a, b = (a.doit() if hasattr(a, "doit") else a), (b.doit() if hasattr(b, "doit") else b)
            if s["tur"] == "sayi":
                a, b = _sayisal(sp, a), _sayisal(sp, b)
                ayni = a is None or abs(a - b) <= abs(b) * .02
            else:
                ayni = _ayni(sp, *((sp.diff(a, sp.Symbol("x")), sp.diff(b, sp.Symbol("x"))) if s.get("sabit_farki") else (a, b)))
            if n and not ayni:
                l.append({"cevap": c, "neden": n})
        except Exception:      # noqa: BLE001
            continue
    return {"yanilgi": l, "ipucu": [i for i in g.get("ipucu") or [] if not _sizinti(sp, s, g.get("metin") or "", i)]}


def _hangi_yanilgi(sp, s, deger=None, ifade=None):
    for y in s.get("yanilgi") or []:
        try:
            if ifade is None:
                v = _sayisal(sp, oku(y["cevap"], sp))
                if v is not None and abs(v - deger) <= max(abs(v) * float(s.get("tolerans") or .01), 1e-9):
                    return y["neden"]
            else:
                v = oku(y["cevap"], sp)
                v = v.doit() if hasattr(v, "doit") else v
                if s.get("sabit_farki"):
                    v = sp.diff(v, sp.Symbol(s.get("degisken") or "x"))
                if _ayni(sp, v, ifade):
                    return y["neden"]
        except Exception:      # noqa: BLE001
            continue
    return ""


def _notla(sp, g):
    """Öğrencinin cevabı ↔ referans. tur: sayi (birimli olabilir) · ifade · secim. Notu model değil bu işlev verir."""
    s, c = g["soru"], str(g["cevap"]).strip()
    if not c:
        return {"dogru": False, "neden": "Cevap boş."}
    if s["tur"] == "secim":
        return {"dogru": c == str(s["dogru"]), "neden": "", "yanilgi": next((y["neden"] for y in s.get("yanilgi") or [] if str(y["cevap"]) == c and c != str(s["dogru"])), "")}
    if s["tur"] == "sayi":
        ref = _sayisal(sp, oku(s["cevap"], sp))
        if ref is None:
            raise Hata("Referans cevap sayı değil.")
        sy, br = _sayi_ayir(c)
        kat = 1.0
        if sy is None or br and re.match(r"^[+\-*/^(]", br) and s.get("birim") != br:
            m = re.match(r"^(.*?)(?:\s+([A-Za-zµΩ°%][\w/^*²³·µΩ°%]*))?$", c.replace(",", ".") if c.count(",") == 1 and "(" not in c else c)
            v = _sayisal(sp, oku(m[1], sp))
            br = m[2] or ""
        else:
            v = float(sy)
        if v is None:
            return {"dogru": False, "neden": "Sayı olarak okunamadı."}
        if br:
            try:
                k1, d1 = birim(br)
                k2, d2 = birim(s.get("birim") or "")
            except Hata as h:
                return {"dogru": False, "neden": str(h)}
            if d1 != d2:
                return {"dogru": False, "neden": "Birim uymuyor: beklenen %s." % (s.get("birim") or "birimsiz sayı")}
            kat = k1 / k2
        tol = float(s.get("tolerans") or .01)
        y = v * kat
        iyi = abs(y - ref) <= max(abs(ref) * tol, 1e-9)
        if not iyi and sy is not None and re.match(r"^\D*-?\d{1,3}(\.\d{3})+(?![\d,])", c):      # «1.000» bin de olabilir
            y = float(re.match(r"^\D*?(-?\d{1,3}(?:\.\d{3})+)", c)[1].replace(".", "")) * kat
            iyi = abs(y - ref) <= abs(ref) * tol
        ip = ""
        if not iyi and ref:
            o = y / ref
            ip = "İşareti ters." if abs(o + 1) < tol else "%s kat farklı; birim çevirmeye bakın." % ("10" if abs(o - 10) < .1 or abs(o - .1) < .001 else "1000" if abs(o - 1000) < 10 or abs(o - .001) < 1e-5 else "3,6") if any(abs(o / q - 1) < .01 for q in (10, .1, 1000, .001, 3.6, 1 / 3.6)) else "İki katı ya da yarısı." if any(abs(o / q - 1) < .01 for q in (2, .5)) else ""
        return {"dogru": iyi, "neden": ip, "yanilgi": "" if iyi else _hangi_yanilgi(sp, s, y), "birim_yok": bool(s.get("birim")) and not br}
    if s["tur"] == "ifade":
        try:
            a = oku(re.sub(r"^\s*[a-zA-Z]('?|\([a-z]\))\s*=\s*(?!=)", "", c), sp)
        except Hata as h:
            return {"dogru": False, "okunamadi": True, "neden": str(h)}
        b = oku(s["cevap"], sp)
        a, b = (a.doit() if hasattr(a, "doit") else a), (b.doit() if hasattr(b, "doit") else b)
        if s.get("sabit_farki"):
            x = sp.Symbol(s.get("degisken") or "x")
            a, b = sp.diff(a, x), sp.diff(b, x)
        iyi = bool(_ayni(sp, a, b))
        return {"dogru": iyi, "neden": "", "yanilgi": "" if iyi else _hangi_yanilgi(sp, s, ifade=a)}
    raise Hata("Bilinmeyen soru türü.")


def calis(g, sure=SURE):
    """Ayrı süreçte koşar; takılan hesap durdurulur."""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__)], input=json.dumps(g).encode("utf-8"), capture_output=True, timeout=sure, env=env, creationflags=0x08000000 | 0x00004000 if os.name == "nt" else 0)
    except subprocess.TimeoutExpired:
        raise Hata("Hesap %d saniyede bitmedi." % sure) from None
    try:
        j = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        raise Hata("Hesap yapılamadı: %s" % (r.stderr.decode("utf-8", "replace").strip().splitlines() or ["?"])[-1][:200]) from None
    if "hata" in j:
        raise Hata(j["hata"])
    return j


if __name__ == "__main__":
    sys.path[:] = [y for y in sys.path if os.path.abspath(y or ".") != os.path.dirname(os.path.abspath(__file__))]
    try:
        c_ = _isle(json.loads(sys.stdin.buffer.read().decode("utf-8")))
    except Hata as h_:
        c_ = {"hata": str(h_)}
    except RecursionError:
        c_ = {"hata": "İfade çok karmaşık."}
    except Exception as h_:      # noqa: BLE001
        c_ = {"hata": "Hesaplanamadı (%s)." % str(h_)[:150]}
    sys.stdout.buffer.write(json.dumps(c_, ensure_ascii=False).encode("utf-8"))
