"""Baskı devre kartı (PCB): parça listesi + bağlantılardan yerleşimi ve yolları kendisi çizer, KiCad'in kural denetiminden geçirir, üretim dosyalarını (gerber) çıkarır.

    from kart_kit import kart
    print(kart("kart.kicad_pcb", {"J1": ("PIL", "5 V"), "SW1": ("DUGME", ""), "R1": ("R", "220"), "D1": ("LED", "Kırmızı")},
               {"+5V": "J1.+ SW1.1", "N1": "SW1.2 R1.1", "N2": "R1.2 D1.A", "GND": "D1.K J1.-"}, boy=(40, 30)))
Parça ve bağlantı biçimi elektronik_kit.sema ile AYNIDIR (aynı sözlük ikisine de verilir). Bacaklı (delikli) parçalar, iki yüzlü kart."""
import heapq
import json
import math
import os
import random
import re
import subprocess
import tempfile
import uuid
import zipfile

G = 0.635      # yol ızgarası (mm): 2,54'lük bacakların tam ortasından yol geçer
IZ, ARA = 0.4, 0.2      # yol genişliği, en az aralık

# tür: ([(uç, x, y)], delik, ped, gövde (x0, y0, x1, y1), açıklama)
_P = {
    "R": ([("1", 0, 0), ("2", 10.16, 0)], .8, 1.7, (-1, -1.6, 11.2, 1.6), "direnç 1/4 W"), "L": ([("1", 0, 0), ("2", 10.16, 0)], .8, 1.7, (-1, -2.2, 11.2, 2.2), "bobin"),
    "SIGORTA": ([("1", 0, 0), ("2", 10.16, 0)], .8, 1.7, (-1, -1.8, 11.2, 1.8), "sigorta"), "D": ([("K", 0, 0), ("A", 10.16, 0)], .9, 1.9, (-1.2, -1.8, 11.4, 1.8), "diyot DO-41"),
    "ZENER": ([("K", 0, 0), ("A", 7.62, 0)], .8, 1.7, (-1, -1.6, 8.7, 1.6), "zener"), "C": ([("1", 0, 0), ("2", 5.08, 0)], .8, 1.7, (-1.2, -1.8, 6.3, 1.8), "kondansatör 5 mm"),
    "CP": ([("+", 0, 0), ("-", 2.54, 0)], .8, 1.5, (-1.8, -3.1, 4.4, 3.1), "elektrolitik"), "LED": ([("K", 0, 0), ("A", 2.54, 0)], .9, 1.6, (-1.7, -2.9, 4.3, 2.9), "LED 5 mm"),
    "NTC": ([("1", 0, 0), ("2", 5.08, 0)], .8, 1.7, (-1.2, -1.8, 6.3, 1.8), "termistör ucu"), "LDR": ([("1", 0, 0), ("2", 5.08, 0)], .8, 1.7, (-1.2, -2, 6.3, 2), "ışık direnci"),
    "PIL": ([("+", 0, 0), ("-", 5.08, 0)], 1.3, 2.6, (-2.7, -4.2, 7.8, 4.2), "vidalı klemens"), "MOTOR": ([("+", 0, 0), ("-", 5.08, 0)], 1.3, 2.6, (-2.7, -4.2, 7.8, 4.2), "vidalı klemens"),
    "LAMBA": ([("1", 0, 0), ("2", 5.08, 0)], 1.3, 2.6, (-2.7, -4.2, 7.8, 4.2), "vidalı klemens"), "KLEMENS": ([("1", 0, 0), ("2", 5.08, 0)], 1.3, 2.6, (-2.7, -4.2, 7.8, 4.2), "vidalı klemens"),
    "DUGME": ([("1", 0, 0), ("1", 6.35, 0), ("2", 0, 4.445), ("2", 6.35, 4.445)], 1.0, 1.9, (-1.1, -1.2, 7.5, 5.7), "düğme 6x6"), "ANAHTAR": ([("1", 0, 0), ("2", 2.54, 0)], 1.0, 1.7, (-1.3, -1.3, 3.9, 1.3), "2 uçlu bağlantı"),
    "NPN": ([("C", 0, 0), ("B", 2.54, 0), ("E", 5.08, 0)], .8, 1.5, (-1.4, -2.2, 6.5, 2.4), "TO-92 (BC547: C-B-E)"), "PNP": ([("C", 0, 0), ("B", 2.54, 0), ("E", 5.08, 0)], .8, 1.5, (-1.4, -2.2, 6.5, 2.4), "TO-92 (BC557: C-B-E)"),
    "NMOS": ([("G", 0, 0), ("D", 2.54, 0), ("S", 5.08, 0)], 1.1, 1.7, (-2.7, -3.2, 7.8, 1.6), "TO-220 (IRLZ44N: G-D-S)"), "POT": ([("1", 0, 0), ("W", 2.54, 0), ("2", 5.08, 0)], .9, 1.6, (-2.4, -2.6, 7.5, 2.6), "çok turlu trimpot 3296"),
    "ROLE": ([("COM", 0, 0), ("A1", 1.905, 6.0325), ("NO", 14.2875, 6.0325), ("NC", 14.2875, -6.0325), ("A2", 1.905, -6.0325)], 1.3, 2.4, (-1.6, -7.9, 17.6, 7.9), "röle SRD (5 bacak)"), "ZIL": ([("+", 0, 0), ("-", 7.62, 0)], 1.0, 1.9, (-2.4, -6.2, 10, 6.2), "zil 12 mm"),
}


