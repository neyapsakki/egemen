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


# ------------------------------------------------------------------ ekip için komutlar (python -m bilgin_ekip.masa …): 24.12.2026'da üç site açmak 12 dakika sürmüştü
TARAYICI = {"chrome": r"Google\Chrome\Application\chrome.exe", "edge": r"Microsoft\Edge\Application\msedge.exe", "firefox": r"Mozilla Firefox\firefox.exe"}


def _exe(ad):
    import os
    for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        p = os.path.join(os.environ.get(k) or "", TARAYICI[ad])
        if os.path.isfile(p):
            return p
    return None


def site_ac(adresler, tarayici=None, sn=15):
    """Adresleri kullanıcının tarayıcısında yeni pencerede açar (her adres bir sekme). Döner: (oldu, açılan pencerenin başlığı ya da neden)."""
    import re
    adresler = [a if re.match(r"(?i)https?://", a) else "https://" + a for a in adresler]
    if not adresler or any(not re.match(r"(?i)^https?://[\w.-]+(:\d+)?([/?#]\S*)?$", a) for a in adresler):
        return False, "Adres geçersiz (yalnız http / https)."
    exe = _exe(tarayici) if tarayici else next((e for e in map(_exe, TARAYICI) if e), None)
    if not exe:
        return False, "%s bu bilgisayarda yok. Olanlar: %s" % (tarayici or "Tarayıcı", ", ".join(a for a in TARAYICI if _exe(a)) or "-")
    once = set(pencereler()[1])
    marka = "Chrome" if "chrome" in exe.lower() else "Edge" if "msedge" in exe.lower() else "Firefox"
    subprocess.Popen([exe] + (["--no-first-run", "--no-default-browser-check", "--new-window"] if "firefox" not in exe else ["-new-window"]) + adresler)
    son = time.time() + sn
    yeni = []
    while time.time() < son:
        time.sleep(.7)
        yeni = [x for x in pencereler()[1] if x not in once and re.search(r"\S.* [-–—] .*%s\W*$" % marka, x)]      # çeviri balonu gibi küçük pencereler sayılmaz
        if yeni and not any(re.search(r"(?i)yeni sekme|new tab|untitled|adsız|about:blank|^https?:|^[\w-]+(\.[\w-]+)+(/\S*)? [-–—]", x) for x in yeni):
            break
    if yeni:
        return True, yeni[0]
    baska = [x for x in pencereler()[1] if x not in once]
    return False, "pencerenin başlığı %d saniyede görünmedi%s" % (sn, "; yeni açılanlar: " + ", ".join(baska[:3]) if baska else "")


def kapat(parca):
    """Başlığında «parca» geçen pencereleri kapatır. İçinde başka sekmeler de olan tarayıcı penceresine dokunmaz."""
    import ctypes
    import re
    from ctypes import wintypes
    u, r = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def f(h, _):
        n = u.GetWindowTextLengthW(wintypes.HWND(h))
        b = ctypes.create_unicode_buffer(n + 1)
        u.GetWindowTextW(wintypes.HWND(h), b, n + 1)
        if parca.lower() in b.value.lower() and u.IsWindowVisible(wintypes.HWND(h)) and not b.value.startswith(GIZLE):
            if re.search(r"(?i)ve diğer \d+ sayfa|and \d+ more page", b.value):
                r.append("DOKUNULMADI (başka sekmeler var): " + b.value)
            else:
                u.PostMessageW(wintypes.HWND(h), 0x0010, 0, 0)
                r.append("kapatıldı: " + b.value)
        return True
    if len(parca.strip()) < 3:
        return ["Kapatılacak pencerenin adını yazın (en az 3 harf)."]
    u.EnumWindows(f, 0)
    return r or ["Adında «%s» geçen açık pencere yok." % parca]


def main(a):
    from pathlib import Path
    if len(a) >= 2 and a[0] == "ac":
        t = a[a.index("--tarayici") + 1].lower() if "--tarayici" in a[:-1] else None
        l = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and a[i - 1] != "--tarayici"]
        if t and t not in TARAYICI:
            print("✘ Tarayıcı adı: chrome, edge ya da firefox")
            return 1
        g, m = site_ac(l, t)
        print(("✔ Açıldı, ekranda: " if g else "✘ ") + m)
        return 0 if g else 1
    if a[:1] == ["pencereler"]:
        on, l = pencereler()
        print("Önde: %s\n%s" % (on or "-", "\n".join("- " + x for x in l)))
        return 0
    if len(a) == 2 and a[0] == "ekran":
        print("✔ " + str(ekran_resmi(Path(a[1]).resolve())))
        return 0
    if len(a) == 2 and a[0] == "kapat":
        print("\n".join(kapat(a[1])))
        return 0
    if len(a) == 2 and a[0] == "tus" and (a[1] in TUS or a[1] == "masaustu"):
        tus(a[1])
        print("✔")
        return 0
    print("python -m bilgin_ekip.masa ac ADRES [ADRES…] [--tarayici chrome|edge|firefox] · pencereler · ekran resim.jpg · kapat «başlıktan bir parça» · tus %s" % "|".join(list(TUS) + ["masaustu"]))
    return 2


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
