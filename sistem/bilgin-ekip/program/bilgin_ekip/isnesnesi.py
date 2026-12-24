"""2.1 — Kod ajanını (OpenCode) ve onun açtığı bütün alt süreçleri (araç sunucuları, komutlar) TEK parça olarak başlatıp durdurma.

Neden: Windows'ta yalnız ana süreci öldürmek, OpenCode'un açtığı araç sunucularını (Python) ve komutları açık bırakıyor
(OpenCode #52251). «Durdur»dan sonra arkada çalışan süreç kalmasın, iş klasörü kilitli kalmasın diye:
* Windows: süreç ASKIDA başlatılır → «kapanınca hepsini öldür» ayarlı bir iş nesnesine (Job Object) bağlanır → sürdürülür.
  Durdururken iş nesnesi bütünüyle sonlandırılır; olmazsa yedek: taskkill /T /F.
* Linux (deneme ortamı): yeni süreç grubu; durdururken bütün grup öldürülür."""
import logging
import os
import signal
import subprocess

from . import ayar

log = logging.getLogger("ekip.isnesnesi")

CREATE_SUSPENDED = 0x00000004
CREATE_NO_WINDOW = 0x08000000
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
JobObjectExtendedLimitInformation = 9


def _win_yapilar():
    import ctypes
    from ctypes import wintypes

    class TEMEL(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64), ("LimitFlags", wintypes.DWORD),
                    ("MinimumWorkingSetSize", ctypes.c_size_t), ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

    class GC(ctypes.Structure):
        _fields_ = [(a, ctypes.c_uint64) for a in ("R", "W", "O", "RB", "WB", "OB")]

    class GENIS(ctypes.Structure):
        _fields_ = [("Basic", TEMEL), ("Io", GC), ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]
    return ctypes, wintypes, GENIS


def baslat(komut, **kw):
    """subprocess.Popen gibi; dönen sürecin bütün ağacı oldur() ile kapanır."""
    if not ayar.WINDOWS:
        kw.setdefault("start_new_session", True)
        return subprocess.Popen(komut, **kw)
    bayrak = kw.pop("creationflags", 0) | CREATE_NO_WINDOW
    try:
        ctypes, wintypes, GENIS = _win_yapilar()
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        is_ = k32.CreateJobObjectW(None, None)
        if not is_:
            raise OSError("CreateJobObject")
        bilgi = GENIS()
        bilgi.Basic.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | 0x800      # 0x800: yalnız açıkça isteyen (masa.disarida) işten ayrılabilir; ötekiler iş bitince kapanır
        if not k32.SetInformationJobObject(wintypes.HANDLE(is_), JobObjectExtendedLimitInformation, ctypes.byref(bilgi), ctypes.sizeof(bilgi)):
            raise OSError("SetInformationJobObject")
    except Exception:      # noqa: BLE001 — iş nesnesi kurulamazsa eski yol (taskkill yedeği hâlâ çalışır)
        log.warning("iş nesnesi kurulamadı; süreç doğrudan başlatılıyor", exc_info=True)
        p = subprocess.Popen(komut, creationflags=bayrak, **kw)
        p._is_nesnesi = None
        return p
    p = subprocess.Popen(komut, creationflags=bayrak | CREATE_SUSPENDED, **kw)
    try:
        if not k32.AssignProcessToJobObject(wintypes.HANDLE(is_), wintypes.HANDLE(int(p._handle))):
            raise OSError("AssignProcessToJobObject %d" % ctypes.get_last_error())
        p._is_nesnesi = is_
    except Exception:      # noqa: BLE001
        log.warning("süreç iş nesnesine bağlanamadı", exc_info=True)
        k32.CloseHandle(wintypes.HANDLE(is_))
        p._is_nesnesi = None
    finally:
        ntdll = ctypes.WinDLL("ntdll")
        ntdll.NtResumeProcess(wintypes.HANDLE(int(p._handle)))      # askıdan çıkar (ne olursa olsun)
    return p


def oldur(p):
    """Sürecin bütün ağacını kapatır (zaten kapandıysa zararsız)."""
    if p is None:
        return
    if not ayar.WINDOWS:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (OSError, ProcessLookupError):
            try:
                p.kill()
            except OSError:
                pass
        return
    is_ = getattr(p, "_is_nesnesi", None)
    if is_:
        try:
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32")
            k32.TerminateJobObject(wintypes.HANDLE(is_), 1)
            k32.CloseHandle(wintypes.HANDLE(is_))
            p._is_nesnesi = None
            return
        except Exception:      # noqa: BLE001
            log.warning("iş nesnesi kapatılamadı; taskkill deneniyor", exc_info=True)
    try:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, timeout=30, creationflags=CREATE_NO_WINDOW)
    except (OSError, subprocess.SubprocessError):
        try:
            p.kill()
        except OSError:
            pass


def kapat(p):
    """Süreç kendiliğinden bittiyse iş nesnesi tutamacını bırakır (kapanırken artakalan alt süreçler de kapanır)."""
    is_ = getattr(p, "_is_nesnesi", None)
    if ayar.WINDOWS and is_:
        oldur(p)
    elif not ayar.WINDOWS:
        try:
            os.killpg(p.pid, signal.SIGKILL)      # ana süreç bitti; grupta kalan (öksüz) alt süreçler
        except (OSError, ProcessLookupError):
            pass
