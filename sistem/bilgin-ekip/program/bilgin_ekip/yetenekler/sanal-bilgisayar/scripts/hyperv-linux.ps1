# Hyper-V'de Linux makinesi açar (kur.ps1 adıyla, calistir.cmd'nin yanına). Üstteki ayarları işe göre doldurun.
$Ad = 'Linux'
$Klasor = 'E:\SanalPC'
$Iso = 'E:\kaliplar\debian.iso'
$BellekGB = 4; $Cekirdek = 4; $DiskGB = 60
$GuvenliAcilis = $true      # Debian, Ubuntu, Fedora: $true · Arch, Alpine, NixOS, kendi ISO'nuz: $false
$ErrorActionPreference = 'Stop'

function De($m) { Write-Host "• $m" }
try {
    $sur = (Get-CimInstance Win32_OperatingSystem).Caption
    if ($sur -match 'Home') { throw "Bu Windows ($sur) Hyper-V içermiyor. VirtualBox ya da WSL kullanın." }
    if (-not (Test-Path -LiteralPath $Iso)) { throw "Kurulum kalıbı yok: $Iso" }
    $oz = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All
    if ($oz.State -ne 'Enabled') {
        De 'Hyper-V açılıyor (birkaç dakika)…'
        Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All -All -NoRestart | Out-Null
        Write-Host "`nHyper-V açıldı. Bilgisayarı YENİDEN BAŞLATIN, sonra bu dosyaya bir kez daha çift tıklayın." -ForegroundColor Yellow
        return
    }
    if (Get-VM -Name $Ad -ErrorAction SilentlyContinue) { throw "«$Ad» adında bir sanal makine zaten var; dokunulmadı." }
    $kok = Join-Path $Klasor $Ad
    $disk = Join-Path $kok 'disk.vhdx'
    if (Test-Path -LiteralPath $disk) { throw "Disk dosyası zaten var; dokunulmadı: $disk" }
    $bos = (Get-PSDrive -Name $Klasor.Substring(0, 1)).Free / 1GB
    if ($bos -lt 25) { throw ("{0} sürücüsünde yalnız {1:N0} GB boş; en az 25 GB gerekli." -f $Klasor.Substring(0, 2), $bos) }
    New-Item -ItemType Directory -Force -Path $kok | Out-Null
    De "$Ad oluşturuluyor ($BellekGB GB bellek, $DiskGB GB büyüyen disk)"
    New-VM -Name $Ad -Generation 2 -MemoryStartupBytes ($BellekGB * 1GB) -NewVHDPath $disk -NewVHDSizeBytes ($DiskGB * 1GB) -Path $Klasor -SwitchName 'Default Switch' | Out-Null
    Set-VM -Name $Ad -ProcessorCount $Cekirdek -DynamicMemory -MemoryMinimumBytes 1GB -MemoryMaximumBytes ($BellekGB * 1GB) -CheckpointType Standard -AutomaticCheckpointsEnabled $false
    $dvd = Add-VMDvdDrive -VMName $Ad -Path $Iso -Passthru
    if ($GuvenliAcilis) { Set-VMFirmware -VMName $Ad -EnableSecureBoot On -SecureBootTemplate MicrosoftUEFICertificateAuthority -FirstBootDevice $dvd }
    else { Set-VMFirmware -VMName $Ad -EnableSecureBoot Off -FirstBootDevice $dvd }
    Start-VM -Name $Ad
    De 'Makine açıldı; ekranı geliyor. Kurucuyu orada sürdürün.'
    Start-Process vmconnect.exe -ArgumentList 'localhost', "`"$Ad`""
} catch {
    Write-Host "`nOLMADI: $($_.Exception.Message)" -ForegroundColor Red
}
