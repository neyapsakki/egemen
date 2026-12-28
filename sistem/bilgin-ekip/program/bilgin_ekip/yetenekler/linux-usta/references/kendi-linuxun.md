# Kendi Linux'unu yapma (kolaydan zora)

## 1. En küçük çalışan Linux: çekirdek + busybox (yarım saat)
Linux içinde (WSL olur):
```
mkdir -p kok/{bin,proc,sys,dev,etc} && cp "$(command -v busybox)" kok/bin/       # busybox-static paketi
cat > kok/init <<'S'
#!/bin/busybox sh
/bin/busybox --install -s /bin
mount -t proc proc /proc; mount -t sysfs sys /sys; mount -t devtmpfs dev /dev
echo "Benim Linux'um"; exec setsid cttyhack sh
S
chmod +x kok/init && (cd kok && find . | cpio -o -H newc | gzip) > kok.cpio.gz
qemu-system-x86_64 -kernel /boot/vmlinuz-$(uname -r) -initrd kok.cpio.gz -append "console=ttyS0 quiet" -nographic -m 512M     # çıkış: Ctrl+A, X
```
Öğrettiği: PID 1 = `/init`. Biterse çekirdek «panic: Attempted to kill init» der.

## 2. Alpine kalıbı (Python ile, Linux GEREKMEZ)
`python -m bilgin_ekip.uzman.tarayici_linux HEDEF --paket …` çekirdek + kök üretir; tarayıcıda da QEMU'da da açılır (32 bit): `qemu-system-i386 -kernel cekirdek.bin -initrd kok-sade.bin -append "console=ttyS0" -nographic -m 512`.

## 3. Debian / Ubuntu tabanlı sistem
`sudo debootstrap --variant=minbase stable kok https://deb.debian.org/debian` → `sudo systemd-nspawn -D kok` (ya da chroot) → paket, kullanıcı, servis ekle. Disk kalıbı ve ISO için: `mkosi` (ayar dosyasından imzalı imaj), `live-build` (Debian canlı ISO: `lb config --debian-installer live && sudo lb build`). Konteynere: `tar -C kok -c . | docker import - benim:1`; WSL'e: `tar -C kok -czf kok.tar.gz .` → `wsl --import Benim E:\wsl\benim kok.tar.gz`.

## 4. Arch tabanlı canlı ISO
`archiso`: `cp -r /usr/share/archiso/configs/releng profil` → `profil/packages.x86_64`e paket, `profil/airootfs/` içine dosya → `sudo mkarchiso -v -w /tmp/is -o cikti profil`.

## 5. Gömülü / özel: Buildroot
`git clone https://gitlab.com/buildroot.org/buildroot.git` → `make qemu_x86_64_defconfig` → `make menuconfig` → `make` (30–90 dk) → `output/images/`. Kendi dosyaların: `BR2_ROOTFS_OVERLAY`. Büyük ürün ailesi: Yocto.

## 6. Her şeyi elle: Linux From Scratch
https://www.linuxfromscratch.org — çapraz derleyici → geçici araçlar → chroot → bütün paketler → çekirdek → GRUB. 2–5 gün; Linux'u en derinden öğreten yol. Sanal bilgisayarda, her bölüm sonunda anlık görüntü al.

## ISO'yu açılır yapma
GRUB: `mkdir -p iso/boot/grub; cp vmlinuz kok.cpio.gz iso/boot/` + `iso/boot/grub/grub.cfg`:
```
set timeout=3
menuentry "Benim Linux" { linux /boot/vmlinuz quiet; initrd /boot/kok.cpio.gz }
```
`grub-mkrescue -o benim.iso iso` (paketler: `grub-pc-bin grub-efi-amd64-bin xorriso mtools`). Dene: `qemu-system-x86_64 -cdrom benim.iso -m 1G`. USB'ye: Ventoy (ISO'yu kopyala yeter), Rufus (Windows), `dd if=benim.iso of=/dev/sdX bs=4M conv=fsync` (aygıtı `lsblk` ile doğrula).

## Dağıtım gibi olması için
Paket yöneticisi (hazır depo kullan), güncelleme yolu, `/etc/os-release` (ad + sürüm), kullanıcı oluşturma, kurucu (Calamares), imza. Marka: Debian / Ubuntu adını ve logosunu taşıma.
