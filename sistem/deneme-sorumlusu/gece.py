"""Gece denemesi sorumlusu (24.12.2026, Furkan Bey: «sen iş ver, sen sına, sabaha kadar durma»).

Asıl bilgisayarda Bilgin Ekip'in Python'uyla çalışır. isler.json'daki DÜZ YAZI işleri sırayla ekibe verir (telefondan yazılmış gibi), 10 saniyede bir
bakar, sonucu kendi denemeleriyle sınar, yazar. Komut kapısı DEĞİLDİR: isler.json'da yalnız iş metni ve aşağıdaki hazır sınama türleri vardır.
Yeni iş eklenirse kendiliğinden görür. Durdurmak: DURDUR.cmd ya da pencereyi kapatmak."""
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = Path(os.environ["BILGIN_EKIP_KOK"])
sys.path.insert(0, str(KOK / "program"))
from bilgin_ekip import SURUM, ayar, uzman  # noqa: E402
from bilgin_ekip.depo import Depo  # noqa: E402

SON = BURASI / "sonuc"
(SON / "asama").mkdir(parents=True, exist_ok=True)
WIN = os.name == "nt"
GIZLI = 0x08000000 if WIN else 0
SESSIZ_SN = int(os.environ.get("GECE_SESSIZ") or 300)          # bu kadar süre hiçbir şey değişmezse «takıldı» yazılır
IS_SINIRI = 50 * 60
SAAT = float(os.environ.get("GECE_SAAT") or 24)
AD = lambda m: re.sub(r"[^\w-]+", "_", m)[:40]      # noqa: E731


def yaz(m):
    s = time.strftime("%H:%M:%S ") + str(m)
    print(s.encode("utf-8", "replace").decode("utf-8"), flush=True)
    with open(SON / "gunluk.txt", "a", encoding="utf-8") as f:
        f.write(s + "\n")


def ekran(ad):
    """Ekranın küçük bir resmi (en çok 1280 geniş). Son hâl hep aynı dosyaya yazılır, birikmez."""
    try:
        from PIL import ImageGrab
        r = ImageGrab.grab(all_screens=False).convert("RGB")
        r.thumbnail((1280, 1280))
        r.save(SON / ad, "JPEG", quality=70)
    except Exception as h:      # noqa: BLE001 — oturum kilitliyken ekran alınamaz
        (SON / (ad + ".txt")).write_text("ekran alınamadı: %s" % h, encoding="utf-8")


def asama(iid, n):
    """İşin aşama resimleri: 30 sn'de bir, iş başına en çok 40. Toplam 1 GB'ı geçince en eskiler silinir."""
    ekran("asama/is%d-%03d.jpg" % (iid, n % 40))
    l = sorted((p for p in SON.rglob("*.jpg")), key=lambda p: p.stat().st_mtime)
    t = sum(p.stat().st_size for p in l)
    while t > 1 << 30 and l:
        p = l.pop(0)
        t -= p.stat().st_size
        p.unlink()


def sayfa(kl, dosya, adimlar=(), bekle="", sure=60, ad="sayfa", adres=None):
    """Sayfayı gerçek tarayıcıda (telefon ölçüsünde) açar, yazar, ekrandaki yazıya bakar, her adımın resmini alır."""
    import functools
    import http.server
    import threading
    from playwright.sync_api import sync_playwright
    from bilgin_ekip.uzman import html as UH
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(KOK / "tarayici"))
    sv = None
    if adres is None:
        sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(UH._Sessiz, directory=str(kl)))
        threading.Thread(target=sv.serve_forever, daemon=True).start()
        adres = "http://127.0.0.1:%d/%s" % (sv.server_address[1], str(Path(dosya).relative_to(kl)).replace("\\", "/"))
    hatalar_ = []
    try:
        with sync_playwright() as pw:
            t = UH._chromium(pw)
            s = t.new_page(viewport={"width": 412, "height": 900})
            s.on("pageerror", lambda e: hatalar_.append(str(e)[:200]))
            s.goto(adres, timeout=60000)
            oku = lambda: s.evaluate("() => document.body.innerText + '\\n' + [...document.querySelectorAll('input,textarea')].map(e => e.value).join('\\n')")      # noqa: E731
            for n, a in enumerate([None] + list(adimlar)):
                if a:
                    if a.get("bekle"):
                        son = time.time() + a.get("sure", 60)
                        while time.time() < son and not re.search(a["bekle"], oku(), re.I | re.S):
                            time.sleep(1)
                    if a.get("tikla"):
                        s.mouse.click(*a["tikla"]) if isinstance(a["tikla"], list) else s.locator(a["tikla"]).first.click(timeout=8000)
                    if a.get("yaz"):
                        s.keyboard.type(a["yaz"], delay=40)
                    if a.get("tus"):
                        s.keyboard.press(a["tus"])
                time.sleep(1.5)
                s.screenshot(path=str(SON / ("%s-%d.png" % (ad, n))))
            son = time.time() + sure
            while time.time() < son and not re.search(bekle, oku(), re.I | re.S):
                time.sleep(1)
            y = oku()
            s.screenshot(path=str(SON / ("%s-son.png" % ad)))
            t.close()
        return bool(re.search(bekle, y, re.I | re.S)), "ekranda: %s%s" % (y[-500:], (" · sayfa hatası: " + "; ".join(hatalar_[:3])) if hatalar_ else "")
    finally:
        if sv:
            sv.shutdown()


