# WSL2

## Kur
Yönetici PowerShell: `wsl --install -d Debian` → yeniden başlat → ilk açılışta kullanıcı adı + parola (yazarken görünmez; normaldir). Liste: `wsl --list --online`. Güncelle: `wsl --update`. Durum: `wsl -l -v`.
Hata 0x80370102 / HCS_E_HYPERV_NOT_INSTALLED → BIOS sanallaştırma ya da `wsl --install --no-distribution` sonrası yeniden başlatma. 0x800701bc → `wsl --update`.

## Gündelik
`wsl` gir · `wsl -d Debian -- komut` · `wsl --shutdown` (hepsini kapat) · `wsl -t Debian` · `wsl --set-default Debian` · root: `wsl -d Debian -u root` (parola unutulunca `passwd ali`).
Dosyalar: Linux'tan Windows `/mnt/c/…`; Windows'tan Linux `\\wsl.localhost\Debian\home\ali`. **Projeleri Linux tarafında (`~`) tut**: `/mnt` üzerinden 5–10 kat yavaş. Windows programı: `explorer.exe .`. Çizimli Linux programları doğrudan açılır (WSLg).

## Ayarlar
Linux içinde `/etc/wsl.conf` (sonra `wsl --shutdown`):
```
[boot]
systemd=true
[user]
default=ali
[automount]
enabled=true
[interop]
appendWindowsPath=false
```
Windows'ta `%UserProfile%\.wslconfig` (bütün dağıtımlar):
```
[wsl2]
memory=6GB
processors=4
swap=4GB
networkingMode=mirrored
[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
```
`mirrored`: Linux'taki kapıya `localhost`tan ve ağdan erişilir (Windows 11 22H2+). NAT kipinde dış cihaz için `netsh interface portproxy` gerekir.
**Ajan / güvenilmez iş için yalıtılmış dağıtım:** `[automount] enabled=false` + `[interop] enabled=false, appendWindowsPath=false` → Windows dosyalarını göremez.

## Yedek, taşıma, temiz kopya
`wsl --export Debian E:\yedek\debian.tar` (ya da `--vhd`) · `wsl --import Deneme E:\wsl\deneme E:\yedek\debian.tar` · başka diske: `wsl --manage Debian --move E:\wsl\debian` · sil: `wsl --unregister Deneme` (**içindeki HER ŞEY gider**; önce export).
Kendi kökün: `alpine-minirootfs` ya da debootstrap çıktısı `--import` edilir.

## Ekran kartı (CUDA)
Windows'taki NVIDIA sürücüsü yeter; WSL içine NVIDIA Linux SÜRÜCÜSÜ KURMA (bozar). `nvidia-smi` WSL'de çalışmalı. CUDA araç takımı gerekirse `wsl-ubuntu` deposundan (sürücüsüz). Kart belleği Windows'la ortaktır: yapay zekâ modeli yüklüyse boş yer azdır.

## Docker
WSL içinde (systemd açık) doğrudan Docker Engine kurulabilir; Docker Desktop şart değil.

## Sorun
İnternet yok: `wsl --shutdown`; VPN varsa `networkingMode=mirrored` + `dnsTunneling=true`. Disk şişti: `sparseVhd` ya da `wsl --shutdown` → `Optimize-VHD` / diskpart `compact vdisk`. Saat kaydı: `wsl --shutdown`. `vmmemWSL` çok bellek: `.wslconfig` memory.
