"""2.9.2 — Nöbetçi (işletme sahibi 24.12: «ben sorunca mı aksiyon alıyorsun? Kendini anlık aksiyonlara al, rapor versin»).
Olay: iş 199'da Android derlemesi 6 saniyede bitti; arkada açık kalan derleme hizmeti (Gradle daemon) çıktı borusunu tuttuğu için ajan 10 dakika boş bekledi.
* Boru: ajanın komutu bitmiş (kabuğu kapanmış) ama torunu yaşıyorsa birkaç saniyede yalnız o artıklar kapatılır; iş sürer.
* Rapor: 5 saniyede bir bakılır; gunluk/nobet.json şu anı, gunluk/nobet.md dakika dakika ne olduğunu, takılmaları ve çözümünü yazar. Yalnız standart kitaplık."""
import json
import logging
import os
import threading
import time

from . import ayar

log = logging.getLogger("ekip.nobet")
WIN = os.name == "nt"
KABUK = {"powershell", "pwsh", "cmd", "bash", "sh", "dash", "zsh"}
BEKLE = 12      # komut verildikten sonra en az bu kadar saniye geçmeden bakılmaz
DURGUN = 90      # komut açık ama bu kadar saniyedir ne işlemci ne disk kullanıyor: soru sorup bekliyor ya da kapanmayan bir pencere açmış
ARKADA_EN = 900      # 2.9.47 (iş 286): arkada kalan program gerçekten çalışıyorsa (indiriyor, açıyor) en çok bu kadar beklenir
SESSIZ = 180      # bu kadar saniye ne model ne komut ilerliyorsa «takıldı» diye yazılır


def surecler():
    """{no: (üst no, ad)}"""
    d = {}
    if not WIN:
        for x in os.listdir("/proc"):
            if x.isdigit():
                try:
                    s = open("/proc/%s/stat" % x).read()
                    ad, k = s[s.index("(") + 1:s.rindex(")")], s[s.rindex(")") + 2:].split()
                    if k[0] != "Z":
                        d[int(x)] = (int(k[1]), ad.lower())
                except (OSError, ValueError):
                    pass
        return d
    import ctypes
    from ctypes import wintypes as w

    class G(ctypes.Structure):
        _fields_ = [("boy", w.DWORD), ("k", w.DWORD), ("no", w.DWORD), ("yigin", ctypes.c_size_t), ("mod", w.DWORD), ("ip", w.DWORD), ("ust", w.DWORD), ("onc", w.LONG), ("b", w.DWORD), ("ad", w.WCHAR * 260)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateToolhelp32Snapshot.restype = w.HANDLE
    k.CreateToolhelp32Snapshot.argtypes = [w.DWORD, w.DWORD]
    k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [w.HANDLE, ctypes.POINTER(G)]
    k.CloseHandle.argtypes = [w.HANDLE]
    h = k.CreateToolhelp32Snapshot(2, 0)
    if not h or h == w.HANDLE(-1).value:
        return d
    g = G()
    g.boy = ctypes.sizeof(G)
    v = k.Process32FirstW(h, ctypes.byref(g))
    while v:
        ad = g.ad.lower()
        d[g.no] = (g.ust, ad[:-4] if ad.endswith(".exe") else ad)
        v = k.Process32NextW(h, ctypes.byref(g))
    k.CloseHandle(h)
    return d


def uyeler(p):
    """Ajanın iş nesnesindeki (Linux: süreç grubundaki) bütün süreçler. Yarım saniyeden kısa süren komutun ardında kalan da böyle bulunur."""
    if not WIN:
        l = set()
        for x in os.listdir("/proc"):
            if x.isdigit():
                try:
                    s = open("/proc/%s/stat" % x).read()
                    if s[s.rindex(")") + 2:].split()[2] == str(p.pid):
                        l.add(int(x))
                except (OSError, ValueError):
                    pass
        return l
    h = getattr(p, "_is_nesnesi", None)
    if not h:
        return set()
    import ctypes
    from ctypes import wintypes as w

    class L(ctypes.Structure):
        _fields_ = [("a", w.DWORD), ("n", w.DWORD), ("l", ctypes.c_size_t * 1024)]
    k, v = ctypes.WinDLL("kernel32"), L()
    k.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p]
    return set(v.l[:min(1024, v.n)]) if k.QueryInformationJobObject(w.HANDLE(h), 3, ctypes.byref(v), ctypes.sizeof(v), None) else set()