def _ayak(t):
    if t[0] == "KUTU":
        u = list(t[2])
        n = len(u)
        if n % 2 == 0 and 4 <= n <= 40:      # tümleşik (DIP): sol yukarıdan aşağı, sağ aşağıdan yukarı
            y = n // 2
            return [(a, 0, i * 2.54) for i, a in enumerate(u[:y])] + [(a, 7.62, (y - 1 - i) * 2.54) for i, a in enumerate(u[y:])], .8, 1.6, (-1.1, -1.3, 8.7, (y - 1) * 2.54 + 1.3), "DIP-%d" % n
        return [(a, 0, i * 2.54) for i, a in enumerate(u)], 1.0, 1.7, (-1.3, -1.3, 1.3, (n - 1) * 2.54 + 1.3), "%d'li başlık" % n
    if t[0] not in _P:
        raise ValueError("Kartta «%s» türü yok. Türler: %s KUTU" % (t[0], " ".join(_P)))
    return _P[t[0]]


def _don(x, y, a):
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[a]
    return x * c + y * s, -x * s + y * c


def _yerlesim(ps, baglar, en, boy, tohum, kenar, delikler):
    """Gövdeler çakışmasın, bağlı uçlar yakın olsun (benzetimli tavlama)."""
    rnd = random.Random(tohum)
    ad = list(ps)
    uc = {a: [x.split(".", 1) for x in (l.split() if isinstance(l, str) else l)] for a, l in baglar.items()}

    def kut(r, k):
        x, y, a = k
        b = ps[r][3]
        n = [_don(px, py, a) for px in (b[0], b[2]) for py in (b[1], b[3])]
        return x + min(p[0] for p in n), y + min(p[1] for p in n), x + max(p[0] for p in n), y + max(p[1] for p in n)

    def tasma(yer):
        c, l = 0.0, [kut(r, yer[r]) for r in ad]
        for i, a in enumerate(l):
            c += sum(max(0, z) for z in (kenar - a[0], kenar - a[1], a[2] - en + kenar, a[3] - boy + kenar)) * 6
            for b in l[i + 1:]:
                w, h = min(a[2], b[2]) - max(a[0], b[0]) + .4, min(a[3], b[3]) - max(a[1], b[1]) + .4
                if w > 0 and h > 0:
                    c += 4 + min(w, h) * 4
            for dx, dy, dr in delikler:
                w, h = max(a[0] - dx, 0, dx - a[2]), max(a[1] - dy, 0, dy - a[3])
                if math.hypot(w, h) < dr:
                    c += 4 + (dr - math.hypot(w, h)) * 4
        return c

    def tel(yer):
        t = 0.0
        for q in ad:      # klemensler kart kenarında dursun (kablo oradan girer)
            if ps[q][4] == "vidalı klemens":
                b = kut(q, yer[q])
                t += 2.2 * max(0, min(b[0], b[1], en - b[2], boy - b[3]) - kenar)
        for l in uc.values():
            n = []
            for r, u in l:
                x, y, a = yer[r]
                p = next(q for q in ps[r][0] if q[0] == u)
                q = _don(p[1], p[2], a)
                n.append((x + q[0], y + q[1]))
            t += max(p[0] for p in n) - min(p[0] for p in n) + max(p[1] for p in n) - min(p[1] for p in n)
        return t
    S = 1.27
    yer = {r: (round(rnd.uniform(kenar, en - kenar) / S) * S, round(rnd.uniform(kenar, boy - kenar) / S) * S, rnd.choice((0, 90, 180, 270))) for r in ad}
    c, iyi, T = tasma(yer) * 8 + tel(yer), None, 40.0
    n = 2500 + 900 * len(ad)
    for i in range(n):
        T = 40.0 * (0.004 ** (i / n))
        r = rnd.choice(ad)
        e = dict(yer)
        z = rnd.random()
        x, y, a = yer[r]
        if z < .6:
            m = max(1, int(T / 4))
            e[r] = (x + rnd.randint(-m, m) * S, y + rnd.randint(-m, m) * S, a)
        elif z < .8:
            e[r] = (x, y, rnd.choice((0, 90, 180, 270)))
        elif len(ad) > 1:
            q = rnd.choice([k for k in ad if k != r])
            e[r], e[q] = (yer[q][0], yer[q][1], a), (x, y, yer[q][2])
        k = tasma(e) * 8 + tel(e)
        if k < c or rnd.random() < math.exp(min(0, (c - k) / T)):
            yer, c = e, k
            if tasma(yer) == 0 and (iyi is None or c < iyi[0]):
                iyi = (c, dict(yer))
    return iyi and iyi[1]


