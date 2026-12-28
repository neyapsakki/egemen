"""Hazır, ölçülü makine parçaları (mm) ve usta hesapları. Hepsi parametriktir; dönen şey build123d katısıdır: delik aç, yuvarla, birleştir, kaydet.

    from makine_kit import *            # disli, disli_cifti, mil, kasnak, rulman, piston, biyel, krank, fren_diski, kaplin + hesaplar + teknik_resim
    from mekanik_kit import kaydet, kontrol, cakisma, dayanim
    k, b, a = disli_cifti(15, 45, m=2, kalin=10, delik=(8, 20))      # a = 60 mm (millerin arası)
    kaydet(k, "disli_kucuk"); kaydet(b, "disli_buyuk"); teknik_resim(b, "disli_buyuk.svg")"""
import math

from build123d import (Align, Axis, Box, Circle, Compound, Cylinder, Edge, Face, Location, Plane, Pos, Rot, Vector, Wire, extrude, fillet, revolve)

T3 = (Align.CENTER, Align.CENTER, Align.MIN)
CELIK, DOKME, ALUMINYUM, PIRINC = 7.85e-3, 7.2e-3, 2.70e-3, 8.5e-3      # g/mm³


def _sil(d, h, z=0):
    return Pos(0, 0, z) * Cylinder(d / 2, h, align=T3)


def _dene(p, kenar, r):
    """Yuvarlama tutmazsa daha küçüğü; hiç olmazsa keskin bırakır."""
    for k in (1, .6, .3):
        try:
            q = fillet(kenar, r * k)
            if q.is_valid and q.volume > 0:
                return q
        except Exception:      # noqa: BLE001
            continue
    return p


# ------------------------------------------------------------------ dişli
def disli(z, m, kalin, delik=0, aci=20.0, bosluk=.04, gobek=0, kama=0, bosalt=None):
    """Evolvent düz dişli. z diş, m modül (bölüm çapı = m·z, dış çap = m·(z+2)). bosluk: diş yanı boşluğu (modülün katı). kama: kama yuvası genişliği. bosalt: hafifletme deliği sayısı."""
    if z < 9:
        raise ValueError("En az 9 diş (z=%d): daha azında diş dibi incelir." % z)
    a = math.radians(aci)
    rp = m * z / 2
    rb, ra, rf = rp * math.cos(a), rp + m, rp - 1.25 * m
    inv = lambda t: math.tan(t) - t      # noqa: E731
    yarim = math.pi / (2 * z) - bosluk * m / (2 * rp) + inv(a)      # bölüm çemberindeki yarım diş açısı + evolvent
    r0 = max(rb, rf)
    n = 9
    kol = []
    for i in range(n):
        r = r0 + (ra - r0) * i / (n - 1)
        kol.append((r, yarim - inv(math.acos(min(1, rb / r)))))
    uc_yarim = kol[-1][1]
    if uc_yarim <= 0:
        raise ValueError("Diş ucu sivriliyor; diş sayısını artırın.")
    nokta = lambda r, t: Vector(r * math.cos(t), r * math.sin(t), 0)      # noqa: E731
    kenar, adim = [], 2 * math.pi / z
    for k in range(z):
        c = k * adim
        sag = [nokta(r, c - t) for r, t in kol]
        sol = [nokta(r, c + t) for r, t in reversed(kol)]
        d0, d1 = nokta(rf, c - kol[0][1]), nokta(rf, c + kol[0][1])
        if rf < r0 - 1e-6:
            kenar.append(Edge.make_line(d0, sag[0]))
        kenar.append(Edge.make_spline(sag))
        kenar.append(Edge.make_three_point_arc(sag[-1], nokta(ra, c), sol[0]))
        kenar.append(Edge.make_spline(sol))
        if rf < r0 - 1e-6:
            kenar.append(Edge.make_line(sol[-1], d1))
        s0 = nokta(rf, c + adim - kol[0][1])
        kenar.append(Edge.make_three_point_arc(d1, nokta(rf, c + adim / 2), s0))
    p = extrude(Face(Wire(kenar)), kalin)
    if gobek:
        p += _sil(gobek, kalin * 1.6)
    if bosalt and rf - max(gobek, delik * 1.8) / 2 > 6:
        ic, dis = max(gobek, delik * 1.8) / 2, rf - 1.5 * m
        rr, cap = (ic + dis) / 2, min((dis - ic) * .72, 2 * math.pi * (ic + dis) / 2 / bosalt * .7)
        for i in range(bosalt):
            t = 2 * math.pi * i / bosalt
            p -= Pos(rr * math.cos(t), rr * math.sin(t), 0) * _sil(cap, kalin)
    if delik:
        p -= _sil(delik, kalin * 1.6)
    if delik and kama:
        p -= Pos(delik / 2 + kama * .2, 0, 0) * Box(delik * .5 + kama * .4, kama, kalin * 1.6, align=T3)
    return p


