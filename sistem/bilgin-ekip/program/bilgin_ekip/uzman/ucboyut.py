"""3 boyutlu parça ustası: denetim, ölçü, kesit (delik çapı), onarım, görüntü, biçim çevirme.

  python -m bilgin_ekip.uzman.ucboyut denetle parca.stl [--olcu 40x20x10] [--tolerans 0.2]
  python -m bilgin_ekip.uzman.ucboyut kesit   parca.stl 5            (z=5 mm'de dış ölçü ve delik çapları)
  python -m bilgin_ekip.uzman.ucboyut onar    parca.stl
  python -m bilgin_ekip.uzman.ucboyut resim   parca.stl              (dört yönden tek PNG; resme_bak ile bakılır)
  python -m bilgin_ekip.uzman.ucboyut cevir   parca.stl parca.glb    (glb: Bilgin Depo'da telefondan döndürerek bakmak için)"""
import math
import sys
from pathlib import Path

BASKI = {".stl", ".3mf"}
UZANTI = BASKI | {".glb", ".gltf", ".obj", ".ply", ".off"}
TABLA = (256, 256, 256)      # yaygın yazıcı tablası (mm); aşınca yalnız bilgi verilir


def yukle(p):
    import trimesh
    s = trimesh.load(str(p))
    if hasattr(s, "geometry"):
        if not s.geometry:
            raise ValueError("dosyada geometri yok")
        m = s.to_geometry() if hasattr(s, "to_geometry") else s.dump(concatenate=True)
    else:
        m = s
    if not hasattr(m, "faces") or not len(m.faces):
        raise ValueError("dosyada üçgen yok")
    return m


def denetle(p, olcu=None, tolerans=0.2):
    """(geçti, [sorun], [bilgi])"""
    import numpy as np
    u = Path(p).suffix.lower()
    try:
        m = yukle(p)
    except Exception as e:      # noqa: BLE001
        return False, ["açılmıyor: %s" % str(e)[:200]], []
    m.merge_vertices()
    sorun, b = [], m.bounds[1] - m.bounds[0]
    if not np.isfinite(m.vertices).all():
        return False, ["bozuk köşe (sayı olmayan koordinat)"], []
    birim, not_ = "mm" if u in BASKI else "birim", ""
    if u in (".glb", ".gltf"):      # 2.7.2 (iş 142): glTF metre + Y yukarıdır; doğru dosyaya «0,08 birim, istenen 80» deniyordu, ajan dosyayı bozup 80 metrelik yaptı
        if max(b) < 10:
            b, birim = np.array([b[0], b[2], b[1]]) * 1000, "mm"
        else:
            birim, not_ = "mm", "birimi metre değil mm yazılmış: telefonda 1000 kat büyük açılır; doğrusu «ucboyut cevir parca.stl parca.glb»"
    bilgi = ["%s × %s × %s %s" % (*("%g" % round(float(x), 2) for x in b), birim), "%d üçgen" % len(m.faces)] + ([not_] if not_ else [])
    if min(b) <= 0:
        sorun.append("kalınlığı yok (düz yüzey)")
    if u in BASKI:
        if not m.is_watertight:
            import collections
            say = collections.Counter(map(tuple, m.edges_sorted.tolist()))
            sorun.append("su geçirir: %d açık / %d fazla kenar var; yazıcı doğru dilimleyemez" % (sum(1 for v in say.values() if v == 1),
                                                                                         sum(1 for v in say.values() if v > 2)))
        elif not m.is_winding_consistent:
            sorun.append("yüzey yönleri karışık")
        elif m.volume <= 0:
            sorun.append("yüzeyler içe dönük (hacim eksi)")
        else:
            bilgi.append("hacim %.1f cm³, PLA dolu ≈ %.0f g" % (m.volume / 1000, m.volume / 1000 * 1.24))
            n = m.body_count
            if n > 1:
                bilgi.append("%d ayrı gövde (bilerek değilse birleştir)" % n)
        if max(b) < 1:
            sorun.append("en büyük ölçü 1 mm'den küçük; birim metre olmuş olabilir (1000 ile çarp)")
        if any(x > y for x, y in zip(sorted(b), sorted(TABLA))):
            bilgi.append("256 mm'lik tablaya sığmaz")
    if olcu:
        for ad, var, ist in zip("XYZ", b, olcu):
            if ist and abs(var - ist) > tolerans:
                sorun.append("%s ölçüsü %.2f, istenen %.2f mm" % (ad, var, ist))
    return not sorun, sorun, bilgi


