$ErrorActionPreference='Continue'
"bilgisayar: $env:COMPUTERNAME  kullanici: $env:USERNAME"
$p = ConvertTo-SecureString 'Aa1!deneme-gecici-9x' -AsPlainText -Force
try { New-LocalUser -Name $env:COMPUTERNAME -Password $p -ErrorAction Stop | Out-Null; 'SNC ayni adli kullanici acildi'; Add-LocalGroupMember -SID S-1-5-32-544 -Member "$env:COMPUTERNAME\$env:COMPUTERNAME" } catch { "SNC acilamadi: $_" }
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument '/c exit'
foreach ($lt in 'S4U','Interactive') {
$k = New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\$env:COMPUTERNAME" -LogonType $lt -RunLevel Highest
try { Register-ScheduledTask -TaskName "D$lt" -TaskPath '\Bilgin\' -Action $a -Principal $k -Force -ErrorAction Stop | Out-Null; "SNC ${lt}: ilk gorev tamam" } catch { "SNC ${lt} ilk: $_" }
$g = Get-ScheduledTask -TaskName "D$lt" -TaskPath '\Bilgin\' ; "SNC geri okunan kullanici adi alan adsiz mi: $($g.Principal.UserId -eq $env:COMPUTERNAME) $($g.Principal.LogonType) $($g.Principal.RunLevel)"
try { Register-ScheduledTask -TaskName "E$lt" -TaskPath '\Bilgin\' -Action $a -Principal $g.Principal -Force -ErrorAction Stop | Out-Null; "SNC ${lt} geri okunanla TAMAM" } catch { "SNC ${lt} geri okunanla HATA: $_" }
$sid = (Get-LocalUser -Name $env:COMPUTERNAME).SID.Value
$k = New-ScheduledTaskPrincipal -UserId $sid -LogonType $g.Principal.LogonType -RunLevel $g.Principal.RunLevel
try { Register-ScheduledTask -TaskName "F$lt" -TaskPath '\Bilgin\' -Action $a -Principal $k -Force -ErrorAction Stop | Out-Null; "SNC ${lt} SID ile TAMAM" } catch { "SNC ${lt} SID ile HATA: $_" }
}
