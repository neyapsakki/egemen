"""Tarayıcı sayfasının içinde çalışan küçük bir Linux YAZI EKRANI üretir (Alpine; v86 motoru).
SINIRI: yalnız terminaldir; masaüstü, pencere, fareyle açılan program yoktur, eklenemez; yavaş ve küçüktür. Komut öğrenmek, küçük denemeler içindir. Kullanıcı «masaüstü» ya da «gerçek bilgisayar gibi» istediyse bu araç o iş DEĞİLDİR. Yalnız Python'un kendisi yeter; Linux / Docker / yönetici izni gerekmez.

  python tarayici_linux.py HEDEF_KLASÖR [--takim sade|tam] [--paket git,nano,…] [--dosya usr/local/bin/firin=firin.sh]      (tek başına da çalışır)

Ne yapar: Alpine'in resmî deposundan paket listesini alır, istenen paketleri bağımlılıklarıyla çözer, indirir, HER PAKETİN özetini denetler,
çekirdek + kök dosya sistemini (initramfs) yazar, v86 motorunu ekler. Sonuç klasörü bir web sunucusundan açılır:
  linux.html · libv86.js · v86.wasm · seabios.bin · vgabios.bin · cekirdek.bin · kok-<takım>.bin · kalip.json"""
import base64
import gzip
import hashlib
import io
import json
import os
import re
import stat
import sys
import tarfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "BilginLinux/1.0"}
ALPINE = "https://dl-cdn.alpinelinux.org/alpine/latest-stable/"
V86_SURUM = "0.5.494"
XTERM = {"@xterm/xterm": ("6.0.0", (("package/lib/xterm.js", "xterm.js"), ("package/css/xterm.css", "xterm.css"), ("package/LICENSE", "xterm-LICENSE.txt"))),
         "@xterm/addon-fit": ("0.11.0", (("package/lib/addon-fit.js", "addon-fit.js"),))}
BIOS = "https://raw.githubusercontent.com/copy/v86/master/bios/"
BIOS_OZET = {"seabios.bin": "73e3f359102e3a9982c35fce98eb7cd08f18303ac7f1ba6ebfbe6cdc1c244d98", "vgabios.bin": "a4bc0d80cc3ca028c73dafa8fee396b8d054ce87ebd8abfbd31b06b437607880"}
SADE = ["bash", "nano", "less", "tree", "htop", "file", "ncdu", "coreutils", "e2fsprogs", "iproute2", "strace", "lua5.4", "tmux"]
TAM = SADE + ["vim", "git", "python3", "make", "tcc", "tcc-dev", "musl-dev", "man-pages", "sqlite", "nftables", "openrc", "util-linux-misc", "lsblk", "cryptsetup", "lvm2",
              "btrfs-progs", "mandoc", "mandoc-apropos", "coreutils-doc", "bash-doc", "util-linux-doc", "git-doc", "findutils", "gawk", "procps-ng", "figlet", "cmatrix"]
TAKIM = {"sade": SADE, "tam": TAM}
# tarayıcıdaki makinede işe yarayan çekirdek parçaları (hepsi değil: kalıp küçük kalsın)
MODUL = ["9p", "9pnet_virtio", "virtio_pci", "virtio_net", "virtio_console", "ne2k-pci", "ext4", "btrfs", "vfat", "nls_iso8859-1", "nls_utf8", "nls_cp437", "loop", "overlay", "squashfs",
         "isofs", "xfs", "fuse", "dm-mod", "dm-crypt", "dm-snapshot", "raid1", "raid456", "bridge", "veth", "tun", "nf_tables", "nft_ct", "nft_nat", "nft_masq", "nft_chain_nat", "nf_conntrack", "af_packet",
         "ipv6", "dummy", "zram", "psmouse", "algif_skcipher", "xts", "sha256_generic"]


def _al(adres, sure=180, deneme=4):
    for i in range(deneme):
        try:
            with urllib.request.urlopen(urllib.request.Request(adres, headers=UA), timeout=sure) as r:
                return r.read()
        except OSError as e:
            if getattr(e, "code", 0) in (403, 404) or i == deneme - 1:
                raise
            time.sleep(2 * (i + 1))


