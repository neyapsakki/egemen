# VirtualBox

Kılavuzun tamamı çevrimdışı: `bilgin_belge_ara` «VBoxManage createvm», «NAT port forwarding», «Guest Additions Linux».

## Kur
Resmî yer yalnız https://www.virtualbox.org / https://download.virtualbox.org. Son sürüm: `https://download.virtualbox.org/virtualbox/LATEST.TXT`; aynı klasörde `SHA256SUMS`. winget: `winget install -e --id Oracle.VirtualBox`. Kurulum sırasında ağ birkaç saniye kopar. Extension Pack ayrı lisanslıdır (iş yerinde ücretli); USB 3 ve paylaşım için GEREKMEZ.

## Komutla makine
```
$vb='C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'; $ad='Linux'
& $vb createvm --name $ad --ostype Debian_64 --register --basefolder E:\SanalPC
& $vb modifyvm $ad --memory 4096 --cpus 4 --vram 128 --graphicscontroller vmsvga --firmware efi --nic1 nat --natpf1 'ssh,tcp,127.0.0.1,2222,,22' --clipboard-mode bidirectional --audio-enabled on
& $vb createmedium disk --filename "E:\SanalPC\$ad\$ad.vdi" --size 61440
& $vb storagectl $ad --name SATA --add sata --controller IntelAhci --portcount 2
& $vb storageattach $ad --storagectl SATA --port 0 --device 0 --type hdd --medium "E:\SanalPC\$ad\$ad.vdi"
& $vb storageattach $ad --storagectl SATA --port 1 --device 0 --type dvddrive --medium E:\kaliplar\debian.iso
& $vb startvm $ad
```
`--ostype` listesi: `VBoxManage list ostypes`. Kendiliğinden kurulum: `VBoxManage unattended install` (Ubuntu / Debian / Fedora; parolayı kullanıcı girmeli, betiğe YAZMA → `--user-password-file`).

## Ağ
NAT (varsayılan; dışarı çıkar, dışarıdan girilmez; kapı yönlendirme ile girilir) · Köprü (`--nic1 bridged --bridgeadapter1 "…"`: evde ayrı cihaz gibi) · Yalnız ana makine (`hostonlynet`). `ssh -p 2222 ali@127.0.0.1`.

## Konuk eklentileri (ekran boyu, pano, ortak klasör)
Debian: `sudo apt install build-essential dkms linux-headers-$(uname -r)` → menü **Aygıtlar → Konuk eklentileri CD kalıbını yerleştir** → `sudo sh /media/cdrom0/VBoxLinuxAdditions.run` → yeniden başlat. Ubuntu/Fedora/Arch'ta depoda: `virtualbox-guest-x11` / `virtualbox-guest-additions` / `virtualbox-guest-utils`.
Ortak klasör: `VBoxManage sharedfolder add Linux --name ortak --hostpath E:\ortak --automount` → konukta `sudo usermod -aG vboxsf $USER`, oturumu kapat aç → `/media/sf_ortak`.

## Anlık görüntü
`VBoxManage snapshot Linux take "temiz kurulum"` · `… restore "temiz kurulum"` (kapalıyken) · dışa: `VBoxManage export Linux -o linux.ova`. Disk büyüt: `VBoxManage modifymedium disk x.vdi --resize 102400` → konukta `growpart` + `resize2fs`.

## Sorun
| Belirti | Çözüm |
|---|---|
| VERR_NEM_VM_CREATE_FAILED / kaplumbağa simgesi | Hyper-V / WSL / Çekirdek yalıtımı açık. Yavaş ama çalışır. Kapatmak WSL'i ve güvenliği etkiler: sormadan kapatma |
| VT-x is disabled | BIOS'ta aç |
| Siyah ekran | VMSVGA + 128 MB; «3B hızlandırma»yı kapat; EFI ↔ BIOS değiştir |
| Kurucudan sonra yine kurucu açılıyor | ISO'yu çıkar: `storageattach … --medium emptydrive` |
| Klavye / fare içeride kaldı | sağ Ctrl |
| Kernel driver not installed | VirtualBox'ı onar, yeniden başlat |
