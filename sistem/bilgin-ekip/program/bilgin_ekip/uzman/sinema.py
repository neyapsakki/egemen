"""2.7 — Sinema: fizik, ışık, takip kamerası ve sesi harekete bağlı canlı sahne; internetsiz tek .html ve istenirse kare atlamayan .mp4.

  python -m bilgin_ekip.uzman.sinema liste                          hazır sahneler
  python -m bilgin_ekip.uzman.sinema sablon balik denizanasi.js     en yakınını kopyala, SONRA kopyayı değiştir
  python -m bilgin_ekip.uzman.sinema yap denizanasi.js              dener → denizanasi.html (sesli, canlı) + denizanasi-kareler.jpg (4 an; bak)
  python -m bilgin_ekip.uzman.sinema yap denizanasi.js --video      ayrıca denizanasi.mp4 (saniyede 60 kare, ses −14 LUFS)
  python -m bilgin_ekip.uzman.sinema denetle denizanasi.html

OYUN({...}) ile aynı yoldan tek sayfalık oyun da yapılır: sablon oyun-uzay oyun.js → yap oyun.js (program oyunu kendisi oynayıp dener).

Saat sanaldır: görüntü yalnız kare numarasına bağlıdır; video ile canlı sayfa birebir aynıdır. Çizim işlemcide yapılır, ekran kartındaki model yerinde kalır.
Ses, sahnedeki olaylardan (çarpma, dönüş, atış) burada üretilir; hazır müzik dosyası kullanılmaz (telif derdi yok)."""
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path

KIT = Path(__file__).resolve().parent / "kit" / "sinema"
IZ = "/* sinema:cekirdek */"
ANLAR = (0.04, .18, .32, .46, .6, .72, .84, .97)


# ------------------------------------------------------------------ dosyalar
def sahneler():
    d = {}
    for p in sorted(KIT.glob("*.js")):
        if p.stem != "cekirdek":
            m = re.match(r"\s*/\*\s*(.+?)\s*\*/", p.read_text(encoding="utf-8"), re.S)
            d[p.stem] = " ".join(m[1].split()) if m else ""
    return d


def _fotolar(kod, klasor):
    """Sahnenin foto: { ad: 'dosya.jpg' } listesi → küçültülmüş, sayfaya gömülecek veri. Dosya yoksa ne yapılacağını söyler."""
    import io
    m = re.search(r"\bfoto\s*:\s*\{([^}]*)\}", re.sub(r"/\*.*?\*/", "", kod, flags=re.S))
    d = {}
    for ad, yol in re.findall(r"(\w+)\s*:\s*['\"]([^'\"]+)['\"]", m[1] if m else ""):
        p = Path(klasor) / yol
        if not p.is_file():
            raise ValueError("Fotoğraf yok: «%s» sahnenin yanında olmalı. Kullanıcı fotoğraf eklediyse onu bu adla kopyala; eklemediyse bilgin_resim_uret ile gerçekçi bir fotoğraf üret (ör. «taze somun ekmek, ahşap tezgâh, sabah ışığı, yakın çekim»)." % yol)
        from PIL import Image, ImageOps
        i = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        if min(i.size) < 500:
            raise ValueError("Fotoğraf çok küçük: «%s» %dx%d; en az 1000 piksel olsun." % (yol, *i.size))
        i.thumbnail((2400, 2400))
        b = io.BytesIO()
        i.save(b, "JPEG", quality=88)
        d[ad] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return d


def _html(sahne, ad, ses=None, foto=None):
    g = lambda s: re.sub(r"(?i)</(script)", r"<\\/\1", s)      # noqa: E731
    ad = re.sub(r"[<>&]", " ", ad)
    return ("<!doctype html><html lang=\"tr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>%s</title></head><body>\n<script>%s\n%s</script>\n%s<script>/* sinema:sahne */\n%s\n/* sinema:son */</script>\n</body></html>\n"
            % (ad, IZ, g((KIT / "cekirdek.js").read_text(encoding="utf-8")), ("<script>window.SES_VERI=\"data:audio/mpeg;base64,%s\"</script>\n" % base64.b64encode(ses).decode() if ses else "") + ("<script>window.FOTO_VERI=%s</script>\n" % json.dumps(foto) if foto else ""), g(sahne)))


def oku(p):
    """.js sahnesi ya da paketlenmiş .html → sahnenin kodu"""
    y = Path(p).read_text(encoding="utf-8-sig")
    if Path(p).suffix.lower() in (".html", ".htm"):
        m = re.search(r"/\* sinema:sahne \*/\n(.*)\n/\* sinema:son \*/", y, re.S)
        if not m:
            raise ValueError("Bu sayfa sinema sahnesi değil: %s" % Path(p).name)
        return m[1].replace("<\\/script", "</script")
    return y