def emek(p):
    """Ajanın bütün ağacının şimdiye dek harcadığı (işlemci saniyesi, okunan + yazılan + öteki bayt). Artmıyorsa hiçbir şey çalışmıyordur."""
    if not WIN:
        c = b = 0
        for n in uyeler(p):
            try:
                s = open("/proc/%d/stat" % n).read()
                k = s[s.rindex(")") + 2:].split()
                c += (int(k[11]) + int(k[12])) / os.sysconf("SC_CLK_TCK")
                b += sum(int(x.split()[1]) for x in open("/proc/%d/io" % n) if x.startswith(("rchar", "wchar")))
            except (OSError, ValueError, IndexError):
                pass
        return c, b
    h = getattr(p, "_is_nesnesi", None)
    if not h:
        return None
    import ctypes
    from ctypes import wintypes as w

    class S(ctypes.Structure):
        _fields_ = [("kul", ctypes.c_int64), ("cek", ctypes.c_int64), ("a", ctypes.c_int64), ("b", ctypes.c_int64), ("s", w.DWORD * 4), ("io", ctypes.c_uint64 * 6)]
    k, v = ctypes.WinDLL("kernel32"), S()
    k.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p]
    return ((v.kul + v.cek) / 1e7, sum(v.io[3:6])) if k.QueryInformationJobObject(w.HANDLE(h), 8, ctypes.byref(v), ctypes.sizeof(v), None) else None


def emek_l(nolar):
    """2.9.47: yalnız verilen süreçlerin (işlemci saniyesi, bayt) toplamı. Boşta duran hizmet artmaz, indiren program artar."""
    c = b = 0
    if not WIN:
        for n in nolar:
            try:
                s = open("/proc/%d/stat" % n).read()
                k = s[s.rindex(")") + 2:].split()
                c += (int(k[11]) + int(k[12])) / os.sysconf("SC_CLK_TCK")
                b += sum(int(x.split()[1]) for x in open("/proc/%d/io" % n) if x.startswith(("rchar", "wchar")))
            except (OSError, ValueError, IndexError):
                pass
        return c, b
    import ctypes
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32")
    k.OpenProcess.restype = w.HANDLE
    k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    k.CloseHandle.argtypes = [w.HANDLE]
    k.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.c_void_p] * 4
    k.GetProcessIoCounters.argtypes = [w.HANDLE, ctypes.c_void_p]
    for n in nolar:
        h = k.OpenProcess(0x1000, False, n)
        if not h:
            continue
        try:
            t, io = (ctypes.c_uint64 * 4)(), (ctypes.c_uint64 * 6)()
            if k.GetProcessTimes(h, *[ctypes.byref(t, 8 * i) for i in range(4)]):
                c += (t[2] + t[3]) / 1e7
            if k.GetProcessIoCounters(h, ctypes.byref(io)):
                b += sum(io[3:6])
        finally:
            k.CloseHandle(h)
    return c, b


