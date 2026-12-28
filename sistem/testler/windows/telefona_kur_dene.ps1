$ErrorActionPreference = 'Stop'; $script:hata = 0; $D = 'C:\dnm telefon'; [void](New-Item -ItemType Directory -Force $D); Copy-Item "$PSScriptRoot\telefona-kur.ps1" $D
function D($ad, $k, $ek = '') { if (-not $k) { $script:hata++ }; Write-Host ("SNC {0} {1} {2}" -f $(if ($k) { 'OK  ' } else { 'HATA' }), $ad, "$ek") }
"PS $($PSVersionTable.PSVersion)"
# sahte adb (gerçek .exe): durum dosyasından cevap verir
Add-Type -OutputAssembly "$D\adb.exe" -OutputType ConsoleApplication -TypeDefinition @'
using System; using System.IO; using System.Linq;
class A { static int Main(string[] a) { string d = AppDomain.CurrentDomain.BaseDirectory; File.AppendAllText(d + "cagri.txt", string.Join("|", a) + "\n"); string k = string.Join(" ", a); string m = File.ReadAllText(d + "durum.txt").Trim();
 if (k == "devices") { int n = File.Exists(d + "n.txt") ? int.Parse(File.ReadAllText(d + "n.txt")) : 0; File.WriteAllText(d + "n.txt", (n + 1).ToString()); Console.Write("List of devices attached\r\n"); if (m == "yok") return 0; if (n == 0) return 0; if (n == 1) { Console.Write("ABC123\tunauthorized\r\n"); return 0; } Console.Write("ABC123\tdevice\r\n\r\n"); return 0; }
 if (k.Contains("getprop")) { Console.Write("CPH1234\n"); return 0; }
 if (k.Contains("install")) { if (!File.Exists(a.Last())) { Console.Error.Write("adb: failed to stat " + a.Last()); return 1; } if (m == "red") { Console.Error.Write("adb: failed to install x.apk: Failure [INSTALL_FAILED_USER_RESTRICTED: Install canceled by user]\n"); return 1; } Console.Write("Performing Streamed Install\nSuccess\n"); return 0; }
 if (k.Contains("dumpsys")) { Console.Write("    versionName=1.0.x\n"); return 0; } return 0; } }
'@
$env:EGEMEN_ADB = "$D\adb.exe"
function Kos2($m, $bekle = 60) { $m | Set-Content "$D\durum.txt"; Remove-Item "$D\n.txt", "$D\cagri.txt" -ErrorAction SilentlyContinue; $env:EGEMEN_BEKLE = "$bekle"; $e = $ErrorActionPreference; $ErrorActionPreference = 'Continue'; & powershell -NoProfile -ExecutionPolicy Bypass -File "$D\telefona-kur.ps1" 2>&1 | ForEach-Object { Write-Host "      $_" }; $script:kod = $LASTEXITCODE; $ErrorActionPreference = $e; $m = [IO.File]::ReadAllText("$D\telefona-kur-sonuc.txt"); Write-Host "      [kod=$($script:kod) uzunluk=$($m.Length)]"; return $m }
$t = Kos2 'iyi'; D 'indi, özeti tuttu, izin bekledi, kurdu' ($kod -eq 0 -and $t -match 'hazır, sağlam' -and $t -match 'izin verilsin' -and $t -match 'SONUÇ: TAMAM')
D 'uygulama açıldı' ((Get-Content "$D\cagri.txt" -Raw) -match 'monkey\|-p\|com.bilgin.egemen'); $a = Get-Item "$D\Egemen-*.apk"; $z = $a.LastWriteTime
$t = Kos2 'red'; D 'telefon reddedince sebep yazıldı' ($kod -eq 1 -and $t -match 'USB üzerinden yükleme' -and $t -match 'USER_RESTRICTED'); D 'ikinci kez indirmedi' ((Get-Item $a.FullName).LastWriteTime -eq $z)
[IO.File]::WriteAllText($a.FullName, 'bozuk'); $t = Kos2 'yok' 4; D 'bozuk dosya yeniden indi' ((Get-Item $a.FullName).Length -gt 1e8); D 'telefon yoksa süre dolunca durur' ($kod -eq 1 -and $t -match 'Telefon görülmedi')
function Kos3($m, $bekle) { $env:EGEMEN_BEKLE = "$bekle"; $q = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList ('-NoProfile -ExecutionPolicy Bypass -File "{0}\telefona-kur.ps1"' -f $D); [void]$q.Handle; if (-not $q.WaitForExit(150000)) { $q.Kill(); $script:kod = 99 } else { $script:kod = $q.ExitCode }; return [IO.File]::ReadAllText("$D\telefona-kur-sonuc.txt") }
# Asıl gibi: adb hiç yok → Google'dan iner, imzası denetlenir, telefon beklenir
$env:EGEMEN_ADB = "C:\yok\adb.exe"
$t = Kos3 'yok' 6; D 'kablo programı yokken indi, telefonu bekledi' ($kod -eq 1 -and $t -match 'Google' -and $t -match 'Telefon bekleniyor' -and $t -match 'Telefon görülmedi' -and (Test-Path "$D\platform-tools\adb.exe") -and -not (Test-Path "$D\kablo.zip") -and -not (Test-Path "$D\kablo-gecici")) $t
$t = Kos3 'yok' 4; D 'ikinci kez indirmedi (kablo programı)' ($t -notmatch 'iniyor' -and $t -match 'Telefon görülmedi') $t; & "$D\platform-tools\adb.exe" kill-server 2>$null; Get-Process adb -ErrorAction SilentlyContinue | Stop-Process -Force
Write-Host "SNC SONUÇ $(if ($script:hata) { "HATA $script:hata" } else { 'HATASIZ' })"; exit $script:hata