def _yolla(ps, yer, baglar, en, boy, delikler, gen, tohum):
    """İki yüzlü ızgara yönlendirme (A*); sıkışan bağlantı öne alınıp yeniden denenir."""
    NX, NY = int(en / G) + 1, int(boy / G) + 1
    uc = {}      # ped: (x, y, yarıçap, bağlantı)
    ped = []
    ait = {u: a for a, l in baglar.items() for u in (l.split() if isinstance(l, str) else l)}
    for r, (pl, _d, cap, _k, _a) in ps.items():
        x, y, a = yer[r]
        for i, (u, px, py) in enumerate(pl):
            q = _don(px, py, a)
            n = ait.get("%s.%s" % (r, u))
            ped.append((x + q[0], y + q[1], cap / 2, n, i == 0))      # ilk ped karedir
            uc.setdefault(n, []).append((x + q[0], y + q[1], cap / 2))
    aglar = {n: l for n, l in uc.items() if n is not None and len(l) > 1}
    yak = lambda x, y: (min(NX - 1, max(0, round(x / G))), min(NY - 1, max(0, round(y / G))))      # noqa: E731
    sira = sorted(aglar, key=lambda n: sum(math.dist(aglar[n][0][:2], p[:2]) for p in aglar[n]))
    rnd = random.Random(tohum)
    for deneme in range(60):
        yollar, gecis = [], []      # (ağ, kat, x0, y0, x1, y1, genişlik) · (ağ, x, y)
        olmadi = None
        for n in sira:
            w = gen.get(n, IZ)
            yasak = [bytearray(NX * NY), bytearray(NX * NY)]
            gyasak = bytearray(NX * NY)

            def isaretle(x, y, r, katlar=(0, 1), kare=False):
                for t, m in [(yasak[k], r + w / 2 + ARA + .025) for k in katlar] + [(gyasak, r + .4 + ARA + .025)]:
                    m += 1e-6
                    for i in range(max(0, math.ceil((x - m) / G)), min(NX - 1, math.floor((x + m) / G)) + 1):
                        for j in range(max(0, math.ceil((y - m) / G)), min(NY - 1, math.floor((y + m) / G)) + 1):
                            u_, v_ = abs(i * G - x), abs(j * G - y)
                            if kare:
                                u_, v_ = max(0, u_ - r), max(0, v_ - r)
                            if u_ * u_ + v_ * v_ < (m - r if kare else m) ** 2:
                                t[j * NX + i] = 1
            for x, y, r, a, kr in ped:
                if a != n:
                    isaretle(x, y, r, kare=kr)
                else:      # kendi pedinin içine delik açılmaz
                    m = r + .5
                    for i in range(max(0, math.ceil((x - m) / G)), min(NX - 1, math.floor((x + m) / G)) + 1):
                        for j in range(max(0, math.ceil((y - m) / G)), min(NY - 1, math.floor((y + m) / G)) + 1):
                            gyasak[j * NX + i] = 1
            for x, y, r in delikler:
                isaretle(x, y, r)
            for a, k, x0, y0, x1, y1, g in yollar:
                if a != n:
                    s = max(1, 2 * round(max(abs(x1 - x0), abs(y1 - y0)) / G))      # yarım adım: çapraz yolun ortası da sayılsın
                    for q in range(s + 1):
                        isaretle(x0 + (x1 - x0) * q / s, y0 + (y1 - y0) * q / s, g / 2, (k,))
            for a, x, y in gecis:
                isaretle(x, y, .4) if a != n else None
            m = .3 + w / 2      # kart kenarı
            for i in range(NX):
                for j in range(NY):
                    if i * G < m or j * G < m or en - i * G < m or boy - j * G < m:
                        yasak[0][j * NX + i] = yasak[1][j * NX + i] = gyasak[j * NX + i] = 1
            pl = list(aglar[n])
            bagli, kalan = [pl[0]], pl[1:]
            hedef_dugum = {}
            var = set()

            def ekle(p):
                c = yak(p[0], p[1])
                for k in (0, 1):
                    var.add((c[0], c[1], k))
                hedef_dugum[c] = p
            ekle(pl[0])
            while kalan:
                p = min(kalan, key=lambda p: min(math.dist(p[:2], b[:2]) for b in bagli))
                h = yak(p[0], p[1])
                acik = [(0, x, y, k, None) for x, y, k in var]
                heapq.heapify(acik)
                gor, son = {}, None
                f = lambda x, y: (abs(x - h[0]) + abs(y - h[1]) - .58 * min(abs(x - h[0]), abs(y - h[1])))      # noqa: E731
                acik = [(f(x, y), 0.0, x, y, k, None) for x, y, k in var]
                heapq.heapify(acik)
                while acik:
                    _, c, x, y, k, onc = heapq.heappop(acik)
                    if (x, y, k) in gor:
                        continue
                    gor[(x, y, k)] = onc
                    if (x, y) == h:
                        son = (x, y, k)
                        break
                    for dx, dy, m_ in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.42), (1, -1, 1.42), (-1, 1, 1.42), (-1, -1, 1.42)):
                        u, v = x + dx, y + dy
                        if 0 <= u < NX and 0 <= v < NY and (u, v, k) not in gor and (not yasak[k][v * NX + u] or (u, v) == h):
                            if dx and dy and (yasak[k][y * NX + u] or yasak[k][v * NX + x]):
                                continue
                            d = 0 if onc is None or (x - onc[0], y - onc[1]) == (dx, dy) else .25      # az köşe
                            heapq.heappush(acik, (c + m_ + d + f(u, v), c + m_ + d, u, v, k, (x, y, k)))
                    if not gyasak[y * NX + x] and (x, y, 1 - k) not in gor and not yasak[1 - k][y * NX + x]:
                        heapq.heappush(acik, (c + 9 + f(x, y), c + 9, x, y, 1 - k, (x, y, k)))
                if son is None:
                    olmadi = n
                    break
                z = [son]
                while gor[z[-1]] is not None:
                    z.append(gor[z[-1]])
                z.reverse()
                i = 0
                while i < len(z) - 1:
                    a = z[i]
                    if z[i + 1][2] != a[2]:
                        gecis.append((n, a[0] * G, a[1] * G))
                        i += 1
                        continue
                    d = (z[i + 1][0] - a[0], z[i + 1][1] - a[1])
                    j = i + 1
                    while j < len(z) - 1 and z[j + 1][2] == a[2] and (z[j + 1][0] - z[j][0], z[j + 1][1] - z[j][1]) == d:
                        j += 1
                    yollar.append((n, a[2], a[0] * G, a[1] * G, z[j][0] * G, z[j][1] * G, w))
                    i = j
                for c_, p_, k_ in ((h, p, son[2]), ((z[0][0], z[0][1]), hedef_dugum.get((z[0][0], z[0][1])), z[0][2])):      # ızgara dışındaki pedin ortasına kısa ek
                    if p_ and math.dist((c_[0] * G, c_[1] * G), p_[:2]) > 1e-3:
                        yollar.append((n, k_, c_[0] * G, c_[1] * G, p_[0], p_[1], w))
                var.update(z)
                ekle(p)
                bagli.append(p)
                kalan.remove(p)
            if olmadi:
                break
        if not olmadi:
            return yollar, gecis
        sira.remove(olmadi)
        sira.insert(rnd.randint(0, min(2, len(sira))), olmadi)
    return None


