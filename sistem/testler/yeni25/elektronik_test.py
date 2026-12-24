"""Elektronik şema yazıcı: kicad-cli varsa gerçek KiCad ile açar (netlist + 8.0'dan sonra ERC)."""
import os, shutil, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program", "bilgin_ekip", "uzman", "kit"))
os.environ.setdefault("KICAD_CLI", shutil.which("kicad-cli") or "")
from elektronik_kit import sema, led_direnci, standart
hata = 0
def d(ad, ok, ek=""):
    global hata
    print("SNC", "✔" if ok else "✘", ad, ek); hata += not ok
T = tempfile.mkdtemp()
h = led_direnci(5)
d("LED direnci 5 V → 220 Ω, 13,6 mA", h["ohm"] == 220 and h["ma"] == 13.6, h)
d("standart değer yukarı yuvarlar", standart(221) == 270 and standart(4700) == 4700)
ORNEK = {
    "led": ({"BT1": ("PIL", "5 V"), "SW1": ("DUGME", "Düğme"), "R1": ("R", "220"), "D1": ("LED", "Kırmızı")}, {"+5V": "BT1.+ SW1.1", "N1": "SW1.2 R1.1", "N2": "R1.2 D1.A", "GND": "D1.K BT1.-"}),
    "555": ({"BT1": ("PIL", "9 V"), "U1": ("KUTU", "NE555", ["GND", "TRIG", "OUT", "RESET", "CTRL", "THR", "DIS", "VCC"]), "R1": ("R", "10k"), "R2": ("R", "47k"), "C1": ("CP", "10u"), "C2": ("C", "100n"), "R3": ("R", "470"), "D1": ("LED", "")},
            {"+9V": "BT1.+ U1.VCC U1.RESET R1.1", "DIS": "R1.2 R2.1 U1.DIS", "THR": "R2.2 C1.+ U1.THR U1.TRIG", "GND": "BT1.- U1.GND C1.- C2.2 D1.K", "CTRL": "U1.CTRL C2.1", "OUT": "U1.OUT R3.1", "L1": "R3.2 D1.A"}),
    "motor": ({"BT1": ("PIL", "12 V"), "M1": ("MOTOR", "12 V"), "D1": ("D", "1N4007"), "Q1": ("NMOS", "IRLZ44N"), "R1": ("R", "220"), "R2": ("R", "10k"), "J1": ("KUTU", "Arduino", ["D9", "GND", "BOS"])},
              {"+12V": "BT1.+ M1.+ D1.K", "SUR": "M1.- D1.A Q1.D", "GND": "BT1.- Q1.S R2.2 J1.GND", "G": "Q1.G R1.2 R2.1", "P9": "J1.D9 R1.1"}),
    "hepsi": ({"V1": ("PIL", "3 V"), "S1": ("ANAHTAR", "Aç/Kapa"), "L1": ("L", "10 mH"), "H1": ("LAMBA", "3 V"), "Q1": ("NPN", "BC547"), "R1": ("R", "1k")}, {"VCC": "V1.+ S1.1", "A": "S1.2 L1.1 R1.1", "B": "L1.2 H1.1", "C": "H1.2 Q1.C", "BB": "R1.2 Q1.B", "GND": "Q1.E V1.-"}),
}
for ad, (p, b) in ORNEK.items():
    try:
        s = sema(os.path.join(T, ad), p, b, ad)
        d("şema " + ad, os.path.getsize(s["dosya"]) > 3000 and (not os.environ["KICAD_CLI"] or (s["denetlendi"] and os.path.getsize(s["resim"]) > 2000)), {k: v for k, v in s.items() if k not in ("dosya", "resim")})
    except Exception as e:
        d("şema " + ad, False, repr(e)[:600])
P, B = ORNEK["led"]
for ad, p, b, ara in (("olmayan uç", P, {**B, "N1": "SW1.3 R1.1"}, "ucu yok"), ("olmayan parça", P, {**B, "N1": "SW1.2 R9.1"}, "listesinde yok"), ("olmayan tür", {**P, "R1": ("DIRENC", "1")}, B, "Türler"),
                      ("çift bağlantı", P, {**B, "X": "SW1.1 R1.2"}, "iki ayrı"), ("tek uç", P, {**B, "N1": "SW1.2"}, "Tek uçta")):
    try:
        sema(os.path.join(T, "x"), p, b); d(ad + " yakalanır", False)
    except ValueError as e:
        d(ad + " yakalanır", ara in str(e), str(e)[:90])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