def dizin(yaz=print):
    p, veren = {}, {}
    for depo in ("main", "community"):
        with tarfile.open(fileobj=io.BytesIO(_al(ALPINE + depo + "/x86/APKINDEX.tar.gz")), mode="r:gz") as t:
            y = t.extractfile("APKINDEX").read().decode("utf-8")
        for blok in y.split("\n\n"):
            d = {s[0]: s[2:] for s in blok.splitlines() if len(s) > 2 and s[1] == ":"}
            if d.get("P") and d["P"] not in p:
                d["_depo"] = depo
                p[d["P"]] = d
                for v in d.get("p", "").split():
                    veren.setdefault(re.split(r"[=<>~]", v)[0], []).append(d["P"])
    return p, veren


def coz(istenen, p, veren, var=()):
    """Bağımlılık çözümü: ad, so:, cmd:, pc: ve /yol gerekleri."""
    sonuc, sira = {}, list(istenen)
    while sira:
        ad = re.split(r"[=<>~]", sira.pop(0))[0]
        if ad.startswith("!") or ad in sonuc or ad in var:
            continue
        if ad not in p:
            l = sorted(veren.get(ad, []), key=lambda x: (-int(p[x].get("k", 0) or 0), len(x)))
            if not l:
                if ad.startswith("/") or ad == "initramfs-generator":
                    continue
                raise RuntimeError("paket bulunamadı: %s" % ad)
            if any(x in sonuc or x in var for x in l):
                continue
            ad = l[0]
        sonuc[ad] = p[ad]
        sira += [x for x in p[ad].get("D", "").split() if x != "initramfs-generator"]
    return sonuc


def _uyeler(ham):
    """.apk = art arda gzip akışları (imza, denetim, veri). Döner: [(ham parça, açılmış)]"""
    import zlib
    l, i = [], 0
    while i < len(ham):
        z = zlib.decompressobj(31)
        a = z.decompress(ham[i:]) + z.flush()
        n = len(ham) - i - len(z.unused_data)
        l.append((ham[i:i + n], a))
        i += n
    return l


def apk(d):
    """İndirir ve denetler: denetim bölümünün SHA1'i listedekiyle, veri bölümünün SHA256'sı denetim bölümündekiyle aynı olmalı."""
    ham = _al("%s%s/x86/%s-%s.apk" % (ALPINE, d["_depo"], d["P"], d["V"]))
    u = _uyeler(ham)
    den, veri = u[-2], u[-1]
    if d["C"].startswith("Q1") and hashlib.sha1(den[0]).digest() != base64.b64decode(d["C"][2:]):
        raise RuntimeError("%s paketi BOZUK (özet tutmadı)" % d["P"])
    bilgi = tarfile.open(fileobj=io.BytesIO(den[1] + b"\0" * 1024)).extractfile(".PKGINFO").read().decode("utf-8", "replace")
    m = re.search(r"datahash = ([0-9a-f]{64})", bilgi)
    if not m or hashlib.sha256(veri[0]).hexdigest() != m.group(1):
        raise RuntimeError("%s paketinin içeriği BOZUK (özet tutmadı)" % d["P"])
    return veri[1]


class Kok:
    """Bellekte kök dosya sistemi → cpio (newc)."""

    def __init__(self):
        self.d = {}

    def tar(self, ham, suz=None):
        with tarfile.open(fileobj=io.BytesIO(ham)) as t:
            for m in t:
                ad = m.name.lstrip("./").rstrip("/")
                if not ad or ad.startswith(".PKGINFO") or ad.startswith(".SIGN") or (suz and not suz(ad)):
                    continue
                if m.isdir():
                    self.d.setdefault(ad, (stat.S_IFDIR | m.mode & 0o7777, b"", 0))
                elif m.issym():
                    self.d[ad] = (stat.S_IFLNK | 0o777, m.linkname.encode(), 0)
                elif m.islnk():
                    self.d[ad] = self.d[m.linkname.lstrip("./")]
                elif m.isreg():
                    self.d[ad] = (stat.S_IFREG | m.mode & 0o7777, t.extractfile(m).read(), 0)

    def yaz(self, ad, icerik, kip=0o644):
        self.d[ad] = (stat.S_IFREG | kip, icerik.encode("utf-8") if isinstance(icerik, str) else icerik, 0)

    def klasor(self, ad, kip=0o755):
        self.d.setdefault(ad, (stat.S_IFDIR | kip, b"", 0))

    def aygit(self, ad, ana, alt, kip=0o600):
        self.d[ad] = (stat.S_IFCHR | kip, b"", ana << 8 | alt)

    def cpio(self):
        ust = set()
        for ad in list(self.d):
            p = ad.split("/")
            for i in range(1, len(p)):
                ust.add("/".join(p[:i]))
        for u in ust:
            self.klasor(u)
        o, zaman = io.BytesIO(), int(time.time())

        def kayit(ad, kip, veri, rdev, no):
            a = ad.encode("utf-8") + b"\0"
            o.write(("070701" + "%08X" * 13 % (no, kip, 0, 0, 1, zaman, len(veri), 0, 0, rdev >> 8, rdev & 255, len(a), 0)).encode() + a)
            o.write(b"\0" * (-o.tell() % 4) + veri)
            o.write(b"\0" * (-o.tell() % 4))
        for no, ad in enumerate(sorted(self.d), 1):
            kip, veri, rdev = self.d[ad]
            kayit(ad, kip, veri, rdev, no)
        kayit("TRAILER!!!", 0, b"", 0, 0)
        return o.getvalue()