def kart(yol, parcalar, baglar, boy=None, baslik="", vida=3.2, kalin=None, deneme=8):
    """boy: (en, boy) mm; verilmezse sığan en küçük kart bulunur · vida: köşe vida deliği çapı (0 = yok) · kalin: {"GND": 1.0} geniş yol istenen bağlantılar (1 A için ≥ 0,5 mm).
    Döner: {"dosya", "kural": "temiz", "yol_sayisi", "gecis", "resim", "gerber", "malzeme"}. Sığmazsa ya da kural bozulursa ValueError."""
    ps = {r: _ayak(t) for r, t in parcalar.items()}
    for a, l in baglar.items():
        for u in l.split() if isinstance(l, str) else l:
            r, _, p = u.partition(".")
            if r not in ps:
                raise ValueError("«%s» bağlantısındaki %s parça listesinde yok" % (a, r))
            if p not in [x[0] for x in ps[r][0]]:
                raise ValueError("%s parçasının «%s» ucu yok; uçları: %s" % (r, p, " ".join(dict.fromkeys(x[0] for x in ps[r][0]))))
    alan = sum((p[3][2] - p[3][0]) * (p[3][3] - p[3][1]) for p in ps.values())
    if boy is None:
        k = max(25, math.sqrt(alan / .55))
        for z in range(8):
            b_ = (5 * math.ceil(k * 1.15 / 5), 5 * math.ceil(k * .87 / 5))
            try:
                return kart(yol, parcalar, baglar, b_, baslik, vida, kalin, 3)
            except ValueError as h:
                son_h = h
                k *= 1.13
        raise son_h
    en, by = boy
    dk = [(x, y, vida / 2 + 1.2) for x in (vida / 2 + 1.8, en - vida / 2 - 1.8) for y in (vida / 2 + 1.8, by - vida / 2 - 1.8)] if vida else []
    if alan > .8 * en * by:
        raise ValueError("Parçalar %d x %d mm karta sığmaz (parça alanı %.0f mm², kart %.0f mm²). En az %.0f x %.0f mm verin." % (en, by, alan, en * by, *(z * math.sqrt(alan / .55 / en / by) for z in (en, by))))
    s = None
    for t in range(deneme):
        yer = _yerlesim(ps, baglar, en, by, 7 + t, .8, dk)
        s = yer and _yolla(ps, yer, baglar, en, by, dk, dict(kalin or {}), t)
        if s:
            break
    if not s:
        raise ValueError("%d x %d mm kartta yerleşim / yollar tamamlanamadı; kartı büyütün ya da vida deliklerini kaldırın." % (en, by))
    yollar, gecis = s
    OX, OY = 100, 60
    U = lambda: str(uuid.uuid4())      # noqa: E731
    no = {a: i + 1 for i, a in enumerate(baglar)}
    ait = {u: a for a, l in baglar.items() for u in (l.split() if isinstance(l, str) else l)}
    c = ['(kicad_pcb (version 20221018) (generator bilgin_ekip) (general (thickness 1.6)) (paper "A4") (title_block (title "%s"))' % (baslik or os.path.basename(str(yol))).replace('"', "'"),
         '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user) (46 "B.CrtYd" user "B.Courtyard") (47 "F.CrtYd" user "F.Courtyard") (49 "F.Fab" user))',
         '(setup (pad_to_mask_clearance 0.05) (pcbplotparams (layerselection 0x00010fc_ffffffff)))', '(net 0 "")'] + ['(net %d "%s")' % (i, a) for a, i in no.items()]
    yz = lambda t, x, y, b=1.0, kt="F.SilkS": '(fp_text user "%s" (at %.4g %.4g) (layer "%s") (effects (font (size %g %g) (thickness %g))) (tstamp %s))' % (t, x, y, kt, b, b, b * .15, U())      # noqa: E731
    for r, (pl, dl, cap, kt, ac) in ps.items():
        x, y, a = yer[r]
        ek, say = [], {}
        n4 = [_don(px, py, a) for px in (kt[0], kt[2]) for py in (kt[1], kt[3])]
        x0, y0, x1, y1 = min(p[0] for p in n4), min(p[1] for p in n4), max(p[0] for p in n4), max(p[1] for p in n4)
        ek.append('(fp_rect (start %.4g %.4g) (end %.4g %.4g) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab") (tstamp %s))' % (x0, y0, x1, y1, U()))
        ek.append('(fp_rect (start %.4g %.4g) (end %.4g %.4g) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd") (tstamp %s))' % (x0, y0, x1, y1, U()))
        for i, (u, px, py) in enumerate(pl):
            q = _don(px, py, a)
            say[u] = say.get(u, 0) + 1
            n = ait.get("%s.%s" % (r, u))
            ek.append('(pad "%s" thru_hole %s (at %.6g %.6g) (size %g %g) (drill %g) (layers "*.Cu" "*.Mask")%s (tstamp %s))' % (u, "rect" if i == 0 else "circle", q[0], q[1], cap, cap, dl, ' (net %d "%s")' % (no[n], n) if n else "", U()))
        dg = str(parcalar[r][1]).replace('"', "'")
        ortx, orty = (x0 + x1) / 2, (y0 + y1) / 2
        c.append('(footprint "%s" (layer "F.Cu") (tstamp %s) (at %.6g %.6g) (descr "%s") (attr through_hole) (fp_text reference "%s" (at %.4g %.4g) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (tstamp %s)) (fp_text value "%s" (at %.4g %.4g) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))) (tstamp %s)) %s)' % (
            parcalar[r][0], U(), OX + x, OY + y, ac, r, ortx, orty, U(), dg, ortx, orty + 1.2, U(), " ".join(ek)))
    for i, (x, y, _r) in enumerate(dk):
        c.append('(footprint "VIDA" (layer "F.Cu") (tstamp %s) (at %.6g %.6g) (attr exclude_from_pos_files exclude_from_bom) (fp_text reference "H%d" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))) (tstamp %s)) (fp_text value "" (at 0 0) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))) (tstamp %s)) (pad "" np_thru_hole circle (at 0 0) (size %g %g) (drill %g) (layers "*.Cu" "*.Mask") (tstamp %s)))' % (U(), OX + x, OY + y, i + 1, U(), U(), vida, vida, vida, U()))
    c.append('(gr_rect (start %g %g) (end %g %g) (stroke (width 0.1) (type default)) (fill none) (layer "Edge.Cuts") (tstamp %s))' % (OX, OY, OX + en, OY + by, U()))
    for a, k, x0, y0, x1, y1, g in yollar:
        c.append('(segment (start %.6g %.6g) (end %.6g %.6g) (width %g) (layer "%s") (net %d) (tstamp %s))' % (OX + x0, OY + y0, OX + x1, OY + y1, g, "BF"[k == 1 and 1 or 0] + ".Cu", no[a], U()))
    for a, x, y in dict.fromkeys(gecis):
        c.append('(via (at %.6g %.6g) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net %d) (tstamp %s))' % (OX + x, OY + y, no[a], U()))
    c.append(")")
    yol = os.path.abspath(yol if str(yol).endswith(".kicad_pcb") else str(yol) + ".kicad_pcb")
    open(yol, "w", encoding="utf-8", newline="\n").write("\n".join(c) + "\n")
    o = {"dosya": yol, "olcu": "%g x %g mm" % (en, by), "yol_sayisi": len(yollar), "gecis": len(set(gecis)), "malzeme": ["%s: %s %s" % (r, ps[r][4], parcalar[r][1]) for r in ps]}
    e = os.environ.get("KICAD_CLI")
    if not e or not os.path.exists(e):
        return dict(o, kural="denetlenmedi", **{"not": "KiCad kurulu değil; kural denetimi yapılmadı."})

    def cli(*a, sure=240):
        r = subprocess.run([e, *a], capture_output=True, timeout=sure, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0)
        return (r.stdout + r.stderr).decode("utf-8", "replace")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        r = os.path.join(t, "r.json")
        m = cli("pcb", "drc", "--format", "json", "--severity-error", "-o", r, yol)
        if not os.path.exists(r):
            raise ValueError("KiCad kartı açamadı: " + m[-300:])
        j = json.load(open(r, encoding="utf-8"))
        v = [x.get("type", "") + ": " + x.get("description", "") for x in j.get("violations", []) if not str(x.get("type")).startswith("lib_footprint")] + ["bağlanmamış: " + " ↔ ".join(i.get("description", "") for i in x.get("items", [])) for x in j.get("unconnected_items", [])]
        if v:
            raise ValueError("KiCad kart kuralı bozuldu (%d): %s" % (len(v), " | ".join(v[:5])))
        o["kural"] = "temiz"
        g = os.path.join(t, "g")
        os.makedirs(g)
        cli("pcb", "export", "gerbers", "-l", "F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts", "-o", g + os.sep, yol)
        cli("pcb", "export", "drill", "-o", g + os.sep, yol)
        d = sorted(os.listdir(g))
        if len(d) >= 7:
            o["gerber"] = yol[:-10] + "-uretim.zip"
            with zipfile.ZipFile(o["gerber"], "w", zipfile.ZIP_DEFLATED) as z:
                for x in d:
                    z.write(os.path.join(g, x), x)
        s = yol[:-10] + "-kart.svg"
        cli("pcb", "export", "svg", "-l", "B.Cu,F.Cu,F.SilkS,Edge.Cuts,F.Fab", "--page-size-mode", "2", "--exclude-drawing-sheet", "-o", s, yol)
        if os.path.exists(s):
            o["resim"] = s
        p = yol[:-10] + "-3b.png"
        cli("pcb", "render", "--side", "top", "--background", "opaque", "-w", "1200", "-h", "900", "-o", p, yol)
        if os.path.exists(p):
            o["resim_3b"] = p
    return o
