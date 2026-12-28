"""2.7.6: etiketli makine çizimi — becerideki örnek AYNEN çalışır, kopuk parça ve taşma bulunur, etiketler ve çizgiler çakışmaz."""
import os, re, sys, tempfile, xml.dom.minidom as X
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip/program"; sys.path[:0] = [str(R), str(R / "bilgin_ekip/uzman/kit")]; os.chdir(tempfile.mkdtemp()); os.environ.setdefault("BILGIN_EKIP_KOK", os.getcwd())
from cizim_kit import Cizim; from bilgin_ekip import beceri
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
b = [x for x in re.findall(r"```python\n(.*?)```", (R / "bilgin_ekip/yetenekler/sema-cizme/SKILL.md").read_text("utf-8"), re.S)][0]; g = {}; exec(b, g); s = Path("sema.svg").read_text("utf-8"); X.parseString(s); d("becerideki örnek çalışır, sorunsuz", "resim" in g["c"].kaydet("sema.svg") and g["c"].kaydet("sema.svg")["sorun"] == [], g["c"].kaydet("sema.svg"))
def etiketler(s): return [(float(x), float(y), a) for x, y, a in re.findall(r'<text x="([\d.]+)" y="([\d.]+)" class="[ab]" text-anchor="(\w+)"', s)]
def kesisme(s):
    l = [[float(v) for v in re.findall(r"-?[\d.]+", x)] for x in re.findall(r'<path d="(M[^"]+)" fill="none" stroke="#33475f"', s)]; f = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); n = 0
    for i, p in enumerate(l):
        for q in l[i + 1:]: a, b, c, e = p[2:4], p[4:6], q[2:4], q[4:6]; n += f(a, b, c) * f(a, b, e) < 0 and f(c, e, a) * f(c, e, b) < 0
    return n
y = sorted((q, a) for _, q, a in etiketler(s)); d("yazılar üst üste binmez", all(b[0] - a[0] >= 14 for a, b in zip(sorted(q for q, a in y if a == "end"), sorted(q for q, a in y if a == "end")[1:]) for a, b in [((a,), (b,))])); d("etiket çizgileri kesişmez", kesisme(s) == 0, kesisme(s))
c = Cizim("Kopuk", 600, 400); c.kutu("a", 20, 20, 100, 100); c.kutu("b", 110, 60, 80, 60); c.kutu("mil", 400, 200, 20, 100); c.kutu("tasan", 580, 10, 60, 30); c.etiket("a", "A"); r = c.kaydet("k.svg"); d("kopuk ve taşan parça söylenir", any("mil" in x and "değmiyor" in x for x in r["sorun"]) and any("tasan" in x and "taşıyor" in x for x in r["sorun"]), r)
for ad, f in (("olmayan parça", lambda: c.etiket("yok", "x")), ("olmayan renk", lambda: c.kutu("z", 0, 0, 9, 9, renk="mor")), ("aynı ad", lambda: c.kutu("a", 0, 0, 9, 9))):
    try: f(); d(ad, False)
    except ValueError as h: d(ad + " açıkça söylenir", len(str(h)) > 25)
c = Cizim("Çok etiket", 700, 620)
for i in range(8): c.kutu("p%d" % i, 40 + 70 * i, 300, 72, 40); c.etiket("p%d" % i, "Uzunca adı olan parça %d" % i, "bu parçanın iki satıra taşacak kadar uzun açıklaması burada")
r = c.kaydet("c.svg"); s = Path("c.svg").read_text("utf-8"); d("8 uzun etiket sığar, kesişmez", not r["sorun"] and kesisme(s) == 0 and min(q for _, q, _ in etiketler(s)) > 40, (r, kesisme(s)))
for m, k in (("Spiral hamur yoğurma makinesinin nasıl çalıştığını gösteren sade, etiketli bir şema çiz", True), ("Kombinin içinde ne var, kesitini çiz", True), ("Haftalık un hesabını yap", False)): d("beceri: " + m[:40], ("sema-cizme" in beceri.sec(m)) == k, beceri.sec(m))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
