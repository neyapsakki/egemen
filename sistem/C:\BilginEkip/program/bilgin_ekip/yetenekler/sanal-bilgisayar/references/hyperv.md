# Hyper-V (Windows 10/11 Pro, Enterprise, Education; Home'da yok)

## Aç (yönetici, yeniden başlatma ister)
`Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All -NoRestart` → yeniden başlat → `Get-VM` hata vermiyorsa hazır. Yöneticiliksiz kullanım: kullanıcıyı «Hyper-V Administrators» grubuna ekle (S-1-5-32-578).

## Linux makinesi (2. kuşak, UEFI)
```
$ad='Linux'; $kok="E:\SanalPC\$ad"
New-VM -Name $ad -Generation 2 -MemoryStartupBytes 4GB -NewVHDPath "$kok\disk.vhdx" -NewVHDSizeBytes 60GB -Path 'E:\SanalPC' -SwitchName 'Default Switch'
Set-VM -Name $ad -ProcessorCount 4 -DynamicMemory -MemoryMinimumBytes 1GB -MemoryMaximumBytes 6GB -CheckpointType Standard -AutomaticCheckpointsEnabled $false
Add-VMDvdDrive -VMName $ad -Path 'E:\kaliplar\debian.iso'
Set-VMFirmware -VMName $ad -SecureBootTemplate MicrosoftUEFICertificateAuthority -FirstBootDevice (Get-VMDvdDrive -VMName $ad)
Start-VM $ad; vmconnect.exe localhost $ad
```
**En sık tuzak:** Güvenli Önyükleme şablonu «Microsoft Windows» kalırsa Linux ISO'su açılmaz. İmzasız önyükleyicisi olanlarda (Arch, Alpine, NixOS, kendi ISO'n) tümden kapat: `Set-VMFirmware -VMName $ad -EnableSecureBoot Off`.
Bittikten sonra ISO'yu çıkar: `Get-VMDvdDrive -VMName $ad | Set-VMDvdDrive -Path $null`.

## Ağ
**Default Switch**: hazır, NAT, adres her açılışta DEĞİŞİR. Ev ağından erişilecekse dış anahtar: `New-VMSwitch -Name Dis -NetAdapterName 'Ethernet' -AllowManagementOS $true` (bağlantı birkaç saniye kopar; Wi-Fi'de sorun çıkarabilir). Sabit adresli iç ağ: `New-VMSwitch -Name Ic -SwitchType Internal` → `New-NetIPAddress -IPAddress 172.30.0.1 -PrefixLength 24 -InterfaceAlias 'vEthernet (Ic)'` → `New-NetNat -Name IcNat -InternalIPInterfaceAddressPrefix 172.30.0.0/24` (DHCP yoktur: konukta elle adres).
Konuğun adresi: `(Get-VMNetworkAdapter -VMName Linux).IPAddresses`.

## Konuk içinde
Debian/Ubuntu: `sudo apt install linux-cloud-tools-virtual` (Ubuntu) / `hyperv-daemons` (Debian); Arch `hyperv`; Fedora `hyperv-daemons`. Ekran boyu: `Set-VMVideo -VMName Linux -ResolutionType Single -HorizontalResolution 1920 -VerticalResolution 1080` ya da konukta GRUB'a `video=hyperv_fb:1920x1080`. Pano / ses için gelişmiş oturum: konukta xrdp + `Set-VM -VMName Linux -EnhancedSessionTransportType HvSocket`. Kolayı: SSH + `ssh -X` ya da RDP.

## Anlık görüntü
`Checkpoint-VM -Name Linux -SnapshotName 'temiz kurulum'` · `Get-VMCheckpoint Linux` · `Restore-VMCheckpoint -VMName Linux -Name 'temiz kurulum' -Confirm:$false` · kopya: `Export-VM`. Görüntü yedek değildir.

## İç içe sanallaştırma
Makine KAPALIYKEN `Set-VMProcessor -VMName Linux -ExposeVirtualizationExtensions $true`.

## Dosya alışverişi
`Copy-VMFile` (Guest Service açık) · SSH/SFTP (en sağlam) · Windows paylaşımı `mount -t cifs`.

## Sorun
«not enough memory» → `MemoryStartupBytes` düşür. «0x80070002» → yol yok. ISO'dan açılmıyor → Güvenli Önyükleme / ilk aygıt. Kilitli kapanış: `Stop-VM Linux -TurnOff`. Sil: `Remove-VM` disk dosyasını SİLMEZ.
