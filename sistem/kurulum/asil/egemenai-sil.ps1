# EGEMENAI SIL (21.12.2026) - Asil bilgisayar (frknb)
# Kullanicinin karari (21.12 22:46): model KALSIN (Bilgin Ekip KULLANMAZ; E:\Model-yedek klasorune tasinir), dosyalar SILINSIN (yalniz video tasinir),
# PostgreSQL programi KALSIN (yalniz durdurulur, kendiliginden acilmaz). Apollo'ya dokunulmaz.
$ErrorActionPreference = 'Continue'
$hedefKok = 'E:\BilginEkip'
$yedekKok = 'E:\Model-yedek'
New-Item -ItemType Directory -Force -Path $hedefKok, $yedekKok | Out-Null
$gun = Join-Path $hedefKok 'egemenai-sil-sonuc.txt'
function Yaz($m, $r = 'Gray') { Write-Host $m -ForegroundColor $r; Add-Content -Path $gun -Value $m -Encoding utf8 }
Set-Content -Path $gun -Value ('EgemenAI silme ' + (Get-Date -Format 'yyyy-MM-dd HH:mm')) -Encoding utf8

$klasorler = @('E:\EgemenAI', 'E:\EgemenAI_Araclar', 'E:\EgemenAI_Models', 'E:\EgemenAI_Veri', 'D:\EgemenAI_Cold') | Where-Object { Test-Path $_ }
$video = 'E:\EgemenAI_Veri\depo\furkanb\VID20261123202156.mp4'
$belge = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'EgemenAI-dosyalarim'
$modeller = @('E:\EgemenAI_Models\Qwen3.8-27B-Q4_K_M.gguf', 'E:\EgemenAI_Models\mmproj-Qwen3.8-27B-f16.gguf') | Where-Object { Test-Path $_ }
$gorevler = @(Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -like 'EgemenAI*' })

Write-Host ''
Write-Host '================ YAPILACAKLAR' -ForegroundColor Cyan
Write-Host ' TASINACAK (silinmez):'
foreach ($m in $modeller) { Write-Host ('   ' + (Split-Path $m -Leaf) + '  ->  ' + $yedekKok) }
if (Test-Path $video) { Write-Host ('   ' + (Split-Path $video -Leaf) + '  ->  ' + $belge) }
Write-Host ' DURDURULACAK (silinmez): PostgreSQL 18 hizmeti (kendiliginden acilmaz olur)'
Write-Host ' KALDIRILACAK GOREVLER:'
foreach ($g in $gorevler) { Write-Host ('   ' + $g.TaskName) }
Write-Host ' KAPATILACAK: EgemenAI programlari, yapay zeka sunucusu, Cloudflare tuneli (e.bilgin.biz.tr)'
Write-Host ' GUVENLIK DUVARI: yalniz "EgemenAI_EvAgi_443" kurali silinir. Apollo kurallari KALIR.'
Write-Host ' SILINECEK KLASORLER (geri donusum kutusuna gitmez):' -ForegroundColor Yellow
foreach ($k in $klasorler) { Write-Host ('   ' + $k) -ForegroundColor Yellow }
Write-Host ' DOKUNULMAZ: Apollo, Python, oteki programlariniz.'
Write-Host ''
$c = Read-Host 'Devam icin SIL yazip Enter''a basin (baska bir sey yazarsaniz hicbir sey yapilmaz)'
if ($c.Trim().ToUpper() -ne 'SIL') { Yaz 'Vazgecildi. Hicbir sey degismedi.' 'Green'; exit 0 }

# 1) gorevler
Yaz '================ 1) GOREVLER'
foreach ($g in $gorevler) {
  try { Stop-ScheduledTask -TaskName $g.TaskName -TaskPath $g.TaskPath -ErrorAction SilentlyContinue; Unregister-ScheduledTask -TaskName $g.TaskName -TaskPath $g.TaskPath -Confirm:$false -ErrorAction Stop; Yaz ('  kaldirildi: ' + $g.TaskName) }
  catch { Yaz ('  KALDIRILAMADI: ' + $g.TaskName + ' | ' + $_.Exception.Message) 'Yellow' }
}

