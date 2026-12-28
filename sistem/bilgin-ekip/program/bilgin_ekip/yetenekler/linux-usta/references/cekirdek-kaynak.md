# Kaynak kod: nerede, nasıl indirilir, nasıl derlenir

## Kaynak nerede
| Ne | Resmî yer |
|---|---|
| Çekirdek | https://kernel.org (tar + imza) · git: `https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git` (geliştirme), `…/stable/linux.git` (kararlı) |
| Çekirdek belgeleri / koda bakma | https://docs.kernel.org · https://elixir.bootlin.com |
| GNU (bash, coreutils, gcc, glibc) | https://ftp.gnu.org/gnu/ · yansı: https://ftpmirror.gnu.org |
| Alpine kalıp / paket tarifi | https://dl-cdn.alpinelinux.org · https://gitlab.alpinelinux.org/alpine/aports |
| Debian | https://cdimage.debian.org · kaynak: https://sources.debian.org |
| Arch | https://geo.mirror.pkgbuild.com/iso/latest/ · tarif: https://gitlab.archlinux.org/archlinux/packaging |
| Fedora / Ubuntu | https://dl.fedoraproject.org · https://releases.ubuntu.com |
| systemd, Mesa, Wayland | https://github.com/systemd/systemd · https://gitlab.freedesktop.org |
| busybox, musl | https://busybox.net · https://musl.libc.org |

Kalıp (ISO) indirmek için `python -m bilgin_ekip.uzman.iso indir debian HEDEF`: güncel sürümü bulur, SHA256 denetler. **Üçüncü taraf indirme sitesi kullanma.**

## Bir programın dağıtımdaki kaynağı
Debian/Ubuntu: deb-src açık olmalı (`Types: deb deb-src`) → `apt source bash` → `sudo apt build-dep bash` → `dpkg-buildpackage -us -uc -b`. Fedora: `dnf download --source bash`, `rpmbuild --rebuild`. Arch: `pkgctl repo clone bash` → `makepkg -s`. Alpine: aports + `abuild -r`.

## İmza ve özet
`sha256sum -c SHA256SUMS --ignore-missing` dosyanın bozulmadığını gösterir; listenin KENDİSİNİN gerçek olduğunu imza gösterir: `gpg --verify SHA256SUMS.sign SHA256SUMS`. Çekirdek (imza AÇILMIŞ tar içindir):
```
gpg --locate-keys torvalds@kernel.org gregkh@kernel.org
xz -cd linux-X.Y.Z.tar.xz | gpg --verify linux-X.Y.Z.tar.sign -
```
Windows: `Get-FileHash dosya.iso -Algorithm SHA256`.

## Çekirdek derleme (sanal bilgisayarda dene; 25–40 GB yer)
Gerekenler — Debian: `sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev dwarves cpio rsync python3 debhelper`; Fedora: `sudo dnf install gcc make bc bison flex openssl-devel elfutils-libelf-devel ncurses-devel dwarves perl`; Arch: `sudo pacman -S base-devel bc cpio pahole`.
```
cd linux-X.Y.Z
cp /boot/config-$(uname -r) .config        # Arch / konteyner: zcat /proc/config.gz > .config
make olddefconfig                           # yeni sorulara varsayılan
make localmodconfig                         # (isteğe bağlı) yalnız şu an kullanılan parçalar: çok hızlanır
make menuconfig                             # ara: /
scripts/config --set-str LOCALVERSION "-benim"
make -j$(nproc) 2>&1 | tee derleme.log
make -j$(nproc) bindeb-pkg                  # Debian: .deb çıkar → sudo apt install ../linux-image-*.deb
# ya da elle: sudo make modules_install install   (ESKİ çekirdeği silme; GRUB'da seçilebilir kalsın)
```
Debian/Ubuntu ayarında imza anahtarı hatası: `scripts/config --set-str SYSTEM_TRUSTED_KEYS "" --set-str SYSTEM_REVOCATION_KEYS ""`. Güvenli Önyükleme açıksa imzasız çekirdek açılmaz (`mokutil --sb-state`). Hızlı deneme: `qemu-system-x86_64 -kernel arch/x86/boot/bzImage -initrd kok.cpio.gz -append "console=ttyS0" -nographic -m 1G`.

## Kendi çekirdek modülün
`merhaba.c`:
```
#include <linux/module.h>
#include <linux/init.h>
static int __init gir(void) { pr_info("merhaba: yuklendi\n"); return 0; }
static void __exit cik(void) { pr_info("merhaba: kaldirildi\n"); }
module_init(gir); module_exit(cik);
MODULE_LICENSE("GPL"); MODULE_DESCRIPTION("ornek");
```
`Makefile` (girinti SEKME): 
```
obj-m := merhaba.o
all:
	$(MAKE) -C /lib/modules/$(shell uname -r)/build M=$(CURDIR) modules
clean:
	$(MAKE) -C /lib/modules/$(shell uname -r)/build M=$(CURDIR) clean
```
`sudo apt install linux-headers-$(uname -r)` → `make` → `sudo insmod merhaba.ko` → `dmesg | tail` → `sudo rmmod merhaba`. Çekirdek güncellenince yeniden derlensin: DKMS. Hatalı modül makineyi kilitler: SANAL BİLGİSAYARDA dene. Ayrıntı araçları: `modinfo`, `ftrace`, `bpftrace`, `perf`.

## Yama
Al: `git format-patch -1`, uygula: `patch -p1 --dry-run < x.patch` → `patch -p1 < x.patch` / `git am`. Çekirdeğe gönderme: `scripts/checkpatch.pl`, `scripts/get_maintainer.pl`, e-posta (`git send-email`).

## Genel program derleme
Önce README / INSTALL. autotools: `./configure --prefix=/usr/local && make -j$(nproc) && sudo make install` (git'ten geldiyse önce `autoreconf -fi`); CMake: `cmake -B b -DCMAKE_BUILD_TYPE=Release && cmake --build b -j && sudo cmake --install b`; Meson: `meson setup b && ninja -C b`; Rust: `cargo build --release`; Go: `go build ./...`. Eksik başlık dosyası («foo.h: No such file») → `apt-file search foo.h` → `libfoo-dev` (Fedora `foo-devel`). «cannot open shared object file» → `ldd program`, `sudo ldconfig`, `/etc/ld.so.conf.d/`. Kaldırılabilir olsun: `make install DESTDIR=/tmp/p` ile paketle ya da `/opt/ad` öneki.

Hata ayıklama: `gcc -g -O0 -fsanitize=address,undefined`, `gdb ./p`, `coredumpctl gdb`, `valgrind`, `strace -f -o iz.txt ./p`.
