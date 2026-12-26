"""Ölçülü parça kitaplığı (mm). Bütün şekiller su geçirmez katıdır; çıkarma / birleştirme kesindir (manifold).

  from bilgin_ekip.uzman.parca import *
  p = kutu(60, 40, 4, r=5) - delik("M4", 4, x=-24, y=-14) - delik("M4", 4, x=24, y=14)
  p += boru(d=20, ic=16, h=12).tasi(z=4)
  p.yaz("parca.stl", "parca.glb")            # + ekrana ölçüyü yazar

Eksen: Z yukarı; şekiller XY'de ORTALI, tabanı z=0'dadır. İşlemler: +  birleştir,  -  çıkar,  &  kesişim, .tasi(x,y,z) .dondur(x,y,z) .olcekle(k) .ayna("x")"""
import math

import manifold3d as M
import numpy as np

YUVARLAK = 96
# ISO: vida çapı → (boşluklu geçme deliği, sıkı/diş açma deliği, somun anahtar ağzı, somun kalınlığı, silindir baş çapı, baş yüksekliği)
METRIK = {"M2": (2.4, 1.6, 4.0, 1.6, 3.8, 2.0), "M2.5": (2.9, 2.05, 5.0, 2.0, 4.5, 2.5), "M3": (3.4, 2.5, 5.5, 2.4, 5.5, 3.0), "M4": (4.5, 3.3, 7.0, 3.2, 7.0, 4.0),
          "M5": (5.5, 4.2, 8.0, 4.7, 8.5, 5.0), "M6": (6.6, 5.0, 10.0, 5.2, 10.0, 6.0), "M8": (9.0, 6.8, 13.0, 6.8, 13.0, 8.0), "M10": (11.0, 8.5, 16.0, 8.4, 16.0, 10.0)}
BOSLUK = {"siki": 0.1, "normal": 0.2, "rahat": 0.4}      # yazıcıda birbirine geçen iki parça arasında, YÜZEY BAŞINA mm


class Parca:
    def __init__(self, m):
        self.m = m

    def __add__(self, o):
        return Parca(self.m + o.m)

    def __sub__(self, o):
        return Parca(self.m - o.m)

    def __and__(self, o):
        return Parca(self.m ^ o.m)

    def tasi(self, x=0, y=0, z=0):
        return Parca(self.m.translate((x, y, z)))

    def dondur(self, x=0, y=0, z=0):
        return Parca(self.m.rotate((x, y, z)))

    def olcekle(self, k):
        return Parca(self.m.scale((k, k, k) if isinstance(k, (int, float)) else k))

    def ayna(self, eksen):
        return Parca(self.m.mirror({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[eksen]))

    @property
    def olcu(self):
        b = self.m.bounding_box()
        return tuple(round(b[i + 3] - b[i], 3) for i in range(3))

    @property
    def hacim(self):
        return self.m.volume()

    def trimesh(self):
        import trimesh
        k = self.m.to_mesh()
        return trimesh.Trimesh(vertices=np.asarray(k.vert_properties)[:, :3], faces=np.asarray(k.tri_verts), process=False)

    def yaz(self, *yollar):
        if self.m.is_empty():
            raise ValueError("parça boş kaldı (çıkarılan şekil her şeyi kapsıyor ya da kesişim yok)")
        n = len(self.m.decompose())
        t = self.trimesh()
        for y in yollar:
            if str(y).lower().endswith(".glb"):
                k = t.copy()
                k.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]))
                k.apply_scale(0.001)
                k.unmerge_vertices()      # keskin kenarlar ekranda keskin görünsün
                k.export(str(y))
            else:
                t.export(str(y))
        print("%g × %g × %g mm · %.1f cm³%s" % (*self.olcu, self.hacim / 1000, "" if n == 1 else " · DİKKAT: %d ayrı gövde" % n))
        return self