# 2) calisan programlar (yalniz EgemenAI klasorlerinden calisanlar)
Yaz '================ 2) PROGRAMLAR'
function Kapat {
  $n = 0
  Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
    $y = '' + $_.ExecutablePath; $k = '' + $_.CommandLine
    $_.ProcessId -ne $PID -and $_.Name -notmatch '^(sunshine|Apollo)' -and ($y -match '^[A-Za-z]:\\EgemenAI' -or $k -match '[A-Za-z]:\\EgemenAI')
  } | ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop; $n++; Yaz ('  kapatildi: ' + $_.Name + ' (' + $_.ProcessId + ')') } catch { } }
  return $n
}
$n = Kapat; Start-Sleep 3; $n += Kapat
Yaz ('  toplam kapatilan: ' + $n)

# 3) hizmetler
Yaz '================ 3) HIZMETLER'
$pg = Get-CimInstance Win32_Service -Filter "Name='postgresql-x64-18'" -ErrorAction SilentlyContinue
if ($pg) {
  if (('' + $pg.PathName) -match 'EgemenAI_Veri') {
    Stop-Service -Name $pg.Name -Force -ErrorAction SilentlyContinue
    Set-Service -Name $pg.Name -StartupType Disabled -ErrorAction SilentlyContinue
    $s = Get-Service -Name $pg.Name
    Yaz ('  PostgreSQL 18: ' + $s.Status + ' | acilista: ' + $s.StartType + ' (program yerinde duruyor)')
  } else { Yaz '  PostgreSQL 18 EgemenAI verisini kullanmiyor; DOKUNULMADI.' 'Yellow' }
} else { Yaz '  PostgreSQL 18 hizmeti yok.' }
$cf = Get-CimInstance Win32_Service -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'cloudflared' -or ('' + $_.PathName) -match 'cloudflared' }
foreach ($h in $cf) {
  Stop-Service -Name $h.Name -Force -ErrorAction SilentlyContinue
  Set-Service -Name $h.Name -StartupType Disabled -ErrorAction SilentlyContinue
  Yaz ('  Cloudflare tunel hizmeti durduruldu ve kapatildi: ' + $h.Name + ' (silinmedi)')
}
Get-Process cloudflared -ErrorAction SilentlyContinue | ForEach-Object { try { Stop-Process -Id $_.Id -Force; Yaz '  cloudflared kapatildi' } catch { } }

# 4) guvenlik duvari
Yaz '================ 4) GUVENLIK DUVARI'
$r = & netsh advfirewall firewall delete rule name=EgemenAI_EvAgi_443 2>&1
Yaz ('  EgemenAI_EvAgi_443: ' + $(if ($LASTEXITCODE -eq 0) { 'silindi' } else { 'zaten yok' }))
$ap = @(Get-NetFirewallRule -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -match 'Apollo|Sunshine' })
Yaz ('  Apollo kurallari yerinde: ' + $ap.Count + ' kural')

# 5) tasinacaklar
Yaz '================ 5) TASINANLAR'
$tasimaTamam = $true
foreach ($m in $modeller) {
  $h = Join-Path $yedekKok (Split-Path $m -Leaf)
  try { Move-Item -Path $m -Destination $h -Force -ErrorAction Stop; Yaz ('  model tasindi: ' + $h) }
  catch { $tasimaTamam = $false; Yaz ('  MODEL TASINAMADI: ' + $m + ' | ' + $_.Exception.Message) 'Red' }
}
if (Test-Path $video) {
  New-Item -ItemType Directory -Force -Path $belge | Out-Null
  $hv = Join-Path $belge (Split-Path $video -Leaf)
  try {
    Copy-Item $video $hv -Force -ErrorAction Stop
    if ((Get-Item $hv).Length -eq (Get-Item $video).Length) { Yaz ('  video tasindi: ' + $hv) } else { throw 'boyut tutmadi' }
  } catch { $tasimaTamam = $false; Yaz ('  VIDEO TASINAMADI: ' + $_.Exception.Message) 'Red' }
}
if (-not $tasimaTamam) { Yaz 'DUR: Tasima tamamlanmadi; hicbir klasor SILINMEDI. Bana haber verin.' 'Red'; exit 2 }

