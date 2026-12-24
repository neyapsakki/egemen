"""2.5.6 — Bilgisayarın masaüstü: ekran resmi, açık pencereler, ses / oynatma tuşları, birkaç program açma (yapay zekâsız, bir saniyenin altında).

24.12.2026 02:15: «Bilgisayarımdaki ekranın resmini gönder» isteği süren işin bitmesini beklemiş, cevap gelmemişti. Bunlar sohbet kolunda yapılır; süren iş bölünmez.
Yalnız aşağıdaki sabit liste: metinden komut üretilmez. Ekran resmi yalnız kullanıcının kendi Depo'suna gider."""
import re
import subprocess
import time

from . import ayar

TUS = {"ses_kis": (0xAE, 6), "ses_ac": (0xAF, 6), "ses_kapat": (0xAD, 1), "sonraki": (0xB0, 1), "oynat": (0xB3, 1)}
PROGRAM = {"notepad": "notepad.exe", "calc": "calc.exe", "explorer": "explorer.exe"}
GIZLE = ("Program Manager", "Microsoft Text Input Application", "Windows Input Experience", "Egemen gece denemesi", "Windows Shell Experience")


def bosta_sn():
    """Fare / klavyeye en son ne zaman dokunuldu (saniye)."""
    import ctypes

    class S(ctypes.Structure):
        _fields_ = [("n", ctypes.c_uint), ("t", ctypes.c_uint)]
    s = S(ctypes.sizeof(S), 0)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(s)):
        raise OSError("son dokunuş okunamadı")
    return ((ctypes.windll.kernel32.GetTickCount() - s.t) & 0xFFFFFFFF) / 1000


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
    if ne == "saglik":
        return "cevap", saglik_sozu(saglik()), None
    if ne.startswith("klasor:") and ne[7:] in KLASOR:
        return "cevap", klasor_ozeti(ne[7:]), None
    if ne in TUS or ne == "masaustu":
        tus(ne)
        return "cevap", "Yapıldı.", None
    if ne.startswith("ac:") and ne[3:] in PROGRAM:
        g, m = baslat(PROGRAM[ne[3:]])
        return ("cevap", "Zaten açıktı." if m.startswith("zaten") else "Açıldı.", None) if g else ("basarisiz", "Açılamadı: %s" % m, None)
    return "basarisiz", "Bunu tanımıyorum.", None


# ------------------------------------------------------------------ 2.5.7: «bilgisayarım neden yavaş», «disk dolu mu»: yalnız bakar, hiçbir şeyi değiştirmez
KENDIM = {"llama-server": "Egemen'in beyni", "opencode": "Egemen'in eli (kod ajanı)", "windows-mcp": "Egemen'in eli (masaüstü)", "python": "Egemen (Bilgin Ekip) ve Python", "pythonw": "Egemen (Bilgin Ekip) ve Python"}
TANIDIK = {"chrome": "Chrome", "msedge": "Edge", "firefox": "Firefox", "steam": "Steam", "steamwebhelper": "Steam", "claude": "Claude", "explorer": "Dosya Gezgini / masaüstü", "dwm": "Windows ekran çizimi",
           "msmpeng": "Windows Defender (virüs taraması)", "memory compression": "Windows bellek sıkıştırma", "svchost": "Windows hizmetleri", "system": "Windows", "searchindexer": "Windows arama dizini",
           "tiworker": "Windows güncellemesi", "trustedinstaller": "Windows güncellemesi", "wuauclt": "Windows güncellemesi", "sunshine": "Apollo (ekran yayını)", "discord": "Discord", "vmmem": "sanal makine", "vmmemwsl": "sanal makine", "vmwp": "sanal makine"}
_PS_SUREC = ("$a=@{};Get-Process|%{$a[$_.Id]=$_.CPU};Start-Sleep -Milliseconds 1200;"
             "Get-Process|%{'{0}|{1}|{2}' -f $_.Name,$_.WorkingSet64,[math]::Round(1000*($_.CPU-$a[$_.Id]))}")


