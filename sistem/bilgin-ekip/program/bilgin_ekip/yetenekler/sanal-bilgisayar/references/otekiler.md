# VMware, QEMU / KVM, Proxmox, imaj çevirme

## VMware Workstation Pro
Kişisel ve ticari kullanımda ücretsizdir (Broadcom hesabıyla indirilir; hesabı kullanıcı açar). 3B hızlandırması VirtualBox'tan iyidir. `.vmx` ayar dosyası; komut: `vmrun -T ws start x.vmx nogui`. Konuk: `open-vm-tools-desktop`.

## QEMU (Windows)
`winget install -e --id SoftwareFreedomConservancy.QEMU` · hızlandırma Windows'ta `-accel whpx` (Windows Hypervisor Platform açık), Linux'ta `-accel kvm`, yoksa `-accel tcg` (çok yavaş).
```
qemu-img create -f qcow2 disk.qcow2 40G
qemu-system-x86_64 -accel whpx,kernel-irqchip=off -machine q35 -m 4G -smp 4 -drive file=disk.qcow2,if=virtio -cdrom debian.iso -nic user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:2222-:22 -vga virtio
```
Başka mimari (tcg): `qemu-system-aarch64 -M virt -cpu cortex-a72 -bios edk2-aarch64-code.fd …`. Ekransız: `-nographic` (çıkış Ctrl+A X).

## KVM + libvirt (Linux ana makine)
`sudo apt install qemu-system libvirt-daemon-system virtinst virt-manager` → `sudo usermod -aG libvirt $USER`. `virt-install --name d --memory 4096 --vcpus 4 --disk size=40 --cdrom debian.iso --os-variant debian13`. `virsh list --all | start | shutdown | snapshot-create-as d temiz`. Destek var mı: `egrep -c '(vmx|svm)' /proc/cpuinfo`, `kvm-ok`.
Hazır bulut kalıbı + cloud-init: dağıtımın `genericcloud` / `cloudimg` qcow2'si + `user-data` (kullanıcı, SSH anahtarı) → kurucusuz 1 dakikada makine.

## Proxmox VE
Ayrı bir bilgisayarı tümüyle sanallaştırma sunucusu yapar (Debian tabanlı; kurulunca DİSK SİLİNİR). Tarayıcıdan `https://adres:8006`. VM + LXC konteyner, yedek, küme. Depo: aboneliksiz için `pve-no-subscription`.

## Biçim çevirme
`qemu-img convert -p -O vhdx -o subformat=dynamic a.vdi b.vhdx` · tür adları: `raw qcow2 vdi vmdk vhdx vpc(=vhd)` · bilgi `qemu-img info a`. Taşınan makine açılmazsa: denetleyici türü (SATA/virtio) ve EFI/BIOS aynı olmalı; Linux'ta initramfs'e `virtio_blk / hv_storvsc / ahci` girmeli.

## Vagrant / Multipass
`multipass launch --name d -c 2 -m 4G -d 20G lts` (Ubuntu, Hyper-V/VirtualBox üstünde tek komut). Vagrant: `Vagrantfile` ile yinelenebilir makine.

## Konteyner mi, sanal makine mi
Aynı çekirdek yeterse konteyner (Docker / Podman: saniyede açılır); çekirdek denemesi, masaüstü, güçlü yalıtım gerekirse sanal makine.