def _gomulu(p):
    m = re.search(r"<script>window\.FOTO_VERI=(\{.*?\})</script>", Path(p).read_text(encoding="utf-8"), re.S)
    return json.loads(m[1]) if m else None


def yazim(kod):
    """Çalıştırmadan görülen yanlışlar."""
    s = []
    z = re.sub(r"/\*.*?\*/|//[^\n]*", "", kod, flags=re.S)
    if not re.search(r"\b(SAHNE|OYUN)\s*\(", z):
        s.append("SAHNE({...}) ya da OYUN({...}) çağrısı yok")
    for d, n in ((r"\bMath\.random\b", "Math.random kullanılmış; kare kare yinelenemez. kur(r) içindeki r() ya da S.r() kullan"), (r"\bDate\b|performance\.now", "gerçek saat kullanılmış; verilen t'yi kullan"),
                 (r"requestAnimationFrame|setTimeout|setInterval", "kendi döngüsünü kurmuş; döngüyü çekirdek yürütür, yalnız adim ve ciz yaz"), (r"https?://|\bfetch\s*\(|new\s+Image|\bimport\b", "dışarıdan dosya istiyor; her şey kodla çizilir")):
        if re.search(d, z):
            s.append(n)
    return s


# ------------------------------------------------------------------ tarayıcı
_OLC = """(n) => { const s = window.sahne; s.kare(n); const a = document.getElementById('sahne'), k = window.__k || (window.__k = Object.assign(document.createElement('canvas'), {width: 96, height: 54})), x = k.getContext('2d', {willReadFrequently: true});
  x.drawImage(a, 0, 0, 96, 54); const d = x.getImageData(0, 0, 96, 54).data, g = []; for (let i = 0; i < d.length; i += 4) g.push(Math.round(d[i] * .3 + d[i+1] * .59 + d[i+2] * .11));
  return {g, kutu: s.kutu(), yazi: s.yazilar()}; }"""
_OZ = """(n) => { window.sahne.kare(n); const a = document.getElementById('sahne'), d = a.getContext('2d').getImageData(0, 0, a.width, a.height).data; let h = 2166136261; for (let i = 0; i < d.length; i += 28) h = Math.imul(h ^ d[i], 16777619); return h >>> 0; }"""
_TABLO = """(l) => { const a = document.getElementById('sahne'), W = 960, H = Math.round(960 * a.height / a.width), dik = a.height > a.width, su = dik ? 4 : 2, g = dik ? 480 : W, y = Math.round(g * a.height / a.width), k = Object.assign(document.createElement('canvas'), {width: g * su, height: y * (4 / su)}), x = k.getContext('2d');
  l.forEach((n, i) => { window.sahne.kare(n); const X = (i % su) * g, Q = Math.floor(i / su) * y; x.drawImage(a, X, Q, g, y); x.fillStyle = 'rgba(0,0,0,.6)'; x.fillRect(X, Q, 74, 26); x.fillStyle = '#fff'; x.font = '16px sans-serif'; x.fillText((n / 60).toFixed(1) + ' sn', X + 8, Q + 18); }); return k.toDataURL('image/jpeg', .88); }"""


_OYUN = """(k) => { const o = window.oyunum, a = document.getElementById('sahne'), W = 480, H = Math.round(W * a.height / a.width), t = Object.assign(document.createElement('canvas'), {width: W * 4, height: H}), x = t.getContext('2d', {willReadFrequently: true}), y = [], g = []; let ms = 0;
  const cek = (i, ad) => { const z = performance.now(); o.ciz(); ms = Math.max(ms, performance.now() - z); y.push(...o.yazilar()); x.drawImage(a, i * W, 0, W, H); const d = x.getImageData(i * W, 0, W, H).data; let s = 0, q = 0, n = 0; for (let j = 0; j < d.length; j += 404) { const v = d[j] * .3 + d[j+1] * .59 + d[j+2] * .11; s += v; q += v * v; n++; } g.push(Math.sqrt(Math.max(0, q / n - (s / n) ** 2))); x.fillStyle = 'rgba(0,0,0,.6)'; x.fillRect(i * W, 0, 170, 26); x.fillStyle = '#fff'; x.font = '16px sans-serif'; x.fillText(ad, i * W + 8, 18); };
  cek(0, 'açılış'); o.basla(); o.oyna(6, k, 11); cek(1, '6. saniye'); o.oyna(14, k, 12); cek(2, 'sonra: puan ' + o.durum().puan); if (o.durum().hal === 'oyun') { o.oyna(240, 'bos'); } cek(3, 'bitiş'); return {y, g, ms, son: o.durum(), jpg: t.toDataURL('image/jpeg', .88)}; }"""