def _dolu(cizgiler):
    """Yazı tipindeki iç boşluklar (O, A, ğ) yönlerinden anlaşılır: TrueType'ta dış çizgi saat yönünde."""
    def alan(q):
        return 0.5 * float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]))
    dis = [M.CrossSection([q[::-1]]) for q in cizgiler if alan(q) < 0]
    ic = [M.CrossSection([q]) for q in cizgiler if alan(q) > 0]
    d = M.CrossSection.batch_boolean(dis, M.OpType.Add)
    return d - M.CrossSection.batch_boolean(ic, M.OpType.Add) if ic else d


def _kesit(noktalar):
    return M.CrossSection([np.asarray(noktalar, dtype=float)])


def cek(noktalar, h, daralma=1.0, burulma=0):
    """2 boyutlu kapalı çizgiyi (saat yönünün tersine [(x,y)…]) h kadar yükseltir."""
    return Parca(M.Manifold.extrude(_kesit(noktalar), h, 0 if not burulma else max(2, int(h)), burulma, (daralma, daralma)))


def cevir(noktalar, derece=360):
    """[(yarıçap, z)…] kesitini Z ekseni çevresinde döndürür (vazo, makara, kapak)."""
    return Parca(M.Manifold.revolve(_kesit(noktalar), YUVARLAK, derece))


def _yuvarlak_kose(x, y, r, n=16):
    r = min(r, x / 2 - 1e-6, y / 2 - 1e-6)
    return [(sx * (x / 2 - r) + r * math.cos(a), sy * (y / 2 - r) + r * math.sin(a)) for sx, sy, b in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
            for a in (math.radians(b + 90 * i / n) for i in range(n + 1))]


def kutu(x, y, z, r=0):
    """r: dik köşe yuvarlaması."""
    return cek(_yuvarlak_kose(x, y, r), z) if r else Parca(M.Manifold.cube((x, y, z), False).translate((-x / 2, -y / 2, 0)))


def silindir(d, h, d2=None):
    return Parca(M.Manifold.cylinder(h, d / 2, (d if d2 is None else d2) / 2, YUVARLAK))


def kure(d):
    return Parca(M.Manifold.sphere(d / 2, YUVARLAK).translate((0, 0, d / 2)))


def boru(d, ic, h):
    return silindir(d, h) - silindir(ic, h + 2).tasi(z=-1)


def altigen(agiz, h):
    r = agiz / math.sqrt(3)
    return cek([(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)], h)


def delik(cap, h, x=0, y=0, tur="gecme", z=0):
    """ÇIKARILACAK şekil; iki yüzden 1 mm taşar (yüzey kalıntısı olmaz). cap: sayı (mm) ya da «M4». tur: gecme | dis (vidanın dişi parçaya açılır)"""
    d = METRIK[cap][0 if tur == "gecme" else 1] if isinstance(cap, str) else cap
    return silindir(d, h + 2).tasi(x, y, z - 1)


def havsa(vida, h, x=0, y=0):
    """h kalınlığındaki parçada silindir başlı vida: geçme deliği + üstte gömme baş yuvası (çıkarılır)."""
    g, _, _, _, bc, bh = METRIK[vida]
    if h < bh + 1.5:
        raise ValueError("%s başı %g mm gömülür; %g mm kalınlık yetmez (en az %g mm)" % (vida, bh + 0.2, h, bh + 1.5))
    return delik(vida, h, x, y) + silindir(bc + 0.6, bh + 1.2).tasi(x, y, h - bh - 0.2)


def somun_yuvasi(vida, x=0, y=0, z=0, bosluk=0.2):
    """Altıgen somunun gömüleceği yuva (çıkarılır); z: yuvanın tabanı."""
    _, _, a, k, _, _ = METRIK[vida]
    return altigen(a + 2 * bosluk, k + bosluk + 1).tasi(x, y, z)


def kap(x, y, z, et=2, r=4, taban=None):
    """Üstü açık kutu. x, y, z DIŞ ölçüdür."""
    taban = et if taban is None else taban
    return kutu(x, y, z, r) - kutu(x - 2 * et, y - 2 * et, z, max(r - et, 0.6)).tasi(z=taban)


