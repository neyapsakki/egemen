"""2.7.6 — Etiketli makine / alet / beden çizimi (svg + png). Etiketleri kendisi iki yana dizer, çizgiler kesişmez, yazı taşmaz; boşta duran (hiçbir şeye değmeyen) parçayı bulur.

from cizim_kit import Cizim
c = Cizim("Spiral hamur yoğurma makinesi", 1000, 760)              # yalnız çizim alanı; etiket sütunlarını kendisi ekler
c.kutu("govde", 90, 120, 200, 560, renk="beyaz", kose=18)          # ad, sol, üst, en, boy
c.daire("kasnak", 190, 260, 60, renk="celik")
c.cokgen("tekne", [(400, 430), (840, 430), (800, 650), (440, 650)], renk="celik")
c.boru("spiral", [(620, 300), (680, 360), (560, 440), (680, 520), (620, 610)], 22, renk="celik")      # kıvrımlı kalın çizgi
c.ok((520, 700), (720, 700), "tekne döner")                        # hareket oku, yazısıyla
c.etiket("govde", "Elektrik motoru", "kayışı çevirir")             # parça adı, başlık, kısa açıklama (isteğe bağlı)
print(c.kaydet("sema.svg"))                                        # {"dosya","resim","sorun":[...]}"""
import html
import math
import os

RENK = {"celik": ("#f4f7fa", "#aab6c4", "#5f6f82"), "koyu": ("#7c8ba0", "#4a586c", "#263243"), "beyaz": ("#ffffff", "#e3e9f0", "#a9b5c4"), "hamur": ("#fff3d9", "#f0d49c", "#c79a4e"), "kirmizi": ("#ff9d8f", "#d8503f", "#7f231a"),
        "mavi": ("#a9d4ff", "#4a8fd8", "#1d4f8a"), "yesil": ("#b8ecc4", "#4fae6a", "#1f6337"), "sari": ("#fff0a8", "#f2c230", "#8f6a08"), "turuncu": ("#ffd3a3", "#ef8d32", "#8f4a0c"), "siyah": ("#59626e", "#2b323b", "#0f1318"), "su": ("#dff4ff", "#8fd0f2", "#3a86b0"), "ahsap": ("#e6c08d", "#b98549", "#6b431c")}


