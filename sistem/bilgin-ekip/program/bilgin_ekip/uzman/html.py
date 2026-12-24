"""Tarayıcı programı denetçisi: sayfayı GERÇEKTEN açar (telefon + bilgisayar boyunda, internet kapalı), hataları, taşmayı, boş sayfayı bulur,
düğmelere basar ve sayfanın kendi denemesini (window.BILGIN_TEST) çalıştırır.

  python -m bilgin_ekip.uzman.html denetle program.html
  python -m bilgin_ekip.uzman.html denetle linux/index.html    (v86 varsa Linux'u açar, komut yazar, cevabını görür; ayrıca deneme betiği yazma)
  python -m bilgin_ekip.uzman.html dene    program.html "kutu=Ad|Ahmet" "tikla=Ekle" "gor=Ahmet" "yenile" "gor=Ahmet"
        (kullanıcı gibi dener; adımlar: tikla=yazı | kutu=etiket|metin | yaz=metin | tus=Enter | gor=yazı | yok=yazı | yenile | bekle=ms)
  python -m bilgin_ekip.uzman.html resim   program.html        (telefon ve bilgisayar görüntüsü; resme_bak ile bakılır)"""
import functools
import http.server
import os
import re
import sys
import threading
import urllib.parse
from pathlib import Path

TASMA = """() => { const g = document.documentElement.clientWidth, l = [];
  if (Math.max(document.documentElement.scrollWidth, document.body ? document.body.scrollWidth : 0) <= g + 2) return l;
  const st = getComputedStyle(document.documentElement).overflowX, sb = document.body ? getComputedStyle(document.body).overflowX : '';
  if (st === 'hidden' || sb === 'hidden' || st === 'clip' || sb === 'clip') return l;
  for (const e of document.body.querySelectorAll('*')) { const r = e.getBoundingClientRect();
    if (r.width && r.right > g + 2) { let k = e.parentElement, ic = false;
      while (k && k !== document.body) { const o = getComputedStyle(k).overflowX; if (o !== 'visible') { ic = true; break; } k = k.parentElement; }
      if (!ic) l.push((e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && e.className.split ? '.' + e.className.split(' ')[0] : '')) + ' ' + Math.round(r.right - g) + 'px'); } }
  return l.slice(-3).length ? l.slice(-3) : ['sayfa ' + (document.documentElement.scrollWidth - g) + 'px']; }"""
BOS = """() => { const b = document.body; if (!b) return true; if ((b.innerText || '').trim().length > 0) return false;
  return !b.querySelector('canvas,svg,img,video,input,button,iframe,textarea'); }"""


# ekranda gerçekten görünen yazı; uçbirim (xterm) satırları dahil — denetçi «sayfa çalışıyor mu» diye tahmin etmesin (2.5.6)
GORUNEN = """() => { const u = [...document.querySelectorAll('.xterm-rows > div')].map(x => x.textContent.replace(/\\u00a0/g, ' ').trimEnd()).filter(x => x).join('\\n');
  return ((document.body && document.body.innerText || '').trim().slice(0, 1500) + (u ? '\\n[uçbirim]\\n' + u.slice(-1500) : '')).trim(); }"""

if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ:      # ekibin kendi tarayıcısı
    from .. import ayar as _ayar
    if (_ayar.KOK / "tarayici").is_dir() and any((_ayar.KOK / "tarayici").iterdir()):
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(_ayar.KOK / "tarayici")


def _chromium(pw):
    try:
        return pw.chromium.launch(headless=True, args=["--enable-unsafe-swiftshader"])
    except Exception:      # noqa: BLE001 — Playwright'ın kendi tarayıcısı yoksa bilgisayardaki Chrome / Edge
        for k in ("chrome", "msedge"):
            try:
                return pw.chromium.launch(headless=True, channel=k, args=["--enable-unsafe-swiftshader"])
            except Exception:      # noqa: BLE001
                continue
        raise


class _Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):      # v86 gibi motorların istediği yalıtım başlıkları
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()