def _surecler():
    """[(ad, bellek MB, işlemci %)] — aynı adlılar toplanır. İşlemci: bütün çekirdeklerin yüzdesi."""
    import os
    if not ayar.WINDOWS:
        return []
    c = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _PS_SUREC], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25, creationflags=0x08000000)
    t = {}
    for s in c.stdout.splitlines():
        p = s.strip().split("|")
        if len(p) == 3 and p[0].lower() != "idle":
            ad = KENDIM.get(p[0].lower()) or TANIDIK.get(p[0].lower()) or p[0]
            m, i = t.get(ad, (0, 0))
            t[ad] = (m + int(p[1] or 0) / 1048576, i + float((p[2] or "0").replace(",", ".")) / 12 / (os.cpu_count() or 8))
    return [(a, m, i) for a, (m, i) in t.items()]


def yonetici_mi():
    if not ayar.WINDOWS:
        return False
    import ctypes
    return bool(ctypes.windll.shell32.IsUserAnAdmin())


def saglik():
    import os
    import shutil

    from . import model as M
    d = {"bellek": M.bellek_mb(), "kart": M.nvidia(), "disk": [], "surec": [], "yonetici": yonetici_mi(), "acik_saat": None}
    for h in "CDEFGH" if ayar.WINDOWS else "/":
        y = h + ":\\" if ayar.WINDOWS else h
        try:
            if os.path.isdir(y):
                k = shutil.disk_usage(y)
                d["disk"].append((h, k.total / 1024 ** 3, k.free / 1024 ** 3))
        except OSError:
            pass
    try:
        d["surec"] = _surecler()
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    if ayar.WINDOWS:
        import ctypes
        ctypes.windll.kernel32.GetTickCount64.restype = ctypes.c_ulonglong
        d["acik_saat"] = ctypes.windll.kernel32.GetTickCount64() / 3600000
    return d


def saglik_sozu(d):
    n = lambda x: ("%.1f" % x if x < 10 else "%d" % round(x)).replace(".", ",")      # noqa: E731
    b, s, uyari = d.get("bellek") or {}, d.get("surec") or [], []
    l = []
    if b:
        y = 100 * (1 - b["bos_mb"] / b["toplam_mb"])
        ust = sorted(s, key=lambda x: -x[1])[:3]
        l.append("Bellek: yüzde %d dolu (%s GB'ın %s'i boş)%s." % (y, n(b["toplam_mb"] / 1024), n(b["bos_mb"] / 1024), "; en çok " + ", ".join("%s %s GB" % (a, n(m / 1024)) for a, m, _ in ust) if ust else ""))
        if y >= 90:
            uyari.append("bellek dolmak üzere; %s kapatılırsa rahatlar" % next((a for a, _, _ in ust if a not in KENDIM.values() and not a.startswith("Windows")), "açık programlardan biri"))
    if s:
        t = min(100, sum(x[2] for x in s))
        ust = [x for x in sorted(s, key=lambda x: -x[2])[:3] if x[2] >= 1]
        l.append("İşlemci: yüzde %d çalışıyor%s." % (t, "; en çok " + ", ".join("%s yüzde %d" % (a, i) for a, _, i in ust) if ust else ""))
        if t >= 85 and ust:
            uyari.append("işlemciyi %s yoruyor" % ust[0][0])
    g = d.get("kart")
    if g:
        l.append("Ekran kartı: %s GB belleğin %s'i dolu, %d derece%s." % (n(g["toplam_mb"] / 1024), n((g["toplam_mb"] - g["bos_mb"]) / 1024), g["sicaklik"], " (büyük kısmı Egemen'in beyni; oyun açılınca yer açarım)" if any(a == "Egemen'in beyni" for a, _, _ in s) else ""))
        if g["sicaklik"] >= 85:
            uyari.append("ekran kartı çok ısınmış")
    if d.get("disk"):
        l.append("Diskler: " + ", ".join("%s: %s GB boş / %s" % (h, n(bos), n(top)) for h, top, bos in d["disk"]) + ".")
        uyari += ["%s: diski dolmak üzere" % h for h, top, bos in d["disk"] if bos < max(10, top * .05)]
    if d.get("acik_saat") and d["acik_saat"] > 24 * 10:
        uyari.append("bilgisayar %d gündür hiç yeniden başlatılmadı" % (d["acik_saat"] / 24))
    return ("Göze çarpan: " + "; ".join(uyari) + "." if uyari else "Yavaşlatan belirgin bir şey görünmüyor.") + "\n" + "\n".join("- " + x for x in l)


