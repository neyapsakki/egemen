"""2.9.9 — Yanındaki dosyalara muhtaç sayfalar (tarayıcıda Linux: linux.html + v86.wasm + kök dosya sistemi) Yapılanlar'da açılmıyordu; yalnız .html gidiyordu.
İşletme sahibi 24.12.2026: «Şu an Linux'a da giremiyorum.» Sayfanın klasörü tek paket (<ad>.site.zip) olarak Depo'ya gönderilir; orada açılıp çalışır. Eski işlerinki de bir kez gönderilir."""
import json
import logging
import os
import re
import time
import zipfile
from pathlib import Path

from . import ayar

log = logging.getLogger("ekip.site")
SINIR, ADET = 45 * 1024 * 1024, 500
ATLA = {"node_modules", ".git", "__pycache__", "build", "dist-electron", ".vs"}
ATLA_UZ = (".zip", ".cmd", ".bat", ".exe", ".py", ".log", ".md", ".mp4", ".psd")
_REF = re.compile(r"""(?:src|href)\s*=\s*["']([^"'#?:]+)|(?:url|fetch|import|Worker|open)\s*[:(]?\s*\(?\s*["']([^"'#?:]+)|url\(\s*["']?([^"')#?:]+)|["']([\w./-]+\.(?:wasm|js|mjs|css|json|bin|png|jpg|webp|svg|glb|mp3|wav))["'?]""")


def yanindakiler(html):
    """Sayfanın kullandığı, yanında gerçekten duran dosyalar."""
    html = Path(html)
    try:
        y = html.read_text(encoding="utf-8", errors="replace")[:3_000_000]
    except OSError:
        return []
    l = []
    for m in _REF.finditer(y):
        a = next(x for x in m.groups() if x).strip()
        if not a or a.startswith(("/", "\\", "data", "http")) or ".." in a:
            continue
        p = html.parent / a
        if p.is_file() and p != html and p not in l:
            l.append(p)
    return l


def paketle(html, hedef):
    """Döner: paket yolu ya da None (tek dosyalı sayfa / sığmadı)."""
    html, hedef = Path(html), Path(hedef)
    if not yanindakiler(html):
        return None
    l, boy = [], 0
    for kok, kl, ds in os.walk(html.parent):
        kl[:] = [x for x in kl if x not in ATLA and not x.startswith(".")]
        for x in sorted(ds):
            p = Path(kok) / x
            if x.lower().endswith(ATLA_UZ) or x == "kayit.json" or x.startswith("."):
                continue
            boy += p.stat().st_size
            l.append(p)
            if len(l) > ADET or boy > 4 * SINIR:
                log.info("sayfa paketi büyük, gönderilmedi: %s", html)
                return None
    hedef.mkdir(parents=True, exist_ok=True)
    c = hedef / (html.stem + ".site.zip")
    with zipfile.ZipFile(c, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in l:
            z.write(p, p.relative_to(html.parent).as_posix())
        z.writestr("egemen-site.json", json.dumps({"basla": html.name}, ensure_ascii=False))
    if c.stat().st_size > SINIR:
        c.unlink()
        log.info("sayfa paketi %d MB'ı aştı: %s", SINIR >> 20, html)
        return None
    return c


def paketler(dosyalar, hedef):
    """Teslim edilen .html'lerden yanına muhtaç olanların paketleri."""
    l = []
    for d in dosyalar or []:
        if str(d).lower().endswith((".html", ".htm")) and len(l) < 3:
            try:
                p = paketle(d, hedef)
            except (OSError, ValueError, zipfile.BadZipFile) as h:
                log.warning("sayfa paketi yapılamadı (%s): %s", d, h)
                p = None
            if p:
                l.append(str(p))
    return l


def eskileri_gonder(depo, dur, en_cok=12):
    """Bir kez: son işlerin çok dosyalı sayfaları (Linux gibi) Depo'ya gider. Döner: giden sayısı; -1: Depo hazır değil, sonra yine denenir."""
    im = ayar.KOK / "gunluk" / "site-gonderildi-2.json"      # 2.9.10: Depo daha eski sürümdeyken gidemeyenler «gönderildi» sayılmıştı
    try:
        yapilan = json.loads(im.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        yapilan = []
    n = 0
    for k in sorted((x for x in ayar.ISLER.iterdir() if x.is_dir() and x.name.isdigit()), key=lambda x: -int(x.name)) if ayar.ISLER.is_dir() else ():
        if dur() or n >= en_cok:
            break
        if k.name in yapilan:
            continue
        try:
            kd = json.loads((k / "kayit.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if kd.get("durum") not in ("teslim", "dogrulandi", "kabul"):
            continue
        h = [p for p in sorted(k.glob("*.html")) + sorted(k.glob("*/*.html")) if yanindakiler(p)]
        h = [p for p in h if p.name != "index.html"] or h
        try:
            for p in paketler(h[:1], ayar.ISLER / (k.name + ".kilit") / "site"):
                depo.dosya_gonder(int(k.name), p)
                n += 1
                log.info("eski işin sayfası gönderildi: %s (%.0f MB)", p, os.path.getsize(p) / 1e6)
                time.sleep(1)
        except Exception as x:      # noqa: BLE001 — iş Depo'dan silinmiş olabilir
            log.info("eski sayfa gönderilemedi (%s): %s", k.name, str(x)[:160])
            if "15 MB" in str(x) or getattr(x, "ag", False) or isinstance(x, OSError) or getattr(x, "durum", 0) in (502, 503, 504, 530):
                return -1      # Depo eski sürümde ya da kapalı: sonra yeniden denenir
        yapilan.append(k.name)
        im.parent.mkdir(parents=True, exist_ok=True)
        im.write_text(json.dumps(yapilan[-600:]), encoding="utf-8")
    return n
