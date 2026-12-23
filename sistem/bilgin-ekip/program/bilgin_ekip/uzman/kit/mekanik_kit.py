"""Makine tasarımı kolaylıkları: ölçü, hacim, çakışma ve dayanım denetimi. Ölçüler mm, kuvvet N, gerilme MPa."""


def kontrol(parca, kutu=None, hacim=None, tol_mm=.01, tol_hacim=.01):
    """Parça isteneni karşılıyor mu? kutu=(x, y, z) mm, hacim mm³."""
    b = parca.bounding_box().size
    s, o = [], {"kutu": tuple(round(v, 4) for v in (b.X, b.Y, b.Z)), "hacim": round(parca.volume, 3), "kati": bool(parca.is_valid) and parca.volume > 0}
    if not o["kati"]:
        s.append("katı geçersiz ya da boş")
    if kutu and any(abs(a - c) > tol_mm for a, c in zip(o["kutu"], kutu)):
        s.append("dış ölçü %s, istenen %s" % (o["kutu"], tuple(kutu)))
    if hacim and abs(o["hacim"] - hacim) > hacim * tol_hacim:
        s.append("hacim %.1f, istenen %.1f" % (o["hacim"], hacim))
    return dict(o, gecti=not s, sorun=s)


def cakisma(a, b):
    """İki parçanın iç içe geçen hacmi (mm³); 0 olmalı."""
    k = a & b
    return round(getattr(k, "volume", 0) or 0, 4) if k else 0.0


def kaydet(parca, ad):
    from build123d import export_step, export_stl
    export_step(parca, ad + ".step")
    export_stl(parca, ad + ".stl")
    return [ad + ".step", ad + ".stl"]


def adim_denetle(yol):
    from build123d import import_step
    p = import_step(yol)
    k = kontrol(p)
    return ("✔ Katı geçerli · dış ölçü %.2f × %.2f × %.2f mm · hacim %.1f mm³" % (*k["kutu"], k["hacim"])) if k["gecti"] else "✘ " + "; ".join(k["sorun"])


def kiris(L, b, h, E, F, n=(40, 3, 4)):
    """Ucundan yüklü ankastre kiriş: sonlu elemanlar (scikit-fem) ↔ kitap formülü F·L³/(3·E·I). %5 içinde değilse geçmez."""
    import numpy as np
    from skfem import Basis, ElementHex2, ElementVector, FacetBasis, LinearForm, MeshHex, condense, solve
    from skfem.models.elasticity import lame_parameters, linear_elasticity
    m = MeshHex.init_tensor(np.linspace(0, L, n[0] + 1), np.linspace(0, b, n[1] + 1), np.linspace(0, h, n[2] + 1)).with_boundaries({"kok": lambda x: x[0] == 0, "uc": lambda x: x[0] == L})
    e = ElementVector(ElementHex2())
    B, U = Basis(m, e, intorder=5), FacetBasis(m, e, facets="uc", intorder=5)
    K = linear_elasticity(*lame_parameters(E, .3)).assemble(B)
    f = LinearForm(lambda v, w: -F / (b * h) * v[2]).assemble(U)
    u = solve(*condense(K, f, D=B.get_dofs("kok")))
    s = float(-u[B.get_dofs("uc").all(["u^3"])].mean()) if len(B.get_dofs("uc").all(["u^3"])) else float(np.abs(u).max())
    y = F * L ** 3 / (3 * E * (b * h ** 3 / 12))
    return {"hesap_mm": s, "formul_mm": y, "en_buyuk_gerilme_MPa": round(F * L * (h / 2) / (b * h ** 3 / 12), 2), "gecti": abs(s - y) / y < .05}


def _yuzler(m, yon):
    """«-x», «+z» gibi: parçanın o ucundaki düz yüzün parçacıkları."""
    import numpy as np
    e, u = "xyz".index(yon[1]), yon[0] == "+"
    s = (m.p[e].max() if u else m.p[e].min())
    t = 1e-6 * np.ptp(m.p, axis=1).max()
    f = m.boundary_facets()
    f = f[(abs(m.p[e][m.facets[:, f]] - s) < t).all(axis=0)]
    if not len(f):
        raise ValueError("Parçanın %s ucunda düz yüz yok; sabitlenecek / yüklenecek yüzü düz yapın." % yon)
    return f


