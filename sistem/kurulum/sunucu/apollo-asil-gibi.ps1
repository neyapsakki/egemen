# APOLLO ASIL GIBI (21.12.2026)
# Sunucu'daki Apollo'yu Asil bilgisayardaki gibi yapar:
#  1) Her baglanan cihaz kendi boyunda sanal ekran alir (yeni eslesen cihazlar dahil).
#  2) Moonlight bagliyken laptopun kendi ekrani kapanir; baglanti kesilince geri gelir.
# Parola / PIN / oturum ayarlarina DOKUNMAZ. Geri almak: APOLLO-ASIL-GIBI-GERI-AL.cmd
$ErrorActionPreference = 'Stop'
$kok = $PSScriptRoot
$gun = Join-Path $kok 'apollo-asil-gibi-sonuc.txt'
function Yaz($m) { Write-Host $m; Add-Content -Path $gun -Value $m -Encoding utf8 }
Set-Content -Path $gun -Value ('Apollo Asil gibi ' + (Get-Date -Format 'yyyy-MM-dd HH:mm')) -Encoding utf8
$conf = 'C:\Program Files\Apollo\config\sunshine.conf'
$log  = 'C:\Program Files\Apollo\config\sunshine.log'
$yd = Join-Path $kok 'yedek'
New-Item -ItemType Directory -Force -Path $yd | Out-Null
$isaret = Join-Path $yd 'apollo-asil-gibi-ilk-yedek.txt'

function Hizmet { Get-Service | Where-Object { $_.Name -match 'Apollo|Sunshine' } | Select-Object -First 1 }
function Dinliyor { [bool](Get-NetTCPConnection -LocalPort 47989 -State Listen -ErrorAction SilentlyContinue) }

$yf = Join-Path $yd ('sunshine.conf.onceki-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
Copy-Item $conf $yf -Force
if (-not (Test-Path $isaret)) { Set-Content -Path $isaret -Value $yf -Encoding ascii }
Yaz ('[0] Eski ayar yedeklendi: yedek\' + (Split-Path $yf -Leaf))

$ayar = [ordered]@{
  'headless_mode'                  = 'enabled'              # her cihaz sanal ekranla acilir
  'dd_configuration_option'        = 'ensure_only_display'  # bagliyken yalniz sanal ekran acik
  'dd_config_revert_on_disconnect' = 'enabled'              # baglanti kesilince laptop ekrani geri gelir
}
$satir = @([IO.File]::ReadAllLines($conf) | Where-Object {
  $s = $_; -not ($ayar.Keys | Where-Object { $s -match ('^\s*' + [regex]::Escape($_) + '\s*=') })
})
foreach ($k in $ayar.Keys) { $satir += ($k + ' = ' + $ayar[$k]) }

$h = Hizmet
if (-not $h) { Yaz 'HATA: Apollo hizmeti bulunamadi. Hicbir sey degismedi.'; exit 2 }
$logBoy = 0; try { $logBoy = (Get-Item $log).Length } catch { }
Yaz '[1] Apollo yeniden baslatiliyor. Acik Moonlight baglantisi 10-20 sn kopar.'
Stop-Service -Name $h.Name -Force
Start-Sleep 3
[IO.File]::WriteAllLines($conf, [string[]]$satir, (New-Object System.Text.UTF8Encoding($false)))
Start-Service -Name $h.Name

$tamam = $false
for ($i = 0; $i -lt 20; $i++) { Start-Sleep 2; if (((Hizmet).Status -eq 'Running') -and (Dinliyor)) { $tamam = $true; break } }
if (-not $tamam) {
  Yaz 'DIKKAT: Apollo yeni ayarla acilmadi. Eski ayar geri konuyor...'
  Stop-Service -Name $h.Name -Force -ErrorAction SilentlyContinue; Start-Sleep 2
  Copy-Item $yf $conf -Force; Start-Service -Name $h.Name; Start-Sleep 8
  Yaz ('  Eski ayarla Apollo calisiyor: ' + $(if (((Hizmet).Status -eq 'Running') -and (Dinliyor)) { 'EVET' } else { 'HAYIR - bana haber verin' }))
  Yaz 'BITTI (degisiklik yapilmadi).'; exit 1
}
Yaz '[2] Apollo calisiyor ve dinliyor: EVET'

# Apollo ayarlari gercekten okudu mu? (acilis kaydinda "config: 'ad' = deger" satiri)
Start-Sleep 3
$yeni = ''
try {
  $fs = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite,Delete')
  $bas = if ($fs.Length -ge $logBoy) { $logBoy } else { 0 }
  [void]$fs.Seek($bas, 'Begin'); $buf = New-Object byte[] ($fs.Length - $bas); [void]$fs.Read($buf, 0, $buf.Length); $fs.Close()
  $yeni = [Text.Encoding]::UTF8.GetString($buf)
} catch { }
foreach ($k in $ayar.Keys) {
  $okundu = $yeni -match ("config: '" + [regex]::Escape($k) + "' = " + [regex]::Escape($ayar[$k]))
  Yaz ('  ' + $(if ($okundu) { 'TAMAM' } else { 'KAYITTA GORULMEDI' }) + ' ' + $k + ' = ' + $ayar[$k])
}
Yaz ''
Yaz 'SONUC: Moonlight bagliyken laptop ekrani kapanir, cihazin boyunda sanal ekran acilir;'
Yaz '       baglanti kesilince laptop ekrani geri gelir. Parola/PIN ayarlarina dokunulmadi.'
Yaz 'BITTI. Moonlight -> frkn -> Desktop ile yeniden baglanin.'
exit 0