def buyukler(kok, en_cok=10, sn=90):
    """Bir klasörün doğrudan altındakilerin gerçek boyu, büyükten küçüğe. Döner: [(ad, GB, tam mı)]."""
    import os
    from concurrent.futures import ThreadPoolExecutor
    son = time.time() + sn

    def boy(y):
        t, tam, kuy = 0, True, [y]
        while kuy:
            if time.time() > son:
                return t, False
            try:
                with os.scandir(kuy.pop()) as it:
                    for x in it:
                        try:
                            if x.is_symlink() or getattr(x.stat(follow_symlinks=False), "st_file_attributes", 0) & 0x400:      # bağ / kavşak: iki kez sayılmaz
                                continue
                            if x.is_dir(follow_symlinks=False):
                                kuy.append(x.path)
                            else:
                                t += x.stat(follow_symlinks=False).st_size
                        except OSError:
                            tam = False
            except OSError:
                tam = False
        return t, tam
    l = [x for x in os.scandir(kok)]
    with ThreadPoolExecutor(8) as h:
        r = list(h.map(lambda x: (x.name,) + (boy(x.path) if x.is_dir(follow_symlinks=False) else (x.stat().st_size, True)), l))
    return [(a, t / 1024 ** 3, tam) for a, t, tam in sorted(r, key=lambda x: -x[1])[:en_cok]]


KLASOR = {"indirilenler": ("{374DE290-123F-4565-9164-39C4925E467B}", "Downloads", "İndirilenler"), "masaüstü": ("Desktop", "Desktop", "Masaüstü"), "belgeler": ("Personal", "Documents", "Belgeler"),
          "resimler": ("My Pictures", "Pictures", "Resimler"), "videolar": ("My Video", "Videos", "Videolar"), "müzik": ("My Music", "Music", "Müzik")}
CINS = {"resim": "jpg jpeg png gif webp bmp heic svg", "video": "mp4 mkv mov avi webm m4v ts", "ses": "mp3 wav m4a ogg flac opus", "belge": "pdf doc docx odt txt rtf md", "tablo": "xls xlsx xlsm csv ods", "sunum": "ppt pptx",
        "kurulum / program": "exe msi apk bat cmd msix appx", "sıkıştırılmış": "zip rar 7z tar gz iso xz", "yarım inmiş": "crdownload part tmp partial"}


def klasor_yolu(ad):
    """«indirilenler» → gerçek yeri (kullanıcı başka diske taşımış olabilir) ya da verilen yolun kendisi. Döner: (yol, görünen ad)."""
    import os
    from pathlib import Path
    k = KLASOR.get(str(ad or "").strip().lower().replace("i̇", "i"))
    if not k:
        return Path(str(ad)), Path(str(ad)).name or str(ad)
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as a:
                p = Path(os.path.expandvars(winreg.QueryValueEx(a, k[0])[0]))
                if p.is_dir():
                    return p, k[2]
        except OSError:
            pass
    return Path.home() / k[1], k[2]


def _boy(b):
    for u, n in ((1024 ** 3, "GB"), (1024 ** 2, "MB"), (1024, "KB")):
        if b >= u:
            return ("%.1f" % (b / u)).replace(".", ",").replace(",0", "") + " " + n
    return "%d bayt" % b


