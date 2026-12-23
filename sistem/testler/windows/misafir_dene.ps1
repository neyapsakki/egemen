$ErrorActionPreference = 'Stop'
"PS $($PSVersionTable.PSVersion) $((Get-CimInstance Win32_OperatingSystem).Caption)"
$P = 'Deneme.Parola-19'; $K = "\\$env:COMPUTERNAME"; New-Item -ItemType Directory -Force C:\d1, C:\d2 | Out-Null
New-LocalUser dnmkul -Password (ConvertTo-SecureString $P -AsPlainText -Force) | Out-Null
'icerik' | Set-Content C:\d1\a.txt; 'acik' | Set-Content C:\d2\b.txt
icacls C:\d1 /inheritance:r /grant:r '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' "$env:COMPUTERNAME\dnmkul:(OI)(CI)RX" /T /Q | Out-Null
icacls C:\d2 /grant '*S-1-1-0:(OI)(CI)M' /T /Q | Out-Null
New-SmbShare DnmKur$ -Path C:\d1 -ReadAccess "$env:COMPUTERNAME\dnmkul" -FolderEnumerationMode AccessBased | Out-Null
New-SmbShare Herkes -Path C:\d2 -FullAccess Everyone | Out-Null
$lsa = 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa'; $lw = 'HKLM:\SYSTEM\CurrentControlSet\Services\LanmanWorkstation\Parameters'
"baslangic forceguest=$((Get-ItemProperty $lsa).forceguest) misafir=$((Get-LocalUser Guest).Enabled)"
secedit /export /cfg C:\s.inf /areas USER_RIGHTS | Out-Null; Get-Content C:\s.inf | Select-String 'DenyNetwork|SeNetworkLogon'
function Dene($ad, $kul, $par, $pay, $dos) {
  Get-SmbMapping -ErrorAction SilentlyContinue | Remove-SmbMapping -Force -ErrorAction SilentlyContinue; Get-SmbSession | Close-SmbSession -Force -ErrorAction SilentlyContinue; Start-Sleep 1
  $b = 'baglandi'; $o = '-'; $kim = '-'
  try { [void](New-SmbMapping -RemotePath "$K\$pay" -UserName "$env:COMPUTERNAME\$kul" -Password $par -Persistent $false) } catch { $b = 'BAGLANAMADI ' + $_.Exception.Message.Trim() }
  if ($b -eq 'baglandi') { try { $o = [IO.File]::ReadAllText("$K\$pay\$dos").Trim() } catch { $o = 'OKUNMADI ' + $_.Exception.Message.Trim() }; $kim = (Get-SmbSession | ForEach-Object { $_.ClientUserName }) -join ',' }
  "SNC $ad | $kul $pay | $b | $o | oturum=$kim"
}
function Dortlu($ad) { Dene $ad 'dnmkul' $P 'DnmKur$' 'a.txt'; Dene "$ad yanlis" 'dnmkul' 'yanlis-1' 'DnmKur$' 'a.txt'; Dene "$ad tanimsiz" 'kimse' 'x' 'Herkes' 'b.txt' }
Dortlu '1 misafir kapali'
Enable-LocalUser Guest
(Get-Content C:\s.inf) -replace '^SeDenyNetworkLogonRight.*$', 'SeDenyNetworkLogonRight =' | Set-Content C:\s2.inf -Encoding Unicode; secedit /configure /db C:\s.sdb /cfg C:\s2.inf /areas USER_RIGHTS | Out-Null
Set-ItemProperty $lw AllowInsecureGuestAuth 1 -Type DWord; Set-SmbClientConfiguration -EnableInsecureGuestLogons $true -RequireSecuritySignature $false -Force
Dortlu '2 misafir acik, forceguest=0'
Set-ItemProperty $lsa forceguest 1 -Type DWord
Dortlu '3 forceguest=1'
Set-ItemProperty $lsa forceguest 0 -Type DWord
Dortlu '4 forceguest geri 0'
