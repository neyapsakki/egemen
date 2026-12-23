# Diski KULLANAN bilgisayar: ağdaki disk dosyasını gerçek disk gibi bağlar, açılışta ve uykudan dönünce kendiliğinden yeniden bağlar. Ayarlar disk-al.json'da.
param([string]$Is = 'kur')
. (Join-Path $PSScriptRoot 'disk-ortak.ps1')
$A = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'disk-al.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
$PROG = Join-Path $env:ProgramFiles $A.klasor; $VERI = Join-Path $env:ProgramData $A.klasor; $L = New-Object Collections.ArrayList
$SON = $(if ($Is -eq 'bagla') { Join-Path $VERI 'gunluk.txt' } else { Join-Path $PSScriptRoot $A.sonuc })
function Bildir($m, $renk = 'Gray') { Write-Host $m -ForegroundColor $renk; [void]$L.Add((Get-Date).ToString('HH:mm:ss') + ' ' + $m); if ($Is -eq 'kur' -or $Is -eq 'geri') { [IO.File]::WriteAllText($SON, ($L -join "`r`n") + "`r`n", (New-Object Text.UTF8Encoding $true)) } }
function OzelKapat($adlar) { foreach ($n in $adlar) { Get-SmbMapping -ErrorAction SilentlyContinue | Where-Object { $_.RemotePath -ieq "\\$($A.sunucu)\$n" } | Remove-SmbMapping -Force -ErrorAction SilentlyContinue } }
function OzelAc($adlar, $parola) { foreach ($n in $adlar) { [void](New-SmbMapping -RemotePath "\\$($A.sunucu)\$n" -UserName "$($A.sunucu)\$($A.ozelHesap)" -Password $parola -Persistent $false) } }
if ($Is -eq 'bagla') {      # zamanlanmış görev (SYSTEM)
  $m = New-Object Threading.Mutex($false, 'Global\AgDiskiBagla'); if (-not $m.WaitOne(0)) { exit 0 }
  try { $b = AnahtarOku $VERI; $r = DiskBagla $b; if ($r.tamam) { try { SinirUygula $b $r.harf } catch { Add-Content -LiteralPath $SON -Value ((Get-Date).ToString('dd.MM HH:mm:ss') + ' sınır: ' + $_.Exception.Message) -Encoding UTF8 } } } catch { $r = @{ tamam = $false; ne = $_.Exception.Message } } finally { $m.ReleaseMutex() }
  $durum = Join-Path $VERI 'durum.txt'; $yeni = "$($r.tamam)|$($r.harf)|$($r.ne)"; $onceki = $(if (Test-Path $durum) { [IO.File]::ReadAllText($durum) } else { '' })
  [IO.File]::WriteAllText($durum, $yeni); if ($yeni -ne $onceki) { Add-Content -LiteralPath $SON -Value ((Get-Date).ToString('dd.MM HH:mm:ss') + ' ' + $yeni) -Encoding UTF8 }
  exit $(if ($r.tamam) { 0 } else { 1 })
}
if ($Is -eq 'ozel') {      # masaüstü kısayolu: her seferinde şifre sorar, «Kapat»a basınca ya da 1 saat sonra erişim biter
  Add-Type -AssemblyName System.Windows.Forms, System.Drawing; $ad = @([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'ozel.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json | ForEach-Object { $_ })
  $f = New-Object Windows.Forms.Form; $f.Text = $A.ozelBaslik; $f.ClientSize = New-Object Drawing.Size(420, 170); $f.FormBorderStyle = 'FixedDialog'; $f.MaximizeBox = $false; $f.StartPosition = 'CenterScreen'; $f.Font = New-Object Drawing.Font('Segoe UI', 12); $f.TopMost = $true
  $y = New-Object Windows.Forms.Label; $y.Text = 'Şifreyi yazın:'; $y.SetBounds(20, 15, 380, 50); $k = New-Object Windows.Forms.TextBox; $k.SetBounds(20, 65, 380, 34); $d = New-Object Windows.Forms.Button; $d.Text = 'Aç'; $d.SetBounds(230, 115, 170, 42)
  $f.Controls.AddRange(@($y, $k, $d)); $f.AcceptButton = $d; $z = New-Object Windows.Forms.Timer; $z.Interval = 3600000; $z.Add_Tick({ $f.Close() }); $script:acik = $false
  $d.Add_Click({
    if ($script:acik) { $f.Close(); return }
    try { OzelKapat $ad; OzelAc $ad $k.Text.Trim(); $script:acik = $true; $k.Text = ''; $k.Visible = $false; $y.Text = 'Klasörler açık. İşiniz bitince «Kapat»a basın.'; $d.Text = 'Kapat'; $f.TopMost = $false; $z.Start(); Start-Process explorer.exe "\\$($A.sunucu)" }
    catch { OzelKapat $ad; $k.Text = ''; $y.Text = $(if ($_.Exception.Message -match 'password|parola|1326') { 'Şifre yanlış. Yeniden yazın:' } else { 'Açılamadı: ' + $_.Exception.Message.Trim() }); $k.Focus() }
  })
  [void]$f.ShowDialog(); OzelKapat $ad; exit 0
}
try {
  if (-not (YoneticiMi)) { throw 'Yönetici izni gerekiyor. İzin penceresinde «Evet» deyin.' }
  if ($Is -eq 'geri') {
    Unregister-ScheduledTask -TaskName $A.gorev -Confirm:$false -ErrorAction SilentlyContinue; if (Test-Path (Join-Path $VERI 'baglanti.bin')) { if (-not (DiskKopar (AnahtarOku $VERI))) { throw 'Disk ayrılamadı: oradan açık program ya da oyun varsa kapatıp yeniden deneyin.' } }
    Remove-Item (Join-Path ([Environment]::GetFolderPath('CommonDesktopDirectory')) ($A.ozelBaslik + '.lnk')) -ErrorAction SilentlyContinue; Remove-Item $VERI, $PROG -Recurse -Force -ErrorAction SilentlyContinue; Bildir 'GERİ ALINDI. Disk ayrıldı; içindekiler karşı bilgisayarda duruyor.' 'Green'; exit 0
  }
  Bildir '== Ağ diski bağlanıyor' 'Cyan'; Bildir ('Kablo hızı: ' + ((Get-NetAdapter -Physical | Where-Object Status -eq 'Up' | ForEach-Object { "$($_.Name) $($_.LinkSpeed)" }) -join ', '))
  $kok = "\\$($A.sunucu)\$($A.kurPaylasim)"; $bilgi = $null
  for ($dn = 0; $dn -lt 5 -and -not $bilgi; $dn++) {
    if ($env:DISK_DENEME_PAROLA) { $parola = $env:DISK_DENEME_PAROLA } else { Write-Host ''; Write-Host $A.parolaSorusu -ForegroundColor Yellow; $parola = "$(Read-Host 'Şifre (yazdığınız görünür), sonra Enter')".Trim() }
    try { [void](New-SmbMapping -RemotePath $kok -UserName "$($A.sunucu)\$($A.ozelHesap)" -Password $parola -Persistent $false); $bilgi = [IO.File]::ReadAllText("$kok\bilgi.json", [Text.Encoding]::UTF8) | ConvertFrom-Json }
    catch { Bildir ('Olmadı: ' + $_.Exception.Message.Trim()) 'Red'; if ($env:DISK_DENEME_PAROLA) { throw } } finally { Get-SmbMapping -ErrorAction SilentlyContinue | Where-Object { $_.RemotePath -ieq $kok } | Remove-SmbMapping -Force -ErrorAction SilentlyContinue }
  }
  if (-not $bilgi) { throw 'Beş denemede bağlanılamadı.' }
  AnahtarSakla $VERI ([pscustomobject]@{ sunucu = $A.sunucu; paylasim = $bilgi.paylasim; dosya = $bilgi.dosya; hesap = $bilgi.hesap; anahtar = $bilgi.anahtar; harf = $A.harf })
  [void](New-Item -ItemType Directory -Force -Path $PROG); foreach ($n in 'disk-ortak.ps1', 'disk-al.ps1', 'disk-al.json') { Copy-Item (Join-Path $PSScriptRoot $n) $PROG -Force }; [IO.File]::WriteAllText((Join-Path $PROG 'ozel.json'), (ConvertTo-Json @($bilgi.ozel) -Compress), (New-Object Text.UTF8Encoding $false))
  $kos = '-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File "{0}" -Is bagla' -f (Join-Path $PROG 'disk-al.ps1')
  $t = @((New-ScheduledTaskTrigger -AtStartup), (New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)))
  $o = Get-CimClass -Namespace Root/Microsoft/Windows/TaskScheduler -ClassName MSFT_TaskEventTrigger; $u = New-CimInstance -CimClass $o -ClientOnly; $u.Enabled = $true; $u.Subscription = '<QueryList><Query Id="0" Path="System"><Select Path="System">*[System[Provider[@Name=''Microsoft-Windows-Power-Troubleshooter''] and EventID=1]]</Select></Query></QueryList>'; $t += $u
  [void](Register-ScheduledTask -TaskName $A.gorev -Force -Action (New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $kos) -Trigger $t -Principal (New-ScheduledTaskPrincipal -UserId 'SYSTEM' -RunLevel Highest) -Settings (New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 10)))
  $durum = Join-Path $VERI 'durum.txt'; Remove-Item $durum -ErrorAction SilentlyContinue; Start-ScheduledTask -TaskName $A.gorev; for ($i = 0; $i -lt 120 -and -not (Test-Path $durum); $i++) { Start-Sleep 1 }; Start-Sleep 1
  $s = $(if (Test-Path $durum) { [IO.File]::ReadAllText($durum) } else { 'False||görev cevap vermedi' }) -split '\|'; if ($s[0] -ne 'True') { throw "Disk bağlanamadı: $($s[2])" }
  $H = $s[1] + ':\'; $di = New-Object IO.DriveInfo $H; Bildir ("Disk bağlandı: {0} «{1}», {2:N0} GB boş (sınır {3:N0} GB; artırmak Depo'dan)" -f $H, $di.VolumeLabel, ($di.AvailableFreeSpace / 1GB), ($di.TotalSize / 1GB)) 'Green'
  $w = New-Object -ComObject WScript.Shell; $gl = Join-Path $PROG 'kisayol.lnk'; $q = $w.CreateShortcut($gl); $q.TargetPath = 'powershell.exe'; $q.Arguments = '-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "{0}" -Is ozel' -f (Join-Path $PROG 'disk-al.ps1'); $q.IconLocation = 'imageres.dll,54'; $q.Save(); Move-Item -LiteralPath $gl -Destination (Join-Path ([Environment]::GetFolderPath('CommonDesktopDirectory')) ($A.ozelBaslik + '.lnk')) -Force
  Bildir "Masaüstüne «$($A.ozelBaslik)» kısayolu kondu; her açılışta şifre sorar." 'Green'; $z = HizOlc $H $(if ($env:DISK_DENEME_PAROLA) { 256 } else { 2048 }); Bildir "Ağ üzerinden hız: okuma $($z.oku) MB/sn, yazma $($z.yaz) MB/sn"; Bildir 'SONUÇ: TAMAM' 'Green'; exit 0
} catch { Bildir ('SONUÇ: YAPILAMADI — ' + $_.Exception.Message) 'Red'; exit 1 }
