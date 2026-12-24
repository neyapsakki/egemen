"""2.6.0: hazır makine / otomotiv parçaları (makine_kit) + becerideki örneklerin AYNEN çalışması. build123d ortamında koşar."""
import math, os, re, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip/program/bilgin_ekip"; sys.path.insert(0, str(R / "uzman/kit")); os.chdir(tempfile.mkdtemp())
from build123d import Axis, Pos, Rot; from makine_kit import *; from mekanik_kit import *; import makine_kit as MK
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
s = (R / "yetenekler/makine-tasarimi/SKILL.md").read_text("utf-8")
for i, b in enumerate(re.findall(r"```python\n(.*?)```", s, re.S)):
    t = time.time()
    try: exec(b, {}); d("becerideki örnek %d (%.1f sn)" % (i + 1, time.time() - t), True)
    except Exception as h: d("becerideki örnek %d" % (i + 1), False, repr(h))
for c in re.findall(r"`(\w+\([^`]*\))`", s.split("| İş |")[1].split("Hazırı olmayan")[0]): d("tablodaki işlev var: " + c[:30], hasattr(MK, c.split("(")[0]))
def yakin(a, b, y=1): return abs(a - b) <= abs(b) * y / 100
for z1, z2, m in ((12, 30, 1), (15, 45, 2), (17, 51, 1.5), (18, 37, 2.5), (20, 20, 3), (23, 64, 1)):
    k, b, a = disli_cifti(z1, z2, m, 8); d("dişli %d/%d m%g: ara %g, temas yakın" % (z1, z2, m, a), a == m * (z1 + z2) / 2 and k.is_valid and b.is_valid)
    r = max(math.hypot(v.X, v.Y) for v in k.vertices()); d("  dış çap m(z+2)", yakin(2 * r, m * (z1 + 2), .2), 2 * r)
k, b, a = disli_cifti(15, 45, 2, 10); ar = cakisma(k, Pos(a - .8, 0, 0) * Rot(0, 0, 180 + 180 / 45) * b); d("eksen 0,8 mm yaklaşınca çakışma YAKALANIR", ar > 1, ar)
for ad, p, k in (("piston", piston(80, pim=20), (79.95, 79.95, 68)), ("biyel", biyel(130, 20, 45), None), ("krank", krank(), None), ("fren diski", fren_diski(), (280, 280, None)), ("mil", mil([(20, 30), (25, 60), (20, 30)], kama=(1, 8, 4, 30)), (25, 25, 120)), ("kasnak", kasnak(100, 2, 24, kama=8), None), ("kaplin", kaplin(30, 40, 8, 10), None), ("piston 50", piston(50, pim=13), None), ("piston 110", piston(110, pim=30), None), ("biyel 200", biyel(200, 30, 60, 28), None), ("disk 330", fren_diski(330, 28, 70, 5, 114.3), None)):
    t = time.time(); b = p.bounding_box().size; kl = len(p.solids()); d("%s: tek katı, geçerli, ölçüsü doğru" % ad, p.is_valid and kl == 1 and (not k or all(y is None or abs(x - y) < .02 for x, y in zip((b.X, b.Y, b.Z), k))), (p.is_valid, kl, b))
for no in RULMAN: x = rulman(no).bounding_box().size; assert abs(x.X - RULMAN[no][1]) < .01 and abs(x.Z - RULMAN[no][2]) < .01, no
d("%d rulmanın ölçüsü" % len(RULMAN), True); d("piston + biyel birleşir (pim ekseninde çakışma yok)", cakisma(Rot(0, 0, 0) * piston(80, pim=20), Pos(0, 0, 68 * .42) * Rot(0, -90, 0) * Pos(-130, 0, -10) * biyel(130, 20, 45)) < 2000)
h = disli_hesap(15, 45, 2, 10, 1500, .75); d("dişli hesabı", h["oran"] == 3 and yakin(h["giris_tork_Nm"], 4.775) and yakin(h["dis_kuvveti_N"], 318.3) and yakin(h["dis_dibi_MPa"], 318.3 * (6 + 2.356) / 6 / (10 * 2 * (.484 - 2.87 / 15)), 1), h)
e = elektrik_motoru(12, 60, 3000, reduktor=10); d("elektrik motoru", yakin(e["tork_Nm"], .191) and e["akim_A"] == 6.25 and e["cikis_devir"] == 300, e); d("motor hacmi", yakin(motor_olcu(80, 86)["silindir_cc"], 432.3)); d("M8 8.8", yakin(civata(8)["sikma_torku_Nm"], 22.5, 2), civata(8)); d("6204 ömrü", rulman_omru(6204, 1500, 1500) == 8100)
b = biyel_hesap(130, 20, 40, 5000); d("biyel güvenliği makul", b["akma_guvenligi"] > 20 and b["burkulma_guvenligi"] > 20, b); d("ince uzun kol burkulur", biyel_hesap(600, 6, 8, 5000)["burkulma_guvenligi"] < 1, biyel_hesap(600, 6, 8, 5000))
y = kayis(1400, 350, 80, 500, 1.5); d("kayış ve araç hızı", y["buyuk_kasnak_mm"] == 320 and y["kayis_boyu_mm"] == 1657 and arac_hizi(3000, 1.43, 3.94, 1.93) == 61.7, y)
teknik_resim(piston(80), "p.svg", "Piston", "alüminyum"); v = open("p.svg", encoding="utf-8").read(); d("teknik resim: dört görünüş ve ölçü", all(x in v for x in ("Önden", "Üstten", "Yandan", "Genel", "79,95", "68")) and v.count("<polyline") > 30)
try: disli(6, 2, 10); d("az dişli reddedilir", False)
except ValueError as h: d("az dişli reddedilir", "En az 9" in str(h))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
