"""2.5.6 — Bilgisayarın masaüstü: ekran resmi, açık pencereler, ses / oynatma tuşları, birkaç program açma (yapay zekâsız, bir saniyenin altında).

24.12.2026 02:15: «Bilgisayarımdaki ekranın resmini gönder» isteği süren işin bitmesini beklemiş, cevap gelmemişti. Bunlar sohbet kolunda yapılır; süren iş bölünmez.
Yalnız aşağıdaki sabit liste: metinden komut üretilmez. Ekran resmi yalnız kullanıcının kendi Depo'suna gider."""
import subprocess
import time

from . import ayar

TUS = {"ses_kis": (0xAE, 6), "ses_ac": (0xAF, 6), "ses_kapat": (0xAD, 1), "sonraki": (0xB0, 1), "oynat": (0xB3, 1)}
PROGRAM = {"notepad": "notepad.exe", "calc": "calc.exe", "explorer": "explorer.exe"}
GIZLE = ("Program Manager", "Microsoft Text Input Application", "Windows Input Experience", "Egemen gece denemesi", "Windows Shell Experience")


def ekran_resmi(hedef, en=1600):
    from PIL import ImageGrab
    r = ImageGrab.grab(all_screens=False).convert("RGB")
    if r.getextrema() == ((0, 0), (0, 0), (0, 0)):
        raise OSError("ekran kapalı ya da kilitli görünüyor")
    r.thumbnail((en, en))
    r.save(hedef, "JPEG", quality=72)
    return hedef


def pencereler():
    """(öndeki pencere, [açık pencereler])"""
    if not ayar.WINDOWS:
        return "", []
    import ctypes
    from ctypes import wintypes
    u, l = ctypes.windll.user32, []
    u.GetForegroundWindow.restype = wintypes.HWND

    def baslik(h):
        n = u.GetWindowTextLengthW(wintypes.HWND(h))
        b = ctypes.create_unicode_buffer(n + 1)
        u.GetWindowTextW(wintypes.HWND(h), b, n + 1)
        return b.value.strip()

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def f(h, _):
        if u.IsWindowVisible(wintypes.HWND(h)):
            gizli = ctypes.c_int(0)
            try:      # başka masaüstündeki / askıdaki mağaza uygulamaları görünür sayılır ama ekranda yoktur
                ctypes.windll.dwmapi.DwmGetWindowAttribute(wintypes.HWND(h), 14, ctypes.byref(gizli), 4)
            except OSError:
                pass
            a = baslik(h)
            if a and not gizli.value and not a.startswith(GIZLE) and a not in l:
                l.append(a)
        return True
    u.EnumWindows(f, 0)
    on = baslik(u.GetForegroundWindow() or 0)
    return ("" if on.startswith(GIZLE) else on), l


def pencere_sozu():
    on, l = pencereler()
    k = lambda a: a if len(a) <= 60 else a[:58] + "…"      # noqa: E731
    if not l:
        return "Ekranda açık pencere yok."
    oteki = [k(a) for a in l if a != on][:5]
    return ("Ekranda önde «%s» var" % k(on) if on else "Önde bir pencere yok") + ("; açık olanlar: " + ", ".join(oteki) if oteki else "") + "."


def tus(ad):
    import ctypes
    u = ctypes.windll.user32
    if ad == "masaustu":
        for t, y in ((0x5B, 0), (0x44, 0), (0x44, 2), (0x5B, 2)):
            u.keybd_event(t, 0, y, 0)
        return
    t, n = TUS[ad]
    for _ in range(n):
        u.keybd_event(t, 0, 0, 0)
        u.keybd_event(t, 0, 2, 0)
        time.sleep(.02)


def yap(ne, klasor):
    """Döner: (durum, söz, dosya ya da None)."""
    if ne == "pencereler":
        return "cevap", pencere_sozu(), None
    if ne == "ekran":
        klasor.mkdir(parents=True, exist_ok=True)
        p = ekran_resmi(klasor / "ekran.jpg")
        try:
            s = pencere_sozu()
        except Exception:      # noqa: BLE001 — resim yeter
            s = ""
        return "cevap", ("Bilgisayarın ekranı, saat %s. %s" % (time.strftime("%H:%M"), s)).strip(), p
    if ne in TUS or ne == "masaustu":
        tus(ne)
        return "cevap", "Yapıldı.", None
    if ne.startswith("ac:") and ne[3:] in PROGRAM:
        subprocess.Popen([PROGRAM[ne[3:]]])
        return "cevap", "Açıldı.", None
    return "basarisiz", "Bunu tanımıyorum.", None