INIT = """#!/bin/sh
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
mount -t proc proc /proc; mount -t sysfs sys /sys; mount -t devtmpfs dev /dev 2>/dev/null
mkdir -p /dev/pts /dev/shm /run /tmp; mount -t devpts devpts /dev/pts; mount -t tmpfs tmpfs /dev/shm; mount -t tmpfs tmpfs /run
mount -t cgroup2 cgroup2 /sys/fs/cgroup 2>/dev/null
hostname egemen; ip link set lo up 2>/dev/null
echo 4 > /proc/sys/kernel/printk
modprobe -a virtio_pci 9pnet_virtio 9p 2>/dev/null
mkdir -p /mnt/paylas; mount -t 9p -o trans=virtio,version=9p2000.L host9p /mnt/paylas 2>/dev/null
exec /sbin/init
"""
INITTAB = """::sysinit:/bin/true
ttyS0::respawn:/sbin/getty -n -l /usr/local/bin/gir 115200 ttyS0 xterm-256color
tty1::respawn:/sbin/getty -n -l /usr/local/bin/gir 38400 tty1 linux
::ctrlaltdel:/sbin/reboot
::shutdown:/bin/umount -a -r
"""
GIR = """#!/bin/sh
export HOME=/root USER=root LOGNAME=root SHELL=/bin/bash LANG=C.UTF-8 CHARSET=UTF-8 PAGER=less EDITOR=nano
cd /root; cat /etc/motd; exec /bin/bash -l
"""
MOTD = """
Egemen Linux · Alpine %s
Bu sayfanın içinde çalışan gerçek bir Linux.

  yardım        konu konu kısa öğretici
  htop          çalışanlar (çıkış: q)
  nano a.txt    yazı dosyası aç
  /mnt/paylas   sayfayla ortak klasör

Bozmaktan korkmayın: Sıfırla her şeyi geri alır.

"""
YARDIM = r"""#!/bin/bash
# Linux öğretici: konu konu, her satır denenebilir (telefon ekranına sığacak genişlikte)
b() { printf '\n\033[1;36m%s\033[0m\n' "$1"; }
k() { printf '\033[1;32m%s\033[0m\n    %s\n' "$1" "$2"; }
case "$1" in
1) b "1 · Dosyalar ve klasörler"; k "pwd" "neredeyim"; k "ls -lah" "buradakiler (gizliler ve boyutlar)"; k "cd /etc" "klasöre gir (cd .. bir üst)"
   k "cp a b · mv a b · rm a" "kopyala · taşı / ad değiştir · sil"; k "mkdir -p proje/kod" "iç içe klasör aç"; k "find / -name '*.conf'" "ada göre ara"
   k "grep -rn yazı /etc" "içinde yazı geçenleri bul"; k "ncdu /" "yeri ne kaplıyor (gez, q çık)";;
2) b "2 · İzinler ve kullanıcılar"; k "ls -l dosya" "rwx = oku, yaz, çalıştır · sahip, grup, herkes"; k "chmod 755 betik.sh" "sahip her şeyi, diğerleri okur ve çalıştırır"
   k "chown ali:ali dosya" "sahibini değiştir"; k "adduser ali" "kullanıcı aç"; k "su - ali" "o kullanıcı ol (çıkış: exit)"; k "id" "ben kimim";;
3) b "3 · Çalışan programlar (süreçler)"; k "ps aux" "çalışanların listesi"; k "htop" "canlı liste (q çık)"; k "sleep 100 &" "arka planda çalıştır"; k "jobs · fg" "arka plandakiler · öne al"
   k "kill 123 · kill -9 123" "kibarca · zorla durdur"; k "strace ls" "programın çekirdekten istedikleri"; k "cat /proc/1/status" "1 numaralı sürecin kimliği";;
4) b "4 · Diskler"; k "df -h" "bağlı diskler ve boş yer"; k "truncate -s 64M /tmp/d" "64 MB'lık deneme diski yap"
   k "modprobe -a loop ext4" "gereken çekirdek parçalarını yükle"; k "mkfs.ext4 /tmp/d" "biçimlendir"; k "mount -o loop /tmp/d /mnt" "bağla"; k "umount /mnt" "ayır";;
5) b "5 · Çekirdek"; k "uname -a" "sürüm"; k "dmesg | less" "çekirdeğin günlüğü"; k "lsmod" "yüklü parçalar"; k "modprobe dummy" "parça yükle"
   k "sysctl -a | less" "çekirdek ayarları"; k "ls /sys/class" "aygıtlar"; k "cat /proc/cpuinfo" "işlemci (sanal)";;
6) b "6 · Ağ"; k "ip a" "ağ kartları ve adresler"; k "ip route" "yollar"; k "ss -tlnp" "dinleyen kapılar"; k "ip link add d0 type dummy" "deneme ağ kartı ekle"
   k "nft list ruleset" "güvenlik duvarı (Tam sürümde)";;
7) b "7 · Betik yazma"; k "nano merhaba.sh" "ilk satır #!/bin/bash, sonra echo Merhaba"; k "chmod +x merhaba.sh" "çalıştırılabilir yap"; k "./merhaba.sh" "çalıştır"
   k 'for i in 1 2 3; do echo $i; done' "döngü"; k "ls | wc -l" "bir komutun çıktısını ötekine ver"; k "ls > liste.txt 2>&1" "çıktıyı dosyaya yaz";;
8) b "8 · Yalıtma (konteynerin özü)"; k "unshare --pid --fork --mount-proc sh" "kendi süreç listesi olan kabuk"; k "ps aux" "içinde yalnız 2 süreç görünür"
   k "chroot klasör /bin/sh" "kök klasörü değiştir"; k "ls /sys/fs/cgroup" "bellek / işlemci sınırlama";;
9) b "9 · C ile program (Tam sürümde)"; k "nano a.c" "programı yaz"; k "tcc -run a.c" "derlemeden çalıştır"; k "tcc -o a a.c && ./a" "derle, çalıştır"; k "file a" "ne tür dosya"; k "strace ./a" "içini izle";;
*) b "Öğretici — konu numarasıyla:  yardım 1"
   printf '  1 Dosyalar      2 İzinler\n  3 Süreçler      4 Diskler\n  5 Çekirdek      6 Ağ\n  7 Betik         8 Yalıtma\n  9 C ile program\n\n  komut --help    kısa bilgi\n  man ls          kılavuz (Tam sürümde)\n';;
esac
echo
"""