def pencereler():
    if not WIN:
        return []
    import ctypes
    u, l = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def f(h, _):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, b, n + 1)
            l.append(b.value)
        return True
    u.EnumWindows(f, 0)
    return l


def uyuma(ac):
    if WIN:
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if ac else 0))


# ---------------------------------------------------------------- sınama türleri (hepsi yalnız işin kendi klasöründeki dosyalarla)
def agac_kapat(p):
    if WIN:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, creationflags=GIZLI)
    else:
        p.kill()
    try:
        p.wait(10)
    except subprocess.TimeoutExpired:
        pass


def ortam():
    e = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONPATH="")
    e.pop("PYTHONPATH")
    return e


def bul(kl, d):
    l = [Path(x) for x in glob.glob(str(kl / "**" / d), recursive=True)]
    l = [x for x in l if x.is_file() and not re.search(r"[\\/](node_modules|obj|\.git|__pycache__|ciktilar)[\\/]", str(x))]
    return sorted(l, key=lambda x: (len(x.parts), -x.stat().st_size))


def kos(a, kl, girdi="", sure=30):
    """Çıktı dosyaya yazılır: program arkada bir şey açarsa boru yüzünden asılı kalınmaz."""
    c = SON / "_cikti.txt"
    with open(c, "wb") as f:
        p = subprocess.Popen(a, cwd=str(kl), stdin=subprocess.PIPE, stdout=f, stderr=subprocess.STDOUT, env=ortam(), creationflags=GIZLI)
        try:
            p.communicate(girdi.encode("utf-8"), timeout=sure)
            kod = p.returncode
        except subprocess.TimeoutExpired:
            agac_kapat(p)
            kod = "süre doldu"
    return kod, c.read_bytes().decode("utf-8", "replace")