def kesit(p, z):
    """[{dis:(gen, boy), delikler:[{cap, x, y, yuvarlak}]}]"""
    m = yukle(p)
    k = m.section(plane_origin=[0, 0, float(z)], plane_normal=[0, 0, 1])
    if k is None:
        return []
    import numpy as np
    d, don = k.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -float(z)], [0, 0, 0, 1.0]])) if hasattr(k, "to_2D") else k.to_planar()
    l = []
    for c in d.polygons_full:
        x0, y0, x1, y1 = c.bounds
        dl = []
        for i in c.interiors:
            from shapely.geometry import Polygon
            q = Polygon(i)
            cap = 2 * math.sqrt(q.area / math.pi)
            a0, b0, a1, b1 = q.bounds
            dl.append({"cap": round(cap, 2), "x": round(q.centroid.x, 2), "y": round(q.centroid.y, 2),
                       "yuvarlak": abs((a1 - a0) - (b1 - b0)) < 0.05 * max(cap, 0.1) and abs((a1 - a0) - cap) < 0.05 * max(cap, 0.1)})
        l.append({"dis": (round(x1 - x0, 2), round(y1 - y0, 2)), "delikler": dl})
    return l


def _delik_kapat(m):
    """Açık kenar halkalarını (köşeleri tek yönlü zincirleyip) ortadan yelpazeyle kapatır."""
    import numpy as np
    import trimesh
    e = m.edges
    say = {}
    for a, b in e.tolist():
        say[(min(a, b), max(a, b))] = say.get((min(a, b), max(a, b)), 0) + 1
    sonraki = {b: a for a, b in e.tolist() if say[(min(a, b), max(a, b))] == 1}      # karşı yönde dolaş: normaller dışa baksın
    v, f = m.vertices.tolist(), m.faces.tolist()
    while sonraki:
        bas, halka = next(iter(sonraki)), []
        k = bas
        while k in sonraki and len(halka) < 100000:
            halka.append(k)
            k = sonraki.pop(k)
        if k != bas or len(halka) < 3:
            continue
        if len(halka) == 3:
            f.append(halka)
            continue
        try:      # düzlemsel (içbükey de olabilir) halka: düzleme izdüşürüp düzgün üçgenle
            import manifold3d as M
            k3 = np.array([v[i] for i in halka])
            ort = k3 - k3.mean(axis=0)
            _, sv, vt = np.linalg.svd(ort, full_matrices=False)
            if sv[2] < 1e-3 * max(sv[0], 1e-9):
                iki = ort @ vt[:2].T
                alan = 0.5 * np.sum(iki[:, 0] * np.roll(iki[:, 1], -1) - np.roll(iki[:, 0], -1) * iki[:, 1])
                if alan < 0:
                    iki = iki * [1, -1]
                u3 = np.asarray(M.triangulate([iki.astype(np.float64)]))
                if len(u3) == len(halka) - 2:
                    f += [[halka[int(i)] for i in t] for t in u3]
                    continue
        except Exception:      # noqa: BLE001 — olmadı: yelpaze
            pass
        v.append(np.mean([v[i] for i in halka], axis=0).tolist())
        f += [[halka[i], halka[(i + 1) % len(halka)], len(v) - 1] for i in range(len(halka))]
    return trimesh.Trimesh(vertices=v, faces=f, process=True)


def onar(p, hedef=None):
    import trimesh
    m = yukle(p)
    m.merge_vertices()
    m.update_faces(m.unique_faces())
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    trimesh.repair.fix_winding(m)
    if not m.is_watertight:
        m = _delik_kapat(m)
    trimesh.repair.fix_normals(m)
    if not m.is_watertight:
        try:
            import manifold3d as M
            import numpy as np
            k = M.Manifold(M.Mesh(vert_properties=np.asarray(m.vertices, dtype=np.float32), tri_verts=np.asarray(m.faces, dtype=np.uint32)))
            if not k.is_empty():
                y = k.to_mesh()
                m = trimesh.Trimesh(vertices=y.vert_properties[:, :3], faces=y.tri_verts)
        except Exception:      # noqa: BLE001
            pass
    hedef = hedef or Path(p).with_name(Path(p).stem + "-onarilmis.stl")
    m.export(str(hedef))
    return str(hedef), m.is_watertight


