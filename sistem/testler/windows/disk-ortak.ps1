# Ortak parçalar: bir bilgisayardaki klasörde büyüyen bir disk dosyası açar, ötekinde gerçek disk gibi bağlar. Adlar dışarıdan verilir.
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch { }
# pencereye dokununca Windows «seç» kipine geçip programı donduruyordu (23.12): kapalı
try { Add-Type -Name K -Namespace AgDiskiKonsol -MemberDefinition '[DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int h); [DllImport("kernel32.dll")] public static extern bool GetConsoleMode(IntPtr h, out uint m); [DllImport("kernel32.dll")] public static extern bool SetConsoleMode(IntPtr h, uint m);'; $kh = [AgDiskiKonsol.K]::GetStdHandle(-10); $km = [uint32]0; if ([AgDiskiKonsol.K]::GetConsoleMode($kh, [ref]$km)) { [void][AgDiskiKonsol.K]::SetConsoleMode($kh, (($km -bor 0x80) -band 0xFFFFFFBF)) } } catch { }
function YoneticiMi { return ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) }
function RastgeleAnahtar { $b = New-Object byte[] 30; $r = [Security.Cryptography.RandomNumberGenerator]::Create(); $r.GetBytes($b); $r.Dispose(); return 'Aa1' + ([Convert]::ToBase64String($b) -replace '[+/=]', 'x') }
function DiskpartKos([string[]]$satirlar) {
  $f = [IO.Path]::GetTempFileName(); [IO.File]::WriteAllText($f, ($satirlar -join "`r`n") + "`r`n", [Text.Encoding]::Default)
  $e = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  try { $o = & diskpart.exe /s $f 2>&1 | ForEach-Object { "$_" }; $script:DPKOD = $LASTEXITCODE; return ($o -join "`n") } finally { $ErrorActionPreference = $e; Remove-Item $f -Force }
}
# --- diski veren bilgisayar
function HesapHazirla($ad, $anahtar, $aciklama) {      # yalnız ağdan kullanılan hesap: hiçbir gruba girmez, giriş ekranında görünmez
  $s = ConvertTo-SecureString $anahtar -AsPlainText -Force
  if (Get-LocalUser -Name $ad -ErrorAction SilentlyContinue) { Set-LocalUser -Name $ad -Password $s -PasswordNeverExpires $true; Enable-LocalUser -Name $ad }
  else { [void](New-LocalUser -Name $ad -Password $s -Description $aciklama -PasswordNeverExpires -AccountNeverExpires -UserMayNotChangePassword) }
  $r = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\SpecialAccounts\UserList'; if (-not (Test-Path $r)) { [void](New-Item -Path $r -Force) }
  [void](New-ItemProperty -Path $r -Name $ad -Value 0 -PropertyType DWord -Force)
}
function HesapSil($ad) { Remove-LocalUser -Name $ad -ErrorAction SilentlyContinue; Remove-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\SpecialAccounts\UserList' -Name $ad -ErrorAction SilentlyContinue }
function KlasorKilitle($yol, [string[]]$haklar) {      # yalnız sistem, yöneticiler ve verilen hesaplar
  $a = @($yol, '/inheritance:r', '/grant:r', '*S-1-5-18:(OI)(CI)F', '*S-1-5-32-544:(OI)(CI)F') + $haklar + '/Q'
  $e = $ErrorActionPreference; $ErrorActionPreference = 'Continue'; try { $o = & icacls.exe @a 2>&1; $k = $LASTEXITCODE } finally { $ErrorActionPreference = $e }
  if ($k -ne 0) { throw "Klasör izni ayarlanamadı: $o" }
}
function PaylasimAc($ad, $yol, $hesap, $hak, $aciklama) {      # $hak: FullAccess, ChangeAccess, ReadAccess
  $e = Get-SmbShare -Name $ad -ErrorAction SilentlyContinue
  if ($e) { if ($e.Path.TrimEnd('\') -ne $yol.TrimEnd('\')) { return "ATLANDI: $ad adıyla başka bir paylaşım zaten var" }; Remove-SmbShare -Name $ad -Force }
  $p = @{ Name = $ad; Path = $yol; Description = $aciklama; CachingMode = 'None'; FolderEnumerationMode = 'AccessBased' }; $p[$hak] = "$env:COMPUTERNAME\$hesap"
  [void](New-SmbShare @p); return 'TAMAM'
}
function DiskDosyasiYap($dosya, $tavan, $ilk, $etiket) {      # doldukça büyür, baştan yer kaplamaz; $ilk = başlangıç sınırı. Var olan dosyaya ASLA dokunmaz
  if (Test-Path -LiteralPath $dosya) { return 'VARDI' }
  $o = DiskpartKos @("create vdisk file=`"$dosya`" maximum=$($tavan * 1024) type=expandable", 'attach vdisk', 'convert gpt', "create partition primary size=$($ilk * 1024)", "format fs=ntfs quick label=`"$etiket`"", 'detach vdisk')
  if ($script:DPKOD -ne 0 -or -not (Test-Path -LiteralPath $dosya)) { [void](DiskpartKos @("select vdisk file=`"$dosya`"", 'detach vdisk')); throw "Disk dosyası hazırlanamadı.`n$o" }
  return 'YAPILDI'
}
# --- diski kullanan bilgisayar
function AnahtarSakla($klasor, $deger) {
  Add-Type -AssemblyName System.Security; [void](New-Item -ItemType Directory -Force -Path $klasor); KlasorKilitle $klasor @()
  $j = [Text.Encoding]::UTF8.GetBytes(($deger | ConvertTo-Json -Compress)); [IO.File]::WriteAllBytes((Join-Path $klasor 'baglanti.bin'), [Security.Cryptography.ProtectedData]::Protect($j, $null, 'LocalMachine'))
}
function AnahtarOku($klasor) { Add-Type -AssemblyName System.Security; return ([Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes((Join-Path $klasor 'baglanti.bin')), $null, 'LocalMachine')) | ConvertFrom-Json) }
function BagliDisk($uzak) { $k = $uzak.TrimStart('\'); return (Get-Disk -ErrorAction SilentlyContinue | Where-Object { $_.Location -and $_.Location.ToLower().EndsWith($k.ToLower()) } | Select-Object -First 1) }
function HarfCanli($harf, $sn = 25) {      # takılan bir diskte sonsuza kadar beklememek için ayrı işte yoklanır
  if (-not $harf) { return $false }
  $i = Start-Job { param($h) try { [void][IO.Directory]::GetFileSystemEntries("${h}:\"); 'CANLI' } catch { 'OLU' } } -ArgumentList $harf
  try { if (Wait-Job $i -Timeout $sn) { return ((Receive-Job $i -ErrorAction SilentlyContinue) -contains 'CANLI') } else { return $false } } finally { Remove-Job $i -Force -ErrorAction SilentlyContinue }
}
function DiskHarfi($uzak) { $d = BagliDisk $uzak; if (-not $d) { return $null }; $p = Get-Partition -DiskNumber $d.Number -ErrorAction SilentlyContinue | Where-Object { $_.Type -eq 'Basic' } | Select-Object -First 1; if ($p -and [int]$p.DriveLetter -ne 0) { return [string]$p.DriveLetter }; return $null }
function DiskBagla($b) {      # $b: sunucu, paylasim, dosya, hesap, anahtar, harf. Döner: @{tamam; harf; ne}
  $kok = '\\' + $b.sunucu + '\' + $b.paylasim; $uzak = $kok + '\' + $b.dosya
  $h = DiskHarfi $uzak
  if ($h -and (HarfCanli $h)) { return @{ tamam = $true; harf = $h; ne = 'zaten bağlı' } }
  Get-SmbMapping -ErrorAction SilentlyContinue | Where-Object { $_.RemotePath -ieq $kok } | Remove-SmbMapping -Force -ErrorAction SilentlyContinue
  try { [void](New-SmbMapping -RemotePath $kok -UserName "$($b.sunucu)\$($b.hesap)" -Password $b.anahtar -Persistent $false) } catch { return @{ tamam = $false; harf = $null; ne = 'karşı bilgisayara ulaşılamadı: ' + $_.Exception.Message.Trim() } }
  if (-not (Test-Path -LiteralPath $uzak)) { return @{ tamam = $false; harf = $null; ne = 'disk dosyası bulunamadı' } }
  if (BagliDisk $uzak) { [void](DiskpartKos @("select vdisk file=`"$uzak`"", 'detach vdisk')); Start-Sleep 2 }
  $o = DiskpartKos @("select vdisk file=`"$uzak`"", 'attach vdisk')
  $d = $null; for ($i = 0; $i -lt 20 -and -not $d; $i++) { $d = BagliDisk $uzak; if (-not $d) { Start-Sleep 1 } }
  if (-not $d) { return @{ tamam = $false; harf = $null; ne = "bağlanamadı: $o" } }
  if ($d.IsOffline) { Set-Disk -Number $d.Number -IsOffline $false }; if ($d.IsReadOnly) { Set-Disk -Number $d.Number -IsReadOnly $false }
  $p = Get-Partition -DiskNumber $d.Number | Where-Object { $_.Type -eq 'Basic' } | Select-Object -First 1
  $dolu = @([IO.DriveInfo]::GetDrives() | ForEach-Object { $_.Name.Substring(0, 1) })
  if ([int]$p.DriveLetter -eq 0 -or ([string]$p.DriveLetter -ne $b.harf -and $dolu -notcontains $b.harf)) {
    $h = @(@($b.harf) + @('S', 'T', 'U', 'V', 'W') | Where-Object { $dolu -notcontains $_ })[0]
    if ([int]$p.DriveLetter -eq 0) { $p | Add-PartitionAccessPath -AccessPath "${h}:\" } else { $p | Set-Partition -NewDriveLetter $h }
  }
  for ($i = 0; $i -lt 15; $i++) { $h = DiskHarfi $uzak; if ($h -and (Test-Path "${h}:\")) { break }; Start-Sleep 1 }
  if (HarfCanli $h) { return @{ tamam = $true; harf = $h; ne = 'bağlandı' } }; return @{ tamam = $false; harf = $h; ne = 'bağlandı ama okunamıyor' }
}
function SinirUygula($b, $harf) {      # Depo'nun istediği sınırı uygular (disk açıkken, programlar kapanmadan) ve doluluğu yazar
  $kok = '\\' + $b.sunucu + '\' + $b.paylasim; $hata = $null; $y = Join-Path $kok 'durum.json'
  if (-not (Test-Path -LiteralPath (Join-Path $kok 'sinir.json'))) { try { [void](New-SmbMapping -RemotePath $kok -UserName "$($b.sunucu)\$($b.hesap)" -Password $b.anahtar -Persistent $false) } catch { } }
  try { $ist = [double]([IO.File]::ReadAllText((Join-Path $kok 'sinir.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json).gb } catch { $ist = 0 }
  $p = Get-Partition -DriveLetter $harf; $degisti = $false
  if ($ist -ge 1 -and [Math]::Abs($p.Size - $ist * 1GB) -gt 1GB) {
    try {
      $s = Get-PartitionSupportedSize -DriveLetter $harf; $yeni = [Math]::Min([double]$s.SizeMax, $ist * 1GB)
      if ($yeni -lt $s.SizeMin) { $hata = 'Bu kadar küçültülemiyor; en az {0} GB olmalı.' -f [Math]::Ceiling($s.SizeMin / 1GB) } else { Resize-Partition -DriveLetter $harf -Size ([uint64]([Math]::Floor($yeni / 1MB) * 1MB)); $degisti = $true }
    } catch { $hata = 'Sınır değiştirilemedi: ' + $_.Exception.Message.Trim() }
  }
  $v = Get-Volume -DriveLetter $harf; $d = [Math]::Round(($v.Size - $v.SizeRemaining) / 1GB, 1); $g = [Math]::Round($v.Size / 1GB, 1); $e = $null
  try { $e = [IO.File]::ReadAllText($y, [Text.Encoding]::UTF8) | ConvertFrom-Json } catch { }
  $simdi = [int64]([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())      # diski boşuna uyandırmasın: yalnız değişince ya da günde bir yazılır
  if ($degisti -or -not $e -or [Math]::Abs($e.dolu_gb - $d) -ge 1 -or $e.sinir_gb -ne $g -or "$($e.hata)" -ne "$hata" -or $simdi - $e.zaman -gt 86400) { [IO.File]::WriteAllText($y, (@{ dolu_gb = $d; sinir_gb = $g; zaman = $simdi; hata = $hata } | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding $false)) }
}
function DiskKopar($b) {
  $kok = '\\' + $b.sunucu + '\' + $b.paylasim; $uzak = $kok + '\' + $b.dosya; if (-not (BagliDisk $uzak)) { return $true }
  try { [void](New-SmbMapping -RemotePath $kok -UserName "$($b.sunucu)\$($b.hesap)" -Password $b.anahtar -Persistent $false) } catch { }
  [void](DiskpartKos @("select vdisk file=`"$uzak`"", 'detach vdisk')); Start-Sleep 2
  Get-SmbMapping -ErrorAction SilentlyContinue | Where-Object { $_.RemotePath -ieq $kok } | Remove-SmbMapping -Force -ErrorAction SilentlyContinue; return (-not (BagliDisk $uzak))
}
function HizOlc($kok, $mb = 1024) {      # MB/sn: yazma, okuma (önbelleksiz)
  $f = Join-Path $kok ('hiz-' + [guid]::NewGuid().ToString('N') + '.tmp'); $t = New-Object byte[] (4MB); (New-Object Random).NextBytes($t); $dogrudan = [IO.FileOptions]::WriteThrough; $onbelleksiz = [IO.FileOptions]0x20000000
  try {
    $s = [Diagnostics.Stopwatch]::StartNew(); $y = [IO.FileStream]::new($f, [IO.FileMode]::Create, [IO.FileAccess]::Write, [IO.FileShare]::None, [int]4MB, $dogrudan); for ($i = 0; $i -lt $mb / 4; $i++) { $y.Write($t, 0, $t.Length) }; $y.Flush($true); $y.Dispose(); $yaz = $mb / $s.Elapsed.TotalSeconds
    $s.Restart(); $o = [IO.FileStream]::new($f, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::None, 4096, $onbelleksiz); while ($o.Read($t, 0, $t.Length) -gt 0) { }; $o.Dispose(); $okuma = $mb / $s.Elapsed.TotalSeconds
    return @{ yaz = [Math]::Round($yaz); oku = [Math]::Round($okuma) }
  } finally { Remove-Item $f -Force -ErrorAction SilentlyContinue }
}