class _Sayfa:
    """Sahneyi ekransız tarayıcıda açar; her iş parçacığı kendi tarayıcısını kullanır."""

    def __init__(self, html_yolu):
        from playwright.sync_api import sync_playwright
        from .html import _chromium
        self.pw, self.hata, self.dis = sync_playwright().start(), [], []
        try:
            self.t = _chromium(self.pw)
            self.s = self.t.new_page(viewport={"width": 640, "height": 360})
            self.s.set_default_timeout(120000)
            self.s.on("pageerror", lambda e: self.hata.append(self._satir(e)))
            self.s.on("console", lambda m: self.hata.append(m.text[:200]) if m.type == "error" else None)
            self.s.route(re.compile(r"^https?:"), lambda r: (self.dis.append(r.request.url[:100]), r.abort()))
            self.s.goto(Path(html_yolu).resolve().as_uri() + "#kare", wait_until="load")
            for _ in range(200):      # gömülü fotoğraflar çözülsün
                if self.hata or self.s.evaluate("!!window.__hazir"):
                    break
                self.s.wait_for_timeout(100)
        except Exception:
            self.kapat()
            raise

    @staticmethod
    def _satir(e):
        y = str(e) + "\n" + str(getattr(e, "stack", "") or "")
        return re.sub(r"^Page\.evaluate:\s*", "", y.split("\n")[0])[:200] + "".join(" @%s" % x for x in re.findall(r"\.html[^\s:]*:(\d+):\d+", y))

    def kapat(self):
        for f in (lambda: self.t.close(), lambda: self.pw.stop()):
            try:
                f()
            except Exception:      # noqa: BLE001
                pass


