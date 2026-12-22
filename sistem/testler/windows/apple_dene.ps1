$ErrorActionPreference='Continue'; $ProgressPreference='SilentlyContinue'
$e="$env:TEMP\iTunes64Setup.exe"; Invoke-WebRequest -UseBasicParsing -Uri 'https://www.apple.com/itunes/download/win64' -OutFile $e; "SNC boyut $((Get-Item $e).Length) surum $((Get-Item $e).VersionInfo.FileVersion)"
$g="C:\itx"; $p=Start-Process $e -ArgumentList "/extract $g" -Wait -PassThru; "SNC extract kod $($p.ExitCode)"; if (-not (Test-Path $g)) { New-Item -ItemType Directory $g | Out-Null; & 7z x -y "-o$g" $e | Select-Object -Last 3 | % { "SNC 7z $_" } }
Get-ChildItem $g -Recurse | Select-Object -First 40 | % { "SNC dosya $($_.FullName) $($_.Length)" }
$m=Get-ChildItem $g -Recurse -Filter 'AppleMobileDeviceSupport*.msi' | Select-Object -First 1
if ($m) { $p=Start-Process msiexec -ArgumentList "/i `"$($m.FullName)`" /qn /norestart" -Wait -PassThru; "SNC msi kod $($p.ExitCode)" }
Get-Service | ? Name -match 'Apple|Bonjour' | % { "SNC hizmet $($_.Name) $($_.Status)" }
Start-Sleep 5; "SNC kapi $((Test-NetConnection 127.0.0.1 -Port 27015 -WarningAction SilentlyContinue).TcpTestSucceeded)"
winget --version | % { "SNC winget $_" }
winget search --id 9NP83LWLPZ9K --source msstore --accept-source-agreements 2>&1 | Select-Object -Last 4 | % { "SNC magaza $_" }
winget show -e --id Apple.iTunes --accept-source-agreements 2>&1 | Select-String 'Version|Url|Type' | % { "SNC it $_" }
winget search apple --accept-source-agreements 2>&1 | Select-String -Pattern '^\S.*Apple\.' | % { "SNC paket $_" }
