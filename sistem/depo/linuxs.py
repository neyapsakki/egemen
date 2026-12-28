"""2.1 — «Linux» sayfası: telefonun / bilgisayarın tarayıcısında çalışan gerçek Linux. Sunucu yalnız dosyaları verir; Linux kullanıcının kendi
cihazında, tarayıcının içinde (yalıtılmış) çalışır, Sunucu'ya da eve de erişemez. Kalıbı tarayici_linux.py resmî Alpine depolarından üretir."""
import json
import os
import re
import threading

from . import ayar, tarayici_linux as TL

DOSYA_RX = re.compile(r"^(linux\.html|libv86\.js|v86\.wasm|seabios\.bin|vgabios\.bin|cekirdek\.bin|kok-(sade|tam)\.bin|kalip\.json|xterm\.js|xterm\.css|addon-fit\.js|[a-z0-9]+-LICENSE\.txt)$")
IS = {"suruyor": False, "satir": "", "hata": ""}
_KILIT = threading.Lock()


def klasor():
    return os.path.join(ayar.PROGRAM, "linux-kalip")


def bilgi():
    try:
        with open(os.path.join(klasor(), "kalip.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def durum():
    b = bilgi()
    return {"hazir": bool(b), "takim": {k: {"boyut_mb": v["boyut_mb"], "alpine": v["alpine"]} for k, v in (b or {}).get("takim", {}).items()}, "tarih": (b or {}).get("tarih"), "is": dict(IS)}


def kur():
    """Arka planda çalışır; hata olursa eski kalıp yerinde kalır."""
    with _KILIT:
        if IS["suruyor"]:
            return
        IS.update(suruyor=True, satir="paket listesi alınıyor", hata="")
    try:
        TL.kur(klasor(), ("sade", "tam"), yaz=lambda m: IS.update(satir=m))
        IS["satir"] = "hazır"
    except Exception as e:      # noqa: BLE001
        IS["hata"] = str(e)[:300]
    finally:
        IS["suruyor"] = False


def yol(ad):
    if not DOSYA_RX.match(ad or ""):
        return None
    if ad == "linux.html":      # sayfa programla birlikte güncellenir (kalıbı yeniden kurmak gerekmez)
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "linux.html")
    p = os.path.join(klasor(), ad)
    return p if os.path.isfile(p) else None
