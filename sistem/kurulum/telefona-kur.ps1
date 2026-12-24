# Egemen'i kabloyla telefona kurar: son sürümü GitHub'dan indirir, özetini (SHA256) denetler, adb ile yükler. Telefonun koruma ayarlarına dokunmaz.
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
try { Add-Type -Name K -Namespace EgemenKonsol -MemberDefinition '[DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int h); [DllImport("kernel32.dll")] public static extern bool GetConsoleMode(IntPtr h, out uint m); [DllImport("kernel32.dll")] public static extern bool SetConsoleMode(IntPtr h, uint m);'; $kh = [EgemenKonsol.K]::GetStdHandle(-10); $km = [uint32]0; if ([EgemenKonsol.K]::GetConsoleMode($kh, [ref]$km)) { [void][EgemenKonsol.K]::SetConsoleMode($kh, (($km -bor 0x80) -band 0xFFFFFFBF)) } } catch { }
$ADB = $(if ($env:EGEMEN_ADB) { $env:EGEMEN_ADB } else { 'C:\BilginDepo\platform-tools\adb.exe' }); $PK = 'com.bilgin.egemen'; $SON = Join-Path $PSScriptRoot 'telefona-kur-sonuc.txt'; $GUN = New-Object Collections.ArrayList
$BEKLE = $(if ($env:EGEMEN_BEKLE) { [int]$env:EGEMEN_BEKLE } else { 600 })
function Bildir($m, $renk = 'Gray') { Write-Host $m -ForegroundColor $renk; [void]$GUN.Add((Get-Date).ToString('HH:mm:ss') + ' ' + $m); [IO.File]::WriteAllText($SON, ($GUN -join "`r`n") + "`r`n", (New-Object Text.UTF8Encoding $true)) }
function Kos([string[]]$a, $sn = 60) {      # adb çıktısı dosyaya: arkada kalan adb süreci boruyu tutup beklemesin
  $o = [IO.Path]::GetTempFileName(); $h = [IO.Path]::GetTempFileName()
  try { $s = Start-Process -FilePath $ADB -ArgumentList $a -NoNewWindow -PassThru -RedirectStandardOutput $o -RedirectStandardError $h; [void]$s.Handle
    if (-not $s.WaitForExit($sn * 1000)) { try { $s.Kill() } catch { }; return 'ZAMAN DOLDU' }; Start-Sleep -Milliseconds 200
    $oku = { param($f) $r = New-Object IO.StreamReader([IO.File]::Open($f, 'Open', 'Read', 'ReadWrite'), [Text.Encoding]::UTF8); try { $r.ReadToEnd() } finally { $r.Dispose() } }; return ((& $oku $o) + "`n" + (& $oku $h)).Trim()
  } finally { Remove-Item $o, $h -Force -ErrorAction SilentlyContinue }
}
try {
  Bildir '== Egemen telefona kuruluyor' 'Cyan'; if (-not (Test-Path -LiteralPath $ADB)) { $ADB = Join-Path $PSScriptRoot 'platform-tools\adb.exe' }
  if (-not (Test-Path -LiteralPath $ADB)) {      # Asıl bilgisayar: Google'ın kendi aracı bu klasöre iner; imzası Google'a ait değilse kullanılmaz
    Bildir 'Kablo programı Google''dan iniyor (8 MB)…'; $kz = Join-Path $PSScriptRoot 'kablo.zip'; $kg = Join-Path $PSScriptRoot 'kablo-gecici'
    try {
      Invoke-WebRequest -UseBasicParsing -Uri 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile $kz -TimeoutSec 300; Expand-Archive -LiteralPath $kz -DestinationPath $kg -Force
      $im = Get-AuthenticodeSignature -LiteralPath (Join-Path $kg 'platform-tools\adb.exe'); if ($im.Status -ne 'Valid' -or $im.SignerCertificate.Subject -notmatch 'O=Google LLC') { throw 'Kablo programının imzası Google''a ait değil; kullanılmadı.' }
      Move-Item -LiteralPath (Join-Path $kg 'platform-tools') -Destination $PSScriptRoot
    } finally { Remove-Item -LiteralPath $kz, $kg -Recurse -Force -ErrorAction SilentlyContinue }
  }
  $y = Invoke-RestMethod -UseBasicParsing -Uri 'https://api.github.com/repos/neyapsakki/egemen/releases/latest' -Headers @{ 'User-Agent' = 'Egemen' } -TimeoutSec 60
  $v = @($y.assets | Where-Object { $_.name -like 'Egemen-*.apk' })[0]; if (-not $v) { throw 'Son sürümde kurulum dosyası yok.' }
  $oz = "$($v.digest)" -replace '^sha256:', ''; if ($oz -notmatch '^[0-9a-fA-F]{64}$') { throw 'Dosyanın özeti okunamadı.' }
  $f = Join-Path $PSScriptRoot $v.name
  if (-not (Test-Path -LiteralPath $f) -or (Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ine $oz) {
    Bildir ("$($v.name) iniyor ({0:N0} MB)…" -f ($v.size / 1MB)); $w = New-Object Net.WebClient; $w.Headers.Add('User-Agent', 'Egemen'); try { $w.DownloadFile($v.browser_download_url, $f + '.yarim') } finally { $w.Dispose() }
    if ((Get-FileHash -LiteralPath ($f + '.yarim') -Algorithm SHA256).Hash -ine $oz) { Remove-Item ($f + '.yarim'); throw 'Dosya bozuk indi. Yeniden deneyin.' }; Move-Item -LiteralPath ($f + '.yarim') -Destination $f -Force
  }
  Bildir "$($v.name) hazır, sağlam." 'Green'; [void](Kos @('start-server') 40)
  $onceki = ''; $kim = $null; $b = Get-Date
  while (-not $kim) {
    $l = @((Kos @('devices') 20) -split "`r?`n" | Where-Object { $_ -match "^\S+\s+(device|unauthorized|offline)\s*$" }); $hz = @($l | Where-Object { $_ -match '\sdevice\s*$' })
    if ($hz.Count -eq 1) { $kim = ($hz[0] -split '\s+')[0]; break }
    $du = $(if ($hz.Count -gt 1) { 'COK' } elseif ($l -match 'unauthorized') { 'IZIN' } elseif ($l -match 'offline') { 'UYKU' } else { 'YOK' })
    if ($du -ne $onceki) { $onceki = $du; switch ($du) {
      'YOK' { Bildir 'Telefon bekleniyor. Kabloyu takın; telefonda «USB hata ayıklama» açık olsun.' 'Yellow' }
      'IZIN' { Bildir 'Telefon görüldü. Telefonun ekranındaki «USB hata ayıklamasına izin verilsin mi?» sorusuna «İzin ver» deyin.' 'Yellow' }
      'UYKU' { Bildir 'Telefon cevap vermiyor. Ekranını açın, olmazsa kabloyu çıkarıp takın.' 'Yellow' }
      'COK' { Bildir 'Birden çok telefon takılı. Yalnız kurulacak olan kalsın.' 'Yellow' } } }
    if (((Get-Date) - $b).TotalSeconds -gt $BEKLE) { throw 'Telefon görülmedi. Kabloyu ve «USB hata ayıklama» ayarını denetleyip yeniden çalıştırın.' }; Start-Sleep 2
  }
  Bildir ('Telefon: ' + ((Kos @('-s', $kim, 'shell', 'getprop ro.product.model') 20) -split "`n")[0].Trim()) 'Green'
  Bildir 'Yükleniyor… Telefonda bir soru çıkarsa «Yükle» deyin.' 'Yellow'
  $r = Kos @('-s', $kim, 'install', '-r', ('"' + $f + '"')) 600
  if ($r -notmatch '(?m)^Success') {
    $n = $(if ($r -match 'USER_RESTRICTED') { 'Telefon kabloyla yüklemeye izin vermiyor. Geliştirici seçeneklerinde «USB üzerinden yükleme» varsa açın, telefonda çıkan soruya «Yükle» deyin.' } elseif ($r -match 'VERIFICATION_FAILURE') { 'Telefonun koruması bunu da durdurdu. Ekran görüntüsünü gönderin.' }
      elseif ($r -match 'UPDATE_INCOMPATIBLE') { 'Telefonda başka imzalı bir Egemen var; önce onu kaldırın.' } elseif ($r -match 'INSUFFICIENT_STORAGE') { 'Telefonda yer yok.' } elseif ($r -match 'VERSION_DOWNGRADE') { 'Telefondaki sürüm daha yeni.' } else { 'Beklenmeyen cevap.' })
    throw ($n + ' [' + (($r -split "`n" | Where-Object { $_.Trim() } | Select-Object -Last 1) -replace '\s+', ' ').Trim() + ']')
  }
  $s = Kos @('-s', $kim, 'shell', "dumpsys package $PK | grep versionName") 30; Bildir ('Kuruldu: Egemen ' + ([regex]::Match($s, 'versionName=(\S+)').Groups[1].Value)) 'Green'
  [void](Kos @('-s', $kim, 'shell', "monkey -p $PK -c android.intent.category.LAUNCHER 1") 30)
  Bildir 'SONUÇ: TAMAM. Egemen telefonda açıldı, kabloyu çıkarabilirsiniz.' 'Green'; exit 0
} catch { Bildir ('SONUÇ: YAPILAMADI — ' + $_.Exception.Message) 'Red'; exit 1 }