def _dene(tar, adres, izin, bekle, dugme):
    """Döner: {hata:[], tasma:[], bos:bool, dis:[], test:…, dugme:n}"""
    b = {"hata": [], "tasma": [], "bos": False, "dis": [], "test": None, "dugme": 0, "yazi": ""}
    ctx = tar.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", timezone_id="Europe/Istanbul", accept_downloads=True)

    def yol(r):
        u = r.request.url
        if u.startswith(("data:", "blob:")) or izin(u):
            return r.continue_()
        b["dis"].append(u[:120])
        return r.abort()
    ctx.route("**/*", yol)
    s = ctx.new_page()
    s.on("pageerror", lambda e: b["hata"].append(str(e).split("\n")[0][:220]))
    s.on("console", lambda m: b["hata"].append("konsol: " + m.text[:220]) if m.type == "error" and "ERR_FAILED" not in m.text
         and "favicon" not in m.text and "favicon" not in str(m.location) else None)
    s.on("dialog", lambda d: d.accept("1") if d.type == "prompt" else d.accept())
    try:
        s.goto(adres, wait_until="load", timeout=30000)
        s.wait_for_timeout(bekle)
        b["bos"] = s.evaluate(BOS)
        b["yazi"] = " ".join(s.evaluate(GORUNEN).split())[:400]
        b["tasma"] = ["390 px (telefon): " + x for x in s.evaluate(TASMA)]
        s.set_viewport_size({"width": 1366, "height": 800})
        s.wait_for_timeout(150)
        b["tasma"] += ["1366 px (bilgisayar): " + x for x in s.evaluate(TASMA)]
        s.set_viewport_size({"width": 390, "height": 844})
        if s.evaluate("typeof window.BILGIN_TEST === 'function'"):
            b["test"] = s.evaluate("""async () => { try { const r = await Promise.race([Promise.resolve(window.BILGIN_TEST()),
                new Promise((_, k) => setTimeout(() => k(new Error('45 saniyede bitmedi')), 45000))]);
                if (Array.isArray(r)) return {kaldi: r.filter(x => !(x && (x.ok ?? x.gecti))).map(x => String(x && (x.ad || x.name) || JSON.stringify(x)).slice(0, 160)), toplam: r.length};
                return {kaldi: (r === true || (r && (r.ok ?? r.gecti))) ? [] : [JSON.stringify(r === undefined ? 'sonuç dönmedi' : r).slice(0, 300)], toplam: 1};
              } catch (e) { return {kaldi: ['hata: ' + (e && e.message || e)], toplam: 1}; } }""")
        once = len(b["hata"])
        if dugme:
            s.goto(adres, wait_until="load", timeout=30000)
            s.wait_for_timeout(min(bekle, 500))
            for i in range(min(s.locator("button:visible, [role=button]:visible").count(), 40)):
                d = s.locator("button:visible, [role=button]:visible").nth(i)
                try:
                    if d.is_enabled(timeout=300):
                        ad = (d.inner_text(timeout=300) or "").strip()[:30]
                        d.click(timeout=700, no_wait_after=True)
                        b["dugme"] += 1
                        s.wait_for_timeout(40)
                        if len(b["hata"]) > once:
                            b["hata"][-1] = "«%s» düğmesine basınca: %s" % (ad or "adsız", b["hata"][-1])
                            break
                except Exception:      # noqa: BLE001 — örtülü / kaybolan düğme hata sayılmaz
                    continue
    except Exception as e:      # noqa: BLE001
        b["hata"].append("sayfa açılamadı: " + str(e).split("\n")[0][:200])
    finally:
        ctx.close()
    b["hata"] = list(dict.fromkeys(b["hata"]))[:6]
    b["dis"] = list(dict.fromkeys(b["dis"]))
    return b


def linux_dene(p, sure=200):
    """v86 sayfası: internet kapalıyken Linux GERÇEKTEN açılıyor mu, komut yazılıp cevabı görülüyor mu? Döner: (geçti, söz)."""
    import time
    from playwright.sync_api import sync_playwright
    p = Path(p).resolve()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Sessiz, directory=str(p.parent)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    on, dis = "http://127.0.0.1:%d/" % srv.server_port, []
    try:
        with sync_playwright() as pw:
            t = _chromium(pw)
            s = t.new_page(viewport={"width": 1000, "height": 800})
            s.route("**/*", lambda r: r.continue_() if r.request.url.startswith((on, "data:", "blob:")) else (dis.append(r.request.url[:100]), r.abort()))
            s.goto(on + urllib.parse.quote(p.name), wait_until="load", timeout=30000)
            t0, y, girdi = time.time(), "", s.locator(".xterm-helper-textarea, #ekran textarea").first
            while time.time() - t0 < sure:
                y = s.evaluate(GORUNEN).split("[uçbirim]")[-1].strip()
                if re.search(r"[#$%>]\s*$|login:\s*$", y):
                    break
                dg = s.locator("#panel [data-t]:visible")      # 2.7.6 (iş 147): açılış düğmesine kimse basmayınca «Linux gelmedi» deniyordu; ajan 15 dakika sayfayı onarmaya çalıştı
                if dg.count():
                    dg.first.click(timeout=3000)
                s.wait_for_timeout(1000)
            else:
                return False, "Linux %d saniyede komut satırına gelmedi; ekranda: %s" % (sure, " ".join(y.split())[-200:] or "(boş)")
            ac = time.time() - t0
            girdi.focus(timeout=5000)
            s.keyboard.type("echo deneme$((40+2))", delay=25)
            s.keyboard.press("Enter")
            for _ in range(30):
                s.wait_for_timeout(500)
                if "deneme42" in s.evaluate(GORUNEN):
                    s.screenshot(path=str(p.with_name(p.stem + "-calisiyor.png")))
                    return True, "Linux gerçekten açıldı (%.0f sn), «echo deneme$((40+2))» yazıldı, ekranda «deneme42» göründü; internet kapalıydı%s" % (ac, ", dışarıdan istenen: " + dis[0] if dis else "")
            return False, "Linux açıldı ama yazılan komutun cevabı ekranda görünmedi"
    finally:
        srv.shutdown()


