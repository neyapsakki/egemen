# Siz açmadıkça hiçbir uygulama kendiliğinden açılmasın, bir şey indirmesin. Program SİLMEZ; elle açınca hepsi normal çalışır.
# Görev Yöneticisi'nin «Başlangıç» sekmesindeki «Devre dışı bırak»la aynı yolu kullanır. Eski hâl kendiliginden-eski.json'a yazılır; -Geri ile döner.
param([switch]$Geri)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$utf = New-Object Text.UTF8Encoding $false
$kayit = Join-Path $PSScriptRoot 'kendiliginden-eski.json'; $rapor = Join-Path $PSScriptRoot 'KENDILIGINDEN-SONUC.txt'
$satir = New-Object Collections.ArrayList
function Yaz($m, $r = 'Gray') { Write-Host $m -ForegroundColor $r; [void]$satir.Add("$m") }
# Dokunulmayanlar: asistan, uzak ekran, tünel, Claude, güvenlik, ses / ekran kartı / klavye-fare parçaları, OneDrive (dosya eşitlemesi durmasın)
$KORU = 'Bilgin|Egemen|Apollo|Sunshine|cloudflared|Claude|SecurityHealth|Defender|OneDrive|NVIDIA|NvContainer|Realtek|RtkAud|Nahimic|SonicSuite|Razer|\bRZ|THX|SudoVDA|Moonlight|ViGEm|Intel|LGHUB|Logitech|Logi|ctfmon|Keenetic|Tailscale|VNC'
$OYUN = 'Steam|Epic ?Games|EpicOnline|EpicWeb|Ubisoft|Uplay|\bEA ?(App|Desktop|Launcher|Background)|EABackground|EALauncher|Origin|Battle\.?net|Blizzard|Riot ?Client|Rockstar|\bGOG|Galaxy ?(Client|Comm)|BlueStacks|BstHd|Discord|Overwolf|IObit|Driver ?Booster|Advanced ?SystemCare'
$SA = 'Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved'

function Deger($yol, $ad) { $k = Get-Item -LiteralPath $yol -ErrorAction SilentlyContinue; if ($k) { $v = $k.GetValue($ad, $null); if ($null -ne $v) { return , $v } } }
function Yolla($yol, $ad, $deger, $tur) { if (-not (Test-Path -LiteralPath $yol)) { New-Item -Path $yol -Force | Out-Null }; New-ItemProperty -LiteralPath $yol -Name $ad -Value $deger -PropertyType $tur -Force | Out-Null }

if ($Geri) {
  if (-not (Test-Path -LiteralPath $kayit)) { Yaz 'Geri alınacak bir şey yok.' 'Yellow'; exit 0 }
  $h = 0
  $j = [IO.File]::ReadAllText($kayit) | ConvertFrom-Json; foreach ($x in $j) {
    try {
      if ($x.tur -eq 'kayit') { if ($null -eq $x.eski -or "$($x.eski)" -eq 'yok') { Remove-ItemProperty -LiteralPath $x.yol -Name $x.ad -ErrorAction SilentlyContinue } elseif ($x.bicim -eq 'Binary') { Yolla $x.yol $x.ad ([byte[]]@($x.eski)) 'Binary' } else { Yolla $x.yol $x.ad ([int]$x.eski) 'DWord' } }
      elseif ($x.tur -eq 'gorev') { Enable-ScheduledTask -TaskPath $x.yol -TaskName $x.ad | Out-Null }
      elseif ($x.tur -eq 'hizmet') { Set-Service -Name $x.ad -StartupType Automatic }
      elseif ($x.tur -eq 'steam' -and (Test-Path -LiteralPath $x.yol)) { $t = [IO.File]::ReadAllText($x.yol); [IO.File]::WriteAllText($x.yol, ($t -replace '("AutoUpdateBehavior"\s+)"1"', ('$1"' + $x.eski + '"')), $utf) }
    } catch { $h++; Yaz ("– Geri alınamadı: $($x.ad)") 'Yellow' }
  }
  if (-not $h) { Remove-Item -LiteralPath $kayit -Force }
  Yaz '[TAMAM] Hepsi eski hâline döndü.' 'Green'; exit 0
}