def disli_cifti(z1, z2, m, kalin, delik=(0, 0), **ek):
    """Birbirine geçen iki dişli. Döner: (küçük, büyük, miller arası mm). Takılı konumda çakışmadıkları denenir."""
    from mekanik_kit import cakisma
    a = m * (z1 + z2) / 2
    k, b = disli(z1, m, kalin, delik[0], **ek), disli(z2, m, kalin, delik[1], **ek)
    donus = 180 / z2 if z2 % 2 == 0 else 0      # karşı karşıya diş ↔ boşluk
    c = cakisma(k, Pos(a, 0, 0) * Rot(0, 0, 180 + (0 if z2 % 2 else donus) if z2 % 2 == 0 else 180 + 180 / z2) * b)
    if c > .002 * k.volume:
        raise ValueError("Dişliler takılınca %.1f mm³ çakışıyor; «bosluk» değerini artırın." % c)
    return k, b, a


def disli_hesap(z1, z2, m, kalin, devir, kw, akma=350, aci=20):
    """Oran, devir, tork, diş kuvveti ve diş dibi gerilmesi (Lewis). akma MPa (C45 çelik ≈ 350)."""
    t1 = kw * 9550 / devir
    ft = 2000 * t1 / (m * z1)
    y = .484 - 2.87 / z1      # 20° tam derinlik, Lewis katsayısı (z ≥ 12)
    v = math.pi * m * z1 * devir / 60000
    kv = (6 + v) / 6
    s = ft * kv / (kalin * m * y) if y > 0 else float("inf")
    return {"oran": round(z2 / z1, 3), "miller_arasi_mm": m * (z1 + z2) / 2, "cikis_devir": round(devir * z1 / z2, 1), "giris_tork_Nm": round(t1, 3), "cikis_tork_Nm": round(t1 * z2 / z1 * .97, 3), "dis_kuvveti_N": round(ft, 1),
            "hiz_m_s": round(v, 2), "dis_dibi_MPa": round(s, 1), "guvenlik": round(akma / s, 2) if s else None}


# ------------------------------------------------------------------ mil, yatak, kasnak
RULMAN = {"608": (8, 22, 7, 3.45), "6000": (10, 26, 8, 4.75), "6200": (10, 30, 9, 5.4), "6201": (12, 32, 10, 7.28), "6202": (15, 35, 11, 8.06), "6203": (17, 40, 12, 9.95), "6204": (20, 47, 14, 13.5), "6205": (25, 52, 15, 14.8),
          "6206": (30, 62, 16, 20.3), "6207": (35, 72, 17, 27.0), "6208": (40, 80, 18, 32.5), "6209": (45, 85, 19, 35.1), "6210": (50, 90, 20, 37.1)}      # d, D, B mm · C kN


def rulman(no):
    """Sabit bilyalı rulman modeli (dış ölçüleri gerçek)."""
    d, D, B, _ = RULMAN[str(no)]
    o, t = (d + D) / 2, (D - d) / 2
    r = t * .3
    p = (_sil(D, B) - _sil(D - t * .55, B)) + (_sil(d + t * .55, B) - _sil(d, B))
    from build123d import Sphere
    n = max(6, int(math.pi * o / (2.6 * r)))
    return Compound([p] + [Pos(o / 2 * math.cos(2 * math.pi * i / n), o / 2 * math.sin(2 * math.pi * i / n), B / 2) * Sphere(r) for i in range(n)])


