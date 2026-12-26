"""2.4 — Teknik şema / akış çizimi: kutular ve oklar JSON olarak verilir, düzenli bir SVG (ve PNG) çıkar. İnternetsiz, ek program yok.

{"baslik": "Ekmek üretimi", "yon": "asagi" | "saga", "kutular": [{"id": "a", "ad": "Un geldi", "not": "40 çuval", "tur": "basla|is|karar|bitir|uyari|depo"}],
 "oklar": [["a", "b", "isteğe bağlı yazı"]]}
Çizimden sonra kesin denetim: kutular üst üste binmiyor, yazı kutudan taşmıyor, her ok iki kutuyu bağlıyor, ok kutunun içinden geçmiyor."""
import json
import re
import sys
from html import escape
from pathlib import Path

RENK = {"basla": ("#E3F4EC", "#0E7C5B"), "is": ("#FFFFFF", "#22405E"), "karar": ("#FFF3D9", "#B7791F"), "bitir": ("#E3F4EC", "#0E7C5B"), "uyari": ("#FDE8E6", "#B3362B"), "depo": ("#E9EFF7", "#22405E")}
YAZI = "Inter, 'Segoe UI', Roboto, Arial, sans-serif"
PUNTO, KUCUK, SATIR = 17, 14, 22


class Hata(Exception):
    pass


def gen(s, p=PUNTO):
    """Yaklaşık yazı genişliği (geniş tahmin: taşma olmasın)."""
    return sum(.36 if c in "iıjlİI.,:;'|!()ftr " else .92 if c in "mwMWğĞ@%—" else .72 if c.isupper() else .6 for c in s) * p


def sar(s, en, p=PUNTO):
    l, k = [], ""
    for w in str(s).split():
        while gen(w, p) > en:      # çok uzun tek kelime bölünür
            n = len(w)
            while gen(w[:n], p) > en:
                n -= 1
            if k:
                l.append(k)
                k = ""
            l.append(w[:n])
            w = w[n:]
        y = (k + " " + w).strip()
        if gen(y, p) > en and k:
            l.append(k)
            k = w
        else:
            k = y
    return l + ([k] if k else [])


def oku(v):
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError as e:
            raise Hata("Şema JSON olarak okunamadı: %s" % e) from None
    K, O = [], []
    for i, x in enumerate(v.get("kutular") or []):
        x = x if isinstance(x, dict) else {"ad": str(x)}
        k = dict(id=str(x.get("id") or x.get("ad") or i), ad=str(x.get("ad") or x.get("id") or "").strip(), not_=str(x.get("not") or "").strip(), tur=x.get("tur") if x.get("tur") in RENK else "is")
        if not k["ad"]:
            raise Hata("%d. kutunun adı yok." % (i + 1))
        K.append(k)
    if not 1 <= len(K) <= 80:
        raise Hata("1-80 kutu olmalı.")
    if len({k["id"] for k in K}) != len(K):
        raise Hata("Kutu kimlikleri (id) birbirinden farklı olmalı.")
    no = {k["id"]: i for i, k in enumerate(K)}
    for a, i in [(k["ad"], i) for i, k in enumerate(K)]:
        no.setdefault(a, i)
    for x in v.get("oklar") or []:
        a, b, y = (x.get("a") or x.get("kimden"), x.get("b") or x.get("kime"), x.get("yazi", "")) if isinstance(x, dict) else (list(x) + [""])[:3]
        for q in (a, b):
            if str(q) not in no:
                raise Hata("Ok, olmayan bir kutuya gidiyor: «%s»" % q)
        if no[str(a)] != no[str(b)]:
            O.append((no[str(a)], no[str(b)], str(y or "").strip()))
    return str(v.get("baslik") or "").strip(), v.get("yon") == "saga", K, O


