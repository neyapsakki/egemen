"""1.0.49: aynı sözler telefonda da bilgisayardaki gibi mi anlaşılıyor (Android'in düzenli ifadesi «İ/i», «I/ı»da ayrılıyordu). Döküm /tmp/sonuc/parite.txt; karşılaştırma bilgisayarda. /tmp/deneme.apk"""
p_ = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "indir_ortak.py"); __file__ = p_; exec(compile(open(p_, encoding="utf-8").read(), p_, "exec"))
import glob
def sozler():
    s = set()
    for f in glob.glob(next(k for k in (os.path.abspath(os.path.join(os.path.dirname(p_), "../..")), os.path.abspath(os.path.join(os.path.dirname(p_), "../../..")), os.getcwd(), os.environ.get("GITHUB_WORKSPACE", "")) if os.path.isdir(k + "/android/ekran-deneme")) + "/android/ekran-deneme/app/src/test/java/*.kt"):
        for x in re.findall(r'"((?:\\.|[^"\\$])*)"', open(f, encoding="utf-8").read()):
            if " " in x and 5 < len(x) < 140 and x[0].isalpha() and "\\" not in x: s.add(x); s.add(x[0].replace("i", "İ").replace("ı", "I").upper() + x[1:])
    return sorted(s)
try:
    kurulum(); l = sozler(); open("/tmp/sozler.txt", "w", encoding="utf-8").write("\n".join(l) + "\n"); adb("push", "/tmp/sozler.txt", "/data/local/tmp/sozler.txt"); sh("chmod 644 /data/local/tmp/sozler.txt; run-as %s sh -c 'rm -f files/sozler.out; cat /data/local/tmp/sozler.txt > files/sozler.txt'" % PK); b = time.time(); yay("--es sozdok 1")
    while time.time() - b < 400 and "sozler.out" not in sh("run-as %s ls files" % PK): time.sleep(3)
    sn_ = time.time() - b; y = sh("run-as %s cat files/sozler.out" % PK); open(O + "/parite.txt", "w", encoding="utf-8").write(y); c = dict(x.split(" → ", 1) for x in y.splitlines() if " → " in x); print("SNC not: %d söz, %.0f sn, söz başına %.0f ms" % (len(c), sn_, 1000 * sn_ / max(1, len(c))), flush=True); d("bütün sözler döküldü", len(c) >= len(l) - 3, (len(c), len(l))); d("çözerken hata yok", not any(v.startswith("HATA") for v in c.values()), [k + v for k, v in c.items() if v.startswith("HATA")][:5])
    ters = [(k, c[k][:80], c[k2][:80]) for k in c for k2 in [k[0].lower().replace("i̇", "i") + k[1:]] if k[0] == "İ" and k2 in c and c[k].lower() != c[k2].lower()]; print("SNC not: büyük / küçük farkı", len(ters), ters[:8], flush=True)
except Exception: d("beklenmedik", False, traceback.format_exc()[-380:])
bitir_()