def rulman_omru(no, yuk_N, devir):
    """L10 ömrü (saat): 100 rulmandan 90'ının dayandığı süre."""
    return round((RULMAN[str(no)][3] * 1000 / yuk_N) ** 3 * 1e6 / (60 * devir))


def mil(kademe, pah=.5, kama=None):
    """Kademeli mil. kademe: [(çap, boy), …]. kama: (kademe no, genişlik, derinlik, boy) → kama yuvası."""
    z, p, yer = 0, None, []
    for d, h in kademe:
        s = _sil(d, h, z)
        p = s if p is None else p + s
        yer.append((d, z, h))
        z += h
    if pah:
        try:
            from build123d import GeomType, chamfer
            uc = [e for e in p.edges().filter_by(GeomType.CIRCLE) if abs(e.center().Z) < 1e-6 or abs(e.center().Z - z) < 1e-6]
            p = chamfer(uc, pah)
        except Exception:      # noqa: BLE001
            pass
    if kama:
        i, g, t, h = kama
        d, z0, L = yer[i]
        p -= Pos(d / 2 - t / 2, 0, z0 + L / 2) * Box(t + .01, g, h)
    return p


def mil_capi(tork_Nm, egilme_Nm=0, emniyet_MPa=40):
    """Burulma + eğilme için en küçük mil çapı (mm); kama yuvası payı dahil (kayma emniyeti 40 MPa: genel çelik)."""
    te = math.hypot(tork_Nm, 1.5 * egilme_Nm) * 1000
    return round((16 * te / (math.pi * emniyet_MPa)) ** (1 / 3) * 1.05, 1)


def kasnak(cap, kanal=1, delik=20, profil="A", kama=0):
    """V kayış kasnağı (çalışma çapı cap). profil: Z, A, B."""
    g, h, e = {"Z": (10, 9, 12), "A": (13, 11, 15), "B": (17, 14, 19)}[profil]
    en = kanal * e + 5
    dis = cap + 2 * h * .3
    p = _sil(dis, en)
    for i in range(kanal):
        z = 2.5 + e / 2 + i * e
        u, d_ = g / 2, g / 2 - h * math.tan(math.radians(18))
        r1, r0 = dis / 2 + .01, dis / 2 - h
        f = Face(Wire.make_polygon([(r0, 0, z - d_), (r1, 0, z - u), (r1, 0, z + u), (r0, 0, z + d_)], close=True))
        p -= revolve(f, Axis.Z, 360)
    p -= _sil(delik, en)
    if kama:
        p -= Pos(delik / 2 + kama * .2, 0, 0) * Box(delik * .5 + kama * .4, kama, en, align=T3)
    return p


def kaplin(cap, boy, d1, d2, vida=5):
    """Sıkmalı rijit kaplin: iki uca iki ayrı mil."""
    p = _sil(cap, boy) - _sil(d1, boy / 2) - _sil(d2, boy / 2 + .01, boy / 2)
    p -= Pos(cap / 4 + max(d1, d2) / 4, 0, 0) * Box(cap / 2, 1.5, boy, align=T3)
    for z in (boy * .22, boy * .78):
        p -= Pos((cap / 2 + max(d1, d2) / 2) / 2, 0, z) * Rot(90, 0, 0) * Cylinder(vida / 2, cap)
    return p


