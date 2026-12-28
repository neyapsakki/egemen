# VirtualBox'ta Linux makinesi açar (kur.ps1 adıyla, calistir.cmd'nin yanına). Üstteki ayarları işe göre doldurun.
$Ad = 'Linux'
$Klasor = 'E:\SanalPC'
$Iso = 'E:\kaliplar\debian.iso'
$Tur = 'Debian_64'          # VBoxManage list ostypes
$BellekMB = 4096; $Cekirdek = 4; $DiskMB = 61440
$ErrorActionPreference = 'Stop'

function De($m) { Write-Host "• $m" }
$vb = Join-Path $env:ProgramFiles 'Oracle\VirtualBox\VBoxManage.exe'
function VB { & $vb @args; if ($LASTEXITCODE -ne 0) { throw "VBoxManage $($args[0]) hata verdi ($LASTEXITCODE)" } }
$acildi = $false
try {
    if (-not (Test-Path -LiteralPath $vb)) {
        De 'VirtualBox kuruluyor (resmî paket, birkaç dakika; ağ bir an kopabilir)…'
        winget install -e --id Oracle.VirtualBox --accept-package-agreements --accept-source-agreements
        if (-not (Test-Path -LiteralPath $vb)) { throw 'VirtualBox kurulamadı. https://www.virtualbox.org adresinden elle kurup yeniden deneyin.' }
    }
    if (-not (Test-Path -LiteralPath $Iso)) { throw "Kurulum kalıbı yok: $Iso" }
    if ((& $vb list vms) -match ('^"' + [regex]::Escape($Ad) + '" ')) { throw "«$Ad» adında bir sanal makine zaten var; dokunulmadı." }
    $disk = Join-Path (Join-Path $Klasor $Ad) "$Ad.vdi"
    if (Test-Path -LiteralPath $disk) { throw "Disk dosyası zaten var; dokunulmadı: $disk" }
    De "$Ad oluşturuluyor"
    VB createvm --name $Ad --ostype $Tur --register --basefolder $Klasor
    $acildi = $true
    VB modifyvm $Ad --memory $BellekMB --cpus $Cekirdek --vram 128 --graphicscontroller vmsvga --firmware efi --nic1 nat --clipboard-mode bidirectional
    VB modifyvm $Ad --natpf1 'ssh,tcp,127.0.0.1,2222,,22'
    VB createmedium disk --filename $disk --size $DiskMB
    VB storagectl $Ad --name SATA --add sata --controller IntelAhci --portcount 2
    VB storageattach $Ad --storagectl SATA --port 0 --device 0 --type hdd --medium $disk
    VB storageattach $Ad --storagectl SATA --port 1 --device 0 --type dvddrive --medium $Iso
    VB startvm $Ad
    De 'Makine açıldı. Kurucuyu çıkan pencerede sürdürün. (Fare içeride kalırsa: sağ Ctrl)'
} catch {
    Write-Host "`nOLMADI: $($_.Exception.Message)" -ForegroundColor Red
    if ($acildi) { Write-Host "Yarım kalan makine VirtualBox listesinde «$Ad» adıyla duruyor; oradan silebilirsiniz." }
}
