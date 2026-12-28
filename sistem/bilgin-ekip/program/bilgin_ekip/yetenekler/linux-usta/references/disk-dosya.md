# Disk ve dosya sistemi

## Önce bak
`lsblk -f` (disk, bölüm, tür, UUID, bağlı yer) · `df -hT` · `df -i` (inode) · `sudo fdisk -l` · `sudo smartctl -a /dev/sda` (sağlık) · `findmnt` · `du -xh --max-depth=1 / | sort -h` · `ncdu -x /`.
Ad: SATA/USB `sda`, NVMe `nvme0n1` (bölümü `nvme0n1p1`), sanal `vda`. Aygıt adı açılışta DEĞİŞEBİLİR; ayara UUID yaz.

## Yeni disk (veri SİLİNİR; aygıt adını iki kez doğrula)
```
sudo parted -s /dev/sdX mklabel gpt mkpart veri 1MiB 100%
sudo mkfs.ext4 -L veri /dev/sdX1
sudo mkdir -p /mnt/veri
echo "UUID=$(sudo blkid -s UUID -o value /dev/sdX1) /mnt/veri ext4 defaults,nofail 0 2" | sudo tee -a /etc/fstab
sudo systemctl daemon-reload && sudo mount -a && findmnt /mnt/veri
```
`nofail`: disk takılı değilken açılış takılmasın. fstab hatası bilgisayarı açtırmaz: kaydetmeden önce `sudo findmnt --verify`.

## Seçim
ext4 (genel, sağlam) · xfs (büyük dosya, sunucu; KÜÇÜLTÜLEMEZ) · btrfs (anlık görüntü, sıkıştırma, özet denetimi) · zfs (en güçlü veri bütünlüğü, çok bellek) · f2fs (kart) · exfat (Windows + kamera ile ortak) · ntfs3 (Windows diski) · tmpfs (bellek) · squashfs (salt okunur, sıkıştırılmış; canlı ISO).

## Büyüt / küçült
Bölüm: `growpart /dev/sda 2` → ext4 `resize2fs /dev/sda2`, xfs `xfs_growfs /yol`, btrfs `btrfs filesystem resize max /yol`. Küçültme (ext4): bağlı değilken `e2fsck -f` → `resize2fs /dev/X 40G` → sonra bölüm; önce YEDEK.

## LVM
`pvcreate /dev/sdb` → `vgcreate vg0 /dev/sdb` → `lvcreate -L 50G -n veri vg0` → `mkfs.ext4 /dev/vg0/veri`. Büyüt: `lvextend -r -L +20G vg0/veri`. Anlık görüntü: `lvcreate -s -L 5G -n anlik vg0/veri`.

## RAID (mdadm)
`mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/sdb /dev/sdc` · durum `cat /proc/mdstat` · kaydet `mdadm --detail --scan >> /etc/mdadm/mdadm.conf`. RAID YEDEK DEĞİLDİR.

## btrfs
Alt birim `btrfs subvolume create /mnt/@home` · anlık `btrfs subvolume snapshot -r / /.anlik/2026-01-01` · geri dön: bozuk alt birimin adını değiştir, görüntüden yazılabilir kopya al · `compress=zstd:3` · denetim `btrfs scrub start /` · yer `btrfs filesystem usage /`. RAID5/6'sı güvenilir sayılmaz.

## Şifreleme (LUKS)
`cryptsetup luksFormat /dev/sdX1` (SİLER) → `cryptsetup open /dev/sdX1 gizli` → `mkfs.ext4 /dev/mapper/gizli`. Başlık yedeği: `cryptsetup luksHeaderBackup`. Parola unutulursa kurtarma YOKTUR.

## Takas
`fallocate -l 4G /takas && chmod 600 /takas && mkswap /takas && swapon /takas` + fstab `/takas none swap sw 0 0`. (btrfs: `btrfs filesystem mkswapfile --size 4g /takas`). Bellekte sıkıştırma: zram.

## Yedek
`rsync -aHAX --delete --info=progress2 /kaynak/ /hedef/` (sonda `/` = içindekiler; önce `-n` ile dene) · sürümlü ve şifreli: `restic -r /yedek backup /home` / `borg` · disk görüntüsü: `dd if=/dev/sda of=disk.img bs=4M status=progress conv=fsync` (`if` kaynak, `of` hedef: ters yazılırsa veri gider) · 3-2-1: 3 kopya, 2 ortam, 1 dışarıda. **Geri yüklemeyi dene**; denenmemiş yedek yedek değildir.

## Disk dolu ama dosya yok
Silinmiş ama açık dosya: `sudo lsof +L1` → servisi yeniden başlat. inode bitmiş: `df -i`. Günlük: `journalctl --vacuum-size=200M`. Paket önbelleği: `apt clean` / `dnf clean all` / `paccache -r`. Docker: `docker system df`. ext4 %5 ayrılmış: `tune2fs -m 1 /dev/X`.

## Bağ ve arama
Sembolik `ln -s hedef ad`, sabit `ln`. `find /yol -type f -size +500M -mtime -7` · silmeden önce `-delete` yerine önce `-print`. Bozuk dosya sistemi: BAĞLI DEĞİLKEN `fsck -n` (bak) → `fsck -y`.
