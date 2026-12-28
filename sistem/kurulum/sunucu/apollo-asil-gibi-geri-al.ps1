# APOLLO ASIL GIBI - GERI AL (21.12.2026): sunshine.conf'u ilk degisiklikten onceki haline dondurur.
$ErrorActionPreference = 'Stop'
$kok = $PSScriptRoot
$gun = Join-Path $kok 'apollo-asil-gibi-sonuc.txt'
function Yaz($m) { Write-Host $m; Add-Content -Path $gun -Value $m -Encoding utf8 }
Yaz ('--- GERI AL ' + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
$conf = 'C:\Program Files\Apollo\config\sunshine.conf'
$isaret = Join-Path $kok 'yedek\apollo-asil-gibi-ilk-yedek.txt'
if (-not (Test-Path $isaret)) { Yaz 'Yedek bulunamadi; zaten hic degistirilmemis.'; exit 1 }
$yf = (Get-Content $isaret -TotalCount 1).Trim()
if (-not (Test-Path $yf)) { Yaz ('Yedek dosyasi yok: ' + $yf); exit 2 }
$h = Get-Service | Where-Object { $_.Name -match 'Apollo|Sunshine' } | Select-Object -First 1
Yaz 'Apollo yeniden baslatiliyor (Moonlight 10-20 sn kopar)...'
Stop-Service -Name $h.Name -Force; Start-Sleep 3
Copy-Item $yf $conf -Force
Start-Service -Name $h.Name; Start-Sleep 10
$ok = ((Get-Service -Name $h.Name).Status -eq 'Running') -and [bool](Get-NetTCPConnection -LocalPort 47989 -State Listen -ErrorAction SilentlyContinue)
Yaz ('Eski ayar geri kondu. Apollo calisiyor: ' + $(if ($ok) { 'EVET' } else { 'HAYIR - bana haber verin' }))
Remove-Item $isaret -Force
Yaz 'BITTI.'