def modul_sec(tar_ham, istenen):
    """modules.dep'e göre yalnız istenen çekirdek parçaları + bağımlılıkları."""
    with tarfile.open(fileobj=io.BytesIO(tar_ham)) as t:
        dep = next(m for m in t if m.name.endswith("/modules.dep"))
        kok = dep.name.rsplit("/", 1)[0]
        y = t.extractfile(dep).read().decode()
    bag, ad_yol = {}, {}
    for s in y.splitlines():
        a, _, b = s.partition(":")
        bag[a] = b.split()
        ad_yol[re.sub(r"\.ko.*$", "", a.split("/")[-1]).replace("-", "_")] = a
    sec, sira = set(), [ad_yol[m.replace("-", "_")] for m in istenen if m.replace("-", "_") in ad_yol]
    while sira:
        a = sira.pop()
        if a not in sec:
            sec.add(a)
            sira += bag.get(a, [])
    return kok, sec


def kalip(takim="sade", ek=(), yaz=print, dosyalar=()):
    """Döner: (çekirdek bayt, kök bayt (gzip), bilgi). dosyalar: [(Linux içindeki yol, içerik)] — kullanıcının kendi komutları."""
    p, veren = dizin()
    yaml = _al(ALPINE + "releases/x86/latest-releases.yaml").decode()
    blok = next(b for b in yaml.split("\n-") if "flavor: alpine-minirootfs" in b)
    ad, oz = re.search(r"file:\s*(\S+)", blok).group(1), re.search(r"sha256:\s*(\S+)", blok).group(1)
    ham = _al(ALPINE + "releases/x86/" + ad)
    if hashlib.sha256(ham).hexdigest() != oz:
        raise RuntimeError("Alpine kök dosyası BOZUK (özet tutmadı)")
    k = Kok()
    k.tar(gzip.decompress(ham))
    var = set(re.findall(rb"(?m)^P:(\S+)", next(v[1] for a, v in k.d.items() if a.endswith("apk/db/installed"))))
    var = {x.decode() for x in var}
    secili = coz(TAKIM[takim] + list(ek), p, veren, var)
    yaz("%d paket (%.1f MB) indiriliyor…" % (len(secili) + 1, sum(int(d["S"]) for d in secili.values()) / 1e6 + int(p["linux-virt"]["S"]) / 1e6))
    with ThreadPoolExecutor(8) as h:
        cek_is = h.submit(apk, p["linux-virt"])
        icerik = dict(zip(secili, h.map(apk, secili.values())))
        cek_tar = cek_is.result()
    atla = re.compile(r"^(usr/share/(doc|locale|info|gtk-doc|bash-completion|zsh|fish|applications|icons)|usr/lib/python3[^/]*/(test|idlelib|tkinter|ensurepip|turtledemo|lib2to3)|"
                      r"usr/share/vim/vim\d+/(doc|tutor|lang|spell)|usr/lib/python3.*__pycache__)")
    for ad_, t in icerik.items():
        k.tar(t + b"\0" * 1024, suz=lambda a: not atla.match(a))
    # kurulu paket kaydı: «apk info» doğru listelesin
    kur_yol = next(a for a in k.d if a.endswith("apk/db/installed"))
    k.d[kur_yol] = (k.d[kur_yol][0], k.d[kur_yol][1].rstrip(b"\n") + b"\n\n" + "\n\n".join(
        "\n".join("%s:%s" % (x, d[x]) for x in "CPVASITUL" if x in d) for d in secili.values()).encode() + b"\n\n", 0)
    dunya = next(a for a in k.d if a.endswith("etc/apk/world"))
    k.d[dunya] = (k.d[dunya][0], ("\n".join(sorted(set(k.d[dunya][1].decode().split()) | set(TAKIM[takim]) | set(ek))) + "\n").encode(), 0)
    mk, sec = modul_sec(cek_tar + b"\0" * 1024, MODUL)
    k.tar(cek_tar + b"\0" * 1024, suz=lambda a: a.startswith(mk) and (a[len(mk) + 1:] in sec or re.search(r"/modules\.[\w.]+$", a)))
    with tarfile.open(fileobj=io.BytesIO(cek_tar + b"\0" * 1024)) as t:
        cek = t.extractfile(next(m for m in t if m.name.startswith("boot/vmlinuz"))).read()
    if takim == "sade":
        for a in [x for x in k.d if x.startswith("usr/share/man/") and not re.search(r"man[1578]/", x) and stat.S_ISREG(k.d[x][0])]:
            del k.d[a]
    surum = next((v[1].decode().strip() for a, v in k.d.items() if a == "etc/alpine-release"), "?")
    k.yaz("init", INIT, 0o755)
    k.yaz("etc/inittab", INITTAB)
    k.yaz("usr/local/bin/gir", GIR, 0o755)
    k.yaz("usr/local/bin/yardim", YARDIM, 0o755)
    k.d["usr/local/bin/yardım"] = (stat.S_IFLNK | 0o777, b"yardim", 0)
    k.yaz("etc/motd", MOTD % surum)
    k.yaz("etc/hostname", "egemen\n")
    k.yaz("root/.bashrc", "PS1='\\[\\e[1;32m\\]\\u@egemen\\[\\e[0m\\]:\\[\\e[1;34m\\]\\w\\[\\e[0m\\]# '\nalias ls='ls --color=auto' ll='ls -lah'\n[ -t 0 ] && stty sane 2>/dev/null\n")
    k.yaz("root/.profile", ". ~/.bashrc\n")
    for a, v in dosyalar:
        a = a.strip("/")
        if ".." in a.split("/") or not a:
            raise ValueError("Geçersiz yol: %s" % a)
        for n in range(1, len(a.split("/"))):
            u = "/".join(a.split("/")[:n])
            if u not in k.d:
                k.klasor(u)
        k.yaz(a, v.decode("utf-8-sig").replace("\r\n", "\n") if b"\0" not in v else v, 0o755 if "bin/" in a or v[:2] == b"#!" else 0o644)
    for a in ("proc", "sys", "dev", "run", "tmp", "mnt/paylas"):
        k.klasor(a, 0o1777 if a == "tmp" else 0o755)
    if "tcc" in secili:      # tcc başlangıç dosyalarını glibc düzenindeki klasörde arıyor
        k.d["usr/lib/i386-linux-gnu"] = (stat.S_IFLNK | 0o777, b".", 0)
    k.aygit("dev/console", 5, 1)
    k.aygit("dev/null", 1, 3, 0o666)
    kok = gzip.compress(k.cpio(), 9, mtime=0)
    return cek, kok, {"alpine": surum, "cekirdek": p["linux-virt"]["V"], "takim": takim, "paket": sorted(secili), "boyut_mb": round(len(kok) / 1e6, 1)}


