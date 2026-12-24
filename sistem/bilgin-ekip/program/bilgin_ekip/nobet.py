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
    while p.poll() is None and not bitti():
        try:
            canli, artik = boru.bak()
            bekliyor = vekil is not None and vekil.acik == 0 and vekil.son_arac[0] in ("bash", "shell") and time.time() - vekil.son > BEKLE
            bos = bos + 1 if bekliyor and not canli and [a for a in artik.values() if a != "conhost"] else 0
            if bos >= 8:      # sekiz bakışta (4 sn) da aynı: gerçekten bekliyor
                ad = boru.kapat(artik)
                bos = 0
                if ad:
                    yaz("🔓 Komut bitmişti ama arkada kalan %s çıktıyı tutuyordu; kapatıldı, iş sürüyor (%.0f sn'de fark edildi)." % (", ".join(sorted(set(ad))[:4]), time.time() - vekil.son), b)
        except Exception:      # noqa: BLE001 — nöbetçi işi bozmaz
            log.debug("boru", exc_info=True)
        time.sleep(.5)      # işletme sahibi 24.12: «her 0,5 saniyede bir kendisi önlem alsın»


# ------------------------------------------------------------------ rapor
SIMDI = {"is": None, "ne": "", "bas": 0.0, "son": 0.0}
_kilit = threading.Lock()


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
    SIMDI.update(ne=str(metin)[:200], son=time.time(), **({"is": iid, "bas": time.time()} if SIMDI["is"] != iid else {}))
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


def dongu(isci, dur):
    """5 saniyede bir bakar; nobet.json'u yazar, dakikada bir özet, takılınca uyarı."""
    son_ozet, uyarildi, onceki = 0.0, None, None
    while not dur.wait(5):
        try:
            i = isci.calisan
            if onceki and i != onceki:
                yaz("■ iş %s bitti (%.1f dk)" % (onceki, (time.time() - SIMDI["bas"]) / 60 if SIMDI["bas"] else 0))
                uyarildi = None
            if i and i != onceki:
                SIMDI.update({"is": i, "ne": "", "bas": time.time(), "son": time.time()})
                yaz("▶ iş %s başladı" % i)
            onceki = i
            k = {"zaman": time.strftime("%H:%M:%S"), "is": i, "model": isci.model_durum}
            if i:
                t, ad, n = _hareket(i, SIMDI["bas"])
                v = getattr(isci, "vekil_son", lambda: 0.0)()
                son = max(t, SIMDI["son"], v)
                sessiz = time.time() - son if son else 0
                k.update(sure_dk=round((time.time() - SIMDI["bas"]) / 60, 1), ne=SIMDI["ne"], son_dosya=ad, dosya=n, sessiz_sn=round(sessiz))
                if sessiz > SESSIZ and uyarildi != (i, round(son)):
                    uyarildi = (i, round(son))
                    yaz("⚠ iş %s: %.0f dakikadır ilerleme yok. Son yaptığı: %s" % (i, sessiz / 60, SIMDI["ne"] or ad))
                if time.time() - son_ozet > 60:
                    son_ozet = time.time()
                    yaz("· iş %s, %.0f. dakika · %s · son dosya: %s" % (i, k["sure_dk"], SIMDI["ne"][:140] or "başlıyor", ad or "yok"))
            y = _yol("nobet.json")
            y.parent.mkdir(parents=True, exist_ok=True)
            y.write_text(json.dumps(k, ensure_ascii=False), encoding="utf-8")
        except Exception:      # noqa: BLE001
            log.debug("nöbet", exc_info=True)
