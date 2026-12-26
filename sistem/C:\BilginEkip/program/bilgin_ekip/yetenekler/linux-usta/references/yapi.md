# Linux'un yapısı

## Katmanlar
Donanım → **çekirdek** (süreç, bellek, dosya sistemi, ağ, sürücü) → sistem çağrıları (`open read write fork execve mmap socket ioctl…`) → **libc** (glibc; Alpine'de musl) → kabuk, servisler, masaüstü. «Linux» yalnız çekirdektir; üstündeki programların çoğu GNU ve başka projelerdendir; hepsini paketleyene **dağıtım** denir. `strace -f program` sistem çağrılarını, `ltrace` kitaplık çağrılarını gösterir.

## Açılış
UEFI (ya da BIOS) → önyükleyici (GRUB, systemd-boot, Limine) → çekirdek (`/boot/vmlinuz-*`) + **initramfs** (geçici kök: disk sürücüsü, şifre sorma, LVM) → gerçek kök bağlanır (`root=UUID=…`) → PID 1 `/sbin/init` (çoğunda systemd; Alpine: OpenRC, Void: runit) → hedefler (`multi-user.target`, `graphical.target`) → giriş ekranı.
Bak: `cat /proc/cmdline`, `systemd-analyze blame`, `lsinitramfs` (Debian) / `lsinitcpio` (Arch) / `lsinitrd` (Fedora). initramfs yenile: `update-initramfs -u` / `mkinitcpio -P` / `dracut -f`.

## Klasörler
`/etc` ayarlar · `/usr/bin` programlar (`/bin` buna bağdır) · `/usr/lib` kitaplık · `/var` değişen veri (`/var/log`, `/var/lib`) · `/home` kullanıcılar · `/root` · `/boot` · `/opt` elle kurulan · `/usr/local` kendi derlediğin · `/tmp` geçici · `/run` çalışma anı · `/dev` aygıtlar · `/proc` `/sys` çekirdeğin canlı bilgisi (diskte yoktur) · `/mnt` `/media` bağlama. Kullanıcı ayarı: `~/.config`, verisi `~/.local/share`.
Her şey dosyadır: `/dev/sda` disk, `/dev/ttyS0` seri kapı, `/dev/null`, `/proc/PID/fd/`.

## Süreç
Her sürecin PID, üst süreç (PPID), kullanıcı, önceliği (nice −20…19) vardır. `fork`+`execve` ile doğar. Durumlar: R çalışıyor, S uyuyor, D disk bekliyor (öldürülemez), Z zombi (üstü toplamamış), T durmuş. İşaretler: TERM(15) kibar, KILL(9) zorla, HUP(1) ayarı yeniden oku, INT(2) Ctrl+C, STOP/CONT.
Yük (`uptime`): çalışan + D durumundaki süreç ortalaması; çekirdek sayısıyla kıyaslanır. Bellek: `free -h`da **available**'a bak; `buff/cache` boş sayılır. Bitince OOM öldürücü çalışır (`dmesg | grep -i oom`).

## İzin
`-rwxr-x---` = tür, sahip, grup, herkes. r=4 w=2 x=1 → `750`. Klasörde x = içine girebilme. Özel: setuid (`4755`, sahibinin yetkisiyle çalışır), setgid (klasörde yeni dosya grubu alır), sticky (`/tmp`). ACL: `setfacl -m u:ali:rw d`, `getfacl`. Yetenekler: `getcap`, `setcap cap_net_bind_service=+ep prog` (root olmadan 80. kapı). Zorunlu denetim: SELinux (Fedora/RHEL: `getenforce`, `ausearch -m avc`), AppArmor (Ubuntu/Debian: `aa-status`).

## Konteynerin özü
Konteyner = sıradan süreç + **namespace** (ayrı görünüm: pid, mount, net, uts, ipc, user, cgroup) + **cgroup v2** (sınır: bellek, işlemci) + ayrı kök klasör + overlayfs. Elle: `sudo unshare --mount --uts --ipc --net --pid --fork --mount-proc chroot kok /bin/sh`. Sınır: `/sys/fs/cgroup/deneme/memory.max`a yaz, PID'i `cgroup.procs`a ekle. Çekirdek ORTAKTIR; sanal bilgisayarda ise ayrı çekirdek vardır.

## Masaüstü katmanları
Çekirdek DRM/KMS + Mesa → görüntü sunucusu **Wayland** (eskisi X11; X programları XWayland ile) → bileştirici/pencere yöneticisi (Mutter, KWin, Sway) → masaüstü (GNOME, KDE Plasma, XFCE) → giriş yöneticisi (GDM, SDDM, LightDM). Ses: PipeWire. Ağ: NetworkManager. `echo $XDG_SESSION_TYPE`.

## Akış ve boru
0 girdi, 1 çıktı, 2 hata. `>` yaz, `>>` ekle, `2>&1` hatayı çıktıya kat (SIRASI önemli: `>d 2>&1`), `|` boru, `<(komut)`. Çıkış kodu `$?`: 0 başarı, 126 çalıştırılamaz, 127 komut yok, 137 = öldürüldü (128+9).