def _npm(ad, surum, parcalar, hedef):
    """npm paketi: kayıt defterindeki SHA-512 özeti tutmazsa yazılmaz."""
    bilgi = json.loads(_al("https://registry.npmjs.org/%s/%s" % (ad, surum)))
    ham = _al(bilgi["dist"]["tarball"])
    tur, oz = bilgi["dist"]["integrity"].split("-", 1)
    if tur != "sha512" or base64.b64encode(hashlib.sha512(ham).digest()).decode() != oz:
        raise RuntimeError("%s paketi BOZUK (özet tutmadı)" % ad)
    with tarfile.open(fileobj=io.BytesIO(ham), mode="r:gz") as t:
        for ic, d in parcalar:
            _yaz(hedef / d, t.extractfile(ic).read())


def v86(hedef):
    _npm("v86", V86_SURUM, (("package/build/libv86.js", "libv86.js"), ("package/build/v86.wasm", "v86.wasm"), ("package/LICENSE", "v86-LICENSE.txt")), hedef)
    for ad, (surum, parcalar) in XTERM.items():
        _npm(ad, surum, parcalar, hedef)
    for b, oz in BIOS_OZET.items():
        v = _al(BIOS + b)
        if hashlib.sha256(v).hexdigest() != oz:
            raise RuntimeError("%s BOZUK (özet tutmadı)" % b)
        _yaz(hedef / b, v)
    sayfa = Path(__file__).with_name("linux.html")
    if sayfa.is_file():
        _yaz(hedef / "linux.html", sayfa.read_bytes())
    return V86_SURUM


