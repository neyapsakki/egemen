import sys, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); from depo import kesin as K
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else ek)
H = lambda s: K.calis({"islem": "hesapla", "ifade": s})
for s, b in (("integrate(sin(x)^2,(x,0,pi))", "pi/2"), ("diff(x³·ln(x),x)", "3*x^2*log(x) + x^2"), ("solve(x²-5x+6=0" .replace("=0", "") + ",x)", "[2, 3]"), ("limit(sin(x)/x,x,0)", "1"), ("det([[1,2],[3,4]])", "-2"), ("2x + 3(x+1)", "5*x + 3"), ("√(16) + √9", "7"), ("summation(1/n^2,(n,1,oo))", "pi^2/6"), ("inv([[2,0],[0,4]])", "Matrix([[1/2, 0], [0, 1/4]])"), ("dsolve(diff(y(x),x)-y(x), y(x))", "Eq(y(x), C1*exp(x))"), ("factorint(360)", "2: 3, 3: 2, 5: 1"), ("expand((a+b)^2)", "a^2 + 2*a*b + b^2"), ("series(exp(x),x,0,4)", "1 + x + x^2/2 + x^3/6 + O(x^4)")):
    try: r = H(s)["yazi"]
    except K.Hata as h: r = "HATA " + str(h)
    d(s, r == b, r)
for s in ("__import__('os').system('echo x')", "().__class__", "open('/etc/passwd')", "x.__class__", "exec(1)", "Matrix([1]).__init__", "lambda x: x", "[i for i in x]", "9**9**9**9", "factorial(10^9)", "10**99999", "'a'*3", "globals()", "x.subs.__self__", "f\"{1}\"", "a"*3000):
    t = time.time()
    try: r = H(s); d("reddedilir: " + s[:40], False, r)
    except K.Hata as h: d("reddedilir: " + s[:40], time.time() - t < 6, (time.time() - t, h))
def N(tur, cevap, og, **k): return K.calis({"islem": "notla", "soru": dict(k, tur=tur, cevap=cevap), "cevap": og})
for tur, c, og, bek, k in (("sayi", "9.81*2", "19,62", 1, {}), ("sayi", "20", "72 km/sa", 1, {"birim": "m/s"}), ("sayi", "20", "20", 1, {"birim": "m/s"}), ("sayi", "20", "20 kg", 0, {"birim": "m/s"}), ("sayi", "1000", "1.000", 1, {}), ("sayi", "1250.5", "1.250,50", 1, {}), ("sayi", "3e8", "3*10^8 m/s", 1, {"birim": "m/s"}), ("sayi", "pi/4", "pi/4", 1, {}), ("sayi", "0.5", "1/2", 1, {}), ("sayi", "20", "-20", 0, {}), ("sayi", "sqrt(2)", "√2", 1, {}), ("sayi", "50", "50 N", 1, {"birim": "kg*m/s^2"}), ("sayi", "1.5", "1500 mA", 1, {"birim": "A"}), ("sayi", "10", "9,95", 1, {}), ("sayi", "10", "9,5", 0, {}),
        ("ifade", "2*x*cos(x**2)", "2x cos(x^2)", 1, {}), ("ifade", "2*x*cos(x**2)", "y' = 2x·cos(x²)", 1, {}), ("ifade", "sin(x)**2", "1-cos(x)^2", 1, {}), ("ifade", "x**3/3", "x^3/3 + C", 1, {"sabit_farki": True}), ("ifade", "x**3/3", "x^3/3 + 7", 1, {"sabit_farki": True}), ("ifade", "x**3/3", "x^2/3", 0, {"sabit_farki": True}), ("ifade", "(x+1)**2", "x^2+2x+1", 1, {}), ("ifade", "(x+1)**2", "x^2+1", 0, {}), ("ifade", "[2,3]", "[3, 2]", 1, {}), ("ifade", "x+1", "bilmiyorum", 0, {}), ("ifade", "exp(2*x)", "e^(2x)", 1, {}), ("secim", "", "2", 1, {"dogru": 2})):
    try: r = N(tur, c, og, **k)
    except K.Hata as h: r = {"dogru": None, "neden": "HATA %s" % h}
    d("%s ref=%s öğrenci=%s → %s" % (tur, c, og, "doğru" if bek else "yanlış"), r["dogru"] is bool(bek), r)
d("ters işaret ipucu", "ters" in N("sayi", "20", "-20")["neden"]); d("1000 kat ipucu", "1000" in N("sayi", "2", "2000")["neden"], N("sayi", "2", "2000"))
c = K.calis({"islem": "cizim", "ifade": "a*sin(b*x)", "deger": {"a": 2, "b": 3}, "bas": -3, "bit": 3}); d("grafik noktaları", len(c["nokta"]) == 401 and max(p[1] for p in c["nokta"]) > 1.99); c = K.calis({"islem": "cizim", "ifade": "1/x", "bas": -1, "bit": 1}); d("tanımsız nokta boş bırakılır", c["nokta"][200][1] is None)
t = time.time()
try: K.calis({"islem": "hesapla", "ifade": "integrate(exp(sin(x)*x^x*log(x^3+cos(x^x))),x)"}, 5); d("takılan hesap", True)
except K.Hata as h: d("takılan hesap durdurulur", time.time() - t < 7, h)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
