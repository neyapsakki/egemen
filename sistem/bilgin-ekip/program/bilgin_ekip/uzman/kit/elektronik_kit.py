"""Elektronik kolaylıkları: devreyi ngspice ile gerçekten benzetir, ölçülen değerleri sayı olarak verir."""
import os
import re
import subprocess
import tempfile


def benzet(devre, sure=120):
    """devre: ngspice netlist'i (ilk satır başlık). Döner: {ölçüm adı: değer}. Hata varsa ValueError."""
    e = os.environ.get("NGSPICE") or "ngspice"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        p = os.path.join(t, "d.cir")
        if not re.search(r"(?im)^\s*\.?save\b", devre):      # yeni ngspice .meas'in istediğini kendiliğinden saklamıyor: «no data saved»
            devre = re.sub(r"(?im)^\s*\.end\s*$", ".save all\n.end", devre.rstrip() + "\n", count=1)
        open(p, "w", encoding="utf-8").write(devre)
        r = subprocess.run([e, "-b", p], capture_output=True, timeout=sure, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0)
    o = (r.stdout + b"\n" + r.stderr).decode("utf-8", "replace")
    h = [x for x in re.findall(r"(?im)^.*(?:error|failed|singular matrix).*$", o) if not re.search(r"(?i)no error", x)]
    if h:
        raise ValueError("ngspice: " + " | ".join(h[:4]))
    return {k.lower(): float(v) for k, v in re.findall(r"(?m)^\s*([A-Za-z_][\w()#.]*)\s*=\s*([-+]?\d[\d.]*(?:[eE][-+]?\d+)?)", o)}


def yakin(olculen, beklenen, yuzde=5):
    return abs(olculen - beklenen) <= abs(beklenen) * yuzde / 100


E12 = (1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2)


def standart(ohm, yukari=True):
    """En yakın standart (E12) değer; yukari=True → aşağı düşmez (akım sınırlamada güvenli yön)."""
    l = sorted(b * 10 ** k for k in range(-1, 7) for b in E12)
    return round(next((x for x in l if x >= ohm * 0.999), l[-1]) if yukari else min(l, key=lambda x: abs(x - ohm)), 3)


def led_direnci(kaynak_v, led_v=2.0, ma=15):
    """LED için seri direnç: {"hesap","ohm","ma","watt"} (ohm: satılan değer)."""
    if kaynak_v <= led_v:
        raise ValueError("Kaynak gerilimi (%s V) LED geriliminden (%s V) büyük olmalı." % (kaynak_v, led_v))
    h = (kaynak_v - led_v) / (ma / 1000)
    r = standart(h)
    i = (kaynak_v - led_v) / r
    return {"hesap": round(h, 1), "ohm": r, "ma": round(i * 1000, 1), "watt": round(i * i * r, 3)}


def zaman555(saniye):
    """555 tek atım (bir kez süre tut) devresi: {"ohm","mikrofarad","saniye"}; t = 1,1·R·C. R 10k-1M arasında kalır, C satılan değerdir."""
    l = [(abs(1.1 * r * c * 1e-6 - saniye) / saniye, c, r) for c in (.01, .1, 1, 10, 22, 47, 100, 220, 470, 1000) for r in [standart(saniye / (1.1 * c * 1e-6), False)] if 1e4 <= r <= 1e6]
    if l:
        _, c, r = min(l, key=lambda x: (x[0] > .03, x[1], x[0]) if min(l)[0] <= .03 else x)      # %3 içinde tutanların en küçük kondansatörlüsü
        return {"ohm": r, "mikrofarad": c, "saniye": round(1.1 * r * c * 1e-6, 2)}
    raise ValueError("555 ile %g saniye uygun değil (0,0001 ile 1000 saniye arası; uzun süreler için mikrodenetleyici kullan)." % saniye)