class Boru:
    """Bir ajan sürecinin torunlarını izler: hangi süreç onun kabuğundan doğdu (kabuk ölünce üst bağı kopar; görüldükçe not edilir)."""

    def __init__(self, ana, uye=None):
        self.ana, self.kabuk, self.torun, self.uye = ana, set(), {}, uye

    def bak(self, t=None):
        """Döner: (yaşayan kabuk var mı, kabuğu ölmüş ama yaşayan torunlar {no: ad})."""
        t = surecler() if t is None else t
        for n, (u, ad) in t.items():
            if u == self.ana and ad in KABUK:
                self.kabuk.add(n)
        if self.uye:      # üst süreci ölmüş üye: kabuğu biz bakamadan açılıp kapanmış
            for n in self.uye():
                if n != self.ana and n in t and n not in self.kabuk and (t[n][0] not in t or t[n][0] == 1):
                    self.torun.setdefault(n, t[n][1])
        degisti = True
        while degisti:
            degisti = False
            for n, (u, ad) in t.items():
                if n not in self.torun and n not in self.kabuk and (u in self.kabuk or u in self.torun):
                    self.torun[n] = ad
                    degisti = True
        self.torun = {n: a for n, a in self.torun.items() if n in t and t[n][1] == a}      # numara başka programa geçtiyse düşer
        canli = any(n in t and t[n][0] == self.ana for n in self.kabuk)
        self.kabuk = {n for n in self.kabuk if n in t or any(t[x][0] == n for x in self.torun)}
        return canli, dict(self.torun)

    def kapat(self, l):
        ad = []
        for n, a in l.items():
            if a in ("conhost", "opencode", "llama-server") or n == self.ana:
                continue
            try:
                import signal
                os.kill(n, signal.SIGTERM if WIN else signal.SIGKILL)      # Windows'ta TerminateProcess
                ad.append(a)
            except OSError:
                pass
        return ad


def boru_bekcisi(b, p, vekil, bitti=lambda: False):
    """Ajan çalıştığı sürece: komut bitti ama ajan hâlâ onun çıktısını bekliyorsa boruyu tutan artıkları kapatır."""
    boru, bos = Boru(p.pid, lambda: uyeler(p)), 0
    onceki, durgun = None, time.time()
    a_once, a_son, a_bas = None, 0.0, 0.0      # arkada kalanın emeği · son ilerlediği an · beklemenin başı
    while p.poll() is None and not bitti():
        try:
            canli, artik = boru.bak()
            bekliyor = vekil is not None and vekil.acik == 0 and vekil.son_arac[0] in ("bash", "shell") and time.time() - vekil.son > BEKLE
            kalan = [n for n, a in artik.items() if a != "conhost"] if bekliyor and not canli else []
            bos = bos + 1 if kalan else 0
            if kalan:      # 2.9.47 (iş 286): Linux'u indiren program «artık» sanılıp yarıda kapatıldı. Çalışan artık iş yapıyordur; yalnız boşta duran kapatılır
                e2, t = emek_l(kalan), time.time()
                a_bas = a_bas or t
                if a_once is None or e2[0] - a_once[0] > .1 or e2[1] - a_once[1] > 50_000:
                    if a_once is not None:
                        if not a_son:
                            yaz("⏳ Arkada başlattığı %s hâlâ çalışıyor (indiriyor ya da açıyor); bitmesi bekleniyor." % artik[kalan[0]], b)
                        a_son = t
                    a_once = e2
                if a_son and t - a_son < 20 and t - a_bas < ARKADA_EN:
                    bos = 0
            else:
                a_once, a_son, a_bas = None, 0.0, 0.0
            if bos >= 8:      # sekiz bakışta (4 sn) da aynı: gerçekten bekliyor
                ad = boru.kapat(artik)
                bos = 0
                if ad:
                    COZULEN[0] += 1
                    yaz("🔓 Komut bitmişti ama arkada kalan %s çıktıyı tutuyordu; kapatıldı, iş sürüyor (%.0f sn'de fark edildi)." % (", ".join(sorted(set(ad))[:4]), time.time() - vekil.son), b)
            e = emek(p) if bekliyor and canli else None
            if e is None or onceki is None or e[0] - onceki[0] > .25 or e[1] - onceki[1] > 200_000:
                onceki, durgun = e, time.time()
            elif time.time() - durgun > DURGUN:      # kabuk açık, bütün ağaç uykuda: yalnız o komut kapatılır, ajan sonucu görüp başka yoldan sürer
                ad = boru.kapat({**artik, **{n: "komut" for n in boru.kabuk}})
                onceki, durgun = None, time.time()
                if ad:
                    COZULEN[0] += 1
                    yaz("🔓 Komut %d saniyedir hiçbir şey yapmadan bekliyordu (soru sormuş ya da kapanmayan bir pencere açmış olabilir); kapatıldı, iş sürüyor." % DURGUN, b)
        except Exception:      # noqa: BLE001 — nöbetçi işi bozmaz
            log.warning("teftiş: komut denetimi", exc_info=True)
        time.sleep(.5)      # işletme sahibi 24.12: «her 0,5 saniyede bir kendisi önlem alsın»


