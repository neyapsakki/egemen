"""2.1 — İş başına ekran kartı enerjisi (Wh) ve tepe bellek; NVIDIA'nın kendi kütüphanesi (NVML) ile, ek program kurmadan.
Okunamazsa «ölçülemedi» (iş etkilenmez)."""
import ctypes
import logging
import os
import threading
import time

from . import ayar

log = logging.getLogger("ekip.enerji")


class _Nvml:
    def __init__(self):
        self.k = None
        self.cihaz = None
        try:
            ad = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "nvml.dll") if ayar.WINDOWS else "libnvidia-ml.so.1"
            self.k = ctypes.CDLL(ad)
            if self.k.nvmlInit_v2() != 0:
                raise OSError("nvmlInit")
            h = ctypes.c_void_p()
            if self.k.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(h)) != 0:
                raise OSError("handle")
            self.cihaz = h
        except Exception:      # noqa: BLE001
            self.k = None

    def enerji_mj(self):
        if not self.k:
            return None
        v = ctypes.c_ulonglong()
        return v.value if self.k.nvmlDeviceGetTotalEnergyConsumption(self.cihaz, ctypes.byref(v)) == 0 else None

    def bellek_mb(self):
        if not self.k:
            return None

        class M(ctypes.Structure):
            _fields_ = [("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong), ("used", ctypes.c_ulonglong)]
        m = M()
        return m.used // 1048576 if self.k.nvmlDeviceGetMemoryInfo(self.cihaz, ctypes.byref(m)) == 0 else None


class Olcer:
    def __init__(self):
        self.n = _Nvml() if ayar.duzenek("enerji") else None
        self.e0 = self.n.enerji_mj() if self.n else None
        self.tepe = self.n.bellek_mb() if self.n else None
        self._dur = threading.Event()
        if self.n and self.n.k:
            threading.Thread(target=self._izle, daemon=True).start()

    def _izle(self):
        while not self._dur.wait(2.0):
            b = self.n.bellek_mb()
            if b is not None:
                self.tepe = max(self.tepe or 0, b)

    def bitir(self):
        self._dur.set()
        if not self.n or self.e0 is None:
            return {"gpu_wh": "ölçülemedi", "tepe_vram_mb": None}
        e1 = self.n.enerji_mj()
        return {"gpu_wh": round((e1 - self.e0) / 3.6e6, 2) if e1 is not None else "ölçülemedi", "tepe_vram_mb": self.tepe,
                "olcum_zamani": time.strftime("%H:%M:%S")}