# ------------------------------------------------------------------ motor (otomotiv)
def piston(cap=80, boy=None, pim=20, segman=((1.5, 3.2), (1.5, 3.2), (3, 3.2)), et=None, bosluk=.05):
    """Benzinli motor pistonu. segman: üstten sırayla (yükseklik, derinlik): iki sıkıştırma + bir yağ. bosluk: silindirle çap farkı."""
    boy, et = boy or cap * .85, et or max(4.0, cap * .06)
    d = cap - bosluk
    p = _sil(d, boy)
    tepe, z = max(5.0, cap * .075), boy
    z -= tepe * .9
    for h, der in segman:
        p -= _sil(d + 1, h, z - h) - _sil(d - 2 * der, h, z - h)
        z -= h + max(2.5, cap * .035)
    der_max = max(x[1] for x in segman)
    ic = d - 2 * (et + der_max * .6)
    ic_h = boy - tepe * 1.3
    oyuk = _sil(ic, ic_h)
    try:
        from build123d import GeomType
        oyuk = fillet([e for e in oyuk.edges().filter_by(GeomType.CIRCLE) if e.center().Z > ic_h / 2], cap * .06)
    except Exception:      # noqa: BLE001
        pass
    pz = boy * .42
    gob = Pos(0, 0, pz) * Rot(0, 90, 0) * Cylinder(pim * .85, d) & _sil(d - 1, boy)      # pim göbekleri
    ara = Pos(0, 0, 0) * Box(cap * .36, cap, boy, align=T3)      # biyelin gireceği boşluk
    p = p - (oyuk - (gob - ara))
    p -= Pos(0, 0, pz) * Rot(0, 90, 0) * Cylinder(pim / 2, d + 2)
    for s in (-1, 1):      # etek kesiği: hafiflik ve krankla çarpışmasın
        p -= Pos(s * d / 2, 0, -.01) * Box(cap * .2, cap * .55, boy * .22, align=T3)
    return p


def biyel(merkez=130, kucuk=20, buyuk=45, kalin=20, govde=None, et_k=None, et_b=None):
    """Biyel kolu (I kesitli). merkez: iki delik arası; kucuk/buyuk: delik çapları."""
    et_k, et_b, gv = et_k or kucuk * .35, et_b or buyuk * .24, govde or kucuk * .95
    R1, R2 = kucuk / 2 + et_k, buyuk / 2 + et_b
    k = Pos(merkez, 0, 0) * _sil(2 * R1, kalin)
    b = _sil(2 * R2, kalin)
    g1, g2 = gv * .8, gv * 1.35
    kol = extrude(Face(Wire.make_polygon([(0, -g2, 0), (merkez, -g1, 0), (merkez, g1, 0), (0, g2, 0)], close=True)), kalin * .8)
    kol = Pos(0, 0, kalin * .1) * kol
    p = b + k + kol
    e = g1 * .45
    x0, x1 = R2 + 5, merkez - R1 - 5
    if x1 - x0 > 12:      # I kesit cebi, iki yüzden
        y = lambda x: g2 + (g1 - g2) * x / merkez - e      # noqa: E731
        cep = extrude(Face(Wire.make_polygon([(x0, -y(x0), 0), (x1, -y(x1), 0), (x1, y(x1), 0), (x0, y(x0), 0)], close=True)), kalin * .28)
        try:
            cep = fillet(cep.edges().filter_by(Axis.Z), min(4, e))
        except Exception:      # noqa: BLE001
            pass
        p = p - Pos(0, 0, kalin * .1) * cep - Pos(0, 0, kalin * .62) * cep
    for x in (-1, 1):      # büyük baş cıvataları
        p -= Pos(0, x * (buyuk / 2 + et_b * .5), kalin / 2) * Rot(0, 90, 0) * Cylinder(min(4, et_b * .28), R2 * 2.4)
    p -= _sil(buyuk, kalin)
    p -= Pos(merkez, 0, 0) * _sil(kucuk, kalin)
    return p


def biyel_hesap(merkez, kalin, govde_en, kuvvet_N, akma=600, E=210000):
    """Basma gerilmesi ve burkulma (Euler / Johnson). govde_en: kolun ortadaki toplam eni (mm); I kesit ~%62 dolu sayılır."""
    b, h = govde_en, kalin * .8
    A, I = b * h * .62, h * b ** 3 / 12 * .8
    I2 = b * h ** 3 / 12 * .55
    sb = kuvvet_N / A
    Pc = []
    for J, k in ((I, 1.0), (I2, .5)):      # pim ekseninde mafsallı, dik yönde ankastre
        L = k * merkez
        r = math.sqrt(J / A)
        sinir = math.sqrt(2 * math.pi ** 2 * E / akma)
        Pc.append(math.pi ** 2 * E * J / L ** 2 if L / r > sinir else A * akma * (1 - akma * (L / r) ** 2 / (4 * math.pi ** 2 * E)))
    return {"kesit_mm2": round(A, 1), "basma_MPa": round(sb, 1), "akma_guvenligi": round(akma / sb, 1), "burkulma_yuku_N": round(min(Pc)), "burkulma_guvenligi": round(min(Pc) / kuvvet_N, 1)}