def dayanim(parca, sabit="-x", yuk="+x", kuvvet=(0, 0, -100), E=210000, nu=.3, akma=None, kademe=(1500, 6000, 24000)):
    """Herhangi bir parçanın dayanımı: «sabit» ucundan tutulur, «yuk» ucuna toplam «kuvvet» (N) dağıtılır. Üç ayrı incelikte ağla çözülür; ağ incelince sonuç oturmuyorsa GEÇMEZ.
    En büyük gerilme her incelmede artıyor ama enerji ve uzaktaki gerilme oturuyorsa bu gerçek gerilme değil keskin iç köşenin matematik tekilliğidir («tekillik»): köşeye yarıçap (fillet) verilmeli.
    Döner: sehim_mm, gerilme_MPa, uzak_gerilme_MPa, durum («oturdu» | «tekillik» | «ag_yetersiz»), hata_bandi_yuzde, guvenlik (akma verildiyse), gecti."""
    import math
    import os
    import tempfile

    import gmsh
    import numpy as np
    from build123d import export_step
    from skfem import Basis, ElementTetP2, ElementVector, FacetBasis, Functional, LinearForm, MeshTet, condense, solve, solver_iter_pcg
    from skfem.helpers import eye, sym_grad, trace
    from skfem.models.elasticity import lame_parameters, linear_elasticity
    la, mu = lame_parameters(E, nu)
    F = np.asarray(kuvvet, float)
    d = tempfile.mkdtemp()
    yol = os.path.join(d, "p.step")
    if isinstance(parca, str):
        yol = parca
    else:
        export_step(parca, yol)
    L = []
    for n in kademe:
        gmsh.initialize(interruptible=False)
        try:
            gmsh.option.setNumber("General.Terminal", 0)
            gmsh.model.occ.importShapes(yol)
            gmsh.model.occ.synchronize()
            V = sum(gmsh.model.occ.getMass(3, t) for _, t in gmsh.model.getEntities(3))
            if V <= 0:
                raise ValueError("Parça katı değil.")
            h = (V / n * 8.5) ** (1 / 3)
            gmsh.option.setNumber("Mesh.MeshSizeMax", h)
            gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 20 * (n / kademe[0]) ** (1 / 3))
            gmsh.model.mesh.generate(3)
            ni, xyz, _ = gmsh.model.mesh.getNodes()
            sira = np.zeros(int(ni.max()) + 1, int)
            sira[ni.astype(int)] = np.arange(len(ni))
            t = sira[gmsh.model.mesh.getElementsByType(4)[1].astype(int)].reshape(-1, 4).T
        finally:
            gmsh.finalize()
        kul, t = np.unique(t, return_inverse=True)
        m = MeshTet(xyz.reshape(-1, 3).T[:, kul], t.reshape(4, -1))
        el = ElementVector(ElementTetP2())
        B = Basis(m, el, intorder=3)
        fy = FacetBasis(m, el, facets=_yuzler(m, yuk), intorder=4)
        alan = Functional(lambda w: 1.0 + 0 * w.x[0]).assemble(fy)
        f = LinearForm(lambda v, w: sum(F[i] / alan * v[i] for i in range(3))).assemble(fy)
        K = linear_elasticity(la, mu).assemble(B)
        u = solve(*condense(K, f, D=B.get_dofs(_yuzler(m, sabit))), solver=solver_iter_pcg(rtol=1e-8, maxiter=20000))
        e = sym_grad(B.interpolate(u))
        s = 2 * mu * e + la * eye(trace(e), 3)
        vm = np.sqrt(np.maximum(0, .5 * ((s[0, 0] - s[1, 1]) ** 2 + (s[1, 1] - s[2, 2]) ** 2 + (s[2, 2] - s[0, 0]) ** 2) + 3 * (s[0, 1] ** 2 + s[1, 2] ** 2 + s[0, 2] ** 2))).max(axis=1)
        L.append({"h": (V / m.nelements) ** (1 / 3), "eleman": int(m.nelements), "enerji": float(.5 * u @ f), "sehim": float(np.sqrt((u[B.nodal_dofs] ** 2).sum(axis=0)).max()), "vm": vm, "mrk": m.p[:, m.t].mean(axis=1)})
    boy = np.ptp(m.p, axis=1).max()
    pay = .08 * boy
    kenar = [("xyz".index(y[1]), m.p["xyz".index(y[1])].max() if y[0] == "+" else m.p["xyz".index(y[1])].min()) for y in (sabit, yuk)]
    for x in L:      # tutulan ve yüklenen yüzün dibi: orada gerilmeyi bağlantının kendisi belirler (matematikte sonsuza gider); sayıya katılmaz
        uc = np.logical_and.reduce([abs(x["mrk"][e] - s) > pay for e, s in kenar])
        x["mesnet"] = float(x["vm"][~uc].max()) if (~uc).any() else 0.0
        if uc.any():
            x["vm"], x["mrk"] = x["vm"][uc], x["mrk"][:, uc]
    yer = L[-1]["mrk"][:, L[-1]["vm"].argmax()]      # en ince ağda gerilmenin doruğu
    for x in L:
        x["max"] = float(x["vm"].max())
        uz = np.linalg.norm(x["mrk"] - yer[:, None], axis=0) > pay
        x["uzak"] = float(np.percentile(x["vm"][uz], 99.5)) if uz.any() else x["max"]
    a, b, c = L
    fark = lambda k: abs(c[k] - b[k]) / max(abs(c[k]), 1e-12)      # noqa: E731
    r = b["h"] / c["h"]
    egim = math.log(max(c["max"], 1e-12) / max(b["max"], 1e-12)) / math.log(r), math.log(max(b["max"], 1e-12) / max(a["max"], 1e-12)) / math.log(a["h"] / b["h"])
    if fark("enerji") > .03:
        durum = "ag_yetersiz"
    elif fark("max") <= .05:
        durum = "oturdu"
    elif min(egim) > .08 and fark("uzak") <= .06:
        durum = "tekillik"
    else:
        durum = "ag_yetersiz"
    p = max(.5, min(2.0, math.log(max(abs(b["enerji"] - a["enerji"]), 1e-15) / max(abs(c["enerji"] - b["enerji"]), 1e-15)) / math.log(r)))
    g = c["max"] if durum == "oturdu" else c["uzak"]
    o = {"durum": durum, "gecti": durum == "oturdu", "sehim_mm": round(c["sehim"], 5), "gerilme_MPa": round(c["max"], 3) if durum == "oturdu" else None, "uzak_gerilme_MPa": round(c["uzak"], 3), "doruk_yeri_mm": [round(float(v), 2) for v in yer],
         "hata_bandi_yuzde": round(100 * 1.25 * fark("enerji") / (r ** p - 1), 2), "ag": [x["eleman"] for x in L], "gerilme_ag_ag": [round(x["max"], 2) for x in L]}      # Roache GCI, üç ağ: 1,25
    if durum == "tekillik":
        o["ne_yapmali"] = "%s mm yakınındaki keskin köşeye yarıçap (fillet) verip yeniden hesaplayın; oradaki en büyük gerilme gerçek değildir." % o["doruk_yeri_mm"]
    if c["mesnet"] > 1.3 * max(c["max"], 1e-12):
        o["uyari"] = "Tutulan / yüklenen yüzün hemen dibi hesaba katılmadı (orada daha yüksek gerilme var); bağlantıyı ayrıca (cıvata, kaynak) denetleyin."
    if akma:
        o["guvenlik"] = round(akma / g, 2) if g else None
        o["gecti"] = o["gecti"] and o["guvenlik"] >= 1.5
    return o