def resim(p, hedef=None, en=560):
    """Dört yönden gölgeli görüntü (ekran kartı gerekmez)."""
    import numpy as np
    from PIL import Image, ImageDraw
    m = yukle(p)
    f, v = m.faces, m.vertices - m.bounds.mean(axis=0)
    if len(f) > 400000:
        f = f[np.linspace(0, len(f) - 1, 400000).astype(int)]
    v = v / (np.linalg.norm(m.extents) or 1) * en * 0.92
    tuval = Image.new("RGB", (en * 2, en * 2), "#f3f5f7")
    c = ImageDraw.Draw(tuval)
    kapali = bool(m.is_watertight)
    t = v[f]
    nr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    u = np.linalg.norm(nr, axis=1)
    nr = nr / np.where(u == 0, 1, u)[:, None]
    for i, (ad, az, yk) in enumerate((("izometrik", 45, 30), ("on", 0, 0), ("sag", 90, 0), ("ust", 0, 90))):
        a, e = math.radians(az), math.radians(yk)
        sag = np.array([math.cos(a), math.sin(a), 0])
        ileri = np.array([-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)])
        yukari = np.cross(sag, ileri)
        ox, oy = (i % 2) * en + en / 2, (i // 2) * en + en / 2
        kose = np.stack([ox + t @ sag, oy - t @ yukari], axis=-1)
        sira = np.argsort(-(t @ ileri).mean(axis=1))
        if kapali:
            sira = sira[(nr @ -ileri)[sira] > 0]
        isik = np.clip(0.35 + 0.65 * np.abs(nr @ ((-ileri + yukari * 0.6 - sag * 0.4) / np.linalg.norm(-ileri + yukari * 0.6 - sag * 0.4))), 0, 1)
        renk = (np.array([96, 150, 205]) * isik[:, None]).astype(int)
        for p3, r in zip(kose[sira].reshape(-1, 6).tolist(), map(tuple, renk[sira].tolist())):
            c.polygon(p3, fill=r)
        c.text(((i % 2) * en + 10, (i // 2) * en + 8), ad, fill="#333")
    b = m.extents
    c.text((10, en * 2 - 18), "%.1f x %.1f x %.1f" % tuple(b), fill="#333")
    c.line([(en, 0), (en, en * 2)], fill="#cfd6dd")
    c.line([(0, en), (en * 2, en)], fill="#cfd6dd")
    hedef = hedef or Path(p).with_name(Path(p).stem + "-gorunum.png")
    tuval.save(str(hedef))
    return str(hedef)


def cevir(p, hedef):
    m = yukle(p)
    if Path(hedef).suffix.lower() in (".glb", ".gltf") and Path(p).suffix.lower() in BASKI | {".obj", ".ply", ".off"}:
        import numpy as np      # baskı dosyası Z yukarı + mm; glTF Y yukarı + metre
        m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]]))
        m.apply_scale(0.001)
    m.export(str(hedef))
    return str(hedef)


def main(a):
    if len(a) < 2:
        print(__doc__)
        return 2
    k, p = a[0], a[1]
    if k == "denetle" and Path(p).suffix.lower() in (".step", ".stp"):      # STEP'in denetçisi stüdyoda
        from . import denetle as _d
        ok, _, y = _d(p)
        print(y)
        return 0 if ok is not False else 1
    if k == "denetle":
        o = [float(x) for x in a[a.index("--olcu") + 1].lower().split("x")] if "--olcu" in a else None
        ok, s, b = denetle(p, o, float(a[a.index("--tolerans") + 1]) if "--tolerans" in a else 0.2)
        print("\n".join(["✔ SORUN YOK" if ok else "✘ SORUN VAR"] + ["- " + x for x in s] + ["· " + x for x in b]))
        return 0 if ok else 1
    if k == "kesit":
        for c in kesit(p, a[2]) or [None]:
            if c is None:
                print("bu yükseklikte parça yok")
                break
            print("dış %s × %s mm" % c["dis"])
            for d in c["delikler"]:
                print("  delik: çap %s mm, merkez (%s, %s)%s" % (d["cap"], d["x"], d["y"], "" if d["yuvarlak"] else " — yuvarlak değil"))
        return 0
    if k == "onar":
        r = onar(p)
        print("%s — %s\nKapatılan yüzeyin biçimi TAHMİNDİR; ölçüyü «denetle» ve «resim» ile yeniden doğrula." % (r[0], "su geçirmez ✔" if r[1] else "hâlâ açık ✘"))
        return 0
    if k == "resim":
        print(resim(p))
        return 0
    if k == "cevir":
        print(cevir(p, a[2]))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