def yerlestir(v):
    bas, saga, K, O = oku(v)
    n = len(K)
    # döngüleri kır (derinlik öncelikli), katmanla
    ard, dur, geri = [[] for _ in K], [0] * n, set()
    for i, (a, b, _) in enumerate(O):
        ard[a].append((b, i))
    for kok in [i for i in range(n) if not any(b == i for _, b, _ in O)] + list(range(n)):
        if dur[kok]:
            continue
        yig = [(kok, iter(ard[kok]))]
        dur[kok] = 1
        while yig:
            u, it = yig[-1]
            for b, i in it:
                if dur[b] == 1:
                    geri.add(i)
                elif not dur[b]:
                    dur[b] = 1
                    yig.append((b, iter(ard[b])))
                    break
            else:
                dur[u] = 2
                yig.pop()
    E = [((b, a) if i in geri else (a, b)) + (i,) for i, (a, b, _) in enumerate(O)]
    kat = [0] * n
    for _ in range(n):
        d = False
        for a, b, _i in E:
            if kat[b] < kat[a] + 1:
                kat[b], d = kat[a] + 1, True
        if not d:
            break
    # sanal düğümler: uzun ok, aradaki katmanlardan boş yer alarak geçer (kutunun içinden geçmez)
    D = [dict(kutu=i, kat=kat[i]) for i in range(n)]
    yol = {}
    for a, b, i in E:
        z = [a]
        for c in range(kat[a] + 1, kat[b]):
            D.append(dict(kutu=None, kat=c))
            z.append(len(D) - 1)
        yol[i] = z + [b]
    KT = [[] for _ in range(max(kat) + 1)]
    for i, d in enumerate(D):
        KT[d["kat"]].append(i)
    ust, alt = [[] for _ in D], [[] for _ in D]
    for z in yol.values():
        for a, b in zip(z, z[1:]):
            alt[a].append(b), ust[b].append(a)
    def kesisme(KT):
        sr = {i: j for k in KT for j, i in enumerate(k)}
        t = 0
        for k in KT[:-1]:
            e = [(sr[a], sr[b]) for a in k for b in alt[a]]
            t += sum((p[0] - q[0]) * (p[1] - q[1]) < 0 for x, p in enumerate(e) for q in e[:x])
        return t
    iyi, enaz = [list(k) for k in KT], kesisme(KT)
    for tur in range(16):
        for k in (KT[1:] if tur % 2 == 0 else KT[-2::-1]):
            sr = {i: j for q in KT for j, i in enumerate(q)}
            kom = ust if tur % 2 == 0 else alt
            k.sort(key=lambda i: (sum(sr[j] for j in kom[i]) / len(kom[i]) if kom[i] else sr[i]))
        t = kesisme(KT)
        if t < enaz:
            iyi, enaz = [list(k) for k in KT], t
    KT = iyi
    # boyutlar
    for d in D:
        if d["kutu"] is None:
            d.update(w=16, h=16)
            continue
        k = K[d["kutu"]]
        en = 190 if k["tur"] != "karar" else 200
        k["s"], k["n"] = sar(k["ad"], en), sar(k["not_"], en, KUCUK) if k["not_"] else []
        g = max([gen(x) for x in k["s"]] + [gen(x, KUCUK) for x in k["n"]])
        d.update(w=max(120, g + 36 + (24 if k["tur"] == "karar" else 0)), h=len(k["s"]) * SATIR + len(k["n"]) * 19 + 28)
    A, B = ("h", "w") if saga else ("w", "h")      # A: katman içi, B: katmanlar arası
    ara, kat_ara = 34, 64 + (30 if any(y for _, _, y in O) else 0) + (30 if saga else 0)
    p = 0
    for k in KT:
        x = 0
        for i in k:
            D[i]["a"], D[i]["b"], D[i]["bant"] = x + D[i][A] / 2, p + max(D[j][B] for j in k) / 2, max(D[j][B] for j in k)
            x += D[i][A] + ara
        p += max(D[j][B] for j in k) + kat_ara
    for tur in range(40):      # komşularının ortasına çek, sıra ve aralık korunur
        for k in (KT if tur % 2 == 0 else KT[::-1]):
            hed = [(lambda q: sum(D[j]["a"] for j in q) / len(q) if q else D[i]["a"])(ust[i] + alt[i]) for i in k]
            y = []
            for i, h in zip(k, hed):
                y.append(h if not y else max(h, y[-1] + (D[k[len(y) - 1]][A] + D[i][A]) / 2 + ara))
            kay = sum(a - b for a, b in zip(y, hed)) / len(k)
            for i, a in zip(k, y):
                D[i]["a"] = a - kay
    sol = min(d["a"] - d[A] / 2 for d in D)
    en = max(d["a"] + d[A] / 2 for d in D) - sol
    P, ust_ = 40, 40 + (len(sar(bas, 760, 26)) * 34 + 16 if bas else 0)
    for d in D:
        a, b = d["a"] - sol, d["b"]
        d["x"], d["y"] = (P + b, ust_ + a) if saga else (P + a, ust_ + b)
    boy = p - kat_ara
    W, H = (boy, en) if saga else (en, boy)
    Wb = max([gen(x, 26) for x in sar(bas, 760, 26)] or [0])
    kay = max(0, (Wb - W) / 2)
    for d in D:
        d["x"] += kay
    return dict(bas=bas, saga=saga, K=K, O=O, D=D, yol=yol, geri=geri, W=max(W, Wb) + 2 * P, H=H + ust_ + P)


