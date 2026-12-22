# Gerçek Windows PowerShell 5.1: kurulumdaki StudyoKur işlevi, sahte Asıl klasöründe baştan sona.
$ErrorActionPreference = 'Continue'; [Console]::OutputEncoding = [Text.Encoding]::UTF8
$ps = Join-Path $PWD 'sistem\kurulum\egemen-kur.ps1'
$er = $null; $agac = [Management.Automation.Language.Parser]::ParseFile($ps, [ref]$null, [ref]$er)
"SNC ayristirma hatasi: $($er.Count) (PS $($PSVersionTable.PSVersion))"; $er | % { "SNC $_" }
$K = 'C:\BilginEkip'; New-Item -ItemType Directory -Force "$K\gunluk" | Out-Null; $script:LOG = "$K\gunluk\k.txt"; $sonuc = New-Object Collections.ArrayList
Copy-Item sistem\bilgin-ekip\* $K -Recurse; python -m venv "$K\venv"; $PY = "$K\venv\Scripts\python.exe"
foreach ($f in $agac.FindAll({ $args[0] -is [Management.Automation.Language.FunctionDefinitionAst] }, $false)) { . ([scriptblock]::Create(($f.Extent.Text -replace '1GB -lt 25','1GB -lt 5'))) }
$env:PYTHONUTF8 = '1'; $env:JAVA_HOME = ''; $env:ANDROID_HOME = ''; $env:ANDROID_SDK_ROOT = ''
"SNC bos disk $([int]((Get-PSDrive C).Free/1GB)) GB"
$t = Get-Date; StudyoKur $K $PY; "SNC ilk kurulum $([int]((Get-Date)-$t).TotalSeconds) sn"; Get-Content $script:LOG -Encoding UTF8 | % { "SNC   $_" }
$t = Get-Date; StudyoKur $K $PY; "SNC ikinci basis $([int]((Get-Date)-$t).TotalSeconds) sn"
"bilim`r`n`r`n" | cmd /c "$K\STUDYO-KUR.cmd" | % { "SNC cmd: $_" }
"SNC boyut $([math]::Round((Get-ChildItem $K\studyo -Recurse -File | Measure-Object Length -Sum).Sum/1GB,1)) GB"
$sonuc | % { "SNC SONUC $_" }
if ($er.Count -or -not ($sonuc -match 'hazır \(10 alan')) { exit 1 }