# ------------------------------------------------------------------ Teftiş (rapor)
SIMDI = {}      # iş no → {ne, bas, son}; aynı anda iki iş olabilir
COZULEN, CANLI = [0], [0.0]      # açılıştan beri kendi çözdüğü takılma; teftişin son bakışı
_kilit = threading.Lock()


GOZCU = [""]      # gözcünün son durumu


def durum():
    """Teftiş: Depo'daki «Teftiş açık» yazısı buradan (nabızla gider)."""
    a = time.time() - CANLI[0] < 30
    return {"acik": a, "zaman": time.strftime("%H:%M:%S", time.localtime(CANLI[0])) if CANLI[0] else "", "cozulen": COZULEN[0], "gozcu": GOZCU[0], "ne": " · ".join(x["ne"][:90] for x in list(SIMDI.values()))[:200]}


def basla(isci, dur):
    """Teftiş hep açık kalır: bir nedenle durursa yeniden açılır."""
    def bekci():
        while not dur.is_set():
            t = threading.Thread(target=dongu, args=(isci, dur), daemon=True, name="teftis")
            t.start()
            yaz("✅ Teftiş açık")
            while t.is_alive() and not dur.wait(5):
                pass
    threading.Thread(target=bekci, daemon=True).start()


def _yol(ad):
    return ayar.GUNLUK / ad if hasattr(ayar, "GUNLUK") else ayar.KOK / "gunluk" / ad


def yaz(satir, b=None):
    """Kayda değer olay: raporda kalır, işin sayfasında da görünür."""
    log.info(satir)
    with _kilit:
        try:
            y = _yol("nobet.md")
            y.parent.mkdir(parents=True, exist_ok=True)
            if y.is_file() and y.stat().st_size > 400_000:
                s = y.read_text("utf-8", "replace")
                y.write_text(s[-150_000:], encoding="utf-8")
            with open(y, "a", encoding="utf-8") as f:
                f.write("%s %s\n" % (time.strftime("%d.%m %H:%M:%S"), satir.replace("\n", " ")[:400]))
        except OSError:
            pass
    if b is not None:
        try:
            b.olay(satir)
        except Exception:      # noqa: BLE001
            pass


def adim(iid, metin):
    """Her iş adımı (Depo'ya giden yazının aynısı) yerelde de kalır: isler/<no>.kilit/adimlar.txt"""
    if iid in SIMDI:
        SIMDI[iid].update(ne=str(metin)[:200], son=time.time())
    if not str(metin).startswith("🔧"):      # araç adımları tam hâliyle adim_yaz'dan gelir
        adim_yaz(iid, metin)


def adim_yaz(iid, metin):
    if iid in SIMDI:
        SIMDI[iid]["son"] = time.time()
    try:
        k = ayar.ISLER / ("%s.kilit" % iid)
        k.mkdir(parents=True, exist_ok=True)
        from . import guvenlik
        with open(k / "adimlar.txt", "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%H:%M:%S"), guvenlik.gizli_temizle(str(metin)).replace("\n", " ")[:600]))
    except OSError:
        pass


def _hareket(iid, bas):
    """İş klasöründe en son ne zaman, ne değişti."""
    en, ad, n = 0.0, "", 0
    kok = ayar.ISLER / str(iid)
    for y, k, d in os.walk(kok):
        k[:] = [x for x in k if x not in ("node_modules", ".gradle", ".git", "build", "__pycache__")]
        for x in d:
            try:
                t = os.stat(os.path.join(y, x)).st_mtime
            except OSError:
                continue
            n += 1
            if en < t <= time.time() + 5:
                en, ad = t, os.path.relpath(os.path.join(y, x), kok)
        if n > 3000:
            break
    return en, ad, n