$eski = New-Object Collections.ArrayList
if (Test-Path -LiteralPath $kayit) { $j = [IO.File]::ReadAllText($kayit) | ConvertFrom-Json; foreach ($x in $j) { [void]$eski.Add($x) } }      # ikinci basışta ilk hâl kaybolmasın
# Önceki basışta kapatılıp sonradan «dokunulmayacaklar»a alınanlar geri açılır (23.12: Razer / THX ses parçaları)
$kalsin = New-Object Collections.ArrayList
foreach ($x in $eski) { if ($x.tur -eq 'kayit' -and $x.bicim -eq 'Binary' -and "$($x.ad)" -match $KORU) { if ("$($x.eski)" -eq 'yok') { Remove-ItemProperty -LiteralPath $x.yol -Name $x.ad -ErrorAction SilentlyContinue } else { Yolla $x.yol $x.ad ([byte[]]@($x.eski)) 'Binary' }; Yaz ("[TAMAM] Yeniden açıldı: $($x.ad)") 'Green' } else { [void]$kalsin.Add($x) } }
if ($kalsin.Count -ne $eski.Count) { $eski = $kalsin; [IO.File]::WriteAllText($kayit, (ConvertTo-Json -Depth 5 -InputObject @($eski.ToArray())), $utf) }
function Not($o) { foreach ($x in $eski) { if ($x.tur -eq $o.tur -and $x.yol -eq $o.yol -and $x.ad -eq $o.ad) { return } }; [void]$eski.Add([pscustomobject]$o); [IO.File]::WriteAllText($kayit, (ConvertTo-Json -Depth 5 -InputObject @($eski.ToArray())), $utf) }
$kapanan = New-Object Collections.ArrayList; $kalan = New-Object Collections.ArrayList; $hata = 0
function Kapat($yol, $ad, $gorunen, $iz) {
  if ("$gorunen $iz" -match $KORU) { [void]$kalan.Add($gorunen); return }
  $o = Deger $yol $ad
  if ($o -and ($o[0] -band 1)) { return }      # zaten kapalı
  Not @{ tur = 'kayit'; yol = $yol; ad = $ad; eski = $(if ($o) { @($o | ForEach-Object { [int]$_ }) } else { 'yok' }); bicim = 'Binary' }
  Yolla $yol $ad ([byte[]](@(3, 0, 0, 0) + [BitConverter]::GetBytes([DateTime]::Now.ToFileTime()))) 'Binary'
  [void]$kapanan.Add($gorunen)
}
function Dene($ne, [scriptblock]$is) { try { & $is } catch { $script:hata++; Yaz ("– ${ne}: " + $_.Exception.Message) 'Yellow' } }