def dene(p, adimlar):
    """2.5.6: kullanıcının yapacağı şeyleri sırayla yapar (ayrı deneme betiği yazmaya gerek kalmaz). Döner: (geçti, satırlar)."""
    from playwright.sync_api import sync_playwright
    p = Path(p).resolve()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Sessiz, directory=str(p.parent)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    l, gecti, hata = [], True, []
    try:
        with sync_playwright() as pw:
            t = _chromium(pw)
            s = t.new_context(viewport={"width": 390, "height": 844}, locale="tr-TR", timezone_id="Europe/Istanbul").new_page()
            s.set_default_timeout(4000)
            s.on("pageerror", lambda e: hata.append(str(e).split("\n")[0][:200]))
            s.on("dialog", lambda d: d.accept("1") if d.type == "prompt" else d.accept())
            s.goto("http://127.0.0.1:%d/%s" % (srv.server_port, urllib.parse.quote(p.name)), wait_until="load")
            s.wait_for_timeout(500)
            sade = lambda m: " ".join(str(m).split()).lower()      # noqa: E731
            for a in adimlar:
                ne, _, d = a.partition("=")
                ne = ne.strip().lower()
                try:
                    if ne == "tikla":
                        for f in (lambda: s.get_by_role("button", name=d), lambda: s.get_by_role("link", name=d), lambda: s.get_by_text(d), lambda: s.locator(d)):
                            x = f()
                            if x.count():
                                x.first.click()
                                break
                        else:
                            raise ValueError("sayfada yok")
                    elif ne == "kutu":
                        ad, _, m = d.partition("|")
                        for f in (lambda: s.get_by_label(ad), lambda: s.get_by_placeholder(ad), lambda: s.locator(ad)):
                            x = f()
                            if x.count():
                                x.first.select_option(label=m) if x.first.evaluate("e => e.tagName") == "SELECT" else x.first.fill(m)
                                break
                        else:
                            raise ValueError("böyle bir kutu yok")
                    elif ne == "yaz":      # odak neredeyse oraya; hiçbir yerde değilse sayfadaki ilk yazı kutusuna
                        if s.evaluate("() => !document.activeElement || document.activeElement === document.body") and s.locator("input:visible, textarea:visible").count():
                            s.locator("input:visible, textarea:visible").first.focus()
                        s.keyboard.type(d, delay=8)
                    elif ne == "tus":
                        s.keyboard.press(d or "Enter")
                    elif ne == "yenile":
                        s.reload(wait_until="load")
                        s.wait_for_timeout(500)
                    elif ne == "bekle":
                        s.wait_for_timeout(min(20000, int(d or 500)))
                    elif ne in ("gor", "yok"):
                        for _ in range(15):
                            y = sade(s.evaluate(GORUNEN) + " " + s.evaluate("() => [...document.querySelectorAll('input,textarea')].map(e => e.value).join(' ')"))
                            if (sade(d) in y) == (ne == "gor"):
                                break
                            s.wait_for_timeout(200)
                        else:
                            raise ValueError("ekranda %s; görünen: …%s" % ("yok" if ne == "gor" else "hâlâ var", y[-300:]))
                    else:
                        raise ValueError("bilinmeyen adım")
                    s.wait_for_timeout(120)
                    l.append("✔ " + a)
                except Exception as e:      # noqa: BLE001
                    gecti = False
                    l.append("✘ %s — %s" % (a, str(e).split("\n")[0][:420]))
            s.screenshot(path=str(p.with_name(p.stem + "-deneme.png")))
            t.close()
    finally:
        srv.shutdown()
    if hata:
        gecti = False
        l.append("✘ sayfa hatası: " + "; ".join(dict.fromkeys(hata))[:400])
    return gecti, l


def program_mu(p):
    """Şablon / parça / e-posta gövdesi değil, tek başına açılacak sayfa mı?"""
    y = Path(p).read_text(encoding="utf-8", errors="replace")
    return bool(re.search(r"(?i)<(html|body|!doctype)", y)) and not re.search(r"\{%[-\s]*(if|for|block|extends|include)\b|\{\{\s*[\w.]+\s*(\|[^}]*)?\}\}", re.sub(r"(?is)<script\b.*?</script>", "", y))


