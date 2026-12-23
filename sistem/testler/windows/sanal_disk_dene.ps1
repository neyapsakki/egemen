. (Join-Path $PSScriptRoot 'disk-ortak.ps1'); $script:h = 0
function D($ad, $k, $ek = '') { if (-not $k) { $script:h++ }; Write-Host ("SNC {0} {1} {2}" -f $(if ($k) { 'OK  ' } else { 'HATA' }), $ad, "$ek") }
"PS $($PSVersionTable.PSVersion) $((Get-CimInstance Win32_OperatingSystem).Caption)"
$V = 'C:\veren'; [void](New-Item -ItemType Directory -Force $V, 'C:\ozel\Belgeler'); 'gizli' | Set-Content 'C:\ozel\Belgeler\a.txt'; $K = RastgeleAnahtar
HesapHazirla 'denemedisk' $K 'deneme'; HesapHazirla 'denemeozel' 'Ozel.Deneme-1' 'deneme'
KlasorKilitle $V @("$env:COMPUTERNAME\denemedisk:(OI)(CI)M")
D 'paylaşım' ((PaylasimAc 'Deneme$' $V 'denemedisk' 'FullAccess' 'x') -eq 'TAMAM'); D 'özel paylaşım' ((PaylasimAc 'Belgelerim ğü' 'C:\ozel\Belgeler' 'denemeozel' 'ChangeAccess' 'x') -eq 'TAMAM')
D 'aynı ad başka klasör ezilmez' ((PaylasimAc 'Deneme$' 'C:\ozel' 'denemedisk' 'FullAccess' 'x') -like 'ATLANDI*')
$f = "$V\disk.vhdx"; D 'disk dosyası 3 TB' ((DiskDosyasiYap $f 3072 'DENEME') -eq 'YAPILDI') ("dosya boyu {0} MB" -f [Math]::Round((Get-Item $f).Length / 1MB)); D 'ikinci kez dokunmaz' ((DiskDosyasiYap $f 3072 'DENEME') -eq 'VARDI')
D 'grup yok' (-not (Get-LocalGroup | Where-Object { (Get-LocalGroupMember $_ -ErrorAction SilentlyContinue).Name -like '*\deneme*' }))
$b = @{ sunucu = $env:COMPUTERNAME; paylasim = 'Deneme$'; dosya = 'disk.vhdx'; hesap = 'denemedisk'; anahtar = $K; harf = 'S' }
AnahtarSakla 'C:\ProgramData\DenemeDisk' $b; $b2 = AnahtarOku 'C:\ProgramData\DenemeDisk'; D 'anahtar saklandı' ($b2.anahtar -eq $K); D 'anahtar düz yazı değil' (-not ([Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes('C:\ProgramData\DenemeDisk\baglanti.bin')).Contains($K)))
$r = DiskBagla $b2; D 'bağlandı' $r.tamam ("$($r.harf) $($r.ne)"); Get-Disk | ForEach-Object { "   disk $($_.Number) konum=$($_.Location) tür=$($_.BusType) boy=$([Math]::Round($_.Size/1GB))GB" }
$H = $r.harf + ':\'; $di = New-Object IO.DriveInfo $H; D 'gerçek disk gibi (Fixed, NTFS, 3 TB)' ($di.DriveType -eq 'Fixed' -and $di.DriveFormat -eq 'NTFS' -and $di.TotalSize -gt 2.9TB) "$($di.DriveType) $($di.VolumeLabel)"
Copy-Item C:\Windows\System32\whoami.exe ($H + 'prog.exe'); D 'program oradan çalışıyor' ((& ($H + 'prog.exe')) -match '\\'); $z = HizOlc $H 512; D 'hız ölçümü' ($z.oku -gt 0) "yaz $($z.yaz) oku $($z.oku) MB/sn"
$g = [guid]::NewGuid().ToString(); $g | Set-Content ($H + 'kalsin.txt'); $r = DiskBagla $b2; D 'ikinci çağrı: zaten bağlı' ($r.ne -eq 'zaten bağlı')
D 'yanlış parola girmez' (-not (& { $q = @{} + $b; $q.anahtar = 'yanlis'; $q.sunucu = 'localhost'; (DiskBagla $q).tamam }))
# SYSTEM göreviyle (açılışta olacağı gibi)
D 'koparıldı' (DiskKopar $b2)
$k = @"
. '$PSScriptRoot\disk-ortak.ps1'; `$r = DiskBagla (AnahtarOku 'C:\ProgramData\DenemeDisk'); (`$r | ConvertTo-Json -Compress) | Set-Content C:\veren-sonuc.txt
"@; $k | Set-Content C:\gorev.ps1 -Encoding UTF8
[void](Register-ScheduledTask -TaskName DenemeDisk -Force -Action (New-ScheduledTaskAction -Execute powershell.exe -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\gorev.ps1') -Principal (New-ScheduledTaskPrincipal -UserId SYSTEM -RunLevel Highest))
function GorevKos { Remove-Item C:\veren-sonuc.txt -ErrorAction SilentlyContinue; Start-ScheduledTask DenemeDisk; for ($i = 0; $i -lt 120 -and -not (Test-Path C:\veren-sonuc.txt); $i++) { Start-Sleep 1 }; Start-Sleep 1; Get-Content C:\veren-sonuc.txt -ErrorAction SilentlyContinue }
$s = GorevKos; D 'görev (SYSTEM) bağladı' ($s -match '"tamam":true') $s; Start-Sleep 5; D 'görev bitince disk duruyor, veri yerinde' ((Get-Content ($H + 'kalsin.txt') -ErrorAction SilentlyContinue) -eq $g)
# bağlantı kopması: yazarken sunucu hizmeti 40 sn durur
$is = Start-Job { param($H) try { $s = [IO.File]::Create($H + 'akis.bin'); $t = New-Object byte[] 1MB; for ($i = 0; $i -lt 400; $i++) { $s.Write($t, 0, $t.Length); $s.Flush($true); Start-Sleep -Milliseconds 100 }; $s.Dispose(); 'YAZMA BITTI' } catch { 'YAZMA KESILDI: ' + $_.Exception.Message } } -ArgumentList $H
Start-Sleep 5; Get-SmbOpenFile | Close-SmbOpenFile -Force; Stop-Service LanmanServer -Force; Start-Sleep 40; Start-Service LanmanServer; Start-Sleep 5
[void](Wait-Job $is -Timeout 90); "   " + (Receive-Job $is); Remove-Job $is -Force
"   kopma sonrası canlı mı: $(HarfCanli $r.harf)"; $s = GorevKos; D 'kopma sonrası görev yeniden bağladı' ($s -match '"tamam":true') $s; D 'eski veri yerinde' ((Get-Content ($H + 'kalsin.txt') -ErrorAction SilentlyContinue) -eq $g)
$e = $ErrorActionPreference; $ErrorActionPreference = 'Continue'; $c = (& chkdsk.exe ($H.TrimEnd('\')) 2>&1) -join ' '; $ck = $LASTEXITCODE; $ErrorActionPreference = $e; D 'dosya düzeni sağlam (chkdsk)' ($ck -eq 0) "kod $ck"
# özel paylaşım: parola ister
try { [void](New-SmbMapping -RemotePath "\\127.0.0.1\Belgelerim ğü" -UserName "$env:COMPUTERNAME\denemeozel" -Password 'Ozel.Deneme-1'); D 'özel klasör doğru parolayla açılıyor' ((Get-Content "\\127.0.0.1\Belgelerim ğü\a.txt") -eq 'gizli'); Get-SmbMapping | Remove-SmbMapping -Force } catch { D 'özel klasör' $false $_ }
$y = $false; try { [void](New-SmbMapping -RemotePath "\\127.0.0.1\Belgelerim ğü" -UserName "$env:COMPUTERNAME\denemedisk" -Password $K); [void](Get-ChildItem "\\127.0.0.1\Belgelerim ğü" -ErrorAction Stop); $y = $true } catch { "   ret: $($_.Exception.Message.Trim())" }; D 'disk hesabı özel klasöre GİREMEZ' (-not $y)
Get-SmbMapping | Remove-SmbMapping -Force -ErrorAction SilentlyContinue; [void](DiskKopar $b2); HesapSil 'denemedisk'; HesapSil 'denemeozel'; D 'hesaplar silindi' (-not (Get-LocalUser | Where-Object Name -like 'deneme*'))
Write-Host "SNC SONUÇ $(if ($script:h) { "HATA $script:h" } else { 'HATASIZ' })"; exit $script:h