def _uclar(s, i):
    D, z = s["D"], s["yol"][i]
    n = []
    for j, u in enumerate(z):
        d = D[u]
        for yon in (-1, 1):
            if (j == 0 and yon < 0) or (j == len(z) - 1 and yon > 0):
                continue
            m = [d["w" if s["saga"] else "h"] / 2, d["bant"] / 2]      # kutunun kenarı, sonra katman bandının kenarı: kıvrım yalnız iki bant arasında
            if m[1] - m[0] < 1:
                m = m[1:] if d["kutu"] is None else m[:1]
            for u_ in (m if yon > 0 else m[::-1]):
                n.append((d["x"] + yon * u_, d["y"]) if s["saga"] else (d["x"], d["y"] + yon * u_))
    return n[::-1] if i in s["geri"] else n


def ciz(v):
    s = yerlestir(v)
    c = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="%s">' % (s["W"], s["H"], s["W"], s["H"], YAZI.replace('"', "'")),
         '<defs><marker id="o" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#5B6B7B"/></marker></defs>',
         '<rect width="100%" height="100%" fill="#F7F9FA"/>']
    for j, x in enumerate(sar(s["bas"], 760, 26) if s["bas"] else []):
        c.append('<text x="%.1f" y="%.1f" font-size="26" font-weight="700" fill="#14263A" text-anchor="middle">%s</text>' % (s["W"] / 2, 52 + j * 34, escape(x)))
    yaz = []
    for i, (_, _, y) in enumerate(s["O"]):
        n = _uclar(s, i)
        d = "M%.1f %.1f" % n[0]
        for p, q in zip(n, n[1:]):
            o = (p[0] + q[0]) / 2 if s["saga"] else (p[1] + q[1]) / 2
            d += (" C%.1f %.1f %.1f %.1f %.1f %.1f" % ((o, p[1], o, q[1]) + q if s["saga"] else (p[0], o, q[0], o) + q))
        c.append('<path d="%s" fill="none" stroke="#5B6B7B" stroke-width="2" marker-end="url(#o)"/>' % d)
        if y:
            p, q = max(zip(n, n[1:]), key=lambda z: abs(z[0][0] - z[1][0]) + abs(z[0][1] - z[1][1])) if len(s["yol"][i]) == 2 else (n[0], n[1])
            yaz.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, sar(y, 150, KUCUK)))
    for d in s["D"]:
        if d["kutu"] is None:
            continue
        k = s["K"][d["kutu"]]
        ic, dis = RENK[k["tur"]]
        r = d["h"] / 2 if k["tur"] in ("basla", "bitir") else 10
        x, y = d["x"] - d["w"] / 2, d["y"] - d["h"] / 2
        if k["tur"] == "karar":
            u = 16
            c.append('<path d="M%.1f %.1fh%.1fl%d %.1fl-%d %.1fh-%.1fl-%d -%.1fz" fill="%s" stroke="%s" stroke-width="2"/>' % (x + u, y, d["w"] - 2 * u, u, d["h"] / 2, u, d["h"] / 2, d["w"] - 2 * u, u, d["h"] / 2, ic, dis))
        else:
            c.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, d["w"], d["h"], r, ic, dis))
        t = y + 14
        for q in k["s"]:
            c.append('<text x="%.1f" y="%.1f" font-size="%d" font-weight="600" fill="#14263A" text-anchor="middle">%s</text>' % (d["x"], t + 16, PUNTO, escape(q)))
            t += SATIR
        for q in k["n"]:
            c.append('<text x="%.1f" y="%.1f" font-size="%d" fill="#5B6B7B" text-anchor="middle">%s</text>' % (d["x"], t + 14, KUCUK, escape(q)))
            t += 19
    for x, y, l in yaz:
        g = max(gen(q, KUCUK) for q in l) + 12
        c.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="#F7F9FA"/>' % (x - g / 2, y - len(l) * 9 - 3, g, len(l) * 18 + 6))
        for j, q in enumerate(l):
            c.append('<text x="%.1f" y="%.1f" font-size="%d" font-weight="600" fill="#0E7C5B" text-anchor="middle">%s</text>' % (x, y - len(l) * 9 + 14 + j * 18, KUCUK, escape(q)))
    return "".join(c) + "</svg>", s