class Cizim:
    def __init__(self, baslik, en=1000, boy=700, alt=""):
        self.baslik, self.en, self.boy, self.alt = baslik, en, boy, alt
        self.p, self.kutular, self.etiketler, self.sorun, self._g = [], {}, [], [], set()

    # ---- parçalar
    def _dolgu(self, renk, yon="v"):
        if renk not in RENK:
            raise ValueError("Renk şunlardan biri olmalı: " + ", ".join(RENK))
        self._g.add((renk, yon))
        return 'fill="url(#%s_%s)" stroke="%s" stroke-width="2"' % (renk, yon, RENK[renk][2])

    def _yer(self, ad, x0, y0, x1, y1, n):
        if ad in self.kutular:
            raise ValueError("«%s» adı iki kez kullanılmış; her parçaya ayrı ad ver." % ad)
        self.kutular[ad] = (x0, y0, x1, y1, n)
        if x0 < -2 or y0 < -2 or x1 > self.en + 2 or y1 > self.boy + 2:
            self.sorun.append("«%s» çizim alanından taşıyor" % ad)

    def kutu(self, ad, x, y, en, boy, renk="celik", kose=6, yatik=False):
        self.p.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" %s/>' % (x, y, en, boy, min(kose, en / 2, boy / 2), self._dolgu(renk, "v" if yatik or en > boy else "h")))
        self._yer(ad, x, y, x + en, y + boy, [(x + en * i / 6, y + boy * j / 6) for i in range(7) for j in range(7) if i in (0, 6) or j in (0, 6)])

    def daire(self, ad, x, y, r, renk="celik", delik=0):
        self.p.append('<circle cx="%g" cy="%g" r="%g" %s/>' % (x, y, r, self._dolgu(renk, "r")))
        if delik:
            self.p.append('<circle cx="%g" cy="%g" r="%g" fill="#22303f"/>' % (x, y, delik))
        self._yer(ad, x - r, y - r, x + r, y + r, [(x + r * math.cos(a), y + r * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]])

    def cokgen(self, ad, noktalar, renk="celik"):
        self.p.append('<path d="M%s Z" stroke-linejoin="round" %s/>' % (" L".join("%g %g" % q for q in noktalar), self._dolgu(renk)))
        self._nokta(ad, noktalar, True)

    def yol(self, ad, noktalar, renk="celik"):
        """Kapalı, yumuşak kenarlı şekil (hamur, organ, yaprak)."""
        n = len(noktalar)
        o = [((noktalar[i][0] + noktalar[(i + 1) % n][0]) / 2, (noktalar[i][1] + noktalar[(i + 1) % n][1]) / 2) for i in range(n)]
        self.p.append('<path d="M%g %g %s Z" %s/>' % (*o[-1], " ".join("Q%g %g %g %g" % (*noktalar[i], *o[i]) for i in range(n)), self._dolgu(renk)))
        self._nokta(ad, o, True)

    def boru(self, ad, noktalar, kalin=14, renk="celik", keskin=False):
        """Boru, mil, spiral, kayış, kablo: kalın çizgi (keskin=False → kıvrımlı)."""
        n, a, k, u = noktalar, RENK[renk][0], RENK[renk][1], RENK[renk][2]
        if keskin or len(n) < 3:
            d = "M" + " L".join("%g %g" % q for q in n)
        else:
            d = "M%g %g" % n[0]
            for i in range(1, len(n) - 1):
                b = n[-1] if i == len(n) - 2 else ((n[i][0] + n[i + 1][0]) / 2, (n[i][1] + n[i + 1][1]) / 2)
                d += " Q%g %g %g %g" % (*n[i], *b)
        for w, r in ((kalin + 4, u), (kalin, k), (kalin * .35, a)):
            self.p.append('<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>' % (d, r, w))
        l = []
        for (x, y), (z, t) in zip(n, n[1:]):
            l += [(x + (z - x) * i / 8, y + (t - y) * i / 8) for i in range(9)]
        self._nokta(ad, l, False, kalin / 2)

    def _nokta(self, ad, l, kapali, pay=0):
        if kapali:
            l = [(a[0] + (b[0] - a[0]) * i / 6, a[1] + (b[1] - a[1]) * i / 6) for a, b in zip(l, l[1:] + l[:1]) for i in range(6)]
        self._yer(ad, min(x for x, _ in l) - pay, min(y for _, y in l) - pay, max(x for x, _ in l) + pay, max(y for _, y in l) + pay, l)

    def ok(self, a, b, yazi="", renk="#e0452f", bukum=0):
        """Hareket / akış oku. bukum: + sola, − sağa bükülür (dönüş göstermek için)."""
        mx, my, dx, dy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0] - a[0], b[1] - a[1]
        u = math.hypot(dx, dy) or 1
        q = (mx + dy / u * bukum, my - dx / u * bukum)
        self.p.append('<path d="M%g %g Q%g %g %g %g" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round" marker-end="url(#uc)"/>' % (*a, *q, *b, renk))
        if yazi:
            x, y = (a[0] + 2 * q[0] + b[0]) / 4, (a[1] + 2 * q[1] + b[1]) / 4
            e = len(yazi) * 9.2
            x = max(e / 2 + 6, min(self.en - e / 2 - 6, x))
            self.p.append('<text x="%g" y="%g" class="h">%s</text>' % (x, y - 12 if y > 30 else y + 28, html.escape(yazi)))

    def etiket(self, ad, baslik, aciklama="", yer=None):
        """yer: parçanın üstünde çizginin değeceği nokta (x, y); verilmezse kenara yakın uygun nokta seçilir."""
        if ad not in self.kutular:
            raise ValueError("«%s» diye bir parça yok. Var olanlar: %s" % (ad, ", ".join(self.kutular)))
        self.etiketler.append([ad, baslik, aciklama, yer])

    # ---- denetim ve kayıt
    def _kopuk(self):
        def deg(a, b):
            if a[0] > b[2] + 5 or b[0] > a[2] + 5 or a[1] > b[3] + 5 or b[1] > a[3] + 5:
                return False
            return True
        l = list(self.kutular)
        if len(l) < 2:
            return []
        grup, sira = {l[0]}, [l[0]]
        while sira:
            x = sira.pop()
            for y in l:
                if y not in grup and deg(self.kutular[x], self.kutular[y]):
                    grup.add(y)
                    sira.append(y)
        return [x for x in l if x not in grup]

    def kaydet(self, dosya="sema.svg"):
        sorun = list(dict.fromkeys(self.sorun))
        k = self._kopuk()
        if k:
            sorun.append("boşta duran parça (hiçbir şeye değmiyor): %s. Gerçekte neye bağlıysa ona değdir" % ", ".join(k))
        adsiz = [x for x in self.kutular if x not in {e[0] for e in self.etiketler}]
        SUT, UST, AR = 300, 96 if self.alt else 76, 16
        sol, sag = [], []
        for e in self.etiketler:
            x0, y0, x1, y1, n = self.kutular[e[0]]
            yan = sol if ((e[3][0] if e[3] else (x0 + x1) / 2) < self.en / 2) else sag
            yan.append(e)
        while len(sol) > len(sag) + 3:      # iki yan dengeli: ortaya en yakın olan karşıya geçer
            sag.append(sol.pop(max(range(len(sol)), key=lambda i: self._ort(sol[i]))))
        while len(sag) > len(sol) + 3:
            sol.append(sag.pop(min(range(len(sag)), key=lambda i: self._ort(sag[i]))))
        W, ciz = self.en + 2 * SUT, []

        def sar(m, n):
            s = [""]
            for w in m.split():
                if s[-1] and len(s[-1]) + len(w) + 1 > n:
                    s.append(w)
                else:
                    s[-1] = (s[-1] + " " + w).strip()
            return s
        H = UST + self.boy + 24
        for yan, l in ((0, sol), (1, sag)):
            b = []
            for e in l:
                x0, y0, x1, y1, n = self.kutular[e[0]]
                p = e[3] or min(n, key=lambda q: (q[0] if yan == 0 else -q[0]) + .15 * abs(q[1] - (y0 + y1) / 2))
                t, a = sar(e[1], 25), sar(e[2], 34)
                b.append([p, t, a if e[2] else [], 24 * len(t) + (19 * len(a) if e[2] else 0) + 10])
            b.sort(key=lambda z: z[0][1])
            def yerlestir(b):
                y = []
                for z in b:      # her etiket parçasının hizasında; çakışırsa aşağı kayar
                    y.append(max(z[0][1] + UST - z[3] / 2, (y[-1] + b[len(y) - 1][3] + AR) if y else UST - 6))
                tas = (y[-1] + b[-1][3] - (UST + self.boy + 10)) if b else 0
                for i in range(len(b) - 1, -1, -1):
                    if tas > 0:
                        y[i] = min(y[i], (y[i + 1] - AR if i < len(b) - 1 else UST + self.boy + 10) - b[i][3])
                return y

            def kesisen(b, y):
                kx = SUT - 8 if yan == 0 else W - SUT + 8
                l = [((kx, q + 15), (z[0][0] + SUT, z[0][1] + UST)) for z, q in zip(b, y)]
                f = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])      # noqa: E731
                return sum(f(*l[i], l[j][0]) * f(*l[i], l[j][1]) < 0 and f(*l[j], l[i][0]) * f(*l[j], l[i][1]) < 0 for i in range(len(l)) for j in range(i + 1, len(l)))
            y = yerlestir(b)
            for _ in range(60):      # aynı hizadaki parçalarda sıra değiştirilir: çizgiler kesişmesin
                n0 = kesisen(b, y)
                if not n0:
                    break
                d = []
                for i in range(len(b)):
                    for j in range(i + 1, len(b)):
                        c = b[:i] + [b[j]] + b[i + 1:j] + [b[i]] + b[j + 1:]
                        d.append((kesisen(c, yerlestir(c)), j - i, i, c))
                iyi = min(d, key=lambda x: x[:3])
                if iyi[0] >= n0:
                    break
                b, y = iyi[3], yerlestir(iyi[3])
            if b and y[0] < UST - 30:
                sorun.append("%s yana çok etiket sığmıyor; bazılarını birleştir" % ("sol", "sağ")[yan])
            for z, q in zip(b, y):
                (px, py), t, a, _ = z
                px, py = px + SUT, py + UST
                kx = SUT - 26 if yan == 0 else W - SUT + 26
                yk = q + 15
                ciz.append('<path d="M%g %g L%g %g L%g %g" fill="none" stroke="#33475f" stroke-width="1.6"/><circle cx="%g" cy="%g" r="4.5" fill="#33475f" stroke="#fff" stroke-width="1.5"/>' % (kx, yk, kx + (18 if yan == 0 else -18), yk, px, py, px, py))
                tx, an = (SUT - 34, "end") if yan == 0 else (W - SUT + 34, "start")
                for i, m in enumerate(t):
                    ciz.append('<text x="%g" y="%g" class="b" text-anchor="%s">%s</text>' % (tx, q + 22 + 24 * i, an, html.escape(m)))
                for i, m in enumerate(a):
                    ciz.append('<text x="%g" y="%g" class="a" text-anchor="%s">%s</text>' % (tx, q + 22 + 24 * len(t) - 4 + 19 * i, an, html.escape(m)))
        g = []
        for r, y in sorted(self._g):
            a, b, c = RENK[r]
            g.append(('<radialGradient id="%s_r" cx=".35" cy=".3" r=".8">' if y == "r" else '<linearGradient id="%s_' + y + '" x1="0" y1="0" ' + ('x2="0" y2="1">' if y == "v" else 'x2="1" y2="0">')) % r
                     + '<stop offset="0" stop-color="%s"/><stop offset=".55" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity=".9"/>' % (a, b, b if y != "r" else c) + ("</radialGradient>" if y == "r" else "</linearGradient>"))
        s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="Segoe UI, Noto Sans, Arial, sans-serif"><defs>%s<marker id="uc" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#e0452f"/></marker>'
             '<style>.b{font-size:20px;font-weight:700;fill:#14233a}.a{font-size:15px;fill:#4a5b70}.h{font-size:17px;font-weight:600;fill:#b93120;text-anchor:middle;paint-order:stroke;stroke:#fff;stroke-width:5px}</style></defs><rect width="100%%" height="100%%" fill="#fff"/>'
             '<text x="%g" y="42" text-anchor="middle" font-size="%g" font-weight="700" fill="#14233a">%s</text>%s<g transform="translate(%d %d)">%s</g>%s</svg>'
             % (W, H, W, H, "".join(g), W / 2, min(30, W * .9 / max(1, len(self.baslik)) * 1.75), html.escape(self.baslik), '<text x="%g" y="70" text-anchor="middle" font-size="17" fill="#4a5b70">%s</text>' % (W / 2, html.escape(self.alt)) if self.alt else "", SUT, UST, "".join(self.p), "".join(ciz)))
        with open(dosya, "w", encoding="utf-8") as f:
            f.write(s)
        r = {"dosya": os.path.abspath(dosya), "sorun": sorun}
        if adsiz:
            r["etiketsiz"] = adsiz
        try:
            from playwright.sync_api import sync_playwright
            from bilgin_ekip.uzman.html import _chromium
            h = os.path.splitext(os.path.abspath(dosya))[0] + ".png"
            with sync_playwright() as pw:
                t = _chromium(pw)
                q = t.new_page(viewport={"width": W, "height": int(H)})
                q.set_content('<body style="margin:0">' + s)
                q.screenshot(path=h)
                t.close()
            r["resim"] = h
        except Exception:      # noqa: BLE001 — tarayıcı yoksa svg yeter
            pass
        return r

    def _ort(self, e):
        x0, _, x1, _, _ = self.kutular[e[0]]
        return e[3][0] if e[3] else (x0 + x1) / 2