def krank(strok=86, ana=50, kol=45, kol_boy=22, ana_boy=24, yanak=16):
    """Tek silindirlik krank mili dilimi."""
    r = strok / 2
    y = max(ana, kol) / 2 + 6
    p = _sil(ana, ana_boy)
    z = ana_boy
    yn = lambda: (_sil(2 * y, yanak) + Pos(r, 0, 0) * _sil(2 * y, yanak) + Pos(r / 2, 0, 0) * Box(r, 2 * y, yanak, align=T3) + (Pos(-r * .35, 0, 0) * _sil(2.7 * y, yanak) & Pos(-2 * y, 0, 0) * Box(4 * y, 4 * y, yanak, align=T3)))      # noqa: E731
    p += Pos(0, 0, z) * yn()
    z += yanak
    p += Pos(r, 0, z) * _sil(kol, kol_boy)
    z += kol_boy
    p += Pos(0, 0, z) * yn()
    z += yanak
    return p + _sil(ana, ana_boy, z)


def motor_olcu(cap, strok, silindir=4, devir=5500, bmep_bar=10.5):
    """Silindir hacmi ve kabaca güç (dört zamanlı). bmep: ortalama etkin basınç (atmosferik benzinli 9-11)."""
    v = math.pi * (cap / 20) ** 2 * strok / 10
    kw = bmep_bar * 1e5 * v * silindir * 1e-6 * devir / 120 / 1000
    return {"silindir_cc": round(v, 1), "toplam_cc": round(v * silindir), "guc_kW": round(kw, 1), "guc_BG": round(kw * 1.36), "tork_Nm": round(kw * 9550 / devir, 1), "piston_hizi_m_s": round(2 * strok / 1000 * devir / 60, 1)}


def fren_diski(dis=280, kalin=24, gobek=60, bijon=5, daire=100, bijon_delik=14, canak=45, canak_cap=None, kanat=32):
    """Havalandırmalı fren diski: iki sürtünme yüzü arasında kanatlar + göbek çanağı."""
    cc = canak_cap or daire + bijon_delik + 22
    yz = kalin * .31
    ara = kalin - 2 * yz
    ic = cc + 6
    halka = lambda D, d, h, z=0: _sil(D, h, z) - _sil(d, h, z)      # noqa: E731
    p = halka(dis, ic, yz) + halka(dis, cc - 12, yz, kalin - yz)
    for i in range(kanat):
        p += Rot(0, 0, 360 * i / kanat) * Pos((ic + dis) / 4, 0, yz) * Box((dis - ic) / 2 - 3, max(3.5, dis * .016), ara, align=T3)
    p += halka(cc, cc - 13, canak - yz, kalin - yz)      # çanak duvarı
    p += halka(cc, gobek, 7, kalin - yz + canak - yz - 7)
    ust = kalin - 2 * yz + canak
    for i in range(bijon):
        t = 2 * math.pi * i / bijon
        p -= Pos(daire / 2 * math.cos(t), daire / 2 * math.sin(t), ust - 20) * _sil(bijon_delik, 40)
    return p


# ------------------------------------------------------------------ hesaplar
def elektrik_motoru(volt, watt, devir, verim=.8, reduktor=1, reduktor_verim=.9):
    """watt: milden alınan güç. Tork, akım ve redüktör çıkışı."""
    t = watt * 60 / (2 * math.pi * devir)
    return {"tork_Nm": round(t, 4), "elektrik_W": round(watt / verim, 1), "akim_A": round(watt / verim / volt, 2), "cikis_devir": round(devir / reduktor, 1), "cikis_tork_Nm": round(t * reduktor * (reduktor_verim if reduktor != 1 else 1), 3)}