def klasor_ozeti(ad, en_cok=3, simdi=None):
    """«İndirilenler'de kaç dosya var, en büyükleri hangisi, ne işe yaramaz?» — yalnız bakar. 24.12.2026: aynı soru 4 dakika sürmüş, cevap da yazılamamıştı."""
    import os
    kok, gor = klasor_yolu(ad)
    if not kok.is_dir():
        return "«%s» klasörü bulunamadı." % gor
    simdi, d, kl, okunamayan, son = simdi or time.time(), [], 0, 0, time.time() + 15
    kuy, ilk = [str(kok)], True
    ust = 0
    while kuy and time.time() < son:
        try:
            with os.scandir(kuy.pop()) as it:
                for x in it:
                    try:
                        s = x.stat(follow_symlinks=False)
                        if x.is_symlink() or getattr(s, "st_file_attributes", 0) & 0x400 or x.name.lower() == "desktop.ini":
                            continue
                        if x.is_dir(follow_symlinks=False):
                            kl += ilk
                            kuy.append(x.path)
                        else:
                            ust += ilk
                            d.append((s.st_size, x.name, s.st_mtime))
                    except OSError:
                        okunamayan += 1
        except OSError:
            okunamayan += 1
        ilk = False
    if not d:
        return "%s boş%s." % (gor, ", yalnız %d boş klasör var" % kl if kl else "")
    d.sort(reverse=True)
    say = {}
    for b, a, _t in d:
        u = a.rsplit(".", 1)[-1].lower() if "." in a else ""
        c = next((k for k, v in CINS.items() if u in v.split()), "başka")
        say[c] = (say.get(c, (0, 0))[0] + 1, say.get(c, (0, 0))[1] + b)
    eski = [x for x in d if simdi - x[2] > 180 * 86400]
    l = ["%s: toplam %d dosya, %s%s." % (gor, len(d), _boy(sum(x[0] for x in d)), " (%d tanesi doğrudan içinde, kalanı %d klasörde)" % (ust, kl) if kl and ust != len(d) else ""),
         "En büyük%s: %s." % (" %d" % min(en_cok, len(d)) if len(d) > 1 else "", "; ".join("%s (%s)" % (a, _boy(b)) for b, a, _t in d[:en_cok])),
         "Türler: %s." % ", ".join("%d %s" % (n, k) for k, (n, _b) in sorted(say.items(), key=lambda x: -x[1][0])[:6])]
    if eski:
        l.append("Altı aydır dokunulmamış %d dosya %s tutuyor." % (len(eski), _boy(sum(x[0] for x in eski))))
    if kuy or okunamayan:
        l.append("Klasörün bir kısmına bakılamadı; sayılar en az bu kadar.")
    return "\n".join(l) + "\nHiçbir dosyaya dokunmadım."


# ------------------------------------------------------------------ ekip için komutlar (python -m bilgin_ekip.masa …): 24.12.2026'da üç site açmak 12 dakika sürmüştü
TARAYICI = {"chrome": r"Google\Chrome\Application\chrome.exe", "edge": r"Microsoft\Edge\Application\msedge.exe", "firefox": r"Mozilla Firefox\firefox.exe"}


def _exe(ad):
    import os
    for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        p = os.path.join(os.environ.get(k) or "", TARAYICI[ad])
        if os.path.isfile(p):
            return p
    return None


def disarida(k, klasor=None):
    """Kullanıcı için açılan pencere İŞ BİTİNCE KAPANMASIN: ajanın bütün süreçleri iş bitince topluca kapatılır (isnesnesi); bu, onun dışında başlatılır.
    24.12.2026: «YouTube açık kalsın», «Not Defteri açık kalsın» işlerinde pencere açılmış, iş biter bitmez kapanmıştı. Döner: hangi yolla açıldığı."""
    import base64
    import os
    if os.name != "nt":
        subprocess.Popen(k, cwd=klasor, start_new_session=True)
        return "ayrı"
    try:
        subprocess.Popen(k, cwd=klasor, creationflags=0x01000000 | 0x00000008 | 0x00000200, close_fds=True)      # işten ayrıl + konsolsuz + ayrı küme
        return "ayrı"
    except OSError:      # dıştaki bir iş nesnesi ayrılmaya izin vermiyor: masaüstünün kendisine (explorer) açtırılır
        q = lambda s: "'" + str(s).replace("'", "''") + "'"      # noqa: E731
        ps = ("$w=(New-Object -ComObject Shell.Application).Windows();$h=0;$d=$w.FindWindowSW(0,0,8,[ref]$h,1);if(-not $d){exit 3};$d.Document.Application.ShellExecute(%s,%s,%s)" % (
            q(k[0]), q(subprocess.list2cmdline(k[1:])), q(klasor or "")))
        r = subprocess.run(["powershell", "-NoProfile", "-EncodedCommand", base64.b64encode(ps.encode("utf-16-le")).decode()], capture_output=True, timeout=30, creationflags=0x08000000)
        if r.returncode == 0:
            return "masaüstü"
        subprocess.Popen(k, cwd=klasor)
        return "bağlı"