def regulator_isi(giris_v, cikis_v, amper, ortam=25, isi_direnci=65):
    """Doğrusal regülatörün (7805, LM317) ısınması: {"isi_W","verim_%","sicaklik_C","sogutucu_gerek","en_buyuk_isi_direnci"}. isi_direnci: soğutucusuz TO-220 ≈ 65 °C/W."""
    p = (giris_v - cikis_v) * amper
    t = ortam + p * isi_direnci
    return {"isi_W": round(p, 2), "verim_%": round(100 * cikis_v / giris_v), "sicaklik_C": round(t), "sogutucu_gerek": t > 100, "en_buyuk_isi_direnci": round((100 - ortam) / p, 1) if p else None}


def _cz(*n, dolu="none"):
    return "(polyline (pts %s) (stroke (width 0.254) (type default)) (fill (type %s)))" % (" ".join("(xy %g %g)" % x for x in n), dolu)


def _da(r, x=0, y=0):
    return "(circle (center %g %g) (radius %g) (stroke (width 0.254) (type default)) (fill (type none)))" % (x, y, r)


def _dk(a, b, c, d):
    return "(rectangle (start %g %g) (end %g %g) (stroke (width 0.254) (type default)) (fill (type background)))" % (a, b, c, d)


_OK = [_cz((1.8, 0.4), (3.3, 1.6)), _cz((2.5, 1.6), (3.3, 1.6), (3.1, 0.8)), _cz((1.8, -0.9), (3.3, 0.3)), _cz((2.5, 0.3), (3.3, 0.3), (3.1, -0.5))]
_DIYOT = [_cz((-1.4, 1.1), (1.4, 1.1), (0, -1.1), (-1.4, 1.1), dolu="outline"), _cz((-1.4, -1.1), (1.4, -1.1)), _cz((0, 2.54), (0, 1.1)), _cz((0, -2.54), (0, -1.1))]
# tür: (ref harfi, [(uç adı, x, y, açı)], çizim) — y yukarı doğru; iki uçlularda ilk uç üstte
_TUR = {
    "R": ("R", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_dk(-1.016, 2.54, 1.016, -2.54)]),
    "C": ("C", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_cz((-2, 0.6), (2, 0.6)), _cz((-2, -0.6), (2, -0.6)), _cz((0, 2.54), (0, 0.6)), _cz((0, -2.54), (0, -0.6))]),
    "CP": ("C", [("+", 0, 5.08, 270), ("-", 0, -5.08, 90)], [_dk(-2, 1, 2, 0.5), _cz((-2, -0.6), (2, -0.6)), _cz((0, 2.54), (0, 1)), _cz((0, -2.54), (0, -0.6)), _cz((-2.2, 2), (-1.2, 2)), _cz((-1.7, 2.5), (-1.7, 1.5))]),
    "L": ("L", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], ["(arc (start 0 %g) (mid 0.635 %g) (end 0 %g) (stroke (width 0.254) (type default)) (fill (type none)))" % (a, a + 0.635, a + 1.27) for a in (-2.54, -1.27, 0, 1.27)]),
    "D": ("D", [("A", 0, 5.08, 270), ("K", 0, -5.08, 90)], _DIYOT),
    "LED": ("D", [("A", 0, 5.08, 270), ("K", 0, -5.08, 90)], _DIYOT + _OK),
    "PIL": ("BT", [("+", 0, 5.08, 270), ("-", 0, -5.08, 90)], [_cz((-2.2, 1), (2.2, 1)), _dk(-1.1, 0.3, 1.1, 0), _cz((-2.2, -0.7), (2.2, -0.7)), _dk(-1.1, -1.4, 1.1, -1.7), _cz((0, 2.54), (0, 1)), _cz((0, -2.54), (0, -1.7)), _cz((-2.4, 2.2), (-1.4, 2.2)), _cz((-1.9, 2.7), (-1.9, 1.7))]),
    "DUGME": ("SW", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_da(0.4, 0, 2), _da(0.4, 0, -2), _cz((-1, 2.4), (-1, -2.4)), _cz((-1, 0), (-2.4, 0)), _cz((-2.4, 1), (-2.4, -1))]),
    "ANAHTAR": ("SW", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_da(0.4, 0, 2), _da(0.4, 0, -2), _cz((0, -1.6), (-1.7, 1.8))]),
    "LAMBA": ("LA", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_da(2.54), _cz((-1.8, 1.8), (1.8, -1.8)), _cz((-1.8, -1.8), (1.8, 1.8))]),
    "MOTOR": ("M", [("+", 0, 5.08, 270), ("-", 0, -5.08, 90)], [_da(2.54), _cz((-1.2, -1.2), (-1.2, 1.2), (0, -0.2), (1.2, 1.2), (1.2, -1.2))]),
    "NPN": ("Q", [("B", -5.08, 0, 0), ("C", 2.54, 5.08, 270), ("E", 2.54, -5.08, 90)], [_da(2.9, 1.2, 0), _cz((-2.54, 0), (0.4, 0)), _cz((0.4, 1.8), (0.4, -1.8)), _cz((0.4, 0.6), (2.54, 2.54)), _cz((0.4, -0.6), (2.54, -2.54)), _cz((1.3, -2.1), (2.1, -2.15), (1.9, -1.3), dolu="outline")]),
    "NMOS": ("Q", [("G", -5.08, 0, 0), ("D", 2.54, 5.08, 270), ("S", 2.54, -5.08, 90)], [_da(2.9, 1.2, 0), _cz((-2.54, 0), (0.1, 0)), _cz((0.1, 1.8), (0.1, -1.8)), _cz((0.7, 1.9), (0.7, -1.9)), _cz((0.7, 1.4), (2.54, 1.4), (2.54, 2.54)), _cz((0.7, -1.4), (2.54, -1.4), (2.54, -2.54)), _cz((0.7, 0), (2.54, 0), (2.54, -1.4)), _cz((1.9, 0.5), (0.9, 0), (1.9, -0.5), dolu="outline")]),
    "NTC": ("RT", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_dk(-1.016, 2.54, 1.016, -2.54), _cz((-2.4, -2.2), (-1.6, -2.2), (1.8, 2.4))]),
    "LDR": ("R", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_dk(-1.016, 2.54, 1.016, -2.54), _cz((-3.6, 2.6), (-1.6, 0.8)), _cz((-3.6, 1.2), (-1.6, -0.6))]),
    "SIGORTA": ("F", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_dk(-0.9, 2.54, 0.9, -2.54), _cz((0, 2.54), (0, -2.54))]),
    "ZENER": ("D", [("A", 0, 5.08, 270), ("K", 0, -5.08, 90)], _DIYOT + [_cz((-1.4, -1.1), (-1.8, -0.6)), _cz((1.4, -1.1), (1.8, -1.6))]),
    "ZIL": ("BZ", [("+", 0, 5.08, 270), ("-", 0, -5.08, 90)], [_da(2.54), _cz((-0.9, 0.7), (0, 0.7), (0.9, 1.5), (0.9, -1.5), (0, -0.7), (-0.9, -0.7), (-0.9, 0.7))]),
    "KLEMENS": ("J", [("1", 0, 5.08, 270), ("2", 0, -5.08, 90)], [_dk(-1.5, 2.54, 1.5, -2.54), _da(0.6, 0, 1.3), _da(0.6, 0, -1.3)]),
    "PNP": ("Q", [("B", -5.08, 0, 0), ("E", 2.54, 5.08, 270), ("C", 2.54, -5.08, 90)], [_da(2.9, 1.2, 0), _cz((-2.54, 0), (0.4, 0)), _cz((0.4, 1.8), (0.4, -1.8)), _cz((0.4, 0.6), (2.54, 2.54)), _cz((0.4, -0.6), (2.54, -2.54)), _cz((0.7, 0.9), (1.7, 1.2), (1.1, 1.9), (0.7, 0.9), dolu="outline")]),
    "POT": ("RV", [("1", 2.54, 5.08, 270), ("W", -5.08, 0, 0), ("2", 2.54, -5.08, 90)], [_dk(1.524, 2.54, 3.556, -2.54), _cz((-2.54, 0), (1.4, 0)), _cz((0.5, 0.6), (1.45, 0), (0.5, -0.6), (0.5, 0.6), dolu="outline")]),
    "ROLE": ("K", [("A1", -5.08, 10.16, 270), ("A2", -5.08, -10.16, 90), ("NC", 2.54, 10.16, 270), ("NO", 7.62, 10.16, 270), ("COM", 5.08, -10.16, 90)],
             [_dk(-7.6, 2.54, -2.56, -2.54), _cz((-5.08, 7.62), (-5.08, 2.54)), _cz((-5.08, -2.54), (-5.08, -7.62)), _cz((-7.6, -2.54), (-2.56, 2.54)), _cz((-2.5, 0), (3.6, 0)), _cz((5.08, -7.62), (5.08, -3), (2.9, 4)), _cz((2.54, 7.62), (2.54, 4)), _cz((7.62, 7.62), (7.62, 4)), _da(0.4, 5.08, -3)]),
}


