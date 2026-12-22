#!/bin/bash
# GERÇEK kur.ps1'i baştan sona (13 bölüm) Linux'ta koşturur. Windows'a özgü komutlar (görev, kayıt defteri, winget, donanım) taklittir;
# ayar yazma ve Python komutları gerçektir. Windows PowerShell 5.1'in iki huyu taklit edilir: tırnak silme ve indirilen listeyi tek nesne verme.
# Kullanım: kur_benzetim.sh <python yolu>
set -e
PYY=${1:-python3}; BURA=$(cd "$(dirname "$0")/../../bilgin-ekip" && pwd); W=${W:-/tmp/kurben}
mkdir -p $W/pkt $W/bin $W/BilginEkip/venv/Scripts $W/BilginEkip/llama/b13029 $W/BilginEkip/modeller/Qwen4-35B-A3B
cp -r $BURA/. $W/pkt/; export W PYY
cat > $W/BilginEkip/venv/Scripts/python.exe <<'P'
#!/bin/bash
echo "PY $*" >> $W/cagri.txt
case "$*" in
 "-m pip"*|"-m playwright"*) exit 0;;
 *"bilgin_ekip ayar-yaz"*|*"bilgin_ekip bagli-mi"*|*"bilgin_ekip durum"*) exec $PYY "$@";;
 *"bilgin_ekip medya-hazirla"*) [ -n "$MEDYA_HATA" ] && { echo "Traceback ... ornek medya hatasi" > $W/BilginEkip/gunluk/komut-hata.txt; exit 1; }; exit 0;;
 *"bilgin_ekip"*) exit 0;;
esac
exec $PYY "$@"
P
printf '#!/bin/bash\n[ "$1" = "--version" ] && echo "version: 13029" >&2 || echo "--load-mode draft-mtp --reasoning-budget --ctx-checkpoints --cache-ram"\n' > $W/BilginEkip/llama/b13029/llama-server.exe
printf '#!/bin/bash\necho "WINGET $*" >> $W/cagri.txt; exit 0\n' > $W/bin/winget
printf '#!/bin/bash\n[ "$1" = "-0p" ] && echo " -V:3.13 C:\\\\Py\\\\python.exe" || echo "C:\\\\Py$1\\\\python.exe"\n' > $W/bin/py
chmod +x $W/bin/* $W/BilginEkip/venv/Scripts/python.exe $W/BilginEkip/llama/b13029/llama-server.exe
head -c 1000 /dev/zero > $W/BilginEkip/modeller/Qwen4-35B-A3B/m-00001.gguf; head -c 1000 /dev/zero > $W/BilginEkip/modeller/Qwen4-35B-A3B/mmproj-BF16.gguf
$PYY - <<'P'
import os,re
w=os.environ["W"]; p=w+"/pkt/program/kurulum/kur.ps1"; s=open(p,encoding="ascii").read()
s=s.replace("'E:\\BilginEkip'","'%s/BilginEkip'"%w).replace("if (Test-Path 'E:\\')","if ($true)")
def yol(m): return m.group(0).replace("\\","/")
s=re.sub(r'\$(?:Kok|Kaynak|hedef|md)\\[^"\r\n]*',yol,s)
open(p,"w").write(s)
P
cat > $W/taklit.ps1 <<'P'
$PSNativeCommandArgumentPassing = 'Legacy'
function K($a) { Add-Content "$env:W/cagri.txt" $a }
function global:Get-CimInstance { if ("$args" -match 'Operating') { [pscustomobject]@{Caption='Windows 11';OSArchitecture='64';BuildNumber=26100;TotalVisibleMemorySize=66000000} } elseif ("$args" -match 'Processor') { [pscustomobject]@{Name='i9';NumberOfCores=24;NumberOfLogicalProcessors=32} } else { [pscustomobject]@{DeviceID='E:';FreeSpace=[int64]200GB;Size=[int64]900GB} } }
function global:Get-NetTCPConnection {} ; function global:Get-Service {}
function global:Invoke-WebRequest { if ("$args" -match 'health') { [pscustomobject]@{StatusCode=200} } else { throw 'yok' } }
function global:Invoke-RestMethod {   # 5.1: liste TEK nesne olarak gelir
  $u = "$args"
  if ($u -match 'llama.cpp') { return [pscustomobject]@{ tag_name='b13029'; assets=@([pscustomobject]@{name='llama-b13029-bin-win-cuda-12.4-x64.zip';size=1;browser_download_url='x'}) } }
  if ($u -match 'gemma') { $l=@([pscustomobject]@{path='README.md';size=1},[pscustomobject]@{path='gemma-UD-Q4_K_XL.gguf';size=1000}) }
  elseif ($u -match 'main/UD') { $l=@([pscustomobject]@{path='UD/m-00001.gguf';size=1000},[pscustomobject]@{path='UD/x.txt';size=3}) }
  else { $l=@([pscustomobject]@{path='mmproj-BF16.gguf';size=1000},[pscustomobject]@{path='b';size=2}) }
  Write-Output -NoEnumerate $l }
function global:curl.exe { $i=[array]::IndexOf($args,'-o'); [IO.File]::WriteAllBytes($args[$i+1], (New-Object byte[] 1000)); $global:LASTEXITCODE = 0 }
function global:Get-ItemProperty { [pscustomobject]@{TdrDelay=$null;HiberbootEnabled=1;AutoAdminLogon='1'} }
foreach ($n in 'New-ItemProperty','Remove-ItemProperty','Add-MpPreference','Set-NetAdapterPowerManagement','Get-NetAdapterAdvancedProperty','Set-NetAdapterAdvancedProperty','New-ScheduledTaskSettingsSet','New-ScheduledTaskAction','New-ScheduledTaskPrincipal','Register-ScheduledTask','Stop-ScheduledTask','Start-ScheduledTask') { Set-Item "function:global:$n" ([scriptblock]::Create("Add-Content `"`$env:W/cagri.txt`" ('$n ' + (`$args -join ' ')); [pscustomobject]@{a=1}")) }
function global:New-ScheduledTaskTrigger { [pscustomobject]@{Delay=''} }
function global:Get-NetAdapter { [pscustomobject]@{Name='Ethernet';Status='Up';MediaType='802.3';InterfaceDescription='Intel';MacAddress='00-00-00-00-00-00'} }
function global:Start-Sleep {}
& "$env:W/pkt/program/kurulum/kur.ps1" -Sessiz
"CIKIS $LASTEXITCODE"
P
export PATH=$W/bin:$PATH BILGIN_EKIP_KOK= DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; : > $W/cagri.txt
pwsh -NoProfile -File $W/taklit.ps1 </dev/null