ADLAR = {"not defteri": "notepad", "hesap makinesi": "calc", "word": "winword", "powerpoint": "powerpnt", "dosya gezgini": "explorer", "gezgin": "explorer", "ayarlar": "ms-settings:", "paint": "mspaint", "görev yöneticisi": "taskmgr"}


# ses tanımanın yanlış yazdıkları (iş 105: «cloud'u aç» → Claude istenmişti, Google Drive ve OneDrive açıldı)
SES = {"cloud": "claude", "klod": "claude", "kloud": "claude", "claud": "claude", "clod": "claude", "klot": "claude", "klaud": "claude", "eksel": "excel", "vörd": "word", "stim": "steam", "munlayt": "moonlight", "mun layt": "moonlight"}
_MAGAZA = [0.0, []]


def _kucuk(s):
    return re.sub(r"\s+", " ", str(s).replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")).strip()


def magaza():
    """Başlat menüsündeki BÜTÜN programlar, mağaza uygulamaları dahil: [(ad, kimlik)]. 2.5.9 (iş 110): Claude mağaza paketi olduğu için bulunamamış, 1,5 dakika aranmıştı."""
    if not ayar.WINDOWS:
        return _MAGAZA[1]
    if time.time() - _MAGAZA[0] > 600:
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8;Get-StartApps|%{$_.Name+[char]9+$_.AppID}"], capture_output=True, timeout=25, creationflags=0x08000000)
            l = [tuple(x.strip() for x in s.split("\t", 1)) for s in r.stdout.decode("utf-8", "replace").splitlines() if "\t" in s]
        except (OSError, subprocess.SubprocessError):
            l = []
        if l:
            _MAGAZA[:] = [time.time(), l]
    return _MAGAZA[1]


_TARAYICI_SON = re.compile(r"(?i)[-—–] (?:profil \d+ [-—–] )?(?:google chrome|microsoft\W*edge|mozilla firefox|brave|opera)\s*$")


def acik_pencere(adlar):
    """Bu programın hâlihazırda açık penceresi (başlığında adı geçen). Tarayıcıdaki aynı adlı sayfa sayılmaz."""
    for t in pencereler()[1]:
        for a in adlar:
            if len(a) >= 3 and re.search(r"(?<!\w)%s(?!\w)" % re.escape(_kucuk(a)), _kucuk(t)) and (not _TARAYICI_SON.search(t) or _TARAYICI_SON.search("- " + a) or a in TARAYICI):
                return t
    return ""


def one_getir(baslik):
    """Pencereyi öne alır. Döner: gerçekten önde mi."""
    if not ayar.WINDOWS:
        return False
    import ctypes
    from ctypes import wintypes
    u, bul = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def f(h, _):
        b = ctypes.create_unicode_buffer(400)
        u.GetWindowTextW(wintypes.HWND(h), b, 400)
        if b.value.strip() == baslik and u.IsWindowVisible(wintypes.HWND(h)):
            bul.append(h)
        return True
    u.EnumWindows(f, 0)
    if bul:
        if u.IsIconic(wintypes.HWND(bul[0])):
            u.ShowWindow(wintypes.HWND(bul[0]), 9)
        u.SetForegroundWindow(wintypes.HWND(bul[0]))
        time.sleep(.4)
    return pencereler()[0] == baslik


def calistir(yol, ek=(), sn=100):
    """Kullanıcının komut dosyasını / programını KENDİ klasöründe BİR KEZ çalıştırır, ekrana yazdığını döndürür (iş 109). Döner: (oldu, söz)."""
    import os
    from pathlib import Path
    p = Path(yol)
    if not p.is_file():
        return False, "«%s» diye bir dosya yok." % yol
    u = p.suffix.lower()
    k = (["cmd", "/d", "/c", "call", str(p)] if u in (".cmd", ".bat") else ["powershell", "-NoProfile", "-File", str(p)] if u == ".ps1" else ["python", str(p)] if u == ".py" else [str(p)]) + list(ek)
    if os.name != "nt" and u in (".cmd", ".bat", ".sh"):
        k = ["sh", str(p)] + list(ek)
    t0 = time.time()
    try:
        r = subprocess.run(k, cwd=str(p.parent), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=sn, creationflags=0x08000000 if os.name == "nt" else 0)
    except subprocess.TimeoutExpired as h:
        return False, "%d saniyede bitmedi, durduruldu. O ana kadar yazdığı:\n%s\nPencereli / açık kalan bir programsa: python -m bilgin_ekip.masa baslat \"%s\"" % (sn, _yazi(h.stdout)[-3000:], p)
    except OSError as h:
        return False, "Başlatılamadı: %s" % str(h)[:200]
    y = _yazi(r.stdout).strip()
    return r.returncode == 0, "Çalıştı ve bitti (%.1f sn, çıkış kodu %d). Ekrana yazdığı:\n%s" % (time.time() - t0, r.returncode, y[-6000:] or "(hiçbir şey yazmadı)")


def _yazi(b):
    b = b or b""
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp857" if ayar.WINDOWS else "utf-8", "replace")


_AC_ISTEK = re.compile(r"(?:lütfen )?(?:(?:asıl )?bilgisayar(?:ım)?(?:da|dan|daki)?\s+)?(?P<ad>[^,.:;!?\\/\"«»]{2,40}?)(?P<p>\s+(?:programını|programı|uygulamasını|uygulaması|uygulamayı))?\s+(?:aç|açar mısın|açsana|açıver|başlat|başlatır mısın)(?: lütfen)?(?:[,.]? (?:ve )?açık kalsın| ve açık bırak)?[.! ]*")


def hemen(metin):
    """2.5.9: «Claude'u aç», «bilgisayarımda Hesap Makinesi'ni aç, açık kalsın» → yapay zekâsız, birkaç saniyede. Adı TAM tutmayan hiçbir şey açılmaz (None döner, iş her zamanki yoldan yürür).
    Yalnız Başlat menüsündeki programlar; yol, komut, adres kabul edilmez."""
    m = _AC_ISTEK.fullmatch(_kucuk(metin))
    if not m or not ayar.WINDOWS:
        return None
    ham = m["ad"].strip()
    adlar = list(dict.fromkeys(x.strip() for x in (ham, re.sub(r"\s*['’].*$", "", ham), re.sub(r"\s?[yn]?[ıiuü]$", "", ham)) if len(x.strip()) >= 2))
    menu = {_kucuk(n): n for n, _ in magaza()}
    for a in adlar:
        s = SES.get(a, a)
        if s in ADLAR or s in menu or s in ("excel", "word", "powerpoint", "chrome", "edge", "firefox"):
            break
    else:
        l = [n for k_, n in menu.items() if m["p"] and any(re.match(r"%s(?!\w)" % re.escape(a), k_) for a in adlar)]
        if len(l) != 1:
            return None
        a = s = l[0]
    g, soz = baslat(s)
    ad = menu.get(_kucuk(s), s[:1].replace("i", "İ").upper() + s[1:])
    if not g:
        return False, "%s açılamadı: %s" % (ad, soz)
    return True, "%s %s." % (ad, "zaten açıktı%s" % ("; öne getirdim" if "öne getirildi" in soz else "") if soz.startswith("zaten açıktı") else "açıldı")


def program_bul(ad):
    """«excel», «not defteri», «steam», tam yol → başlatılacak dosya ya da None (App Paths, PATH, Başlat menüsü)."""
    import os
    import shutil
    from pathlib import Path
    a = str(ad).strip()
    a = SES.get(_kucuk(a), a)
    a = ADLAR.get(_kucuk(a), a)
    if Path(a).is_file() or a.startswith("ms-settings:"):
        return a
    if os.name == "nt":
        import winreg
        for kok in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(kok, r"Software\Microsoft\Windows\CurrentVersion\App Paths\%s.exe" % re.sub(r"(?i)\.exe$", "", a)) as h:
                    y = os.path.expandvars(winreg.QueryValue(h, None).strip('"'))
                    if y and Path(y).is_file():
                        return y
            except OSError:
                pass
    for n, i in magaza():      # komut satırındaki aynı adlı araçtan (ör. claude) önce, menüdeki program
        if _kucuk(a) == _kucuk(n):
            return "shell:AppsFolder\\" + i
    y = shutil.which(a) or shutil.which(a + ".exe")
    if y:
        return y
    for k in (os.environ.get("ProgramData"), os.environ.get("APPDATA")):      # Başlat menüsündeki kısayol
        m = Path(k or "/yok") / "Microsoft/Windows/Start Menu/Programs"
        l = sorted((x for x in m.rglob("*.lnk") if a.lower() in x.stem.lower() and not re.search(r"(?i)uninstall|kaldır", x.stem)), key=lambda x: len(x.stem)) if m.is_dir() else []
        if l:
            return str(l[0])
    l = sorted(((n, i) for n, i in magaza() if re.search(r"(?<!\w)%s(?!\w)" % re.escape(_kucuk(a)), _kucuk(n)) and not re.search(r"(?i)uninstall|kaldır", n)), key=lambda x: len(x[0]))
    return "shell:AppsFolder\\" + l[0][1] if l else None


def baslat(ad, ek=(), sn=12):
    """Programı (istenirse bir dosyayla) kullanıcı için açar; iş bitince de açık kalır. Döner: (oldu, pencere başlığı ya da neden)."""
    import os
    from pathlib import Path
    exe = program_bul(ad)
    if not exe:
        return False, "«%s» bu bilgisayarda bulunamadı." % ad
    ek = [str(Path(x).resolve()) if Path(x).exists() else x for x in ek]
    adlar = list(dict.fromkeys([_kucuk(ad), SES.get(_kucuk(ad), _kucuk(ad))] + ([Path(exe).stem.lower()] if not exe.startswith(("shell:", "ms-settings:")) else [])))
    onde, once = pencereler()
    once = set(once)
    vardi = "" if ek else acik_pencere(adlar)
    if exe.lower().endswith(".lnk") or exe.startswith(("ms-settings:", "shell:AppsFolder")):
        exe, ek = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "explorer.exe"), [exe]
    disarida([exe] + list(ek))
    son = time.time() + sn
    while time.time() < son:
        time.sleep(.5)
        y = [x for x in pencereler()[1] if x not in once]
        if y:
            return True, y[0]
        if vardi and time.time() > son - sn + 3:      # tek pencereli program: ikincisi açılmaz, var olan öne gelir
            break
    v = acik_pencere(adlar)
    if v:
        return True, "zaten açıktı%s: %s" % (", öne getirildi" if pencereler()[0] == v or one_getir(v) else "", v)
    return False, "%d saniyede yeni pencere görünmedi" % sn