def kapak(x, y, et=2, r=4, ustu=2, gecme=4, bosluk="normal"):
    """«kap» ile aynı x, y, et, r verilir: içine geçen dudaklı kapak (ters basılır: düz yüz altta)."""
    b = BOSLUK.get(bosluk, bosluk)
    ix, iy = x - 2 * et - 2 * b, y - 2 * et - 2 * b
    ir = max(r - et - b, 0.6)
    return kutu(x, y, ustu, r) + (kutu(ix, iy, ustu + gecme, ir) - kutu(ix - 2 * et, iy - 2 * et, gecme + 1, max(ir - et, 0.6)).tasi(z=ustu))


def dizi(sekil, noktalar):
    """Aynı şekli birçok noktaya koyar: dizi(delik("M4", 5), [(-20,0),(20,0)])"""
    return Parca(M.Manifold.batch_boolean([sekil.tasi(x, y).m for x, y in noktalar], M.OpType.Add))


def daire(cap, adet, bas=0):
    """Çember üzerinde eşit aralıklı noktalar (flanş delikleri)."""
    return [(cap / 2 * math.cos(2 * math.pi * i / adet + math.radians(bas)), cap / 2 * math.sin(2 * math.pi * i / adet + math.radians(bas))) for i in range(adet)]


def yazi(metin, boy, h, en=None, yazi_tipi=None):
    """Kabartma / oyma yazı (Türkçe harfli), ortalı. boy: büyük harf yüksekliği (mm); en: sığacağı genişlik (gerekirse küçültür).
    Kabartma için +, oyma için - ile kullanılır."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.ttLib import TTFont
    import os
    from pathlib import Path
    aday = [yazi_tipi] if yazi_tipi else [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / a for a in ("arialbd.ttf", "segoeuib.ttf", "tahomabd.ttf")] + [
        Path(k) for k in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")]
    yol = next((p for p in aday if p and Path(p).is_file()), None)
    if not yol:
        raise FileNotFoundError("yazı tipi bulunamadı; yazi_tipi=… ile bir .ttf yolu ver")
    f = TTFont(str(yol))
    har, takim = f.getBestCmap(), f.getGlyphSet()
    cizgiler, x = [], 0.0
    for c in metin:
        ad = har.get(ord(c))
        if not ad:
            raise ValueError("yazı tipinde «%s» harfi yok" % c)
        kalem = DecomposingRecordingPen(takim)
        takim[ad].draw(kalem)
        nk = []
        for is_, a in kalem.value:
            if is_ == "moveTo":
                nk = [a[0]]
            elif is_ == "lineTo":
                nk.append(a[0])
            elif is_ == "qCurveTo":
                p0, kontrol = nk[-1], list(a[:-1])
                son = [((kontrol[i][0] + kontrol[i + 1][0]) / 2, (kontrol[i][1] + kontrol[i + 1][1]) / 2) for i in range(len(kontrol) - 1)] + [a[-1]]
                for k, p2 in zip(kontrol, son):
                    nk += [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * k[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * k[1] + t * t * p2[1])
                           for t in (i / 6 for i in range(1, 7))]
                    p0 = p2
            elif is_ == "curveTo":
                p0, (a1, a2, a3) = nk[-1], a
                nk += [tuple((1 - t) ** 3 * p0[j] + 3 * (1 - t) ** 2 * t * a1[j] + 3 * (1 - t) * t * t * a2[j] + t ** 3 * a3[j] for j in (0, 1)) for t in (i / 8 for i in range(1, 9))]
            elif is_ in ("closePath", "endPath") and len(nk) > 2:
                cizgiler.append(np.array([(px + x, py) for px, py in nk], dtype=float))
        x += takim[ad].width
    k = boy / float(getattr(f["OS/2"], "sCapHeight", 0) or f["head"].unitsPerEm * 0.72)
    m = M.Manifold.extrude(_dolu([q * k for q in cizgiler]), h)
    b = m.bounding_box()
    m = m.translate((-(b[0] + b[3]) / 2, -boy / 2, 0))
    if en and b[3] - b[0] > en:
        o = en / (b[3] - b[0])
        m = m.scale((o, o, 1))
    return Parca(m)