def civata(M, sinif=8.8):
    """Metrik cıvata: güvenli çekme yükü (akmanın %60'ı) ve sıkma torku (yağsız, k=0,2)."""
    A = {3: 5.03, 4: 8.78, 5: 14.2, 6: 20.1, 8: 36.6, 10: 58, 12: 84.3, 14: 115, 16: 157, 20: 245}[int(M)]
    ak = int(sinif) * 100 * (sinif % 1)
    f = .6 * ak * A
    return {"kesit_mm2": A, "akma_MPa": round(ak), "guvenli_yuk_N": round(f), "sikma_torku_Nm": round(.2 * M * f / 1000, 1)}


def kutle(parca, yogunluk=CELIK):
    return round(parca.volume * yogunluk, 1)


# ------------------------------------------------------------------ teknik resim
def teknik_resim(parca, yol, baslik="", malzeme="", olcek=None):
    """Önden, üstten, yandan ve eğik görünüş + dış ölçüler; beyaz zeminli .svg (telefonda ve yazıcıda açılır)."""
    b = parca.bounding_box()
    c, s = b.center(), b.size
    gor = {"Önden": ((0, -1, 0), (0, 0, 1), s.X, s.Z), "Üstten": ((0, 0, 1), (0, 1, 0), s.X, s.Y), "Yandan": ((1, 0, 0), (0, 0, 1), s.Y, s.Z), "Genel": ((1, -1, .8), (0, 0, 1), None, None)}
    L = max(s.X, s.Y, s.Z) * 10
    ciz = {}
    for ad, (y, u, w, h) in gor.items():
        v = Vector(*y).normalized()
        acik, gizli = parca.project_to_viewport(tuple(c + v * L), u, tuple(c))
        yl = []
        for g, l in ((1, gizli if ad != "Genel" else []), (0, acik)):
            for e in l:
                n = 2 if str(e.geom_type).endswith("LINE") and "SPLINE" not in str(e.geom_type) else max(8, min(48, int(e.length / max(s.X, s.Y, s.Z) * 60)))
                yl.append((g, [(q.X, -q.Y) for q in (e.position_at(i / (n - 1)) for i in range(n))]))
        X, Y = [p[0] for _, k in yl for p in k], [p[1] for _, k in yl for p in k]
        ciz[ad] = (yl, min(X), min(Y), max(X), max(Y), w, h)
    m = max(s.X, s.Y, s.Z)
    k = olcek or 300 / m
    hucre = [("Önden", 0, 0), ("Yandan", 1, 0), ("Üstten", 0, 1), ("Genel", 1, 1)]
    en = [max((ciz[a][3] - ciz[a][1]) * k for a, i, _ in hucre if i == q) + 110 for q in (0, 1)]
    bo = [max((ciz[a][4] - ciz[a][2]) * k for a, _, j in hucre if j == q) + 100 for q in (0, 1)]
    W, H = max(560, sum(en) + 40), sum(bo) + 90
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %.0f" width="%.0f" height="%.0f" font-family="Segoe UI, Arial, sans-serif"><rect width="100%%" height="100%%" fill="#fff"/>' % (W, H, W, H),
         '<defs><marker id="o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1 10 5 0 9z" fill="#1d4ed8"/></marker></defs>']
    for ad, i, j in hucre:
        yl, x0, y0, x1, y1, w, h = ciz[ad]
        ox, oy = 20 + sum(en[:i]) + 60 + (en[i] - 110 - (x1 - x0) * k) / 2, 20 + sum(bo[:j]) + 30 + (bo[j] - 100 - (y1 - y0) * k) / 2
        f = lambda p: "%.1f,%.1f" % (ox + (p[0] - x0) * k, oy + (p[1] - y0) * k)      # noqa: B023,E731
        for g, ns in yl:
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"%s/>' % (" ".join(f(p) for p in ns), "#9ca3af" if g else "#111827", ".7" if g else "1.5", ' stroke-dasharray="5 3"' if g else ""))
        ax, bx, ay, by = ox, ox + (x1 - x0) * k, oy, oy + (y1 - y0) * k
        o.append('<text x="%.0f" y="%.0f" font-size="14" fill="#6b7280">%s</text>' % (ax, ay - 14, ad))
        if w:
            sy = lambda v: ("%.2f" % v).rstrip("0").rstrip(".").replace(".", ",")      # noqa: E731
            o.append('<path d="M%.1f %.1fV%.1f M%.1f %.1fV%.1f" stroke="#93c5fd" stroke-width=".8"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1d4ed8" marker-start="url(#o)" marker-end="url(#o)"/><text x="%.1f" y="%.1f" font-size="15" text-anchor="middle" fill="#1d4ed8">%s</text>' % (
                ax, by + 4, by + 26, bx, by + 4, by + 26, ax, by + 20, bx, by + 20, (ax + bx) / 2, by + 38, sy(w)))
            o.append('<path d="M%.1f %.1fH%.1f M%.1f %.1fH%.1f" stroke="#93c5fd" stroke-width=".8"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1d4ed8" marker-start="url(#o)" marker-end="url(#o)"/><text transform="translate(%.1f %.1f) rotate(-90)" font-size="15" text-anchor="middle" fill="#1d4ed8">%s</text>' % (
                ax - 4, ay, ax - 26, ax - 4, by, ax - 26, ax - 20, ay, ax - 20, by, ax - 28, (ay + by) / 2, sy(h)))
    o.append('<line x1="20" x2="%.0f" y1="%.0f" y2="%.0f" stroke="#d1d5db"/><text x="24" y="%.0f" font-size="17" font-weight="600" fill="#111827">%s</text><text x="24" y="%.0f" font-size="13" fill="#6b7280">Ölçüler mm · kesikli çizgi: görünmeyen kenar%s · hacim %s cm³</text></svg>' % (
        W - 20, H - 62, H - 62, H - 36, (baslik or "Parça").replace("<", ""), H - 14, " · " + malzeme if malzeme else "", ("%.1f" % (parca.volume / 1000)).replace(".", ",")))
    open(yol, "w", encoding="utf-8").write("\n".join(o))
    return yol


