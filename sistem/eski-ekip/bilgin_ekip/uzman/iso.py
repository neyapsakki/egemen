"""Linux dağıtımı / sanal bilgisayar kalıbı bulma, indirme, DOĞRULAMA. Yalnız resmî adresler; SHA256 tutmazsa dosya silinir.

  python -m bilgin_ekip.uzman.iso liste
  python -m bilgin_ekip.uzman.iso bul alpine-virt
  python -m bilgin_ekip.uzman.iso indir debian E:\\kaliplar"""
import hashlib
import http.client
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = {"User-Agent": "BilginEkip/2.2"}


def _yazi(adres):
    with urllib.request.urlopen(urllib.request.Request(adres, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def _ozet_listesi(kok, dosya, desen):
    """SHA256SUMS biçimleri: «özet  ad», «özet *ad», «SHA256 (ad) = özet»."""
    y = _yazi(kok + dosya)
    l = [(m.group(2), m.group(1)) for m in re.finditer(r"(?m)^([0-9a-f]{64})\s+\*?(\S+)$", y)]
    l += [(m.group(1), m.group(2)) for m in re.finditer(r"(?m)^SHA256 \((\S+)\) = ([0-9a-f]{64})", y)]
    u = [(a, o) for a, o in l if re.fullmatch(desen, a.split("/")[-1])]
    if not u:
        raise RuntimeError("listede uygun dosya yok: %s" % (kok + dosya))
    a, o = sorted(u, key=lambda x: [int(s) if s.isdigit() else 0 for s in re.split(r"\D+", x[0])])[-1]
    return {"adres": kok + a, "sha256": o, "ad": a.split("/")[-1]}


def _alpine(tur, mimari="x86_64"):
    kok = "https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/%s/" % mimari
    for blok in _yazi(kok + "latest-releases.yaml").split("\n-")[0:]:
        if re.search(r"flavor:\s*%s\b" % tur, blok):
            return {"adres": kok + re.search(r"file:\s*(\S+)", blok).group(1), "sha256": re.search(r"sha256:\s*([0-9a-f]{64})", blok).group(1),
                    "ad": re.search(r"file:\s*(\S+)", blok).group(1)}
    raise RuntimeError("Alpine listesinde yok: %s" % tur)


def _ubuntu(desen):
    kok = "https://releases.ubuntu.com/"
    lts = sorted({x for x in re.findall(r'href="(\d\d\.04)/"', _yazi(kok)) if int(x[:2]) % 2 == 0})[-1]
    return _ozet_listesi("%s%s/" % (kok, lts), "SHA256SUMS", desen)


def _fedora():
    kok = "https://dl.fedoraproject.org/pub/fedora/linux/releases/"
    for s in sorted({int(x) for x in re.findall(r'href="(\d\d)/"', _yazi(kok))}, reverse=True):
        k = "%s%d/Workstation/x86_64/iso/" % (kok, s)
        try:
            c = re.search(r'href="([^"]+CHECKSUM)"', _yazi(k)).group(1)
            return _ozet_listesi(k, c, r"Fedora-Workstation-Live-.*\.iso")
        except (urllib.error.URLError, AttributeError, RuntimeError):
            continue
    raise RuntimeError("Fedora bulunamadı")


KALIP = {
    "alpine-virt": ("Alpine (sanal bilgisayar için, ~60 MB — en küçük, denemelik)", lambda: _alpine("alpine-virt")),
    "alpine-standart": ("Alpine standart", lambda: _alpine("alpine-standard")),
    "alpine-kok": ("Alpine minirootfs (WSL'e aktarmak / kapsayıcı için tar.gz)", lambda: _alpine("alpine-minirootfs")),
    "alpine-kok-x86": ("Alpine minirootfs 32 bit (tarayıcıda v86 için)", lambda: _alpine("alpine-minirootfs", "x86")),
    "debian": ("Debian kararlı, ağdan kurulum (netinst)", lambda: _ozet_listesi("https://cdimage.debian.org/debian-cd/current/amd64/iso-cd/", "SHA256SUMS",
                                                                             r"debian-\d[\d.]*-amd64-netinst\.iso")),
    "debian-canli": ("Debian canlı (XFCE masaüstü, kurmadan dene)", lambda: _ozet_listesi("https://cdimage.debian.org/debian-cd/current-live/amd64/iso-hybrid/",
                                                                                       "SHA256SUMS", r"debian-live-[\d.]+-amd64-xfce\.iso")),
    "ubuntu": ("Ubuntu LTS masaüstü", lambda: _ubuntu(r"ubuntu-[\d.]+-desktop-amd64\.iso")),
    "ubuntu-sunucu": ("Ubuntu LTS sunucu", lambda: _ubuntu(r"ubuntu-[\d.]+-live-server-amd64\.iso")),
    "arch": ("Arch Linux (elle kurulum; Linux'u öğrenmek için)", lambda: _ozet_listesi("https://geo.mirror.pkgbuild.com/iso/latest/", "sha256sums.txt",
                                                                                     r"archlinux-[\d.]+-x86_64\.iso")),
    "fedora": ("Fedora Workstation", _fedora),
}


def bul(ad):
    if ad not in KALIP:
        raise KeyError("bilinmeyen: %s (bilinenler: %s)" % (ad, ", ".join(KALIP)))
    return KALIP[ad][1]()


def _ozet(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def indir_dogrula(adres, sha256, hedef, yaz=print):
    """Kesilirse kaldığı yerden sürer; özet tutmazsa siler. Zaten doğru dosya varsa hiç indirmez."""
    hedef = Path(hedef)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    if hedef.is_file() and _ozet(hedef) == sha256:
        return "zaten var, doğrulandı"
    y = hedef.with_name(hedef.name + ".yarim")
    bos, tamam = 0, False      # 2.3: sınır «art arda ilerlemeyen» denemede (saatler süren indirmede 6 kopma normaldir)
    while bos < 8 and not tamam:
        bas = y.stat().st_size if y.exists() else 0
        try:
            r = urllib.request.urlopen(urllib.request.Request(adres, headers=dict(UA, **({"Range": "bytes=%d-" % bas} if bas else {}))), timeout=90)
        except urllib.error.HTTPError as e:
            if e.code == 416:      # tamamı inmiş
                tamam = True
                break
            if e.code < 500 and e.code != 429:
                raise
            bos += 1
            time.sleep(3 * bos)
            continue
        except OSError:
            bos += 1
            time.sleep(3 * bos)
            continue
        try:
            with r, open(y, "ab" if r.status == 206 else "wb") as f:
                n = bas if r.status == 206 else 0
                top, son = n + int(r.headers.get("Content-Length") or 0), 0
                for b in iter(lambda: r.read(1 << 20), b""):
                    f.write(b)
                    n += len(b)
                    if time.time() - son > 10:
                        son = time.time()
                        yaz("%d / %d MB" % (n >> 20, top >> 20))
            tamam = n >= top
        except (OSError, http.client.HTTPException) as e:
            yaz("bağlantı koptu (%s), kaldığı yerden sürüyor" % e)
            time.sleep(3)
        bos = 0 if (y.stat().st_size if y.exists() else 0) > bas else bos + 1
    if not tamam:
        raise RuntimeError("indirme tamamlanamadı (internet?). İnen %d MB duruyor; yeniden çalıştırınca kaldığı yerden sürer." % ((y.stat().st_size if y.exists() else 0) >> 20))
    o = _ozet(y)
    if o != sha256:
        y.unlink()
        raise RuntimeError("SHA256 TUTMADI — dosya bozuk ya da değiştirilmiş, silindi. Beklenen %s, gelen %s" % (sha256, o))
    y.replace(hedef)
    return "indi ve doğrulandı (SHA256 tuttu)"


def main(a):
    if a[:1] == ["liste"]:
        print("\n".join("%-16s %s" % (k, v[0]) for k, v in KALIP.items()))
    elif a[:1] == ["bul"] and len(a) == 2:
        print("\n".join("%s: %s" % x for x in bul(a[1]).items()))
    elif a[:1] == ["indir"] and len(a) == 3:
        b = bul(a[1])
        print(b["adres"], flush=True)
        print(indir_dogrula(b["adres"], b["sha256"], Path(a[2]) / b["ad"], lambda m: print(m, flush=True)))
        print(Path(a[2]) / b["ad"])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