def _inen(d):
    """2.9.20 (iş 234): ESP32 derleyicisi ilk kez inerken 7 dakika «ilerleme yok» yazıldı. Büyüyen indirme dosyası ilerlemedir. Döner: söz ya da ''."""
    en = None
    for kl in (ayar.KOK / "studyo" / "gomulu" / "pio" / ".cache" / "downloads", ayar.KOK / "studyo" / "android" / "sdk" / ".temp"):
        try:
            for x in os.scandir(kl):
                if x.is_file():
                    z = os.stat(x.path)      # Windows'ta scandir'in boyu açık dosyada eski kalır
                    if x.name.endswith(".parca"):      # parçalı indirme: biten parça sayısı ilerlemedir
                        en = (x.path, len(json.loads(open(x.path, encoding="utf-8").read())["bitti"]) * (8 << 20), z.st_mtime + 1e9)
                    elif z.st_size > 1_000_000 and not x.name.endswith(".yarim") and (en is None or z.st_mtime > en[2]):
                        en = (x.path, z.st_size, z.st_mtime)
        except (OSError, ValueError, KeyError):
            continue
    o, d["inen"] = d.get("inen"), (en[0], en[1], time.time()) if en else None
    if not en or not o or o[0] != en[0] or en[1] <= o[1]:
        return ""
    return "⬇ gereken araç ilk kez iniyor: %.0f MB (saniyede %.1f MB)" % (en[1] / 1e6, (en[1] - o[1]) / 1e6 / max(.1, time.time() - o[2]))


def _bak(i, k, d):
    """Süren bir işin durumu; d: o işin izleme kaydı."""
    t, ad, n = _hareket(i, d["bas"])
    if time.time() - max(t, d["son"]) > 30:
        x = _inen(d)
        if x:
            d["son"], d["ne"] = time.time() - 31, x
    else:
        d["inen"] = None
    son = max(t, d["son"])
    sessiz, dk = time.time() - son, (time.time() - d["bas"]) / 60
    k.update(sure_dk=round(dk, 1), ne=d["ne"], son_dosya=ad, dosya=n, sessiz_sn=round(sessiz))
    if sessiz > SESSIZ and d.get("uyari") != round(son):
        d["uyari"] = round(son)
        yaz("⚠ iş %s: %.0f dakikadır ilerleme yok. Son yaptığı: %s" % (i, sessiz / 60, d["ne"] or ad))
    if time.time() - d.get("ozet", 0) > 60:
        d["ozet"] = time.time()
        yaz("· iş %s, %.0f. dakika · %s · son dosya: %s" % (i, dk, d["ne"][:140] or "başlıyor", ad or "yok"))


def dongu(isci, dur):
    """5 saniyede bir bakar; nobet.json'u yazar, dakikada bir özet, takılınca uyarı."""
    while not dur.wait(5):
        CANLI[0] = time.time()
        try:
            suren = [x for x in (isci.calisan, getattr(isci, "ikinci", None)) if x]
            for i in [x for x in SIMDI if x not in suren]:
                yaz("■ iş %s bitti (%.1f dk)" % (i, (time.time() - SIMDI.pop(i)["bas"]) / 60))
            k = {"zaman": time.strftime("%H:%M:%S"), "is": suren[0] if suren else None, "model": isci.model_durum, "cozulen": COZULEN[0]}
            for n, i in enumerate(suren):
                if i not in SIMDI:
                    SIMDI[i] = {"ne": "", "bas": time.time(), "son": time.time()}
                    yaz("▶ iş %s başladı%s" % (i, " (öteki işle aynı anda)" if n else ""))
                _bak(i, k if not n else k.setdefault("ikinci", {"is": i}), SIMDI[i])
            try:      # 2.9.39 (işletme sahibi 25.12.2026): Teftiş gözcüyü de hep yoklar
                from . import gozcu
                k["gozcu"] = GOZCU[0] = gozcu.yokla(yaz, suren)
            except Exception:      # noqa: BLE001
                k["gozcu"] = GOZCU[0] = "bakılamadı"
            y = _yol("nobet.json")
            y.parent.mkdir(parents=True, exist_ok=True)
            y.write_text(json.dumps(k, ensure_ascii=False), encoding="utf-8")
        except Exception:      # noqa: BLE001
            log.warning("teftiş", exc_info=True)