def sina(s, kl, cevap):
    """Döner: (geçti mi, ne görüldü)."""
    t = s["tur"]
    if t in ("cevapta", "cevapta_yok"):
        v = re.search(s["ara"], cevap or "", re.I | re.S)
        return bool(v) == (t == "cevapta"), "cevap: " + (cevap or "")[:300]
    l = bul(kl, s["dosya"]) if t != "pencere" else [kl]
    if not l:
        return False, "dosya yok: %s · klasörde: %s" % (s["dosya"], ", ".join(x.name for x in bul(kl, "*"))[:400])
    p = l[0]
    if t == "dosya":
        return p.stat().st_size >= int(s.get("en_az", 1)), "%s, %d bayt" % (p.name, p.stat().st_size)
    if t == "icinde":
        m = p.read_text(encoding="utf-8", errors="replace")
        return bool(re.search(s["ara"], m, re.I | re.S)), "%s içinde %s" % (p.name, s["ara"])
    if t in ("python", "exe"):
        a = ([sys.executable, str(p)] if t == "python" else [str(p)]) + [str(x) for x in s.get("ek", [])]
        kod, c = kos(a, p.parent, s.get("girdi", ""), s.get("sure", 30))
        return s.get("kod", 0) in (None, kod) and bool(re.search(s.get("bekle", ""), c, re.I | re.S)), "çıkış %s · %s" % (kod, c[-600:])
    if t == "acilir":      # pencereli program: 6 sn ayakta kalıyor mu
        p_ = subprocess.Popen([str(p)] if p.suffix == ".exe" else [sys.executable, str(p)], cwd=str(p.parent), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ortam())
        time.sleep(6)
        ayakta = p_.poll() is None
        ekran("acilir-%s.jpg" % AD(p.stem))
        if ayakta:
            agac_kapat(p_)
        return ayakta, "6 sn sonra %s" % ("açık" if ayakta else "kapanmış (kod %s)" % p_.returncode)
    if t == "denetle":
        g, m, y = uzman.denetle(p, sure=600)
        return g is True, "%s · %s" % (m or "denetçi yok", (y or "")[:700])
    if t == "excel":
        import openpyxl
        w = openpyxl.load_workbook(p)
        f = [c.value for x in w for r in x.iter_rows() for c in r if c.data_type == "f"]
        g, _m, y = uzman.denetle(p)
        return g is True and len(f) >= int(s.get("formul", 1)), "%d sayfa, %d formül · %s" % (len(w.sheetnames), len(f), (y or "")[:300])
    if t == "pencere":      # masaüstü işi: pencere başlığı + ekranın resmi (resme ayrıca Claude bakar)
        b = pencereler()
        ekran("%s-masaustu.jpg" % ("is" + kl.name))
        return any(re.search(s["ara"], x, re.I) for x in b), "açık pencereler: " + " | ".join(b)[:500]
    if t == "tarayici":
        return sayfa(kl, p, s.get("adim", []), s.get("bekle", ""), s.get("sure", 60), "is%s-%s" % (kl.name, AD(p.stem)))
    if t == "sunucu":      # küçük internet uygulaması: aç, sayfaları iste, istenen söz var mı
        with socket.socket() as k:
            k.bind(("127.0.0.1", 0))
            kapi = k.getsockname()[1]
        c = SON / "_sunucu.txt"
        with open(c, "wb") as f:
            p_ = subprocess.Popen([sys.executable, str(p), str(kapi)], cwd=str(p.parent), stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, env=dict(ortam(), PORT=str(kapi)), creationflags=GIZLI)
            try:
                g, son = True, []
                for i in s["istek"]:
                    y, h = None, ""
                    for _ in range(20):
                        try:
                            v = json.dumps(i["gonder"]).encode() if "gonder" in i else None
                            r = urllib.request.Request("http://127.0.0.1:%d%s" % (kapi, i["yol"]), data=v, headers={"Content-Type": "application/json"} if v else {})
                            y = urllib.request.urlopen(r, timeout=5).read().decode("utf-8", "replace")
                            break
                        except urllib.error.HTTPError as e:
                            h = "%s %s" % (e.code, e.read()[:200])
                            break
                        except OSError as e:
                            h = str(e)
                            if p_.poll() is not None:
                                break
                            time.sleep(1)
                    ok = y is not None and bool(re.search(i.get("bekle", ""), y, re.I | re.S))
                    g = g and ok
                    if ok and i["yol"] == "/":
                        try:
                            sayfa(kl, p, ad="is%s-uygulama" % kl.name, sure=1, adres="http://127.0.0.1:%d/" % kapi)
                        except Exception as h_:      # noqa: BLE001
                            yaz("  uygulamanın resmi alınamadı: %s" % str(h_)[:120])
                    son.append("%s %s → %s" % ("✔" if ok else "✘", i["yol"], (y if y is not None else h)[:200]))
            finally:
                agac_kapat(p_)
        return g, " | ".join(son) + (" · " + c.read_text(encoding="utf-8", errors="replace")[-300:] if not g else "")
    return False, "bilinmeyen sınama: %s" % t


# ---------------------------------------------------------------- beyin soruları (telefondaki sohbetin aynı istemiyle, doğrudan modele)
def beyin(i):
    from bilgin_ekip.llm import Model
    t0 = time.time()
    c = Model().sohbet([{"role": "system", "content": i["sistem"]}] + i.get("gecmis", []) + [{"role": "user", "content": i["soru"]}], dusunme="low", butce=1024, en_cok=2048, sure=120)
    y = re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S).strip()
    l = []
    if i.get("bekle"):
        l.append((bool(re.search(i["bekle"], y, re.I | re.S)), "beklenen: " + i["bekle"]))
    if i.get("olmasin"):
        l.append((not re.search(i["olmasin"], y, re.I | re.S), "olmamalı: " + i["olmasin"]))
    if i.get("en_uzun"):
        l.append((len(y) <= i["en_uzun"], "uzunluk %d / %d" % (len(y), i["en_uzun"])))
    return all(x for x, _ in l), y, l, round(time.time() - t0, 1)