def denetle(s):
    h, B = [], [d for d in s["D"] if d["kutu"] is not None]
    ad = lambda d: s["K"][d["kutu"]]["ad"]
    for i, a in enumerate(B):
        if a["x"] - a["w"] / 2 < 0 or a["x"] + a["w"] / 2 > s["W"] or a["y"] + a["h"] / 2 > s["H"]:
            h.append("kutu resmin dışına taşıyor: " + ad(a))
        for b in B[:i]:
            if abs(a["x"] - b["x"]) < (a["w"] + b["w"]) / 2 and abs(a["y"] - b["y"]) < (a["h"] + b["h"]) / 2:
                h.append("kutular üst üste: %s / %s" % (ad(a), ad(b)))
    for i, (u, w, _) in enumerate(s["O"]):
        n = _uclar(s, i)
        for p, q in zip(n, n[1:]):
            for t in range(1, 20):
                t /= 20
                m = 3 * t * t - 2 * t * t * t      # S eğrisi
                lin = 1.5 * t * (1 - t) ** 2 + 1.5 * t * t * (1 - t) + t ** 3
                x, y = (p[0] + (q[0] - p[0]) * lin, p[1] + (q[1] - p[1]) * m) if s["saga"] else (p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * lin)
                for d in B:
                    if d["kutu"] not in (u, w) and abs(x - d["x"]) < d["w"] / 2 - 2 and abs(y - d["y"]) < d["h"] / 2 - 2:
                        h.append("ok kutunun içinden geçiyor: %s → %s, %s" % (s["K"][u]["ad"], s["K"][w]["ad"], ad(d)))
    return sorted(set(h))


def yap(v, hedef, png=True):
    svg, s = ciz(v)
    h = denetle(s)
    if h:
        raise Hata("Şema düzgün çizilemedi: " + "; ".join(h[:5]))
    p = Path(hedef).with_suffix(".svg")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg, encoding="utf-8")
    cik = [p]
    if png:
        try:
            from playwright.sync_api import sync_playwright
            from .html import _chromium
            with sync_playwright() as pw:
                t = _chromium(pw)
                o = min(2.0, 4000 / max(s["W"], s["H"]))
                y = t.new_page(viewport={"width": int(s["W"]) + 1, "height": int(s["H"]) + 1}, device_scale_factor=max(.5, o))
                y.set_content("<body style='margin:0'>" + svg)
                tas = y.evaluate("[...document.querySelectorAll('text')].filter(t=>{const b=t.getBBox();return b.x<0||b.x+b.width>%f}).length" % s["W"])
                y.screenshot(path=str(p.with_suffix(".png")))
                t.close()
            if tas:
                raise Hata("Şemada yazı taşıyor.")
            cik.append(p.with_suffix(".png"))
        except ImportError:
            pass
    return cik, "%d kutu, %d ok; üst üste binme ve taşma yok" % (len(s["K"]), len(s["O"]))


def arac(b, kutular, oklar, baslik="", yon="asagi", dosya_adi="sema"):
    try:
        c, bilgi = yap({"baslik": baslik, "yon": yon or "asagi", "kutular": kutular, "oklar": oklar}, b.calisma / (re.sub(r"[^\w-]+", "-", re.sub(r"(?i)\.(png|svg|pdf|jpe?g)$", "", str(dosya_adi or "").strip()) or "sema").strip("-")[:60] or "sema"))
    except (Hata, ValueError, KeyError, TypeError, AttributeError) as e:
        return "HATA. %s" % e
    for p in c:
        b.degisiklik.append("yazıldı: %s" % p)
    b.kanitlar.append({"sema": str(c[0]), "bilgi": bilgi})
    return "Şema hazır: %s (%s)." % (", ".join(p.name for p in c), bilgi)


if __name__ == "__main__":
    try:
        _c, _b = yap(open(sys.argv[1], encoding="utf-8-sig").read(), sys.argv[2])
        print("✔ %s: %s" % (_b, ", ".join(map(str, _c))))
    except Hata as _e:
        print("HATA. %s" % _e)
        raise SystemExit(1) from None
