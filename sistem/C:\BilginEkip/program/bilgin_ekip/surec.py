"""2.8.1 — Yarım kalan işin arkada süreç bırakmaması. 24.12.2026 (iş 167 → 170): bırakılan bir Arduino işinin indirmesi arkada yaşamaya devam etti, derleyicinin kilidini tuttu; sonraki
Arduino işleri 5-8 dakika boş bekledi ve kendini düzeltme «süre doldu» diye geri alındı. Artık dış programlar bir Windows iş nesnesine bağlanır: süre dolunca ya da onu başlatan süreç
ölünce torunlarıyla birlikte kapanır. Yalnız standart kitaplık."""
import os
import signal
import subprocess
import threading
import time

WIN = os.name == "nt"
ISLER = []      # süren işlerin bağlamları (.iptal): iş bırakılınca onun için beklenen dış program da hemen kapatılır


BU = threading.local()      # 2.9.3: bu iş parçacığı hangi iş için çalışıyor (aynı anda iki iş: biri bırakılınca ötekinin programı kapanmasın)


def birakildi(b=None):
    b = b or getattr(BU, "b", None)
    if b is not None:
        return bool(getattr(b, "iptal", False))
    return any(getattr(b, "iptal", False) for b in list(ISLER))


def _is_nesnesi(p):
    """Süreci, tutamağı kapanınca hepsini öldüren bir iş nesnesine koyar. Döner: tutamak ya da None."""
    import ctypes
    from ctypes import wintypes as w

    class Temel(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]

    class Genis(ctypes.Structure):
        _fields_ = [("temel", Temel), ("io", ctypes.c_uint64 * 6), ("m1", ctypes.c_size_t), ("m2", ctypes.c_size_t), ("m3", ctypes.c_size_t), ("m4", ctypes.c_size_t)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE
    k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
    k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
    k.CloseHandle.argtypes = [w.HANDLE]
    h = k.CreateJobObjectW(None, None)
    if not h:
        return None
    g = Genis()
    g.temel.LimitFlags = 0x2000      # KILL_ON_JOB_CLOSE
    if not k.SetInformationJobObject(h, 9, ctypes.byref(g), ctypes.sizeof(g)) or not k.AssignProcessToJobObject(h, int(p._handle)):
        k.CloseHandle(h)
        return None
    return k, h


class Surec:
    """subprocess.Popen + torunlarıyla kapanma."""

    def __init__(self, a, **k):
        if not WIN:
            k.setdefault("start_new_session", True)
        self.p = subprocess.Popen(a, **k)
        try:
            self.n = _is_nesnesi(self.p) if WIN else None
        except Exception:      # noqa: BLE001 — iş nesnesi kurulamazsa eskisi gibi çalışır
            self.n = None

    def bitir(self):
        """Hâlâ yaşayan bütün torunları kapatır."""
        try:
            if self.n:
                k, h = self.n
                self.n = None
                k.TerminateJobObject(h, 1)
                k.CloseHandle(h)
            elif not WIN:
                os.killpg(self.p.pid, signal.SIGKILL)
        except OSError:
            pass
        if self.p.poll() is None:
            self.p.kill()


def kos(a, cwd=None, sure=600, env=None, girdi=None, bayrak=0):
    """subprocess.run(capture_output) gibi: (kod, stdout, stderr). Süre dolarsa subprocess.TimeoutExpired; her durumda arkada süreç kalmaz."""
    s = Surec([str(x) for x in a], cwd=cwd, env=env, stdin=subprocess.PIPE if girdi is not None else subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=bayrak)
    dolan, bitti, bu = [False], threading.Event(), getattr(BU, "b", None)

    def bekci():
        t0 = time.time()
        while s.p.poll() is None and not bitti.is_set():
            if time.time() - t0 > sure or birakildi(bu):
                dolan[0] = True
                s.bitir()
                return
            time.sleep(.05 if time.time() - t0 < 2 else .3)
        if not bitti.wait(2):      # ana program bitti ama torunu boruyu açık tutuyor: okuma sonsuza dek beklemesin
            s.bitir()
    threading.Thread(target=bekci, daemon=True).start()
    try:
        o, e = s.p.communicate(girdi)
    finally:
        bitti.set()
        s.bitir()
    if dolan[0]:
        raise subprocess.TimeoutExpired(a, sure, o, e)
    return s.p.returncode, o, e


def artik_temizle(kok, sozler=("studyo",)):
    """Açılışta: önceki çalışmadan kalmış, programı bizim stüdyo klasörümüzde duran süreçler kapatılır (o anda süren iş yoktur). Döner: kapatılan adlar."""
    if not WIN:
        return []
    yer = [os.path.join(str(kok), x).replace("'", "''") + "\\" for x in sozler]
    b = "$y=@(%s); Get-CimInstance Win32_Process | Where-Object { $e=$_.ExecutablePath; $e -and ($y | Where-Object { $e.StartsWith($_, 'OrdinalIgnoreCase') }) } | ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop; $_.Name } catch {} }" % ",".join("'%s'" % x for x in yer)
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", b], capture_output=True, timeout=60, creationflags=0x08000000)
        return [x.strip() for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip()]
    except (OSError, subprocess.SubprocessError):
        return []