def _dene(html_yolu, kayma=0):
    """(sorunlar, bilgiler, izleme, kareler_jpg). kayma: sahne kodunun html'deki ilk satırından önceki satır sayısı."""
    sorun, bilgi, p = [], [], _Sayfa(html_yolu)

    def h():
        l = []
        for x in dict.fromkeys(p.hata):
            n = [int(k) for k in re.findall(r" @(\d+)", x)]
            sh = next((k - kayma for k in n if kayma and k > kayma), 0)      # yığında sahne dosyasının ilk satırı
            l.append(re.sub(r" @\d+", "", x) + (" (satır %d%s)" % (sh, "" if n[0] > kayma else "; oradan verilen değer yanlış") if sh else ""))
        return l[:5]
    try:
        if not p.hata and p.s.evaluate("!!window.oyunum"):
            return _dene_oyun(p)
        if p.hata or not p.s.evaluate("!!window.sahne"):
            return h() or ["Sahne açılmadı; SAHNE({...}) çalışmıyor."], [], None, None
        n = p.s.evaluate("sahne.kareSayisi")
        W, H = p.s.evaluate("sahne.boy")
        sure = n / 60
        if not 2 <= sure <= 120:
            sorun.append("süre %g saniye; 2 ile 120 arası olmalı" % sure)
            return sorun, bilgi, None, None
        t = time.time()
        iz = p.s.evaluate("sahne.izle()")
        t_iz = time.time() - t
        if len(iz["olaylar"]) > 400 * max(1, sure / 10):
            sorun.append("%d ses olayı var; her karede olay() çağrılıyor olabilir. Yalnız an değişince çağır" % len(iz["olaylar"]))
        kareler = [min(n - 8, int(a * n)) for a in ANLAR]
        bos = hareket = 0
        disari, minik, yazi, dev = [], [], [], []
        t = time.time()
        for k in kareler:
            a, b = p.s.evaluate(_OLC, k), p.s.evaluate(_OLC, k + 7)
            g = a["g"]
            o = sum(g) / len(g)
            ss = math.sqrt(sum((x - o) ** 2 for x in g) / len(g))
            bos += ss < 5
            f = [abs(x - y) for x, y in zip(g, b["g"])]
            hareket += sum(f) / len(f) > .12 or sum(x > 6 for x in f) >= 6
            q = a["kutu"]
            if q:
                gx, gy = min(q[2], W) - max(q[0], 0), min(q[3], H) - max(q[1], 0)
                al = max(1, (q[2] - q[0]) * (q[3] - q[1]))
                if gx <= 0 or gy <= 0 or gx * gy < .9 * al:
                    disari.append("%.1f" % (k / 60))
                elif (q[2] - q[0]) < .12 * W and (q[3] - q[1]) < .12 * H:
                    minik.append("%.1f" % (k / 60))
            y = a["yazi"]
            for i, u in enumerate(y):
                if u[5] < H * .018:
                    yazi.append("«%s» okunmayacak kadar küçük" % u[0][:40])
                if u[1] < 0 or u[3] > W or u[2] < 0 or u[4] > H:
                    yazi.append("«%s» ekrandan taşıyor" % u[0][:40])
                for v in y[i + 1:]:
                    if min(u[3], v[3]) - max(u[1], v[1]) > 4 and min(u[4], v[4]) - max(u[2], v[2]) > .25 * min(u[4] - u[2], v[4] - v[2]):
                        yazi.append("«%s» ile «%s» üst üste biniyor" % (u[0][:30], v[0][:30]))
        ms = (time.time() - t) / 16 * 1000
        if p.hata:
            sorun += h()
        if bos >= 2:
            sorun.append("%d / 8 anda ekran boş ya da tek renk" % bos)
        if hareket < 6:
            sorun.append("8 anın yalnız %d'inde hareket var; sahne donuk" % hareket)
        if disari:
            sorun.append("özne kadrajdan taşıyor (saniye %s); ozne() kutusu gerçek yeri vermeli" % ", ".join(disari))
        if len(minik) >= 4:
            sorun.append("özne çok küçük görünüyor (saniye %s); kamera.yakin ya da kamera.dolu büyüt" % ", ".join(minik))
        sorun += list(dict.fromkeys(yazi))[:4]
        o1 = p.s.evaluate(_OZ, n // 2)
        p.s.evaluate(_OZ, n - 1)
        if p.s.evaluate(_OZ, n // 2) != o1:
            sorun.append("aynı kare iki kez farklı çıktı; durum yalnız S içinde tutulmalı, dışarıda değişen değişken olmamalı")
        if p.dis:
            sorun.append("internetten dosya istiyor: " + p.dis[0])
        jpg = base64.b64decode(p.s.evaluate(_TABLO, [int(n * x) for x in (.08, .36, .64, .94)]).split(",")[1])
        if p.hata and not sorun:
            sorun += h()
        bilgi.append("%g sn, %dx%d, kare başına yaklaşık %d ms, %d ses olayı" % (sure, W, H, ms, len(iz["olaylar"])))
        if t_iz > 20:
            bilgi.append("hesap ağır (%.0f sn); parça / tur sayısını azalt" % t_iz)
        return sorun, bilgi, iz, jpg
    except Exception as e:      # noqa: BLE001 — sahnenin kendi hatası tarayıcıdan böyle döner
        if type(e).__module__.split(".")[0] != "playwright":
            raise
        p.hata.append(p._satir(e))
        return h(), bilgi, None, None
    finally:
        p.kapat()


def _dene_oyun(p):
    """Oyunu ekransız gerçekten oynar: boş durarak, rastgele basarak, sahnenin kendi bot()'uyla."""
    sorun, bilgi, W, H = [], [], *p.s.evaluate("[document.getElementById('sahne').width, document.getElementById('sahne').height]")
    kos = lambda sn, g, t: p.s.evaluate("([s, g, t]) => { oyunum.basla(); return oyunum.oyna(s, g, t); }", [sn, g, t])      # noqa: E731
    bot = p.s.evaluate("oyunum.botVar")
    bos = kos(240, "bos", 1)
    for t in (3, 4, 5, 6):
        kos(60, "rastgele", t)
    if bos["hal"] != "bitti":
        bilgi.append("oyuncu hiçbir şey yapmazsa oyun bitmiyor (bilerek mi?)")
    if bot:
        l = [kos(45, "bot", t) for t in (1, 2, 3)]
        puan = sorted(x["puan"] for x in l)
        bilgi.append("bot 45 saniyede %s puan aldı, %s; boş duran %s puan, %.0f saniye dayandı" % (" / ".join("%g" % x for x in puan), ", ".join("yandı" if x["hal"] == "bitti" else "sürüyor" for x in l), "%g" % bos["puan"], bos["sure"]))
        if puan[1] <= bos["puan"]:
            sorun.append("oynayan (bot %g puan) boş durandan (%g puan) iyi değil: oyun kazandırmıyor ya da bot(S) yanlış" % (puan[1], bos["puan"]))
        if max(x["sure"] for x in l) < 8:
            sorun.append("bot 8 saniye bile dayanamadı; oyun çok zor ya da bot(S) yanlış")
    else:
        sorun.append("bot(S) yok: denetçinin oyunu oynayabilmesi için, o anki en iyi hamleyi döndüren küçük bir bot(S) yaz (ör. { x: enYakin.x })")
    if kos(0.1, "bos", 9)["hal"] != "oyun":
        sorun.append("bitince yeniden başlamıyor")
    p.s.reload(wait_until="load")
    p.s.wait_for_function("window.__hazir", timeout=20000)
    d = p.s.evaluate(_OYUN, "bot" if bot else "rastgele")
    if sum(x < 6 for x in d["g"][:3]):
        sorun.append("ekran boş ya da tek renk görünüyor")
    y = d["y"]
    sorun += list(dict.fromkeys(["«%s» ekrandan taşıyor" % u[0][:40] for u in y if u[1] < 0 or u[3] > W or u[2] < 0 or u[4] > H] + ["«%s» okunmayacak kadar küçük" % u[0][:40] for u in y if u[5] < H * .016]))[:4]
    bilgi.append("%dx%d, kare en çok %d ms" % (W, H, d["ms"]))
    if d["ms"] > 60:
        bilgi.append("çizim ağır; telefonda takılabilir (gölge ve parıltı sayısını azalt)")
    if p.dis:
        sorun.append("internetten dosya istiyor: " + p.dis[0])
    if p.hata:
        sorun += [re.sub(r" @\d+", "", x) for x in dict.fromkeys(p.hata)][:4]
    return sorun, bilgi, {"oyun": True}, base64.b64decode(d["jpg"].split(",")[1])


# ------------------------------------------------------------------ ses
SR = 48000


def _sesler(sure, tanim, iz):
    """Olaylardan stereo ses (numpy, −1..1). tanim: {ortam, surekli, olaylar:{ad:{tur,hz,guc,uzun}}}"""
    import numpy as np
    from scipy.signal import butter, sosfilt
    n = int(sure * SR)
    t = np.arange(n) / SR
    rg = np.random.default_rng(11)
    c = np.zeros((n, 2), np.float64)

    def suz(x, tip, f):
        return sosfilt(butter(2, np.clip(np.asarray(f, float) / (SR / 2), 1e-4, .98), tip, output="sos"), x, axis=0)

    def gur():
        return rg.standard_normal((n, 2))

    def dalga(f, fz=0.0):
        return .5 + .5 * np.sin(2 * np.pi * f * t + fz)
    o = str(tanim.get("ortam") or "").lower()
    if o == "su":
        c += suz(gur(), "low", 420) * (.35 + .3 * dalga(.13))[:, None] * .5 + suz(gur(), "band", (500, 1400)) * (.04 * dalga(.21, 1.0))[:, None]
        for _ in range(int(sure * 1.6)):
            _kon(c, _vurus("kabarcik", {"hz": float(rg.uniform(420, 1100)), "guc": .12}, rg), rg.uniform(0, sure), float(rg.uniform(-.7, .7)))
    elif o == "ruzgar":
        c += suz(gur(), "band", (180, 900)) * (.15 + .5 * dalga(.11) * dalga(.07, 2))[:, None] * .5
    elif o == "elektrik":
        c += (sum(np.sin(2 * np.pi * 50 * k * t) / k for k in (1, 2, 3, 5)) * .10 * (.7 + .3 * dalga(.5)))[:, None] + suz(gur(), "high", 5000) * .012
    elif o == "firin":
        c += suz(gur(), "low", 160) * .55 + suz(gur(), "band", (900, 3000)) * .015
        for _ in range(int(sure * 5)):
            _kon(c, _vurus("tik", {"hz": float(rg.uniform(1500, 4200)), "guc": float(rg.uniform(.03, .16))}, rg), rg.uniform(0, sure), float(rg.uniform(-.8, .8)))
    elif o == "uzay":
        c += suz(gur(), "low", 110) * .6 + np.stack([np.sin(2 * np.pi * 55 * t), np.sin(2 * np.pi * 55.4 * t)], 1) * .12
    mz = {"sicak": ((57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 67)), "umut": ((60, 64, 67, 71), (57, 60, 64, 69), (53, 57, 60, 64), (55, 60, 62, 67)),
          "gizem": ((50, 57, 60, 65), (46, 53, 58, 62), (43, 50, 58, 62), (45, 52, 57, 60)), "guclu": ((45, 52, 57, 60), (41, 48, 53, 57), (48, 55, 60, 64), (43, 50, 55, 59))}.get(str(tanim.get("muzik") or "").lower())
    if mz:
        ol = max(2.0, sure / max(4, 4 * round(sure / 12)))
        for i in range(math.ceil(sure / ol)):
            u = np.arange(int((ol + 1.2) * SR)) / SR
            zf = np.minimum(u / .8, 1) * np.clip((ol + 1.2 - u) / 1.2, 0, 1)
            for j, nt in enumerate(mz[i % 4]):
                f = 440 * 2 ** ((nt - 69) / 12)
                l = sum(np.sin(2 * np.pi * f * (1 + d) * u + j) + .25 * np.sin(4 * np.pi * f * (1 + d) * u) for d in (-.0016, .0017))
                _kon(c, l * zf * .035, i * ol, (j - 1.5) * .3)
            for j in range(int(ol / .5)):
                nt = mz[i % 4][(j * 2 + i) % 4] + 12
                _kon(c, _vurus("cin", {"hz": 440 * 2 ** ((nt - 69) / 12), "guc": .11, "uzun": 1.2}, rg), i * ol + j * .5, math.sin(j) * .5)
    if tanim.get("surekli") and iz["guc"]:
        g = np.interp(t * 60, np.arange(len(iz["guc"])), iz["guc"])
        g = sosfilt(butter(1, 12 / (SR / 2), output="sos"), g)
        s = str(tanim["surekli"]).lower()
        if s == "motor":
            fz = 2 * np.pi * np.cumsum(38 + 90 * g) / SR
            c += (np.sign(np.sin(fz)) * .3 + np.sin(fz * 2) * .4 + np.sin(fz * .5) * .3)[:, None] * (.05 + .2 * g)[:, None]
        else:
            c += suz(gur(), "band", {"su": (250, 1100), "ruzgar": (300, 1800)}.get(s, (700, 4200))) * (g ** 1.5)[:, None] * .42
    for x in iz["olaylar"]:
        a = (tanim.get("olaylar") or {}).get(x["ad"]) or {"tur": x["ad"]}
        a = dict(a, guc=float(a.get("guc", .8)) * (.25 + .75 * x["guc"]))
        if x.get("hz"):
            a["hz"] = float(x["hz"])
        _kon(c, _vurus(a.get("tur"), a, rg), x["t"], max(-1.0, min(1.0, float(x.get("yan", 0)))))
    k = min(n, int(.35 * SR))
    c[:k // 3] *= np.linspace(0, 1, k // 3)[:, None]
    c[-k:] *= np.linspace(1, 0, k)[:, None]
    return np.tanh(c * 1.1)


TURLER = ("vurus", "kalp", "damla", "kabarcik", "cin", "hisirti", "tik", "kivilcim", "metal", "ton")


def _vurus(tur, a, rg):
    import numpy as np
    from scipy.signal import butter, sosfilt
    tur, g = str(tur or "tik").lower(), max(0.0, min(1.0, float(a.get("guc", .8))))
    L = {"vurus": .6, "kalp": .42, "damla": .35, "kabarcik": .12, "cin": 1.8, "hisirti": .7, "tik": .05, "kivilcim": .25, "metal": 1.4, "ton": .6}
    uz = max(.02, min(6.0, float(a.get("uzun") or L.get(tur, .3))))
    u = np.arange(int(uz * SR)) / SR
    hz = float(a.get("hz") or {"vurus": 62, "kalp": 52, "damla": 900, "kabarcik": 700, "cin": 1046, "tik": 2600, "metal": 420, "ton": 440}.get(tur, 500))
    s = lambda k: np.exp(-u * k / uz)      # noqa: E731
    r = rg.standard_normal(len(u))
    bant = lambda x, a1, b1: sosfilt(butter(2, (a1 / (SR / 2), min(.98, b1 / (SR / 2))), "band", output="sos"), x)      # noqa: E731
    if tur in ("vurus", "kalp"):
        y = np.sin(2 * np.pi * np.cumsum(hz * (1 + 1.6 * np.exp(-u * 32))) / SR) * s(6.5) * 1.1 + bant(r, 60, 900) * np.exp(-u * 60) * .8
    elif tur in ("damla", "kabarcik"):
        y = np.sin(2 * np.pi * np.cumsum(hz * (1 + (.9 if tur == "damla" else .6) * u / uz)) / SR) * s(7) * np.minimum(u / .003, 1) * .6
    elif tur == "cin":
        y = sum(np.sin(2 * np.pi * hz * k * u) * np.exp(-u * (4 + 3 * i) / uz) / (1 + 1.4 * i) for i, k in enumerate((1, 2.0, 2.99, 4.1))) * np.minimum(u / .004, 1) * .5
    elif tur == "metal":
        y = sum(np.sin(2 * np.pi * hz * k * u) * np.exp(-u * (5 + 2 * i) / uz) / (1 + i * .6) for i, k in enumerate((1, 2.76, 5.4, 8.93))) * .5 + bant(r, 1500, 7000) * np.exp(-u * 90) * .5
    elif tur == "hisirti":
        y = bant(r, 500, 5200) * np.sin(np.pi * np.minimum(1, u / uz)) ** 2 * .8
    elif tur == "kivilcim":
        y = bant(r, 2500, 12000) * (rg.random(len(u)) > .985).astype(float) * s(4) * 9
    elif tur == "ton":
        y = np.sin(2 * np.pi * hz * u) * np.minimum(u / .02, 1) * np.clip((uz - u) / .08, 0, 1) * .5
    else:
        y = bant(r, max(200, hz * .6), hz * 1.6) * s(8) * 2.2
    return y * g * .8


def _kon(c, y, t, yan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(c):
        return
    m = min(len(y), len(c) - i)
    a = (yan + 1) * math.pi / 4
    c[i:i + m, 0] += y[:m] * math.cos(a) * 1.2
    c[i:i + m, 1] += y[:m] * math.sin(a) * 1.2


def _ff(*a, sure=900):
    from .video import _kos
    k, e = _kos(a, sure)
    if k:
        raise ValueError("ffmpeg: " + " | ".join(e.strip().splitlines()[-3:])[:400])
    return e


def ses_olc(p):
    e = _ff("-i", p, "-af", "ebur128=peak=true", "-f", "null", "-")
    i, t = re.findall(r"I:\s*(-?[\d.]+) LUFS", e), re.findall(r"Peak:\s*(-?[\d.]+|-inf) dBFS", e)
    return float(i[-1]), float(t[-1])


def ses_yap(sure, tanim, iz, hedef):
    """hedef: .wav, −14 LUFS, tepe ≤ −1 dB"""
    import numpy as np
    y = _sesler(sure, tanim or {}, iz)
    if float(np.abs(y).max()) < 1e-4:
        return None
    ham = str(hedef) + ".ham.wav"
    y = y / float(np.abs(y).max()) * .7
    with wave.open(ham, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    try:
        for tur in range(3):      # kısa ve vurmalı seslerde tek geçiş hedefe varmaz: ölç, yükselt, tepeyi sınırla, yine ölç
            kz = 0.0 if not tur else kz + (-14 - ses_olc(hedef)[0])
            if not tur:
                kz = -14 - ses_olc(ham)[0]
            _ff("-i", ham, "-af", "volume=%.2fdB,alimiter=limit=0.8:attack=2:release=60:level=disabled" % kz, "-ar", SR, "-c:a", "pcm_s16le", hedef)
            if abs(ses_olc(hedef)[0] + 14) < .5:
                break
    finally:
        os.remove(ham)
    return ses_olc(hedef)


# ------------------------------------------------------------------ video
def _video(html_yolu, n, boy, ses, hedef, adim=1):
    """Kareler bölüm bölüm (her bölüm ayrı tarayıcı) çizilir; ekrandan kayıt yoktur, kare atlamaz."""
    isci = max(1, min(6, (os.cpu_count() or 2) // 3 or 1, n // 60 or 1))
    kl = Path(tempfile.mkdtemp(prefix="sinema_"))
    from .video import BAYRAK, _ff as ffyol
    hata = []

    def bolum(i):
        b, s = n * i // isci, n * (i + 1) // isci
        c = p = None
        try:
            c = _Sayfa(html_yolu)
            p = subprocess.Popen([ffyol(), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", "60", "-c:v", "mjpeg", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(kl / ("%d.mp4" % i))], stdin=subprocess.PIPE, creationflags=BAYRAK)
            for k in range(b, s, 6):
                for u in c.s.evaluate("([a, b]) => { const l = []; for (let i = a; i < b; i++) { sahne.kare(i); l.push(document.getElementById('sahne').toDataURL('image/jpeg', .93)); } return l; }", [k, min(s, k + 6)]):
                    p.stdin.write(base64.b64decode(u[23:]))
            p.stdin.close()
            if p.wait(300) or c.hata:
                hata.append("bölüm %d: %s" % (i, c.hata or "kodlanamadı"))
        except Exception as h:      # noqa: BLE001
            hata.append("bölüm %d: %s" % (i, str(h).split("\n")[0][:200]))
            if p and p.poll() is None:
                p.kill()
        finally:
            if c:
                c.kapat()
    try:
        l = [threading.Thread(target=bolum, args=(i,)) for i in range(isci)]
        for x in l:
            x.start()
        for x in l:
            x.join()
        if hata:
            raise ValueError("Video çizilemedi: " + "; ".join(hata[:2]))
        (kl / "l.txt").write_text("".join("file '%d.mp4'\n" % i for i in range(isci)), encoding="utf-8")
        gec = str(hedef) + ".yeni.mp4"
        _ff("-f", "concat", "-safe", "0", "-i", kl / "l.txt", *(["-i", ses] if ses else []), "-map", "0:v", *(["-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"] if ses else []), "-c:v", "copy", "-movflags", "+faststart", gec)
        os.replace(gec, hedef)
    finally:
        shutil.rmtree(kl, ignore_errors=True)


def video_denetle(p, sure, boy, sesli=True):
    from .video import bilgi
    d, s = bilgi(p), []
    v = d["video"] or {}
    if [v.get("g"), v.get("y")] != list(boy) or abs(v.get("fps", 0) - 60) > .1:
        s.append("video %sx%s, saniyede %s kare; beklenen %dx%d, 60" % (v.get("g"), v.get("y"), v.get("fps"), boy[0], boy[1]))
    if abs(d["sure"] - sure) > .15:
        s.append("video %.2f sn; beklenen %.2f" % (d["sure"], sure))
    if sesli:
        i, t = ses_olc(p)
        if abs(i + 14) > 1.5 or t > -.5:
            s.append("ses %.1f LUFS, tepe %.1f dB; beklenen −14 ± 1,5 ve en çok −0,5" % (i, t))
    return s


# ------------------------------------------------------------------ komutlar
def yap(p, video=False):
    """Döner: (geçti, [sorun], [bilgi], [dosya])"""
    p = Path(p).resolve()
    kod = oku(p)
    s = yazim(kod)
    if s:
        return False, s, [], []
    ad = (re.search(r"\bad\s*:\s*(['\"`])(.{1,80}?)\1", kod) or [0, 0, p.stem])[2]
    kl = Path(tempfile.mkdtemp(prefix="sinema_"))
    try:
        d = kl / "sahne.html"
        foto = _fotolar(kod, p.parent) if p.suffix.lower() == ".js" else _gomulu(p)
        y = _html(kod, ad, None, foto)
        d.write_text(y, encoding="utf-8", newline="\n")
        kayma = y[:y.index("/* sinema:sahne */")].count("\n") + 1
        sorun, bilgi, iz, jpg = _dene(d, kayma)
        dosya = []
        if jpg:
            k = p.with_name(p.stem + "-kareler.jpg")
            k.write_bytes(jpg)
            dosya.append(k)
        if sorun:
            return False, sorun, bilgi, dosya
        if iz.get("oyun"):
            h = p.with_name(p.stem + ".html")
            if p.suffix.lower() == ".js":
                h.write_text(y, encoding="utf-8", newline="\n")
                dosya.insert(0, h)
            return True, [], bilgi + (["oyunun videosu olmaz; .html dosyası yeterli"] if video else []), dosya
        c = _Sayfa(d)
        try:
            n, boy, tanim = c.s.evaluate("[sahne.kareSayisi, sahne.boy, sahne.ses]")
        finally:
            c.kapat()
        ses, olc = kl / "ses.wav", None
        if tanim:
            yok = [k for k, v in (tanim.get("olaylar") or {}).items() if str((v or {}).get("tur")) not in TURLER]
            if yok:
                return False, ["ses.olaylar.%s: tur şunlardan biri olmalı: %s" % (yok[0], ", ".join(TURLER))], bilgi, dosya
            olc = ses_yap(n / 60, tanim, iz, ses)
        mp3 = None
        if olc:
            bilgi.append("ses %.1f LUFS, tepe %.1f dB" % olc)
            _ff("-i", ses, "-c:a", "libmp3lame", "-b:a", "128k", kl / "ses.mp3")
            mp3 = (kl / "ses.mp3").read_bytes()
        h = p.with_name(p.stem + ".html")
        if p.suffix.lower() == ".js":
            h.write_text(_html(kod, ad, mp3, foto), encoding="utf-8", newline="\n")
            dosya.insert(0, h)
        if video:
            t = time.time()
            m = p.with_name(p.stem + ".mp4")
            _video(d, n, boy, ses if olc else None, m)
            sorun = video_denetle(m, n / 60, boy, bool(olc))
            bilgi.append("video %.0f sn'de çizildi, %.1f MB" % (time.time() - t, m.stat().st_size / 1048576))
            dosya.insert(1, m)
        return not sorun, sorun, bilgi, dosya
    finally:
        shutil.rmtree(kl, ignore_errors=True)


def main(a):
    if a[:1] == ["liste"]:
        print("\n".join("- %s: %s" % x for x in sahneler().items()))
        return 0
    if len(a) == 3 and a[0] == "sablon":
        if a[1] not in sahneler():
            print("✘ Böyle hazır sahne yok. Var olanlar: " + ", ".join(sahneler()))
            return 1
        h = Path(a[2]).with_suffix(".js")
        if h.exists():
            print("✘ %s zaten var; üstüne yazılmadı." % h)
            return 1
        shutil.copyfile(KIT / (a[1] + ".js"), h)
        print("Kopyalandı: %s — şimdi bu dosyayı isteğe göre değiştir, sonra: python -m bilgin_ekip.uzman.sinema yap %s" % (h, h.name))
        return 0
    if len(a) >= 2 and a[0] in ("yap", "denetle") and os.path.isfile(a[1]):
        try:
            if a[0] == "denetle":
                kod = oku(a[1])
                s = yazim(kod)
                b = []
                if not s:
                    y = Path(a[1]) if a[1].lower().endswith((".html", ".htm")) else None
                    if y:
                        s, b, _, _ = _dene(y)
                    else:
                        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
                            d = Path(t, "s.html")
                            d.write_text(_html(kod, "s", None, _fotolar(kod, Path(a[1]).parent)), encoding="utf-8", newline="\n")
                            s, b, _, _ = _dene(d)
                ok, l = not s, []
            else:
                ok, s, b, l = yap(a[1], "--video" in a)
        except ImportError as h:
            print("— DENENEMEDİ\n- %s" % h)
            return 0
        except ValueError as h:
            ok, s, b, l = False, [str(h)], [], []
        print("\n".join(["✔ SORUN YOK" if ok else "✘ SORUN VAR"] + ["- " + x for x in s] + ["· " + x for x in b] + ["Dosya: %s" % x for x in l]))
        if ok and a[0] == "yap":
            print("Şimdi %s resmine BAK: kafa / uzuv kopuk mu, şekil ne olduğu anlaşılıyor mu, yazı okunuyor mu? Somut kusur varsa sahneyi düzelt, yeniden yap." % Path(l[-1]).name)
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    for x in (sys.stdout, sys.stderr):
        try:
            x.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main(sys.argv[1:]))
