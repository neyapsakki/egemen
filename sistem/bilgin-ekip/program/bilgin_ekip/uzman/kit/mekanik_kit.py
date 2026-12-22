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
    B, U = Basis(m, e, intorder=3), FacetBasis(m, e, facets="uc", intorder=3)
    K = linear_elasticity(*lame_parameters(E, .3)).assemble(B)
    f = LinearForm(lambda v, w: -F / (b * h) * v[2]).assemble(U)
    u = solve(*condense(K, f, D=B.get_dofs("kok")))
    s = float(-u[B.get_dofs("uc").all(["u^3"])].mean()) if len(B.get_dofs("uc").all(["u^3"])) else float(np.abs(u).max())
    y = F * L ** 3 / (3 * E * (b * h ** 3 / 12))
    return {"hesap_mm": s, "formul_mm": y, "en_buyuk_gerilme_MPa": round(F * L * (h / 2) / (b * h ** 3 / 12), 2), "gecti": abs(s - y) / y < .05}
