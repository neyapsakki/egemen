"""2.9.48 — Egemen'in gerçek Linux'u (kurulum ve açma). Bu bilgisayarda, Windows'un kendi Linux altyapısında (WSL2) ayrı bir Ubuntu.

* Kaynaklar sabit ve doğrulanır: WSL (github.com/microsoft/WSL, SHA256 + Microsoft imzası), Ubuntu (cloud-images.ubuntu.com, SHA256SUMS).
* Ayrı kutu: Windows diskleri Linux'a bağlanmaz, Linux'tan Windows programı çalıştırılamaz, ağ kapısı açılmaz.
* Masaüstü telefon kapansa da açık durur; dosyalar bilgisayar kapansa da kalır.
  python -m bilgin_ekip.uzman.linux_kur kur | durum | dene
  python -m bilgin_ekip.uzman.linux_kur ic "komut"        kullanıcının Linux'unun içinde çalıştırır (sudo parolasız; DISPLAY hazır)
  python -m bilgin_ekip.uzman.linux_kur ver <bu bilgisayardaki dosya> [Linux'taki yol] | al <Linux'taki yol> <buradaki dosya>
  python -m bilgin_ekip.uzman.linux_kur ekran <resim.png>     masaüstünün şu anki resmi"""
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

from .. import ayar

log = logging.getLogger("ekip.linux")
AD = "EgemenLinux"
WSL_SURUM = "https://api.github.com/repos/microsoft/WSL/releases/latest"
UBUNTU = "https://cloud-images.ubuntu.com/wsl/releases/24.04/current/"
UBUNTU_AD = "ubuntu-noble-wsl-amd64-wsl.rootfs.tar.gz"
KUTU = "[automount]\nenabled=false\nmountFsTab=false\n[interop]\nenabled=false\nappendWindowsPath=false\n[user]\ndefault=egemen\n[boot]\nsystemd=false\ncommand=/bin/bash /etc/egemen-kapat\n"
_kilit, _D, SURUYOR = threading.Lock(), {}, [False]


def yer():
    return Path(ayar.KOK) / "linux"


def durum():
    if not _D:
        try:
            _D.update(json.loads((yer() / "durum.json").read_text("utf-8")))
        except (OSError, ValueError):
            _D.update(hazir=False, metin="Linux daha kurulmadı.", yuzde=0)
    return {k: _D.get(k) for k in ("hazir", "metin", "yuzde")}


def _yaz(**k):
    _D.update(k, t=time.strftime("%d.%m %H:%M:%S"))
    yer().mkdir(parents=True, exist_ok=True)
    g = yer() / "durum.json.yeni"
    g.write_text(json.dumps(_D, ensure_ascii=False, indent=1), "utf-8")
    os.replace(g, yer() / "durum.json")
    log.info("linux: %%%s · %s", _D.get("yuzde"), _D.get("metin") or "hazır")


def _wsl():
    """Yeni WSL kendi klasörüne kurulur; Windows'un eski kısayolu onu bulamayabilir."""
    for p in (Path(os.environ.get("ProgramW6432") or os.environ.get("ProgramFiles") or "C:/Program Files") / "WSL/wsl.exe",):
        if p.is_file():
            return str(p)
    return "wsl.exe"