def kayis(motor_devir, mil_devir, motor_kasnak, eksen, guc_kw=0.0):
    """Kayış kasnak hesabı: {"oran","buyuk_kasnak_mm","kayis_boyu_mm","sarim_derece","kayis_hizi_m_s"[,"cevre_kuvveti_N"]}. Boy, düz / V kayış için ortalama çaptan hesaplanır; katalogdaki en yakın boy alınır, eksen gergiyle ayarlanır."""
    o = motor_devir / mil_devir
    d1, d2 = sorted((motor_kasnak, motor_kasnak * o))
    if eksen <= (d1 + d2) / 2:
        raise ValueError("Eksen arası (%g mm) kasnakların yarıçap toplamından (%g mm) büyük olmalı." % (eksen, (d1 + d2) / 2))
    a = math.asin((d2 - d1) / 2 / eksen)
    boy = 2 * eksen * math.cos(a) + math.pi * (d1 + d2) / 2 + a * (d2 - d1)
    v = math.pi * motor_kasnak * motor_devir / 60000
    s = {"oran": round(o, 3), "buyuk_kasnak_mm": round(motor_kasnak * o, 1), "kayis_boyu_mm": round(boy), "sarim_derece": round(180 - 2 * math.degrees(a)), "kayis_hizi_m_s": round(v, 2)}
    if guc_kw:
        s["cevre_kuvveti_N"] = round(guc_kw * 1000 / v)
    return s


def arac_hizi(motor_devir, vites, diferansiyel, lastik_cevresi_m):
    """km/saat = devir ÷ (vites × diferansiyel) × lastik çevresi × 60 ÷ 1000"""
    return round(motor_devir / (vites * diferansiyel) * lastik_cevresi_m * 60 / 1000, 1)