# ---------------------------------------------------------------- iş verme ve izleme
def iz(kl):
    """Bir şey ilerliyor mu? Model günlüğü ve işin klasörü."""
    v = []
    for p in [KOK / "gunluk" / "model-sunucu.log", KOK / "gunluk" / "denetci-sunucu.log"] + (list(kl.rglob("*"))[:3000] if kl.is_dir() else []) + (list(Path(str(kl) + ".kilit").rglob("*"))[:500]):
        try:
            s = p.stat()
            v.append((str(p), s.st_size, int(s.st_mtime)))
        except OSError:
            pass
    return hash(tuple(sorted(v)))


def is_yap(depo, i):
    metin = i["is"]
    iid = depo.is_ekle(metin, i.get("cins") or "otomatik", "deneme")
    kl = KOK / "isler" / str(iid)
    yaz("▶ %s → iş %d: %s" % (i["ad"], iid, metin[:110]))
    t0 = degisme = time.time()
    son, takildi, basladi, ek_t, ek_n, dep_t, teyit, d = None, [], None, 0, 0, 0, 0, {"durum": "bekliyor"}
    while time.time() - t0 < IS_SINIRI and not (BURASI / "dur").exists():
        time.sleep(.5 if time.time() - degisme < 6 or teyit else 5)      # hareket varken yarım saniyede, sessizken (indirme, düşünme) en geç 5 saniyede bir
        n = iz(kl)
        simdi = time.time()
        if n != son:
            son, degisme = n, simdi
        elif simdi - degisme > SESSIZ_SN and (not takildi or simdi - takildi[-1] > SESSIZ_SN):
            takildi.append(simdi)
            yaz("  ⚠ %d dakikadır ilerleme yok" % ((simdi - degisme) / 60))
            ekran("takildi-is%d-%d.jpg" % (iid, len(takildi)))
            surecler(iid)
        if simdi - ek_t > 28:
            ek_t = simdi
            ek_n += 1
            asama(iid, ek_n)
            ekran("ekran-son.jpg")
        if simdi - dep_t < 2 and not teyit:
            continue
        dep_t = simdi
        try:
            d = depo.is_durumu(iid)
        except Exception as h:      # noqa: BLE001 — işçi başka hesapla aldıysa ya da ağ koptuysa kayıt dosyasına bakılır
            d = {"durum": "?", "hata": str(h)[:100]}
        if d.get("durum") == "calisiyor" and basladi is None:
            basladi = simdi
        durum_yaz(is_no=iid, ad=i["ad"], gecen_dk=round((simdi - t0) / 60, 1), durum=d.get("durum"), sessiz_sn=int(simdi - degisme))
        if d.get("durum") not in ("bekliyor", "calisiyor", "onay", "ek_bekliyor", "?", None) or ((kl / "kayit.json").is_file() and simdi - (kl / "kayit.json").stat().st_mtime > 45):
            teyit += 1      # bitti demek için üç kez üst üste aynı şey görülmeli
            if teyit >= 3:
                break
        else:
            teyit = 0
    try:
        k = json.loads((kl / "kayit.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        k = {}
    cevap = k.get("cevap") or ""
    s = []
    for x in [q for q in bul(kl, "*.html")[:2] + bul(kl, "*.htm")[:1]]:      # yapılan her sayfanın resmi
        try:
            sayfa(kl, x, ad="is%d-%s" % (iid, AD(x.stem)), sure=1)
        except Exception as h:      # noqa: BLE001
            yaz("  sayfanın resmi alınamadı: %s" % str(h)[:120])
    for x in i.get("sina", []):
        for tur_ in range(2):      # kalan sınama bir kez daha yapılır: gerçekten bozuk mu, o anlık mı
            try:
                g, n = sina(x, kl, cevap)
            except Exception as h:      # noqa: BLE001
                g, n = False, "sınama hatası: %s" % h
            if g or x["tur"].startswith("cevapta"):
                break
            time.sleep(1)
        s.append({"sinama": x["tur"] + " " + str(x.get("dosya") or x.get("ara") or ""), "gecti": bool(g), "goruldu": n})
        yaz("  %s %s — %s" % ("✔" if g else "✘", s[-1]["sinama"], str(n).replace("\n", " ")[:160]))
    m = k.get("motor") or {}
    return {"ad": i["ad"], "is_no": iid, "sure_dk": round((time.time() - t0) / 60, 1), "durum": k.get("durum") or (depo_durum(depo, iid)), "gecti": bool(s) and all(x["gecti"] for x in s), "takildi": len(takildi),
            "sinamalar": s, "cevap": cevap[:2500], "denemeler": [{a: x.get(a) for a in ("adim", "sure_sn", "durma", "arac")} for x in m.get("denemeler") or []],
            "arac_hatalari": [{"arac": x["arac"], "cikti": str(x.get("cikti"))[:200]} for x in m.get("adimlar") or [] if x.get("hata")][:12]}


def depo_durum(depo, iid):
    try:
        return depo.is_durumu(iid).get("durum") or "kayıt yok"
    except Exception:      # noqa: BLE001
        return "kayıt yok"


def surecler(iid):
    try:
        import psutil
        l = ["%6d %-24s %6.0f MB %s" % (p.info["pid"], (p.info["name"] or "")[:24], p.info["memory_info"].rss / 1e6, " ".join(p.info["cmdline"] or [])[:160])
             for p in psutil.process_iter(["pid", "name", "memory_info", "cmdline"]) if re.search(r"python|opencode|llama|soffice|node|dotnet|java|kicad|msedge\.exe|agy|claude", p.info["name"] or "", re.I)]
        (SON / ("takildi-is%d.txt" % iid)).write_text("\n".join(l), encoding="utf-8")
    except Exception as h:      # noqa: BLE001
        yaz("  süreç listesi alınamadı: %s" % h)


BASLADI = time.strftime("%Y-%m-%d %H:%M:%S")


def durum_yaz(**k):
    t = SON / "durum.json"
    v = dict(k, saat=time.strftime("%Y-%m-%d %H:%M:%S"), basladi=BASLADI, ekip=SURUM)
    try:
        t.with_suffix(".yeni").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(t.with_suffix(".yeni"), t)
    except OSError:
        pass      # o an okunuyorsa bir sonraki turda yazılır


def sonuclar():
    try:
        return [json.loads(x) for x in (SON / "sonuclar.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    except OSError:
        return []


def ekle(r):
    r = dict(r, saat=time.strftime("%Y-%m-%d %H:%M:%S"), ekip=SURUM)
    with open(SON / "sonuclar.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    l = sonuclar()
    g = sum(1 for x in l if x["gecti"])
    yaz("%s %s (%s dk) · toplam %d geçti / %d" % ("✔ GEÇTİ" if r["gecti"] else "✘ KALDI", r["ad"], r.get("sure_dk", "-"), g, len(l)))


def isler():
    try:
        return json.loads((BURASI / "isler.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as h:      # dosya o an yazılıyor olabilir
        yaz("isler.json okunamadı: %s" % h)
        return {"beyin": [], "isler": []}


def main():
    try:
        (BURASI / "dur").unlink()
    except OSError:
        pass
    uyuma(True)
    depo = Depo()
    yaz("== Gece denemesi başladı · Bilgin Ekip %s" % SURUM)
    try:
        yaz("Depo: %s" % depo.istek("GET", "/saglik", anahtar=False).get("surum"))
    except Exception as h:      # noqa: BLE001
        yaz("Depo'ya ulaşılamadı: %s" % h)
    bitis, bos = time.time() + SAAT * 3600, 0
    while time.time() < bitis and not (BURASI / "dur").exists():
        l = isler()
        yapilan = {x["ad"] for x in sonuclar()}
        b = next((x for x in l.get("beyin", []) if x["ad"] not in yapilan), None)
        i = next((x for x in l.get("isler", []) if x["ad"] not in yapilan), None)
        try:
            if b:
                g, y, n, sn = beyin(b)
                ekle({"ad": b["ad"], "tur": "beyin", "gecti": g, "sure_dk": round(sn / 60, 2), "soru": b["soru"], "cevap": y[:1500], "sinamalar": [{"sinama": a, "gecti": z} for z, a in n]})
                durum_yaz(ad=b["ad"], tur="beyin")
                bos = 0
            elif i:
                ekle(is_yap(depo, i))
                bos = 0
            else:
                if not bos:
                    yaz("Bütün işler bitti; yeni iş bekleniyor.")
                bos = 1
                durum_yaz(ad="", bekliyor=True)
                time.sleep(10)
        except Exception as h:      # noqa: BLE001 — bir iş bozulursa gece durmaz
            yaz("hata: %s" % h)
            (SON / "hata.txt").write_text(traceback.format_exc(), encoding="utf-8")
            n = (b or i or {}).get("ad")
            hatalar[n] = hatalar.get(n, 0) + 1
            if n and hatalar[n] >= 3:
                ekle({"ad": n, "gecti": False, "durum": "sorumlu hatası", "sinamalar": [], "cevap": str(h)[:500]})
            time.sleep(30)
    uyuma(False)
    yaz("== Bitti.")


hatalar = {}
if __name__ == "__main__":
    main()