# 6) klasorler
Yaz '================ 6) SILINEN KLASORLER'
function Sil($k) {
  if (-not (Test-Path $k)) { return $true }
  & attrib -r -s -h "$k\*" /s /d 2>$null | Out-Null
  Remove-Item -LiteralPath $k -Recurse -Force -ErrorAction SilentlyContinue
  if (Test-Path $k) { & cmd.exe /c "rd /s /q `"$k`"" 2>$null | Out-Null }
  if (Test-Path $k) {
    # izin sorunu (veritabani klasoru gibi): sahipligi yoneticilere al, sonra yeniden dene
    foreach ($e in @('Y', 'E')) { & takeown.exe /F $k /R /A /D $e 2>$null | Out-Null; if ($LASTEXITCODE -eq 0) { break } }
    & icacls.exe $k /grant '*S-1-5-32-544:(OI)(CI)F' /T /C /Q 2>$null | Out-Null
    & cmd.exe /c "rd /s /q `"$k`"" 2>$null | Out-Null
  }
  return -not (Test-Path $k)
}
$hepsi = $true
foreach ($k in $klasorler) {
  if (Sil $k) { Yaz ('  silindi: ' + $k) } else { $hepsi = $false; Yaz ('  TAMAMEN SILINEMEDI: ' + $k + ' (bazi dosyalar kullanimda olabilir; yeniden baslatip bu dosyayi tekrar calistirin)') 'Yellow' }
}

# 7) kisayollar
Yaz '================ 7) KISAYOLLAR'
$yerler = @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('CommonDesktopDirectory'), [Environment]::GetFolderPath('Startup'), [Environment]::GetFolderPath('CommonStartup'), [Environment]::GetFolderPath('Programs'))
$sh = New-Object -ComObject WScript.Shell
foreach ($y in $yerler) {
  if (-not $y -or -not (Test-Path $y)) { continue }
  Get-ChildItem -Path $y -File -Include *.lnk, *.url -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
    $hedef = ''; try { if ($_.Extension -eq '.lnk') { $hedef = $sh.CreateShortcut($_.FullName).TargetPath + ' ' + $sh.CreateShortcut($_.FullName).Arguments } else { $hedef = (Get-Content $_.FullName -Raw) } } catch { }
    if ($_.Name -match 'EgemenAI' -or $hedef -match '[A-Za-z]:\\EgemenAI') { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue; Yaz ('  silindi: ' + $_.FullName) }
  }
}

Yaz ''
Yaz '================ DENETIM'
$kalanGorev = @(Get-ScheduledTask -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -like 'EgemenAI*' }).Count
$kalanSurec = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object { ('' + $_.CommandLine) -match '[A-Za-z]:\\EgemenAI' -and $_.ProcessId -ne $PID }).Count
$ap2 = Get-Service | Where-Object { $_.Name -match 'Apollo|Sunshine' } | Select-Object -First 1
Yaz ('  kalan EgemenAI gorevi: ' + $kalanGorev)
Yaz ('  kalan EgemenAI programi: ' + $kalanSurec)
Yaz ('  kalan EgemenAI klasoru: ' + @($klasorler | Where-Object { Test-Path $_ }).Count)
Yaz ('  Apollo: ' + $(if ($ap2) { $ap2.Status } else { 'bulunamadi' }))
$bos = [math]::Round((Get-PSDrive E).Free / 1GB)
Yaz ('  E: bos alan: ' + $bos + ' GB')
if ($hepsi -and $kalanGorev -eq 0) { Yaz 'SONUC: EgemenAI kaldirildi. Model E:\Model-yedek, video Belgeler klasorunde.' 'Green' } else { Yaz 'SONUC: Eksik kalan var, yukariya bakin.' 'Yellow' }
Yaz 'BITTI. Simdi Bilgin Ekip KUR.cmd calistirilabilir.'
Yaz '  (KUR.cmd "Ikinci gorus modeli indirilsin mi?" diye sorarsa H deyin.)'
exit 0