def denetle(p, bekle=900, dugme=True):
    """(geçti, [sorun], [bilgi]); tarayıcı yoksa (None, [], [neden])."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, [], ["tarayıcı kurulu değil"]
    p = Path(p).resolve()
    kok = p.parent
    linux_ = (kok / "v86.wasm").is_file() and re.search(r"\bV86\b", p.read_text(encoding="utf-8", errors="replace"))
    dugme = dugme and not linux_
    dosya_on = kok.as_uri() + "/"
    try:
        pw = sync_playwright().start()
    except Exception as e:      # noqa: BLE001 — ör. aynı süreçte başka döngü
        return None, [], ["tarayıcı açılamadı: %s" % str(e)[:120]]
    try:
        try:
            tar = _chromium(pw)
        except Exception as e:      # noqa: BLE001
            return None, [], ["tarayıcı açılamadı: %s" % str(e).split("\n")[0][:120]]
        b = _dene(tar, p.as_uri(), lambda u: urllib.parse.unquote(u).startswith(urllib.parse.unquote(dosya_on)), bekle, dugme)
        sorun, bilgi = [], []
        if b["hata"] or b["bos"]:      # modül / fetch kullanan sayfa: yerel sunucuyla dene
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Sessiz, directory=str(kok)))
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            on = "http://127.0.0.1:%d/" % srv.server_port
            try:
                b2 = _dene(tar, on + urllib.parse.quote(p.name), lambda u: u.startswith(on), bekle, dugme)
            finally:
                srv.shutdown()
            if not b2["hata"] and not b2["bos"]:
                baslatici = [x.name for x in kok.iterdir() if x.suffix.lower() in (".cmd", ".bat", ".ps1", ".sh", ".py")]
                if baslatici:
                    bilgi.append("çift tıklayınca değil, %s ile (yerel sunucu) çalışıyor" % baslatici[0])
                else:
                    sorun.append("dosyaya çift tıklayınca çalışmıyor (%s); yalnız sunucudan çalışır. Her şeyi tek dosyaya göm ya da "
                                 "yerel sunucu açan bir baslat.cmd ver" % (b["hata"][0] if b["hata"] else "boş sayfa"))
                b = b2
        tar.close()
    finally:
        pw.stop()
    sorun += b["hata"]
    if b["bos"]:
        sorun.append("sayfa boş görünüyor")
    sorun += ["ekrandan taşıyor — " + x for x in b["tasma"][:4]]
    if b["test"]:
        sorun += ["sayfanın kendi denemesi kaldı: " + x for x in b["test"]["kaldi"][:6]]
        bilgi.append("kendi denemesi: %d / %d geçti" % (b["test"]["toplam"] - len(b["test"]["kaldi"]), b["test"]["toplam"]))
    if b["dugme"]:
        bilgi.append("%d düğmeye basıldı" % b["dugme"])
    if b["yazi"]:
        bilgi.append("ekranda görünen: " + b["yazi"])
    if linux_:
        try:
            g, m = linux_dene(p)
        except Exception as e:      # noqa: BLE001
            g, m = False, "Linux denemesi yapılamadı: %s" % str(e).split("\n")[0][:200]
        (bilgi if g else sorun).append(m)
    if b["dis"]:
        bilgi.append("internetten %d dosya istiyor (çevrimdışı eksik kalır): %s" % (len(b["dis"]), b["dis"][0]))
    return not sorun, sorun, bilgi


def resim(p):
    from playwright.sync_api import sync_playwright
    p = Path(p).resolve()
    l = []
    with sync_playwright() as pw:
        t = _chromium(pw)
        for ad, g, y in (("telefon", 390, 844), ("bilgisayar", 1366, 800)):
            s = t.new_page(viewport={"width": g, "height": y})
            s.goto(p.as_uri())
            s.wait_for_timeout(900)
            h = p.with_name("%s-gorunum-%s.png" % (p.stem, ad))
            s.screenshot(path=str(h))
            l.append(str(h))
        t.close()
    return l


def main(a):
    if len(a) >= 3 and a[0] == "dene" and os.path.isfile(a[1]):
        ok, l = dene(a[1], a[2:])
        print("\n".join(["✔ HEPSİ OLDU" if ok else "✘ OLMAYAN VAR"] + l))
        return 0 if ok else 1
    if len(a) != 2 or a[0] not in ("denetle", "resim") or not os.path.isfile(a[1]):
        print(__doc__)
        return 2
    if a[0] == "resim":
        print("\n".join(resim(a[1])))
        return 0
    ok, s, b = denetle(a[1])
    print("\n".join(["✔ SORUN YOK" if ok else "— DENENEMEDİ" if ok is None else "✘ SORUN VAR"] + ["- " + x for x in s] + ["· " + x for x in b]))
    return 0 if ok is not False else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
