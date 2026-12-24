# kullanıcı adı = bilgisayar adı (işletmedeki bilgisayar gibi): güncelleme denemesi o kullanıcıyla koşar
$ErrorActionPreference='Stop'; $u = $env:COMPUTERNAME; $s = 'Aa1!' + [guid]::NewGuid().ToString('N').Substring(0,12)
New-LocalUser -Name $u -Password (ConvertTo-SecureString $s -AsPlainText -Force) | Out-Null; Add-LocalGroupMember -SID S-1-5-32-544 -Member "$u\$u"
icacls $pwd /grant "${u}:(OI)(CI)F" /T /Q | Out-Null
$py = (Get-Command python).Source
"@echo off`r`nset PYTHONUTF8=1`r`ncd /d $pwd`r`nwhoami > C:\cikti.txt`r`n`"$py`" sistem\testler\yeni25\ekip_guncelle_windows.py >> C:\cikti.txt 2>&1`r`necho BITTI >> C:\cikti.txt" | Set-Content C:\kos.cmd -Encoding ascii
Register-ScheduledTask -TaskName DENEME -Action (New-ScheduledTaskAction -Execute cmd.exe -Argument '/c C:\kos.cmd') -User "$u\$u" -Password $s -RunLevel Highest -Force | Out-Null; Start-ScheduledTask DENEME
for ($i=0; $i -lt 150; $i++) { Start-Sleep 6; if ((Test-Path C:\cikti.txt) -and (Select-String -Path C:\cikti.txt -Pattern '^BITTI' -Quiet)) { break } }
Get-Content C:\cikti.txt -Encoding utf8
