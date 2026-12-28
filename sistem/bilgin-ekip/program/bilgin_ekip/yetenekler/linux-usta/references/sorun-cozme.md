# Sorun çözme

## Yöntem
Ne değişti? → hata iletisini AYNEN oku → günlük (`journalctl -b -p err`, `dmesg -T | tail -50`, `systemctl --failed`) → tek şeyi değiştir → dene. Tahminle on komut verme; her komutun neyi ayırt ettiğini söyle.

## Açılmıyor
| Belirti | Yol |
|---|---|
| `grub rescue>` | canlı USB → aşağıdaki chroot → `grub-install` + `update-grub` |
| «You are in emergency mode» | çoğu kez fstab: `journalctl -xb`, satıra `nofail` ekle ya da `#` koy, `systemctl daemon-reload`, `exit` |
| Kernel panic … unable to mount root | initramfs bozuk → GRUB'da eski çekirdeği seç → initramfs'i yenile |
| Siyah ekran, giriş yok | Ctrl+Alt+F3 ile metin ekranı; GRUB'da satıra `nomodeset`; ekran kartı sürücüsü |
| Güncellemeden sonra | GRUB → Advanced → eski çekirdek; btrfs / Timeshift görüntüsü |
| Parola unutuldu | GRUB'da `e` → `linux` satırına `init=/bin/bash rw` → `passwd ali` → `sync; reboot -f` |

Canlı USB'den kurtarma (UEFI örneği):
```
sudo mount /dev/KOK /mnt && sudo mount /dev/EFI /mnt/boot/efi
for d in dev dev/pts proc sys run; do sudo mount --rbind /$d /mnt/$d; done
sudo chroot /mnt
grub-install --target=x86_64-efi --efi-directory=/boot/efi && update-grub     # Fedora: dnf reinstall grub2-efi-x64 shim-x64 · Arch: arch-chroot + grub-mkconfig -o /boot/grub/grub.cfg
```
btrfs kökte `-o subvol=@` ekle.

## Yavaş
`htop` (işlemci) · `free -h` (bellek; available) · `iostat -xz 1` / `iotop` (disk; %util) · `vmstat 1` (`wa` yüksek = disk, `si/so` = takas) · `sudo perf top` · `systemd-cgtop`. Yük yüksek ama işlemci boşsa D durumundaki süreçlere bak: `ps -eo state,pid,cmd | grep ^D`.

## Sık hatalar
| İleti | Neden → çözüm |
|---|---|
| command not found | paket yok / PATH → `apt-file search bin/ad`; `echo $PATH` |
| Permission denied | izin, `noexec` bağlama, SELinux → `ls -l`, `namei -l /yol`, `ausearch -m avc -ts recent` |
| bad interpreter: ^M | Windows satır sonu → `sed -i 's/\r$//' x.sh` |
| No space left on device | `df -h` VE `df -i` |
| Address already in use | `ss -tlnp 'sport = :80'` |
| Could not get lock /var/lib/dpkg | başka güncelleme sürüyor; bekle. Kilidi SİLME |
| Temporary failure in name resolution | DNS → `ag.md` |
| Text file busy · Device or resource busy | `fuser -vm /yol`, `lsof +f -- /yol` |
| error while loading shared libraries | `ldd program` → eksik kitaplığın paketi |
| Read-only file system | disk hatası olabilir: `dmesg`; YEDEK AL, sonra `fsck` (bağlı değilken) |
| Too many open files | servis: `LimitNOFILE=65536` |
| ssh: Host key verification failed | makine yeniden kurulduysa `ssh-keygen -R ad`; değilse DUR, sor |

## Donanım
`lspci -nnk` (sürücüsüyle) · `lsusb` · `lshw -short` · `sensors` · eksik firmware: `dmesg | grep -i firmware`. NVIDIA: Ubuntu `ubuntu-drivers install`; Fedora RPM Fusion `akmod-nvidia`; Arch `nvidia-open`; Güvenli Önyüklemede MOK kaydı. Wi-Fi kartı tanınmıyorsa önce firmware paketi.

## Bellek dökümü ve çökme
`coredumpctl list`, `coredumpctl info PID`. Donup kalma: Alt+SysRq+R,E,I,S,U,B (sırayla; `kernel.sysrq=1`).