def _kos(k, girdi=None, sure=120, satir=None):
    """Döner: (kod, yazı). satir: her satırda çağrılır."""
    o = dict(os.environ, WSL_UTF8="1")
    p = subprocess.Popen(k, stdin=subprocess.PIPE if girdi is not None else subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=o, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    z = threading.Timer(sure, p.kill)
    z.start()
    if girdi is not None:
        def ver():
            try:
                p.stdin.write(girdi)
                p.stdin.close()
            except OSError:
                pass
        threading.Thread(target=ver, daemon=True).start()
    l = []
    try:
        for s in p.stdout:
            s = s.replace(b"\x00", b"").decode("utf-8", "replace").rstrip()
            l.append(s)
            if satir:
                satir(s)
        p.wait()
    finally:
        z.cancel()
    return p.returncode, "\n".join(l[-60:])


def ic(komut, kisi="egemen", girdi=None, sure=120, satir=None):
    """Linux'un içinde çalıştırır."""
    return _kos([_wsl(), "-d", AD, "-u", kisi, "--exec", "/bin/bash", "-c", komut], girdi, sure, satir)


def _indir(adres, hedef, ozet, bas, son, ad):
    """Kaldığı yerden süren, özeti tutmazsa silinip hata veren indirme."""
    hedef.parent.mkdir(parents=True, exist_ok=True)
    y = hedef.with_suffix(hedef.suffix + ".iniyor")
    for d in range(6):
        v = y.stat().st_size if y.exists() else 0
        try:
            r = urllib.request.urlopen(urllib.request.Request(adres, headers={"User-Agent": "BilginEkip", **({"Range": "bytes=%d-" % v} if v else {})}), timeout=60)
            if v and r.status != 206:
                v = 0
            top, z = v + int(r.headers.get("Content-Length") or 0), 0
            with r, open(y, "ab" if v else "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
                    v += len(b)
                    if time.time() - z > 3:
                        z = time.time()
                        _yaz(metin="%s iniyor (%d / %d MB)" % (ad, v >> 20, top >> 20), yuzde=round(bas + (son - bas) * v / max(top, 1)))
            if v >= top:
                break
        except urllib.error.HTTPError as h:
            if h.code != 416:
                raise
            break
        except OSError as h:
            log.info("linux: indirme koptu, sürüyor: %s", h)
            time.sleep(3 * (d + 1))
    h = hashlib.sha256()
    with open(y, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != ozet.lower():
        os.replace(y, str(y) + ".bozuk")
        raise RuntimeError("%s doğru inmedi; yeniden denenecek" % ad)
    os.replace(y, hedef)
    return hedef


def _wsl_var():
    k, s = _kos([_wsl(), "--version"], sure=40)
    return k == 0 and bool(re.search(r"\b(?:[2-9]|\d\d)\.\d+\.\d+", s))


def _wsl_kur():
    if _wsl_var():
        return
    _yaz(metin="Windows'un Linux parçası bulunuyor", yuzde=2)
    j = json.loads(urllib.request.urlopen(urllib.request.Request(WSL_SURUM, headers={"User-Agent": "BilginEkip", "Accept": "application/vnd.github+json"}), timeout=60).read())
    a = next(x for x in j["assets"] if re.fullmatch(r"wsl\.[\d.]+\.x64\.msi", x["name"]) and x["browser_download_url"].startswith("https://github.com/microsoft/WSL/releases/download/"))
    if not str(a.get("digest")).startswith("sha256:"):
        raise RuntimeError("WSL paketinin özeti yayımlanmamış")
    p = yer() / a["name"]
    if not p.exists():
        _indir(a["browser_download_url"], p, a["digest"][7:], 2, 15, "Windows'un Linux parçası")
    k, s = _kos(["powershell", "-NoProfile", "-NonInteractive", "-Command", "$s=Get-AuthenticodeSignature -LiteralPath '%s'; $s.Status; $s.SignerCertificate.Subject" % str(p).replace("'", "''")], sure=90)
    if not re.match(r"Valid\s", s + " ") or "O=Microsoft Corporation" not in s:
        raise RuntimeError("WSL paketinin Microsoft imzası doğrulanamadı")
    _yaz(metin="Windows'un Linux parçası kuruluyor", yuzde=16)
    k, s = _kos(["msiexec.exe", "/i", str(p), "/qn", "/norestart", "/l*v", str(yer() / "wsl-kur.log")], sure=900)
    if k == 3010:
        _D["yeniden"] = True
    elif k:
        raise RuntimeError("Windows'un Linux parçası kurulamadı (kod %s)" % k)
    if not _wsl_var():
        raise RuntimeError("Windows'un Linux parçası kuruldu ama çalışmadı; bilgisayar bir kez yeniden başlayınca sürecek")


def _var():
    k, s = _kos([_wsl(), "-l", "-q"], sure=40)
    return k == 0 and AD in s.split()


def _ubuntu_kur():
    if _var():
        return
    s = urllib.request.urlopen(UBUNTU + "SHA256SUMS", timeout=60).read().decode()
    o = next(x.split()[0] for x in s.splitlines() if x.split()[-1].lstrip("*") == UBUNTU_AD)
    p = yer() / UBUNTU_AD
    if not p.exists():
        _indir(UBUNTU + UBUNTU_AD, p, o, 18, 36, "Linux")
    _yaz(metin="Linux yerleştiriliyor", yuzde=38)
    k, s = _kos([_wsl(), "--import", AD, str(yer() / "disk"), str(p), "--version", "2"], sure=900)
    if k or not _var():
        raise RuntimeError("Linux yerleşmedi: " + re.sub(r"\s+", " ", s)[-300:])


# WSL'in kendi yardımcı parçası «Windows programı çalıştır» kaydını bütün Linux'lar için ORTAK açar; bu Linux'ta interop kapalı olsa da kayıt «enabled» görünür
# (25.12.2026 21:25, gerçek bilgisayar: kurulum burada durdu). Kayıt her açılışta kapatılır; kapandığı ve gerçekten çalıştırmadığı görülmeden sürülmez.
KAPAT = """#!/bin/bash
kapat() { for w in /proc/sys/fs/binfmt_misc/WSLInterop*; do [ -e "$w" ] && echo 0 > "$w"; done; }
kapat
[ "$1" = bir ] || (for i in 1 2 3 4 5 6 7 8 9 10; do sleep 2; kapat; done) >/dev/null 2>&1 &
exit 0
"""
KUTU_BAK = r"""bash /etc/egemen-kapat bir
echo "DISK $(grep -c -E ' /mnt/[a-z] |aname=drvfs' /proc/mounts)"
echo "KAYIT $(cat /proc/sys/fs/binfmt_misc/WSLInterop* 2>/dev/null | grep -c '^enabled')"
printf 'MZ' > /tmp/pe.exe; chmod +x /tmp/pe.exe; timeout 15 /tmp/pe.exe >/dev/null 2>&1; echo "PE $?"
echo "KAPI ${WSL_INTEROP:-yok} $(ls /run/WSL 2>/dev/null | tr '\n' ' ')"
echo SON"""


def _kutula():
    """Windows'a kapı kalmasın: diskler ve Windows programları Linux'a kapalı. Kapalı olduğu görülmeden sürmez."""
    ic("cat > /etc/wsl.conf", "root", KUTU.encode(), 60)
    ic("cat > /etc/egemen-kapat && chmod 755 /etc/egemen-kapat", "root", KAPAT.encode(), 60)
    _kos([_wsl(), "--terminate", AD], sure=60)
    for d in range(3):
        k, s = ic(KUTU_BAK, "root", sure=90)
        _D["kutu"] = s[-600:]
        b = dict(re.findall(r"^(DISK|KAYIT|PE) (\d+)", s, re.M))
        if "SON" in s and b.get("DISK") == "0" and b.get("KAYIT") == "0" and b.get("PE") not in (None, "0"):
            return
        time.sleep(3)
    raise RuntimeError("Linux, Windows'tan ayrılamadı: " + s[-300:])


def _hazirla():
    b = (Path(__file__).with_name("linux_hazirla.sh")).read_bytes().replace(b"\r\n", b"\n")

    def satir(s):
        m = re.match(r"ADIM (\d+) (.+)", s)
        if m:
            _yaz(metin=m[2], yuzde=int(m[1]))
    k, s = ic("cat > /tmp/hazirla.sh && bash /tmp/hazirla.sh 2>&1", "root", b, 3600, satir)
    if k:
        raise RuntimeError("Linux hazırlanamadı: " + s[-300:])


def _ayakta_tut():
    """Kimse bağlı değilken WSL kendini kapatır, açık programlar giderdi. Bir uyuyan süreç onu ayakta tutar (Ekip yeniden açılsa da)."""
    k, s = ic("pgrep -fx 'sleep 2147483000' >/dev/null && echo VAR", sure=60)
    if "VAR" not in s:
        from .. import masa
        masa.disarida([_wsl(), "-d", AD, "-u", "egemen", "--exec", "/bin/sleep", "2147483000"])
        time.sleep(1.5)


AG_ONAR = r"""timeout 8 getent ahostsv4 pypi.org >/dev/null && echo VAR && exit 0
grep -q generateResolvConf /etc/wsl.conf || printf '[network]\ngenerateResolvConf=false\n' >> /etc/wsl.conf
rm -f /etc/resolv.conf; printf 'nameserver 1.1.1.1\nnameserver 8.8.8.8\noptions timeout:3 attempts:2\n' > /etc/resolv.conf
timeout 12 getent ahostsv4 pypi.org >/dev/null && echo ONARILDI || echo YOK"""
_AG = [False]


def ag_onar():
    """2.9.71: bu bilgisayarda Windows'un ad çözücüsü Linux'a cevap vermiyor; kapanıp açılınca internet gidiyordu (pip «hiç sürüm yok» dedi). Kalıcı ad çözücü yazılır."""
    if not _AG[0]:
        k, s = ic(AG_ONAR, "root", sure=60)
        _AG[0] = "VAR" in s or "ONARILDI" in s
        log.info("linux internet: %s", s[-60:])
    return _AG[0]


def ac():
    """Masaüstünü ayağa kaldırır; telefonun ekranına bağlanacak komutu döner."""
    with _kilit:
        _ayakta_tut()
        ag_onar()
        k, s = ic("/usr/local/bin/egemen-masa", sure=70)
        if "HAZIR" not in s:
            raise RuntimeError("Linux masaüstü açılmadı: " + s[-150:])
    return [_wsl(), "-d", AD, "-u", "egemen", "--exec", "/usr/bin/socat", "-b65536", "STDIO", "UNIX-CONNECT:/tmp/egemen-ekran/ekran"]


DENE = r"""python3 --version && pip --version >/dev/null && git --version && command -v xfce4-terminal geany mousepad >/dev/null && python3 -c "print('çğıöşü İĞ')" && test "$(locale charmap)" = UTF-8 && pip install --quiet --disable-pip-version-check colorama && python3 -c "import colorama; print('PIP TAMAM')" && DISPLAY=:7 xdpyinfo | grep dimensions && pgrep -x xfce4-panel >/dev/null && echo MASAUSTU TAMAM"""


def dene():
    """Gerçekten çalışıyor mu? Döner: (tamam mı, çıktı)."""
    ac()
    k, s = ic("export LANG=tr_TR.UTF-8 LC_ALL=tr_TR.UTF-8; " + DENE, sure=240)
    return k == 0 and "PIP TAMAM" in s and "MASAUSTU TAMAM" in s, s


def kur():
    """Eksik olan adımdan sürer. Döner: hazır mı."""
    if durum()["hazir"]:
        return True
    SURUYOR[0] = True
    try:
        _wsl_kur()
        _ubuntu_kur()
        _yaz(metin="Linux ayrı kutusuna alınıyor", yuzde=42)
        ic("id egemen >/dev/null 2>&1 || useradd -m -s /bin/bash egemen", "root", sure=90)
        _kutula()
        _hazirla()
        tamam, s = dene()
        _D["dene"] = s[-800:]
        if not tamam:
            raise RuntimeError("kuruldu ama deneme geçmedi: " + s[-200:])
        _yaz(hazir=True, metin="", yuzde=100, hata="")
        return True
    except Exception as h:      # noqa: BLE001 — neden yazılır, sonra kaldığı yerden sürer
        log.warning("linux kurulumu", exc_info=True)
        yb = "OPTIONAL_COMPONENT" in str(h) or "yeniden başla" in str(h)      # Windows özelliği açılmış ama bilgisayar o günden beri yeniden başlamamış
        _yaz(hazir=False, metin="Linux indi. Bilgisayar bir kez yeniden başlatılınca kurulum kendiliğinden sürecek." if yb else "Linux kurulumu takıldı, birazdan yeniden denenecek.", hata=str(h)[:600])
        return False
    finally:
        SURUYOR[0] = False


ORTAM = "export LANG=tr_TR.UTF-8 LC_ALL=tr_TR.UTF-8 DISPLAY=:7 XDG_RUNTIME_DIR=/tmp/egemen-ekran PATH=$HOME/.local/bin:$PATH; cd ~; "


def _ham(komut, girdi=None, sure=120):
    """İkili veri için: (kod, bayt)."""
    r = subprocess.run([_wsl(), "-d", AD, "-u", "egemen", "--exec", "/bin/bash", "-c", komut], input=girdi, capture_output=True, timeout=sure, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, r.stdout


def _tirnak(y):
    return "'" + str(y).replace("'", "'\\''") + "'"


def ver(dosya, yol=""):
    d = Path(dosya)
    y = yol or "Belgeler/" + d.name
    k, _ = _ham("%scat > %s" % (ORTAM, _tirnak(y)), d.read_bytes(), 600)
    if k:
        raise RuntimeError("dosya Linux'a konamadı")
    return y


def al(yol, dosya):
    k, v = _ham("%scat %s" % (ORTAM, _tirnak(yol)), None, 600)
    if k:
        raise RuntimeError("Linux'ta böyle bir dosya yok: %s" % yol)
    Path(dosya).write_bytes(v)
    return dosya


def ekran(dosya):
    k, v = _ham(ORTAM + "import -window root png:- 2>/dev/null || (command -v scrot >/dev/null && scrot -o /tmp/e.png && cat /tmp/e.png)")
    if k or not v.startswith(b"\x89PNG"):
        raise RuntimeError("Linux masaüstünün resmi alınamadı")
    Path(dosya).write_bytes(v)
    return dosya


def kabul():
    """Gerçekten kullanılıyor mu? Fare ve klavyeyle dener, kapatıp açar, dosya duruyor mu bakar. Sonuç: gunluk/linux-kabul.json + resimler."""
    yer_ = Path(ayar.KOK) / "gunluk" / "linux-kabul"
    yer_.mkdir(parents=True, exist_ok=True)
    ac()
    b = Path(__file__).with_name("linux_kabul.sh").read_bytes().replace(b"\r\n", b"\n")
    ic("cat > /tmp/kabul.sh", girdi=b)
    k, s = ic(ORTAM + "bash /tmp/kabul.sh 2>/dev/null", sure=400)
    for r in ("1-masaustu", "2-ucbirim", "3-sagtik", "4-dosyalar", "5-surukle"):
        try:
            al(".kabul/%s.png" % r, yer_ / (r + ".png"))
        except (RuntimeError, OSError, subprocess.SubprocessError):
            pass
    _kos([_wsl(), "--terminate", AD], sure=60)
    _AG[0] = False
    ac()
    s += "\n%s kapatıp açınca internet duruyor" % ("OLDU" if ic("timeout 8 getent ahostsv4 pypi.org >/dev/null && echo VAR", sure=30)[1].strip() == "VAR" else "OLMADI")
    k, t = ic("cat ~/Belgeler/kabul/kalici.txt; python3 -c 'import cowsay; print(1)' 2>/dev/null", sure=60)
    s += "\n%s kapatıp açınca dosya duruyor\n%s kapatıp açınca kurulan program duruyor" % ("OLDU" if "kapaninca" in t else "OLMADI", "OLDU" if t.strip().endswith("1") else "OLMADI")
    try:
        ekran(yer_ / "6-yeniden.png")
    except (RuntimeError, OSError, subprocess.SubprocessError):
        pass
    l = [x for x in s.splitlines() if x.startswith(("OLDU", "OLMADI"))]
    j = {"t": time.strftime("%d.%m %H:%M:%S"), "olan": sum(x.startswith("OLDU ") for x in l), "toplam": len(l), "satirlar": l}
    (yer_.parent / "linux-kabul.json").write_text(json.dumps(j, ensure_ascii=False, indent=1), "utf-8")
    log.info("linux kabul: %s/%s · %s", j["olan"], j["toplam"], "; ".join(x for x in l if x.startswith("OLMADI")))
    return j


def _ana(a):
    b = a[0] if a else ""
    if b == "kur":
        kur()
    elif b in ("ic", "ver", "al", "ekran"):
        if not durum()["hazir"]:
            print("Linux daha hazır değil: " + str(durum()["metin"]))
            return 1
        try:
            if b == "ic":
                k, s = ic(ORTAM + " ".join(a[1:]), sure=900)
                print(s)
                return k
            print({"ver": ver, "al": al, "ekran": ekran}[b](*a[1:]))
            return 0
        except (RuntimeError, OSError, TypeError) as h:
            print("OLMADI: %s" % h)
            return 1
    elif b == "kabul":
        print(json.dumps(kabul(), ensure_ascii=False, indent=1))
    elif b == "dene":
        print(dene())
    print(json.dumps(dict(durum(), hata=_D.get("hata"), dene=_D.get("dene")), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(_ana(sys.argv[1:]))
