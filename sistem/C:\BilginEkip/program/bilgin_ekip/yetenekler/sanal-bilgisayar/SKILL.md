---
name: sanal-bilgisayar
description: Windows'ta Linux (ya da başka sistem) kurma — WSL2, Hyper-V, VirtualBox, VMware, QEMU; ISO bulup doğrulama, sanal makine açma, kurulum adımları, ağ, paylaşım, anlık görüntü, çift açılış.
tetik: virtual ?box|hyper-?v|vmware|\bqemu\b|\bkvm\b|proxmox|\bwsl\b|sanal (makine|bilgisayar|sunucu)|\biso\b|linux.{0,30}(kur|yükle)|(kur|yükle).{0,30}linux|çift açılış|dual ?boot
oncelik: 65
---
# Sanal bilgisayar ve Linux kurma

## 1. Yolu seç
| İhtiyaç | Yol | Dosya |
|---|---|---|
| Hiç kurmadan denemek | Bilgin Depo → Linux sayfası | — |
| Linux komutları, programlama, sunucu yazılımı, ekran kartı (CUDA) | **WSL2** — en hafif, 5 dk | `references/wsl.md` |
| Tam ayrı bilgisayar, sunucu denemesi, Windows'un kendi aracı | **Hyper-V** (Pro / Enterprise) | `references/hyperv.md` |
| Masaüstü Linux'u pencerede kullanmak, USB, en kolay ekran | **VirtualBox** (Home'da da) | `references/virtualbox.md` |
| VMware, QEMU/KVM, Proxmox, Linux'ta sanallaştırma, imaj çevirme | — | `references/otekiler.md` |
| Gerçek donanıma kurma, yanına kurma | çift açılış | `references/gercek-kurulum.md` |
Söylenmediyse: masaüstü görmek istiyorsa VirtualBox, komut satırı yeterse WSL2.

Hyper-V / WSL açıkken VirtualBox çalışır ama YAVAŞLAR (pencerede kaplumbağa simgesi). İkisini birden önerme; hangisi zaten kuruluysa onu kullan.

## 2. Önce bak (salt okunur, yönetici istemez)
```
$o=Get-CimInstance Win32_OperatingSystem; $c=Get-CimInstance Win32_ComputerSystem; $p=Get-CimInstance Win32_Processor
"$($o.Caption) $($o.Version) | $([math]::Round($c.TotalPhysicalMemory/1GB)) GB bellek | $($p.Name) | $($p.NumberOfLogicalProcessors) iş parçacığı | hipervizör açık: $($c.HypervisorPresent) | BIOS sanallaştırma: $($p.VirtualizationFirmwareEnabled)"
Get-PSDrive -PSProvider FileSystem | ft Name,@{n='Boş GB';e={[int]($_.Free/1GB)}}
wsl --status; Test-Path 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
```
`HypervisorPresent=True` ise sanallaştırma zaten açıktır (o durumda VirtualizationFirmwareEnabled False görünebilir, sorun değil). İkisi de False → BIOS'ta Intel VT-x / AMD SVM açılmalı.

## 3. Kalıbı (ISO) indir + doğrula
`python -m bilgin_ekip.uzman.iso liste` → `… indir debian E:\kaliplar`. Yalnız resmî adres, SHA256 denetimli, kesilirse sürer. Sürümü ezberden yazma, araç güncelini bulur.

## 4. Kur
**Yönetici isteyen işi sen çalıştırma.** Tek bir `.cmd` hazırla (kendini yönetici olarak yeniden başlatır, ne yapacağını ekrana yazar, sonunda pencere açık kalır, Esc istemez); kullanıcı çift tıklar. Kalıp: `scripts/hyperv-linux.ps1`, `scripts/virtualbox-linux.ps1`, `scripts/wsl-linux.ps1` + `scripts/calistir.cmd`. Bunları oku, üstteki ayarları işe göre doldur, `bilgin_denetle` ile sözdizimini sına.
Var olan sanal makine / dağıtımın aynı adlısı varsa ÜSTÜNE YAZMA, dur.

Kaynak: konuk belleği toplamın en çok yarısı; bu bilgisayarda yapay zekâ modeli çalışıyorsa 4–8 GB'ı geçme. Disk büyüyen türde (dinamik), 40 GB+. Yazılım NVMe'de değilse kurulum yavaşlar.

## 5. Kurucu ekranlarını anlat
Her ekran için: **görünen başlık → seçilecek → sonraki**. Dil Türkçe, klavye Türkçe Q, saat Europe/Istanbul, disk «tamamını kullan» (sanal diskte güvenli; GERÇEK bilgisayarda DEĞİL — önce sor), kullanıcı adı küçük İngilizce harf, SSH sunucusu işaretli. Parolayı kullanıcı kendi yazar; sen parola belirleme / kaydetme.

## 6. İlk işler (kurulum bitince)
Güncelle → konuk eklentileri (ekran, pano, saat) → SSH ile bağlan → **anlık görüntü «temiz kurulum»**. Bozulursa dakikada geri dönülür; denemeye bununla başlat.

## 7. Doğrula
Makine listede ve çalışıyor (`Get-VM`, `VBoxManage list runningvms`, `wsl -l -v`), adres alıyor, dışarı çıkıyor (`ping -c2 1.1.1.1`, `getent hosts kernel.org`), yeniden başlatınca açılıyor. Göremediğin adımı «yapıldı» diye yazma.

Linux'un içi için: `linux-usta`.