# 1) Windows açılınca başlayanlar
foreach ($r in @(@('HKCU:', 'Software\Microsoft\Windows\CurrentVersion\Run', 'Run'), @('HKLM:', 'Software\Microsoft\Windows\CurrentVersion\Run', 'Run'), @('HKLM:', 'Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run', 'Run32'))) {
  Dene 'Başlangıç' { $k = Get-Item -LiteralPath "$($r[0])\$($r[1])" -ErrorAction SilentlyContinue; if ($k) { foreach ($a in $k.GetValueNames()) { if ($a) { Kapat "$($r[0])\$SA\$($r[2])" $a $a "$($k.GetValue($a))" } } } }
}
foreach ($f in @(@('HKCU:', [Environment]::GetFolderPath('Startup')), @('HKLM:', [Environment]::GetFolderPath('CommonStartup')))) {
  Dene 'Başlangıç klasörü' { if ($f[1] -and (Test-Path -LiteralPath $f[1])) { foreach ($d in Get-ChildItem -LiteralPath $f[1] -File) { if ($d.Name -ne 'desktop.ini') { $iz = ''; if ($d.Extension -eq '.lnk') { $iz = (New-Object -ComObject WScript.Shell).CreateShortcut($d.FullName).TargetPath }; Kapat "$($f[0])\$SA\StartupFolder" $d.Name $d.BaseName $iz } } } }
}
Dene 'Mağaza uygulamaları' {
  $kok = 'HKCU:\Software\Classes\Local Settings\Software\Microsoft\Windows\CurrentVersion\AppModel\SystemAppData'
  if (Test-Path -LiteralPath $kok) { foreach ($p in Get-ChildItem -LiteralPath $kok) { foreach ($t in Get-ChildItem -LiteralPath $p.PSPath -ErrorAction SilentlyContinue) {
    $s = $t.GetValue('State', $null); if ($s -ne 2) { continue }
    $ad = ($p.PSChildName -split '_')[0]; if ($p.PSChildName -match $KORU) { [void]$kalan.Add($ad); continue }
    $y = $t.PSPath -replace '^.*?::HKEY_CURRENT_USER', 'HKCU:'
    Not @{ tur = 'kayit'; yol = $y; ad = 'State'; eski = 2; bicim = 'DWord' }; Yolla $y 'State' 1 'DWord'; [void]$kapanan.Add($ad)
  } } }
}
# 2) oyun programlarının arka plan hizmetleri ve görevleri
Dene 'Hizmetler' { foreach ($s in Get-CimInstance Win32_Service -Filter "StartMode='Auto'") { if ("$($s.Name) $($s.DisplayName)" -match $OYUN -and "$($s.Name) $($s.DisplayName)" -notmatch $KORU) { Not @{ tur = 'hizmet'; yol = ''; ad = $s.Name; eski = 'Automatic' }; Set-Service -Name $s.Name -StartupType Manual; [void]$kapanan.Add($s.DisplayName) } } }
Dene 'Görevler' { foreach ($g in Get-ScheduledTask | Where-Object { "$($_.State)" -ne 'Disabled' -and $_.TaskPath -notlike '\Microsoft\*' }) { if ("$($g.TaskPath)$($g.TaskName)" -match $OYUN -and "$($g.TaskPath)$($g.TaskName)" -notmatch $KORU) { Not @{ tur = 'gorev'; yol = $g.TaskPath; ad = $g.TaskName; eski = '' }; Disable-ScheduledTask -TaskPath $g.TaskPath -TaskName $g.TaskName | Out-Null; [void]$kapanan.Add($g.TaskName) } } }
# 3) Microsoft Store kendiliğinden güncelleme indirmesin; Windows başka bilgisayarlara dosya dağıtmasın. (Windows'un güvenlik güncellemelerine DOKUNULMAZ.)
Dene 'İndirme ayarları' { foreach ($x in @(@('HKLM:\SOFTWARE\Policies\Microsoft\WindowsStore', 'AutoDownload', 2), @('HKLM:\SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization', 'DODownloadMode', 0))) { $o = Deger $x[0] $x[1]; if ("$o" -ne "$($x[2])") { Not @{ tur = 'kayit'; yol = $x[0]; ad = $x[1]; eski = $(if ($null -eq $o) { 'yok' } else { [int]$o }); bicim = 'DWord' }; Yolla $x[0] $x[1] $x[2] 'DWord' } } }
# 4) Steam: oyunlar yalnız siz o oyunu başlatınca güncellensin
Dene 'Steam' {
  $st = Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue
  if ($st -and $st.SteamPath) {
    $sp = $st.SteamPath -replace '/', '\'
    if ($st.RunningAppID) { Yaz '– Şu an Steam oyunu açık; Steam''in oyun ayarına dokunulmadı. Oyundan çıkınca bu dosyaya yeniden basın.' 'Yellow' }
    else {
      if (Get-Process steam -ErrorAction SilentlyContinue) { Start-Process (Join-Path $sp 'steam.exe') '-shutdown'; for ($i = 0; $i -lt 40 -and (Get-Process steam -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 } }
      if (Get-Process steam -ErrorAction SilentlyContinue) { throw 'Steam kapanmadı; sağ alttan kapatıp dosyaya yeniden basın.' }
      $l = @($sp); $v = Join-Path $sp 'steamapps\libraryfolders.vdf'
      if (Test-Path -LiteralPath $v) { $l += [regex]::Matches([IO.File]::ReadAllText($v), '"path"\s+"([^"]+)"') | ForEach-Object { $_.Groups[1].Value -replace '\\\\', '\' } }
      $n = 0
      foreach ($k in ($l | Sort-Object -Unique)) { $sa = $k.TrimEnd('\') + '\steamapps'; if ([IO.Directory]::Exists($sa)) { foreach ($m in Get-ChildItem -LiteralPath $sa -Filter 'appmanifest_*.acf') { $t = [IO.File]::ReadAllText($m.FullName); $e = [regex]::Match($t, '"AutoUpdateBehavior"\s+"([02])"'); if ($e.Success) { Not @{ tur = 'steam'; yol = $m.FullName; ad = $m.Name; eski = $e.Groups[1].Value }; [IO.File]::WriteAllText($m.FullName, ($t -replace '("AutoUpdateBehavior"\s+)"[02]"', '$1"1"'), $utf); $n++ } } } }
      if ($n) { Yaz "[TAMAM] Steam: $n oyun artık yalnız siz başlatınca güncellenecek." 'Green' }
    }
  }
}
Yaz ''
if ($kapanan.Count) { Yaz "[TAMAM] Artık kendiliğinden açılmayacak ($($kapanan.Count)):" 'Green'; foreach ($x in ($kapanan | Sort-Object -Unique)) { Yaz "   - $x" } } else { Yaz '[TAMAM] Kapatılacak yeni bir şey yok, hepsi zaten kapalı.' 'Green' }
if ($kalan.Count) { Yaz 'Bilerek bırakılanlar (asistan, uzak ekran, ses, ekran kartı, güvenlik, OneDrive):' ; foreach ($x in ($kalan | Sort-Object -Unique)) { Yaz "   - $x" } }
$acik = @(Get-Process | Where-Object { $_.ProcessName -match '^(steam|EpicGamesLauncher|EADesktop|upc|UbisoftConnect|Battle\.net|RiotClientServices|Discord|HD-Player)$' } | ForEach-Object ProcessName | Sort-Object -Unique)
if ($acik.Count) { Yaz ('Şu an açık, işiniz bitince kapatın: ' + ($acik -join ', ')) 'Yellow' }
Yaz ''
Yaz 'Programlar silinmedi. Siz açınca hepsi eskisi gibi çalışır.'
if ($hata) { Yaz 'Bazı adımlar olmadı; bu pencerenin görüntüsünü Claude''a gönderin.' 'Yellow' }
[IO.File]::WriteAllText($rapor, ((Get-Date).ToString('dd.MM.yyyy HH:mm') + "`r`n" + ($satir -join "`r`n")), (New-Object Text.UTF8Encoding $true))
exit ([int]($hata -gt 0))
