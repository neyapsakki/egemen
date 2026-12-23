# Gerçek Windows: eksik ekran kartı dosyası (cudart) kurulumda kendiliğinden tamamlanıyor mu?
$ErrorActionPreference = 'Stop'; [Console]::OutputEncoding = [Text.Encoding]::UTF8; $er = $null
$agac = [Management.Automation.Language.Parser]::ParseFile((Join-Path $PWD 'sistem\kurulum\egemen-kur.ps1'), [ref]$null, [ref]$er); "SNC ayristirma hatasi: $($er.Count)"
foreach ($f in $agac.FindAll({ $args[0] -is [Management.Automation.Language.FunctionDefinitionAst] }, $false)) { . ([scriptblock]::Create($f.Extent.Text)) }
function Kos { $script:KOD = 0; 'FreeLLMAPI' }
$K = 'C:\ck'; $d = "$K\llama\b13029"; New-Item -ItemType Directory -Force $d, "$K\program" | Out-Null; $script:LOG = "$K\g.txt"; $sonuc = New-Object Collections.ArrayList
Set-Content "$d\llama-server.exe" x; Set-Content "$d\ggml-cuda.dll" x
'{"olcum":{"a":1},"mcp":{"sunucular":{"masaustu":{"etkin":true,"komut":["serve"]}}},"dis_akil":{"claude_yol":"a","gemini_yol":"b"}}' | Set-Content "$K\ayar.json"
EkipEksikler $K 'python'; EkipEksikler $K 'python'; Get-Content $script:LOG -Encoding UTF8 | % { "SNC $_" }; $sonuc | % { "SNC SONUC $_" }
Get-ChildItem $d | % { "SNC $($_.Name) $($_.Length)" }
if ($er.Count -or $sonuc.Count -ne 1 -or -not (Get-ChildItem $d -Filter 'cudart64*.dll')) { exit 1 }
