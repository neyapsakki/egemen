"""2.6.0: baskı devre kartı (kart_kit) + şema türleri + becerideki örneklerin AYNEN çalışması. KICAD_CLI: KiCad 8+ (kural denetimi)."""
import os, random, re, shutil, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip/program/bilgin_ekip"; sys.path.insert(0, str(R / "uzman/kit")); os.environ.setdefault("KICAD_CLI", shutil.which("kicad-cli") or "")
os.chdir(tempfile.mkdtemp()); import elektronik_kit as EK; from kart_kit import kart, _ayak
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
s = (R / "yetenekler/elektronik-devre/SKILL.md").read_text("utf-8"); bl = re.findall(r"```python\n(.*?)```", s, re.S); print("SNC", len(bl), "örnek")
if not (os.environ.get("NGSPICE") or shutil.which("ngspice")): EK.benzet = lambda n, sure=0: {"fc": 1000.0, "v(b)": 6.0}; print("SNC NOT ngspice yok; benzetim taklit")
sonuc = {}; z = EK.zaman555(30); d("555 ve regülatör hesabı", abs(z["saniye"] - 30) < 1 and EK.regulator_isi(24, 5, 1)["isi_W"] == 19 and EK.regulator_isi(24, 5, 1)["sogutucu_gerek"] and not EK.regulator_isi(9, 5, .1)["sogutucu_gerek"], z)
for i, b in enumerate(bl):
    g = {}; t = time.time()
    if "parcalar, baglar" in b: b = "parcalar={'J1':('PIL','5 V'),'SW1':('DUGME',''),'R1':('R','220'),'D1':('LED','')}\nbaglar={'+5V':'J1.+ SW1.1','N1':'SW1.2 R1.1','N2':'R1.2 D1.A','GND':'D1.K J1.-'}\n" + b
    try: exec(b, g); d("becerideki örnek %d (%.1f sn)" % (i + 1, time.time() - t), True)
    except Exception as h: d("becerideki örnek %d" % (i + 1), False, repr(h))
    sonuc.update(g)
o = kart("e.kicad_pcb", sonuc["P"], sonuc["B"], kalin={"COM": 1.5}); print("SNC", {k: v for k, v in o.items() if k != "malzeme"}); d("eşikli röle kartı temiz, üretim dosyası ve resmi var", o["kural"] == "temiz" and os.path.getsize(o["gerber"]) > 3000 and os.path.getsize(o["resim"]) > 5000, o)
m = open("e.kicad_pcb", encoding="utf-8").read(); d("yollar çizili, vida delikleri var", m.count("(segment") > 20 and m.count("np_thru_hole") == 4)
iyi = 0; N = int(os.environ.get("KART_N", 16)); en = 0
for k in range(N):
    r = random.Random(500 + k); P = {"J1": ("PIL", "")}; T = ["R", "R", "C", "CP", "LED", "D", "NPN", "POT", "DUGME", "ZIL", "NTC", "ROLE", "NMOS", "KLEMENS"]
    for i in range(r.randint(4, 12)): t = r.choice(T); P["%s%d" % (t[0] + t[-1], i)] = (t, "")
    if k % 3 == 0: P["U1"] = ("KUTU", "X", ["P%d" % i for i in range(r.choice((8, 14, 5)))])
    U = [a + "." + u for a in P for u in dict.fromkeys(x[0] for x in _ayak(P[a])[0])]; r.shuffle(U); B = {}
    while U:
        n = min(len(U), r.choice([2, 2, 3, 4])); n += len(U) - n == 1; B["N%d" % len(B)] = " ".join(U[:n]); U = U[n:]
    t = time.time()
    try: iyi += kart("r.kicad_pcb", P, B)["kural"] == "temiz"
    except ValueError as h: print("SNC NOT", k, len(P), len(B), str(h)[:300])
    en = max(en, time.time() - t)
d("rastgele %d kartın %d'i temiz, en uzunu %.0f sn" % (N, iyi, en), iyi >= N - 1)
for ad, p, b, by, ara in (("sığmayan", sonuc["P"], sonuc["B"], (20, 15), "sığmaz"), ("olmayan uç", {"A": ("R", ""), "B": ("R", "")}, {"x": "A.1 B.9"}, None, "ucu yok"), ("olmayan tür", {"A": ("FIRIN", "")}, {}, None, "türü yok")):
    try: kart("x.kicad_pcb", p, b, by); d(ad, False, "hata vermedi")
    except ValueError as h: d(ad + " açıkça söylenir", ara in str(h), h)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