def _yaz(p, veri):
    y = p.with_name(p.name + ".yeni")
    y.write_bytes(veri)
    os.replace(y, p)


def kur(hedef, takimlar=("sade",), ek=(), yaz=print, dosyalar=()):
    """Her parça geçici adla yazılıp yerine konur: yarıda kalırsa eski kalıp çalışmaya devam eder."""
    hedef = Path(hedef)
    hedef.mkdir(parents=True, exist_ok=True)
    bil = {"v86": v86(hedef), "takim": {}, "tarih": time.strftime("%Y-%m-%d %H:%M")}
    for t in takimlar:
        cek, kok, b = kalip(t, ek, yaz, dosyalar)
        _yaz(hedef / "cekirdek.bin", cek)
        _yaz(hedef / ("kok-%s.bin" % t), kok)
        bil["takim"][t] = b
        yaz("✔ %s: Alpine %s, çekirdek %s, %d paket, %.1f MB" % (t, b["alpine"], b["cekirdek"], len(b["paket"]), b["boyut_mb"]))
    bil["damga"] = hashlib.sha256(b"".join(hashlib.sha256(p.read_bytes()).digest() for p in sorted(hedef.glob("*.bin")) + [hedef / "v86.wasm"])).hexdigest()[:12]
    _yaz(hedef / "kalip.json", json.dumps(bil, ensure_ascii=False, indent=1).encode("utf-8"))
    return bil


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
        sys.exit(2)
    t_ = a[a.index("--takim") + 1].split(",") if "--takim" in a else ["sade"]
    e_ = a[a.index("--paket") + 1].split(",") if "--paket" in a else []
    d_ = [(x.split("=", 1)[0], Path(x.split("=", 1)[1]).read_bytes()) for i_, x in enumerate(a) if i_ and a[i_ - 1] == "--dosya" and "=" in x]
    kur(a[0], t_, e_, yaz=lambda m: print(m, flush=True), dosyalar=d_)
    print("SINIRI: bu yalnız yazı ekranıdır (terminal); masaüstü ve pencere yoktur. İstenen masaüstüyse bu yol yanlıştır.")
    print("Sınamak için: python -m bilgin_ekip.uzman.html denetle %s" % (Path(a[0]) / "linux.html"))