def _kutu(uclar):
    """Tümleşik / modül: ilk yarı solda (yukarıdan aşağı), kalan sağda (aşağıdan yukarı) — gerçek kılıf dizilişi."""
    n = (len(uclar) + 1) // 2
    h, g = (n - 1) * 1.27, max(6, -(-max(len(x) for x in uclar) // 2) * 2 + 4) * 1.27
    p = [(u, -g - 2.54, h - i * 2.54, 0) for i, u in enumerate(uclar[:n])]
    sag = uclar[n:]
    p += [(u, g + 2.54, h - (len(sag) - 1 - i) * 2.54, 180) for i, u in enumerate(sag)]
    return "U", p, [_dk(-g, h + 2.54, g, -h - 2.54)]


def sema(yol, parcalar, baglar, baslik="", resim=True):
    """KiCad şeması yazar (.kicad_sch), açıp bağlantılarını denetler, yanına .svg resmini koyar.
    parcalar: {"BT1": ("PIL", "5 V"), "R1": ("R", "220"), "U1": ("KUTU", "NE555", ["GND", "TRIG", …uç sırasıyla])}
    baglar:   {"+5V": "BT1.+ SW1.1", "GND": "BT1.- D1.K"}   (uç: parça.uçadı)
    türler: R C CP L D LED ZENER PIL DUGME ANAHTAR LAMBA MOTOR ZIL SIGORTA KLEMENS NTC LDR · NPN PNP (B C E) NMOS (G D S) · POT (1 W 2) · ROLE (A1 A2 COM NO NC) · KUTU"""
    import json
    import uuid
    kok, k = str(uuid.uuid4()), {}
    for ref, t in parcalar.items():
        if t[0] == "KUTU" and len(t) < 3:
            raise ValueError("%s: KUTU için uç adları listesi gerekli" % ref)
        if t[0] != "KUTU" and t[0] not in _TUR:
            raise ValueError("%s: tür «%s» yok. Türler: %s KUTU" % (ref, t[0], " ".join(_TUR)))
        k[ref] = _kutu(list(t[2])) if t[0] == "KUTU" else _TUR[t[0]]
    ag, uc = {}, {}
    for ad, l in baglar.items():
        for u in l.split() if isinstance(l, str) else l:
            r, _, p = u.partition(".")
            if r not in k:
                raise ValueError("«%s» bağlantısındaki %s parça listesinde yok" % (ad, r))
            if p not in [x[0] for x in k[r][1]]:
                raise ValueError("%s parçasının «%s» ucu yok; uçları: %s" % (r, p, " ".join(x[0] for x in k[r][1])))
            if u in uc:
                raise ValueError("%s iki ayrı bağlantıda: %s ve %s" % (u, uc[u], ad))
            uc[u] = ad
            ag.setdefault(ad, []).append(u)
    tek = [a for a, l in ag.items() if len(l) < 2]
    if tek:
        raise ValueError("Tek uçta kalan bağlantı: " + ", ".join(tek))

    def diger(u):
        r, _, p = u.partition(".")
        return r + "." + next(x[0] for x in k[r][1] if x[0] != p)
    iki = [r for r in k if len(k[r][1]) == 2 and parcalar[r][0] != "KUTU" and all("%s.%s" % (r, x[0]) in uc for x in k[r][1])]
    eksi = [a for a in ag if re.fullmatch(r"(?i)gnd|vss|0v?|-|eksi|toprak|vee", a)]
    kalan, sutun = list(iki), []
    while kalan:            # zincirler: iki uçlu bir bağlantıyla birbirini izleyen parçalar aynı sütunda
        bas = next((r for r in kalan if any(re.match(r"(?i)\+|v(cc|dd|in)|art[ıi]", uc["%s.%s" % (r, p[0])]) for p in k[r][1])), kalan[0])
        us = next(("%s.%s" % (bas, p[0]) for p in k[bas][1] if re.match(r"(?i)\+|v(cc|dd|in)|art[ıi]", uc["%s.%s" % (bas, p[0])])), "%s.%s" % (bas, k[bas][1][0][0]))
        if uc[us] in eksi:
            us = diger(us)
        s = []
        while us:
            r = us.split(".")[0]
            s.append((r, us))
            kalan.remove(r)
            a = ag[uc[diger(us)]]
            o = next((x for x in a if x != diger(us)), None)
            us = o if len(a) == 2 and o and o.split(".")[0] in kalan and uc[o] not in eksi else None
            if len(s) == 5:
                us = None
        sutun.append(s)
    c, nokta, G, UST = [], {}, 2.54, 25 * 2.54

    def tel(*n):
        for a, b in zip(n, n[1:]):
            if a != b:
                c.append('(wire (pts (xy %.7g %.7g) (xy %.7g %.7g)) (stroke (width 0) (type default)) (uuid "%s"))' % (*a, *b, uuid.uuid4()))

    def etiket(ad, x, y, aci=0):
        c.append('(label "%s" (at %.7g %.7g %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))' % (ad, x, y, aci, "right" if aci == 180 else "left", uuid.uuid4()))

    def koy(ref, x, y, aci=0):
        t, (_, pin, _z) = parcalar[ref], k[ref]
        us = max(p[2] for p in pin)
        yan = len(pin) == 2 and t[0] != "KUTU"
        ax, ay, bx, by = (x + 3.81, y - 1.27, x + 3.81, y + 1.27) if yan else (x + 5.08, y - 1.27, x + 5.08, y + 1.27) if len(pin) == 3 and t[0] != "KUTU" else (x, y - us - 5.08, x, y + us + 5.08)
        ort = "" if t[0] == "KUTU" else "(justify right)" if aci else "(justify left)"
        c.append('(symbol (lib_id "Bilgin:%s") (at %.7g %.7g %d) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid "%s")' % (ref if t[0] == "KUTU" else t[0], x, y, aci, uuid.uuid4())
                 + ''.join('(property "%s" "%s" (at %.7g %.7g 0) (effects (font (size 1.27 1.27)) %s%s))' % (a, d, px, py, ort, g) for a, d, px, py, g in
                           (("Reference", ref, ax, ay, ""), ("Value", str(t[1]).replace('"', "'") or "~", bx, by, "" if t[1] else " hide"), ("Footprint", "", x, y, " hide"), ("Datasheet", "", x, y, " hide")))
                 + "".join('(pin "%d" (uuid "%s"))' % (i + 1, uuid.uuid4()) for i in range(len(pin)))
                 + '(instances (project "devre" (path "/%s" (reference "%s") (unit 1)))))' % (kok, ref))
        for p, px, py, _a in pin:
            nokta["%s.%s" % (ref, p)] = (round(x + (px if not aci else -px), 3), round(y - (py if not aci else -py), 3))
    X, dip = 12 * G, UST
    for i, s in enumerate(sutun):
        x, y = X + i * 12 * G, UST
        for r, us in s:
            koy(r, x, y + 5.08, 0 if us == "%s.%s" % (r, k[r][1][0][0]) else 180)
            y += 6 * G
        for (r, us), (r2, us2) in zip(s, s[1:]):
            tel(nokta[diger(us)], nokta[us2])
            etiket(uc[us2], *nokta[diger(us)])
        dip = max(dip, y - 2 * G)
    ustler, altlar = [uc[s[0][1]] for s in sutun], [uc[diger(s[-1][1])] for s in sutun]

    def ray(adlar, y, hangi):
        say = {a: adlar.count(a) for a in adlar if adlar.count(a) > 1}
        a = max(say, key=say.get) if say else None
        n = []
        for i, s in enumerate(sutun):
            q = nokta[hangi(s)]
            if adlar[i] == a:
                tel(q, (q[0], y))
                n.append(q[0])
            else:
                yy = q[1] + (-2.54 if y < q[1] else 2.54)
                tel(q, (q[0], yy))
                etiket(adlar[i], q[0], yy)
        for p, q in zip(n, n[1:]):
            tel((p, y), (q, y))
        for p in n[1:-1]:
            c.append('(junction (at %.7g %.7g) (diameter 0) (color 0 0 0 0) (uuid "%s"))' % (p, y, uuid.uuid4()))
        if n:
            etiket(a, n[0] + 2.54, y)
    if sutun:
        ray(ustler, UST - 2 * G, lambda s: s[0][1])
        ray(altlar, dip + 2 * G, lambda s: diger(s[-1][1]))
    X, Y = X + len(sutun) * 12 * G, UST + 5.08
    for r in [r for r in k if r not in iki]:
        gen = max(abs(p[1]) for p in k[r][1])
        yuk = max(abs(p[2]) for p in k[r][1])
        x, Y = X + round(gen / G) * G + 6 * G, Y + round(yuk / G) * G
        koy(r, x, Y)
        for p, px, py, _a in k[r][1]:
            q = nokta["%s.%s" % (r, p)]
            if "%s.%s" % (r, p) not in uc:
                c.append('(no_connect (at %.7g %.7g) (uuid "%s"))' % (*q, uuid.uuid4()))
                continue
            dik = abs(py) > abs(px) or (len(k[r][1]) < 4 and px > 0)
            d = (q[0], q[1] + (-2.54 if py > 0 else 2.54)) if dik else (q[0] + (-5.08 if px < 0 else 5.08), q[1])
            tel(q, d)
            etiket(uc["%s.%s" % (r, p)], *d, 180 if not dik and px < 0 else 0)
        Y += round(yuk / G) * G + 8 * G
    kul = {(r if t[0] == "KUTU" else t[0]): r for r, t in parcalar.items()}
    kit = "".join('(symbol "Bilgin:%s" (pin_numbers hide) (pin_names (offset 0.762)%s) (in_bom yes) (on_board yes) (property "Reference" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)))) (property "Value" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)))) (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) (symbol "%s_0_1" %s) (symbol "%s_1_1" %s))' % (
        ad, "" if parcalar[r][0] == "KUTU" else " hide", k[r][0], ad, ad, " ".join(k[r][2]), ad,
        " ".join('(pin passive line (at %g %g %d) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%d" (effects (font (size 1.27 1.27)))))' % (x, y, a, p, i + 1) for i, (p, x, y, a) in enumerate(k[r][1]))) for ad, r in kul.items())
    boy = "A4" if X < 200 and max(Y, dip) < 170 else "A3"
    yol = os.path.abspath(yol if str(yol).endswith(".kicad_sch") else str(yol) + ".kicad_sch")
    open(yol, "w", encoding="utf-8", newline="\n").write('(kicad_sch (version 20230121) (generator eeschema) (uuid "%s") (paper "%s") (title_block (title "%s")) (lib_symbols %s)\n%s\n(sheet_instances (path "/" (page "1"))))\n' % (kok, boy, (baslik or "Devre").replace('"', "'"), kit, "\n".join(c)))
    e = os.environ.get("KICAD_CLI")
    if not e or not os.path.exists(e):
        return {"dosya": yol, "denetlendi": False, "not": "KiCad kurulu değil; şema açılıp denetlenmedi."}

    def cli(*a):
        r = subprocess.run([e, *a], capture_output=True, timeout=180, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0)
        return (r.stdout + r.stderr).decode("utf-8", "replace")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        n = os.path.join(t, "n.net")
        o = cli("sch", "export", "netlist", "-o", n, yol)
        if not os.path.exists(n):
            raise ValueError("KiCad şemayı açamadı: " + o[-300:])
        x = open(n, encoding="utf-8").read()
        olan = {frozenset(re.findall(r'\(node\s+\(ref\s+"?([^")\s]+)"?\)\s*\(pin\s+"?([^")\s]+)', b)) for b in re.split(r"\(net\s", x)[1:]}
        olan = {s for s in olan if len(s) > 1}
        ist = {frozenset((u.partition(".")[0], str([p[0] for p in k[u.partition(".")[0]][1]].index(u.partition(".")[2]) + 1)) for u in l) for l in ag.values()}
        if olan != ist:
            raise ValueError("Şemadaki bağlantılar istenenle aynı değil. Fazla: %s · eksik: %s" % ([sorted(s) for s in olan - ist], [sorted(s) for s in ist - olan]))
        s = {"dosya": yol, "denetlendi": True, "bag": len(ist)}
        r = os.path.join(t, "r.json")
        cli("sch", "erc", "--format", "json", "--severity-error", "-o", r, yol)
        if os.path.exists(r):
            j = json.load(open(r, encoding="utf-8"))
            v = [y.get("description", "") for h in j.get("sheets", []) for y in h.get("violations", [])]
            if v:
                raise ValueError("KiCad kural ihlali: " + " | ".join(v[:6]))
            s["kural"] = "temiz"
        if resim:
            cli("sch", "export", "svg", "--no-background-color", "-e", "-o", t, yol)
            g = [f for f in os.listdir(t) if f.endswith(".svg")]
            if g:
                s["resim"] = yol[:-10] + ".svg"
                m = open(os.path.join(t, g[0]), encoding="utf-8").read()
                open(s["resim"], "w", encoding="utf-8").write(_kirp(m))
    return s


def _kirp(m):
    """Boş kâğıdı at: çizimin çevresini görünür alan yap (telefonda okunabilsin), beyaz zemin koy."""
    n = [(float(a), float(b)) for a, b in re.findall(r"[ML]\s*(-?[\d.]+)[ ,]+(-?[\d.]+)", m)]
    n += [(float(a), float(b)) for a, b in re.findall(r'<text x="(-?[\d.]+)" y="(-?[\d.]+)"', m)]
    if not n:
        return m
    a, b, c, d = min(x for x, _ in n) - 6, min(y for _, y in n) - 6, max(x for x, _ in n) + 16, max(y for _, y in n) + 6
    m = re.sub(r'(<svg[^>]*?)\s+width="[^"]*"\s+height="[^"]*"\s+viewBox="[^"]*"', r'\1 viewBox="%.4g %.4g %.4g %.4g" width="%d" height="%d"' % (a, b, c - a, d - b, (c - a) * 8, (d - b) * 8), m, count=1, flags=re.S)
    return re.sub(r"(<svg[^>]*>)", r'\1<rect x="%.4g" y="%.4g" width="%.4g" height="%.4g" fill="#fff"/>' % (a, b, c - a, d - b), m, count=1, flags=re.S)