def not_yaz(metin, sn=12):
    """Yeni bir Not Defteri penceresi açar, yazıyı içine koyar; dosyaya KAYDETMEZ, pencere açık kalır (iş 91: tıklayarak denerken 4 dakika sürmüş, «Farklı Kaydet» penceresi açılmıştı)."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    u.SendMessageW.argtypes, u.SendMessageW.restype = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_void_p], ctypes.c_ssize_t

    def bul(ust=None):
        r = []

        @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        def f(h, _):
            b = ctypes.create_unicode_buffer(80)
            u.GetClassNameW(wintypes.HWND(h), b, 80)
            if ust is None and b.value == "Notepad" and u.IsWindowVisible(wintypes.HWND(h)) or ust is not None and b.value in ("Edit", "RichEditD2DPT"):
                r.append(h)
            return True
        u.EnumWindows(f, 0) if ust is None else u.EnumChildWindows(wintypes.HWND(ust), f, 0)
        return r
    once, metin = set(bul()), str(metin).replace("\r\n", "\n").replace("\n", "\r\n")
    disarida([program_bul("notepad") or "notepad"])
    son = time.time() + sn
    while time.time() < son:
        time.sleep(.3)
        for h in [x for x in bul() if x not in once]:
            for e in bul(h):
                u.SendMessageW(e, 0x000C, 0, ctypes.cast(ctypes.c_wchar_p(metin), ctypes.c_void_p))      # WM_SETTEXT
                u.SendMessageW(e, 0x00B9, 1, None)      # EM_SETMODIFY: kapatırken «kaydedilsin mi» diye sorsun, yazı sessizce kaybolmasın
                n = u.SendMessageW(e, 0x000E, 0, None)
                b = ctypes.create_unicode_buffer(n + 1)
                u.SendMessageW(e, 0x000D, n + 1, ctypes.cast(b, ctypes.c_void_p))
                if b.value.replace("\r", "") == metin.replace("\r", ""):
                    u.SetForegroundWindow(wintypes.HWND(h))
                    return True, "Not Defteri açık, içinde «%s» yazıyor; kaydedilmedi" % (metin.replace("\r", "")[:80] + ("…" if len(metin) > 80 else ""))
    return False, "Not Defteri'ne yazılamadı"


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
    disarida([exe] + (["--no-first-run", "--no-default-browser-check", "--new-window"] if "firefox" not in exe else ["-new-window"]) + adresler)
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
    if len(a) >= 2 and a[0] == "not-yaz":
        g, m = not_yaz(" ".join(a[1:]).replace("\\n", "\n"))
        print(("✔ " if g else "✘ ") + m)
        return 0 if g else 1
    if len(a) >= 2 and a[0] == "baslat":
        g, m = baslat(a[1], a[2:])
        print(("✔ " if m.startswith("zaten açıktı") else "✔ Açıldı, ekranda: " if g else "✘ ") + m)
        return 0 if g else 1
    if len(a) >= 2 and a[0] == "calistir":
        g, m = calistir(a[1], a[2:])
        print(("✔ " if g else "✘ ") + m)
        return 0 if g else 1
    if a[:1] == ["pencereler"]:
        on, l = pencereler()
        print("Önde: %s\n%s" % (on or "-", "\n".join("- " + x for x in l)))
        return 0
    if a[:1] == ["durum"]:
        d = saglik()
        print(saglik_sozu(d) + "\n- Yönetici yetkisi: %s." % ("var" if d["yonetici"] else "yok (sıradan kullanıcı olarak çalışılıyor)"))
        return 0
    if len(a) == 2 and a[0] == "buyuk":
        for ad, gb, tam in buyukler(a[1]):
            print("%8.2f GB  %s%s" % (gb, ad, "" if tam else "  (bir kısmı okunamadı; en az bu kadar)"))
        return 0
    if len(a) >= 2 and a[0] == "klasor":
        print(klasor_ozeti(" ".join(a[1:])))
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
    print("python -m bilgin_ekip.masa ac ADRES [ADRES…] [--tarayici chrome|edge|firefox] · baslat PROGRAM [dosya] · calistir DOSYA.cmd · not-yaz «yazı» · durum · klasor indirilenler|masaüstü|belgeler|YOL · buyuk KLASÖR · pencereler · ekran resim.jpg · kapat «başlıktan bir parça» · tus %s" % "|".join(list(TUS) + ["masaustu"]))
    return 2


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
