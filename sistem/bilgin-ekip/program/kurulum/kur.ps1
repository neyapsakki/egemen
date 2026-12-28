# Bilgin Ekip - Asil bilgisayar kurulumu (tek dosya, bastan sona; yarida kalirsa yeniden calistirin: biten adimlari atlar).
# Bu dosya bilerek yalniz ASCII karakter icerir (Windows PowerShell 5.1 Turkce harfleri bozmasin diye).
# Yaptiklari: envanter raporu, Python ortami, llama.cpp (ekran karti surumu), model indirme (sorar), Depo'ya baglama (kod sorar),
# performans / uyandirma ayarlari, acilista calisan gorev, hiz olcumu (sorar), son deneme. Hicbir parola sorulmaz / saklanmaz.
param([switch]$Sessiz)
# 21.12: pencereye tiklaninca kurulum durmasin (Windows 'Hizli Duzenleme' kapatilir; yalniz bu pencere icin)
try { Add-Type -Name K -Namespace BilginKonsol -MemberDefinition '[DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int h); [DllImport("kernel32.dll")] public static extern bool GetConsoleMode(IntPtr h, out uint m); [DllImport("kernel32.dll")] public static extern bool SetConsoleMode(IntPtr h, uint m);'; $kh = [BilginKonsol.K]::GetStdHandle(-10); $km = [uint32]0; if ([BilginKonsol.K]::GetConsoleMode($kh, [ref]$km)) { [void][BilginKonsol.K]::SetConsoleMode($kh, (($km -bor 0x80) -band 0xFFFFFFBF)) } } catch { }
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'
$OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Kaynak = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)      # ZIP'ten cikan BilginEkip klasoru
if (Test-Path 'E:\') { $Kok = 'E:\BilginEkip' } else { $Kok = 'C:\BilginEkip' }
New-Item -ItemType Directory -Force -Path $Kok, "$Kok\gunluk", "$Kok\modeller", "$Kok\llama", "$Kok\tarayici" | Out-Null
$Rapor = "$Kok\kurulum-raporu.md"
$Basla = Get-Date
Remove-Item "$Kok\gunluk\komut-hata.txt" -Force -ErrorAction SilentlyContinue
$Satirlar = New-Object System.Collections.ArrayList

function Yaz($m, $renk = 'Gray') { Write-Host $m -ForegroundColor $renk }
function Adim($n, $m) { Write-Host ''; Write-Host ("== {0}. {1}" -f $n, $m) -ForegroundColor Cyan; [void]$Satirlar.Add(''); [void]$Satirlar.Add("## $n. $m"); [void]$Satirlar.Add('') }
function Not_($m) { Yaz ("   " + $m); [void]$Satirlar.Add("- $m") }
function Iyi($m) { Yaz ("   [TAMAM] " + $m) 'Green'; [void]$Satirlar.Add("- TAMAM: $m") }
function Uyari($m) { Yaz ("   [DIKKAT] " + $m) 'Yellow'; [void]$Satirlar.Add("- DIKKAT: $m") }
function RaporYaz {
  $ust = @('# Bilgin Ekip kurulum raporu', '', ("- Tarih: {0}" -f (Get-Date -Format 'dd.MM.yyyy HH:mm')), ("- Bilgisayar: {0}" -f $env:COMPUTERNAME),
           ("- Kurulum klasoru: {0}" -f $Kok), ("- Sure: {0:N0} dk" -f ((Get-Date) - $Basla).TotalMinutes))
  ($ust + $Satirlar) -join "`r`n" | Out-File -FilePath $Rapor -Encoding UTF8
}
function Calistir($exe, [string[]]$arglar) {
  # Windows PowerShell 5.1: hata akisi yonlendirilen program, 'Stop' ayarinda kurulumu durdurur; burada gecici olarak kapatilir
  $eski = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  try { $o = & $exe @arglar 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $eski }
  return ($o -join "`n")
}
function PyHata {
  # Python komutu durursa asil nedeni rapora yazar (program\bilgin_ekip\__main__.py bu dosyaya birakir)
  $f = "$Kok\gunluk\komut-hata.txt"
  if (Test-Path $f) { $h = [IO.File]::ReadAllText($f); Remove-Item $f -Force -ErrorAction SilentlyContinue; [void]$Satirlar.Add('```'); [void]$Satirlar.Add($h.Trim()); [void]$Satirlar.Add('```'); RaporYaz }
}
function AyarYaz($nesne) {
  # 22.12 10:19: PowerShell 5.1 boruyla gonderilen metnin basina gorunmez isareti (BOM) IKI kez koyuyordu, kurulum burada durdu.
  # Artik boru yok: ayar once BOM'suz bir dosyaya yazilir, Python dosyadan okur.
  $f = "$Kok\gunluk\ayar-gelen.json"
  [IO.File]::WriteAllText($f, ($nesne | ConvertTo-Json -Depth 6), (New-Object Text.UTF8Encoding $false))
  $env:BILGIN_EKIP_KOK = $Kok
  Push-Location "$Kok\program"
  try { $o = Calistir $vpy @('-m', 'bilgin_ekip', 'ayar-yaz', $f); $k = $LASTEXITCODE } finally { Pop-Location }
  Remove-Item $f -Force -ErrorAction SilentlyContinue
  if ($k -ne 0) { Yaz $o 'Red'; [void]$Satirlar.Add('```'); [void]$Satirlar.Add($o); [void]$Satirlar.Add('```') }
  return ($k -eq 0)
}
function Sor($soru, $varsayilan = 'E') {
  if ($Sessiz) { return ($varsayilan -eq 'E') }
  $c = Read-Host ("   {0} (E/H, Enter = {1})" -f $soru, $varsayilan)
  if ([string]::IsNullOrWhiteSpace($c)) { $c = $varsayilan }
  return ($c.Trim().ToUpper().StartsWith('E'))
}
function Indir($adres, $hedef, $boyut = 0) {
  # curl.exe Windows 10'da hazir gelir; yarida kalirsa kaldigi yerden devam eder (-C -)
  if ((Test-Path $hedef) -and $boyut -gt 0 -and (Get-Item $hedef).Length -eq $boyut) { return }
  for ($i = 1; $i -le 30; $i++) {
    & curl.exe -L --fail -C - --retry 10 --retry-delay 5 --connect-timeout 30 -o $hedef $adres
    if ($LASTEXITCODE -eq 0) { break }
    if ($LASTEXITCODE -eq 33) { Remove-Item $hedef -Force -ErrorAction SilentlyContinue }      # sunucu devam desteklemiyor
    Yaz ("   indirme kesildi (kod {0}); 10 sn sonra devam ({1}/30)" -f $LASTEXITCODE, $i) 'Yellow'
    Start-Sleep -Seconds 10
  }
  if ($boyut -gt 0 -and (Get-Item $hedef).Length -ne $boyut) { throw "Indirilen dosya eksik: $hedef" }
}

try {
  Yaz '================================================================' 'Cyan'
  Yaz ' Bilgin Ekip kurulumu (Asil bilgisayar). Pencereyi kapatmayin.' 'Cyan'
  Yaz ' Yalniz 2-3 soru sorulur; model indirmesi uzun surer (soracak).' 'Cyan'
  Yaz '================================================================' 'Cyan'

  # ------------------------------------------------------------ 1. dosyalar
  Adim 1 'Program dosyalari'
  if ($Kaynak -ne $Kok) {
    New-Item -ItemType Directory -Force -Path "$Kok\program" | Out-Null
    if (Test-Path "$Kok\program\bilgin_ekip") {
      $y = "$Kok\program-yedek-" + (Get-Date -Format 'yyyyMMdd-HHmm')
      Copy-Item "$Kok\program" $y -Recurse -Force
      Not_ "Onceki surum yedeklendi: $y"
    }
    Copy-Item "$Kaynak\program\*" "$Kok\program\" -Recurse -Force
    Get-ChildItem "$Kaynak\*.cmd", "$Kaynak\*.md" | Copy-Item -Destination $Kok -Force
  }
  Iyi "Program: $Kok\program"

  # ------------------------------------------------------------ 2. envanter (yalniz okur)
  Adim 2 'Bilgisayar envanteri (yalniz okunur, hicbir sey degismez)'
  $os = Get-CimInstance Win32_OperatingSystem
  $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
  Not_ ("Windows: {0} {1} (surum {2})" -f $os.Caption, $os.OSArchitecture, $os.BuildNumber)
  Not_ ("Islemci: {0} - {1} cekirdek / {2} is parcacigi" -f $cpu.Name.Trim(), $cpu.NumberOfCores, $cpu.NumberOfLogicalProcessors)
  Not_ ("Bellek: {0:N0} GB" -f ($os.TotalVisibleMemorySize / 1MB))
  $nv = "$env:SystemRoot\System32\nvidia-smi.exe"
  $SurucuAna = 0; $VramMb = 0
  if (Test-Path $nv) {
    $g = (& $nv --query-gpu=name,memory.total,memory.used,driver_version --format=csv,noheader,nounits) -split ','
    $SurucuAna = [int](($g[3].Trim() -split '\.')[0]); $VramMb = [int]$g[1].Trim()
    Not_ ("Ekran karti: {0}, {1} MB bellek ({2} MB su an dolu), surucu {3}" -f $g[0].Trim(), $g[1].Trim(), $g[2].Trim(), $g[3].Trim())
    if ([int]$g[2].Trim() -gt 4000) { Uyari 'Ekran kartinin bellegini su an baska bir program kullaniyor (ornegin EgemenAI modeli ya da oyun). Model yine calisir ama yavaslar.' }
  } else { Uyari 'nvidia-smi bulunamadi: NVIDIA surucusu kurulu degil ya da eski. Model islemciyle (cok yavas) calisir.' }
  Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object { Not_ ("Disk {0} {1:N0} GB bos / {2:N0} GB" -f $_.DeviceID, ($_.FreeSpace / 1GB), ($_.Size / 1GB)) }
  $pyList = ''; if (Get-Command py -ErrorAction SilentlyContinue) { $pyList = (Calistir 'py' @('-0p')) -replace "`n", '; ' }
  Not_ ("Python surumleri: {0}" -f $(if ($pyList) { $pyList } else { 'py baslaticisi yok' }))
  foreach ($a in @('git', 'dotnet', 'g++', 'cl', 'node', 'pwsh')) {
    $k = Get-Command $a -ErrorAction SilentlyContinue
    Not_ ("{0}: {1}" -f $a, $(if ($k) { $k.Source } else { 'yok' }))
  }
  $pg = Get-Service -Name 'postgresql*' -ErrorAction SilentlyContinue
  Not_ ("PostgreSQL: {0}" -f $(if ($pg) { ($pg | ForEach-Object { $_.Name + ' (' + $_.Status + ')' }) -join ', ' } else { 'hizmet yok' }))
  foreach ($k in @('E:\EgemenAI', 'E:\EgemenAI_Models', 'E:\EgemenAI_Araclar')) { if (Test-Path $k) { Not_ "Var: $k (dokunulmadi)" } }
  $dinleyen = Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object { $_.LocalPort -in 8001, 8080, 8090, 8888, 11434 } |
    ForEach-Object { "{0}:{1} ({2})" -f $_.LocalAddress, $_.LocalPort, (Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue).ProcessName }
  Not_ ("Dinleyen yerel kapilar: {0}" -f $(if ($dinleyen) { $dinleyen -join ', ' } else { '-' }))
  $Searx = ''
  foreach ($u in @('http://127.0.0.1:8888', 'http://127.0.0.1:8080')) {
    try { $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 "$u/search?q=test&format=json"; if ($r.Content -match '"results"') { $Searx = $u; break } } catch {}
  }
  Not_ ("SearXNG (internet aramasi): {0}" -f $(if ($Searx) { $Searx } else { 'bulunamadi - DuckDuckGo + Vikipedi kullanilacak' }))
  RaporYaz

  # ------------------------------------------------------------ 3. Python ortami
  Adim 3 'Python ortami'
  $py = $null
  if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($v in @('3.13', '3.12', '3.11')) { $p = Calistir 'py' @("-$v", '-c', 'import sys;print(sys.executable)'); if ($LASTEXITCODE -eq 0 -and $p -match '^[A-Za-z]:\\') { $py = $p.Trim(); break } }
  }
  if (-not $py) {
    Uyari 'Python 3.11+ bulunamadi.'
    if (Sor 'Python 3.13 kurulsun mu (winget ile, 2-3 dk)?' 'E') {
      & winget install -e --id Python.Python.3.13 --scope machine --accept-package-agreements --accept-source-agreements
      $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
      $py = (Calistir 'py' @('-3.13', '-c', 'import sys;print(sys.executable)')).Trim()
    } else { throw 'Python olmadan kurulum surmez.' }
  }
  Not_ "Python: $py"
  if (-not (Test-Path "$Kok\venv\Scripts\python.exe")) { & $py -m venv "$Kok\venv"; if ($LASTEXITCODE -ne 0) { throw 'venv olusturulamadi' } }
  $vpy = "$Kok\venv\Scripts\python.exe"
  & $vpy -m pip install --upgrade pip --quiet --disable-pip-version-check
  & $vpy -m pip install -r "$Kok\program\gereksinimler.txt" --quiet --disable-pip-version-check
  if ($LASTEXITCODE -ne 0) { throw 'Python paketleri kurulamadi' }
  $env:PLAYWRIGHT_BROWSERS_PATH = "$Kok\tarayici"
  & $vpy -m playwright install chromium
  if ($LASTEXITCODE -ne 0) { Uyari 'Tarayici (Chromium) indirilemedi; tarayici gerektiren isler calismaz. KUR.cmd yeniden calistirilinca tekrar dener.' } else { Iyi 'Python paketleri ve tarayici hazir' }

  # ------------------------------------------------------------ 4. llama.cpp (model sunucusu)
  Adim 4 'Model sunucusu (llama.cpp, ekran karti surumu)'
  # 2.1: llama.cpp SABIT surum (b13029: ayni ekran kartinda Qwen4 icin olculmus surum). 'latest' kullanilmaz; kendiliginden degismez.
  $LlamaEtiket = 'b13029'
  $rel = Invoke-RestMethod -UseBasicParsing -Headers @{ 'User-Agent' = 'BilginEkip' } "https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/$LlamaEtiket"
  $cuda = $(if ($SurucuAna -ge 580) { '13' } else { '12' })
  $zip = $rel.assets | Where-Object { $_.name -match "^llama-.*-bin-win-cuda-$cuda\.[0-9.]+-x64\.zip$" } | Select-Object -First 1
  $crt = $rel.assets | Where-Object { $_.name -match "^cudart-llama-bin-win-cuda-$cuda\.[0-9.]+-x64\.zip$" } | Select-Object -First 1
  if (-not $zip) { $zip = $rel.assets | Where-Object { $_.name -match '^llama-.*-bin-win-cpu-x64\.zip$' } | Select-Object -First 1; Uyari 'CUDA surumu bulunamadi; islemci surumu kuruluyor (yavas).' }
  $hedef = "$Kok\llama\$($rel.tag_name)"
  if (-not (Test-Path "$hedef\llama-server.exe")) {
    New-Item -ItemType Directory -Force -Path $hedef | Out-Null
    Indir $zip.browser_download_url "$Kok\llama\$($zip.name)" $zip.size
    Expand-Archive "$Kok\llama\$($zip.name)" -DestinationPath $hedef -Force
    if ($crt) { Indir $crt.browser_download_url "$Kok\llama\$($crt.name)" $crt.size; Expand-Archive "$Kok\llama\$($crt.name)" -DestinationPath $hedef -Force }
    $ic = Get-ChildItem $hedef -Recurse -Filter 'llama-server.exe' | Select-Object -First 1
    if ($ic.DirectoryName -ne $hedef) { Get-ChildItem $ic.DirectoryName | Move-Item -Destination $hedef -Force }
  }
  $LlamaExe = "$hedef\llama-server.exe"
  $surum = (Calistir $LlamaExe @('--version')) -replace '\s+', ' '
  Not_ ("llama.cpp {0}: {1}" -f $rel.tag_name, $surum.Substring(0, [Math]::Min(160, $surum.Length)))
  $yardim = Calistir $LlamaExe @('--help')
  # 2.1 bayraklari: MTP derinlik 1, --cache-reuse yok, KV f16, 64K; dusunce butcesi istek basina (-1)
  $Bayrak = @('-fa', 'on', '--jinja', '-np', '1', '-ub', '1024', '-ctk', 'f16', '-ctv', 'f16')
  if ($yardim -match '--load-mode') { $Bayrak += @('--load-mode', 'mmap', '--lazy-mode', 'on', '-ot', 'per_layer_token_embd=CPU') } else { Uyari 'Bu llama.cpp surumunde --load-mode yok (engram SSD ozelligi kapali).' }
  if ($yardim -match 'draft-mtp') { $Bayrak += @('--spec-type', 'draft-mtp', '--spec-draft-n-max', '1') }
  foreach ($b in @(@('--reasoning-budget', '-1'), @('--ctx-checkpoints', '32'), @('--cache-ram', '8192'))) { if ($yardim -match [regex]::Escape($b[0])) { $Bayrak += $b } }
  $Bayrak += @('--metrics')
  if (-not (Test-Path "$hedef\cudart64_*.dll") -and -not (Get-ChildItem $hedef -Filter 'cudart64*.dll' -ErrorAction SilentlyContinue)) { Uyari 'CUDA calisma dosyalari (cudart) llama-server.exe yaninda yok; model islemciye dusebilir. KUR.cmd yeniden calistirilinca tekrar indirir.' }
  Iyi "Model sunucusu: $LlamaExe"
  RaporYaz

  # ------------------------------------------------------------ 5. model
  Adim 5 'Model (Qwen4-35B-A3B, Unsloth GGUF)'
  $repo = 'unsloth/Qwen4-35B-A3B-GGUF'
  $nicel = $(if ($VramMb -ge 30000) { 'UD-Q4_K_XL' } elseif ($VramMb -ge 20000) { 'UD-IQ4_XS' } else { 'UD-IQ3_XXS' })
  $agac = Invoke-RestMethod -UseBasicParsing "https://huggingface.co/api/models/$repo/tree/main/$nicel"
  $parcalar = $agac | Where-Object { $_.path -match '\.gguf$' } | Sort-Object path
  $toplamGb = ($parcalar | Measure-Object -Property size -Sum).Sum / 1GB
  $md = "$Kok\modeller\Qwen4-35B-A3B"
  $hazir = $true; foreach ($p in $parcalar) { $f = Join-Path $md (Split-Path $p.path -Leaf); if (-not ((Test-Path $f) -and (Get-Item $f).Length -eq $p.size)) { $hazir = $false } }
  if ($hazir) { Iyi "Model zaten inmis ($nicel)" }
  else {
    Not_ ("Secilen: {0} ({1:N1} GB, {2} parca). Ekran kartinin {3} MB bellegine gore secildi." -f $nicel, $toplamGb, $parcalar.Count, $VramMb)
    Yaz '   Simdi uzun indirme basliyor (internet hizina gore 15 dk - 2 saat). Bilgisayarin basindan ayrilabilirsiniz.' 'Yellow'
    $surucu = Get-PSDrive -Name $Kok.Substring(0, 1)
    if ($surucu.Free / 1GB -lt ($toplamGb + 5)) { throw ("Diskte yer yok: {0} surucusunde {1:N0} GB bos, model icin {2:N0} GB gerekiyor." -f $surucu.Name, ($surucu.Free / 1GB), ($toplamGb + 5)) }
    if (Sor 'Model simdi indirilsin mi?' 'E') {
      New-Item -ItemType Directory -Force -Path $md | Out-Null
      foreach ($p in $parcalar) {
        $f = Join-Path $md (Split-Path $p.path -Leaf)
        Yaz ("   indiriliyor: {0} ({1:N1} GB)" -f (Split-Path $p.path -Leaf), ($p.size / 1GB))
        Indir "https://huggingface.co/$repo/resolve/main/$($p.path)" $f $p.size
        if ($p.lfs -and $p.lfs.oid) {
          Yaz '   dogrulaniyor (SHA-256)...'
          if ((Get-FileHash $f -Algorithm SHA256).Hash.ToLower() -ne $p.lfs.oid.ToLower()) { Remove-Item $f -Force; throw "Bozuk indirme: $f (silindi; KUR.cmd'yi yeniden calistirin)" }
        }
      }
      Iyi 'Model indi ve dogrulandi'
    } else { Uyari 'Model indirilmedi. Sonra KUR.cmd ile indirebilirsiniz.' }
  }
  $ilk = Join-Path $md (Split-Path ($parcalar | Select-Object -First 1).path -Leaf)
  # goz: resim ve video karelerini okuyabilmesi icin (0,9 GB; her kurulumda denetlenir)
  # parantez sart: Windows PowerShell 5.1 indirilen listeyi tek nesne olarak verir, suzgec calismaz (22.12 09:40 kurulum burada durdu)
  $mp = (Invoke-RestMethod -UseBasicParsing "https://huggingface.co/api/models/$repo/tree/main") | Where-Object { $_.path -eq 'mmproj-BF16.gguf' }
  $Mmproj = ''
  if ($mp) {
    $Mmproj = Join-Path $md 'mmproj-BF16.gguf'
    Yaz ("   'goz' dosyasi: mmproj-BF16.gguf ({0:N1} GB)" -f ($mp.size / 1GB))
    New-Item -ItemType Directory -Force -Path $md | Out-Null
    Indir "https://huggingface.co/$repo/resolve/main/mmproj-BF16.gguf" $Mmproj $mp.size
    Iyi 'Goz dosyasi hazir (resim / video okuma)'
  } else { Uyari 'Goz dosyasi (mmproj) bulunamadi; resim okuma kapali kalir.' }
  if (Sor 'Ikinci gorus modeli (Qwen3.8-27B, 16.6 GB; danisman icin, istege bagli) da indirilsin mi?' 'H') {
    $a2 = (Invoke-RestMethod -UseBasicParsing "https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF/tree/main") | Where-Object { $_.path -eq 'Qwen3.8-27B-UD-Q4_K_M.gguf' }
    if ($a2) { $f2 = "$Kok\modeller\$($a2.path)"; Indir "https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/resolve/main/$($a2.path)" $f2 $a2.size; $Ikinci = $f2; Iyi 'Ikinci model indi' }
  }
  # 2.2: ek denetci (17 GB) EN SONDA iner; asistan onu beklemeden calismaya baslar
  RaporYaz

  # ------------------------------------------------------------ 6. ayarlar (kullanicinin onceki ayarlari korunur)
  Adim 6 'Ayarlar'
  $ayarYol = "$Kok\ayar.json"
  $yeni = @{ model = @{ sunucu = $LlamaExe; dosya = [string]$ilk; ad = 'Qwen4-35B-A3B'; bayraklar = [string[]]$Bayrak; bayrak_surum = '2.1'; mmproj = [string]$Mmproj } }
  if ($Ikinci) { $yeni.model.ikinci_dosya = $Ikinci; $yeni.model.ikinci_ad = 'Qwen3.8-27B' }
  if ($Searx) { $yeni.arama = @{ searxng = $Searx } }
  if (-not (AyarYaz $yeni) -or -not (Test-Path $ayarYol)) { throw 'ayar.json yazilamadi (nedeni raporda, bu satirin ustunde)' }
  Iyi "ayar.json guncellendi (yalniz model / arama satirlari; sizin ayarlariniz korunur)"

  # ------------------------------------------------------------ 6b. medya (ses tanima, Turkce ses, ffmpeg)
  Yaz '   Video ozeti ve seslendirme icin modeller hazirlaniyor (~1,7 GB, bir kez)...'
  Push-Location "$Kok\program"; & $vpy -m bilgin_ekip medya-hazirla; $s6 = $LASTEXITCODE; Pop-Location
  if ($s6 -eq 0) { Iyi 'Video ozeti ve seslendirme hazir' } else { PyHata; Uyari 'Medya modelleri inemedi; ilk video / ses isinde yeniden denenir.' }

  $ofisVar = (Test-Path 'C:\Program Files\LibreOffice\program\soffice.exe') -and (Get-Command pandoc -ErrorAction SilentlyContinue) -and (Get-Command node -ErrorAction SilentlyContinue)
  if ($ofisVar) { Iyi 'Belge araclari (LibreOffice, Pandoc, Node.js) zaten kurulu' }
  elseif (Get-Command winget -ErrorAction SilentlyContinue) {
    if (Sor 'Word / Excel / PowerPoint / PDF becerileri icin belge araclari (LibreOffice, Pandoc, Node.js; ~1 GB) kurulsun mu?' 'E') {
      foreach ($pk in @('TheDocumentFoundation.LibreOffice', 'JohnMacFarlane.Pandoc', 'OpenJS.NodeJS.LTS')) {
        Yaz ("   {0} kuruluyor..." -f $pk)
        $o = Calistir 'winget' @('install', '-e', '--id', $pk, '--scope', 'machine', '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
        if ($LASTEXITCODE -eq 0 -or $o -match 'already installed|zaten') { Not_ "$pk hazir" } else { Uyari "$pk kurulamadi (winget kodu $LASTEXITCODE)" }
      }
      $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
      $npm = 'C:\Program Files\nodejs\npm.cmd'
      if (Test-Path $npm) {
        $o = Calistir $npm @('install', '--prefix', "$Kok\node", 'docx@9.5.1', 'pptxgenjs@4.0.1', '--no-audit', '--no-fund')
        if ($LASTEXITCODE -eq 0) { Iyi 'Belge araclari hazir' } else { Uyari 'docx / pptxgenjs paketleri kurulamadi' }
      }
    } else { Not_ 'Belge araclari kurulmadi; Word/PowerPoint becerileri sinirli calisir.' }
  } else { Uyari 'winget yok; belge araclari elle kurulmali (LibreOffice, Pandoc, Node.js).' }

  # ------------------------------------------------------------ 6c. platform: kod ajani, hazir araclar (MCP), beceriler
  Yaz '   Kod ajani (OpenCode), hazir araclar (git, web getir) ve Anthropic becerileri kuruluyor (bir kez, 2-5 dk)...'
  Push-Location "$Kok\program"; & $vpy -m bilgin_ekip platform-hazirla; $s6c = $LASTEXITCODE; Pop-Location
  if ($s6c -eq 0) { Iyi 'Kod ajani, hazir araclar ve beceriler hazir' } else { PyHata; Uyari 'Platformun bir parcasi kurulamadi (ayrinti yukarida); KUR.cmd yeniden calistirilinca tekrar dener.' }

  # ------------------------------------------------------------ 7. Depo'ya baglama
  Adim 7 "Depo'ya baglama"
  Push-Location "$Kok\program"; & $vpy -m bilgin_ekip bagli-mi; $sb = $LASTEXITCODE; Pop-Location
  if ($sb -eq 0) { Iyi 'Zaten bagli' }
  else {
    Yaz "   Telefonda: Depo -> Asistan -> sag ustteki ... -> 'Asil bilgisayari bagla'. Cikan 8 haneli kodu yazin." 'Yellow'
    $s = 1
    if ($Sessiz) { Uyari "Depo'ya baglama sessiz kurulumda atlandi. Sonra BAGLA.cmd ile 8 haneli kodu bir kez yazin." } else {
    for ($i = 0; $i -lt 3; $i++) {
      $kod = Read-Host '   Kod'
      Push-Location "$Kok\program"; & $vpy -m bilgin_ekip eslestir ($kod -replace '\s', ''); $s = $LASTEXITCODE; Pop-Location
      if ($s -eq 0) { Iyi 'Depo baglandi'; break }
    }
    }
    if ($s -ne 0 -and -not $Sessiz) { Uyari "Depo'ya baglanilamadi. Sunucu'da Depo 1.9.0 kurulu mu? Sonra BAGLA.cmd ile baglayin." }
  }

  # ------------------------------------------------------------ 8. performans ve uyandirma
  Adim 8 'Performans ve uzaktan acma (Wake-on-LAN) ayarlari'
  $gd = 'HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers'
  $once = (Get-ItemProperty $gd -Name TdrDelay -ErrorAction SilentlyContinue).TdrDelay
  New-ItemProperty $gd -Name TdrDelay -Value 60 -PropertyType DWord -Force | Out-Null; New-ItemProperty $gd -Name TdrDdiDelay -Value 60 -PropertyType DWord -Force | Out-Null
  Not_ ("Ekran karti zaman asimi (TdrDelay) {0} -> 60 sn: uzun model hesaplarinda surucu sifirlanmaz (yeniden baslatinca gecerli)" -f $(if ($once) { $once } else { 'varsayilan 2' }))
  try { Add-MpPreference -ExclusionPath "$Kok\modeller", "$Kok\llama" -ExclusionProcess 'llama-server.exe'; Not_ 'Windows Defender: model ve llama klasorleri taranmaz (32 GB dosya her acilista taranip yavaslamasin)' } catch { Uyari "Defender istisnasi eklenemedi: $($_.Exception.Message)" }
  $pw = 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Power'
  $hb = (Get-ItemProperty $pw -Name HiberbootEnabled -ErrorAction SilentlyContinue).HiberbootEnabled
  New-ItemProperty $pw -Name HiberbootEnabled -Value 0 -PropertyType DWord -Force | Out-Null
  Not_ ("Hizli baslatma {0} -> kapali (kapaliyken uzaktan acma daha guvenilir)" -f $(if ($hb -eq 0) { 'zaten kapali' } else { 'acikti' }))
  $nic = Get-NetAdapter -Physical | Where-Object { $_.Status -eq 'Up' -and $_.MediaType -eq '802.3' } | Select-Object -First 1
  if ($nic) {
    try { Set-NetAdapterPowerManagement -Name $nic.Name -WakeOnMagicPacket Enabled -ErrorAction Stop; Not_ "Ag karti ($($nic.InterfaceDescription)): sihirli paketle uyanma acik" } catch { Uyari "Uyanma ayari yapilamadi: $($_.Exception.Message)" }
    Get-NetAdapterAdvancedProperty -Name $nic.Name -ErrorAction SilentlyContinue | ForEach-Object {
      $d = $_.DisplayName
      if ($d -match 'Magic Packet|Shutdown Wake|Wake on Link|WOL') { try { $v = ($_.ValidDisplayValues | Where-Object { $_ -match 'Enabled|Etkin|On' } | Select-Object -First 1); if ($v) { Set-NetAdapterAdvancedProperty -Name $nic.Name -DisplayName $d -DisplayValue $v -ErrorAction Stop; Not_ "  $d = $v" } } catch {} }
      if ($d -match 'Energy Efficient|Green Ethernet|Ultra Low Power|EEE') { try { $v = ($_.ValidDisplayValues | Where-Object { $_ -match 'Disabled|Devre|Off' } | Select-Object -First 1); if ($v) { Set-NetAdapterAdvancedProperty -Name $nic.Name -DisplayName $d -DisplayValue $v -ErrorAction Stop; Not_ "  $d = $v (uykuda baglanti kopmasin)" } } catch {} }
    }
    Not_ ("MAC adresi: {0} (Depo'ya bildirildi)" -f $nic.MacAddress)
  } else { Uyari 'Kablolu ag karti bulunamadi; uzaktan acma kablolu bagliyken calisir.' }
  Not_ "BIOS'ta (ASUS ROG Maximus Z790 Hero) yapilacak tek ayar elle: Advanced > APM Configuration > 'Power On By PCI-E' = Enabled, 'ErP Ready' = Disabled. Ayrinti OKU-BENI.md."
  RaporYaz

  # ------------------------------------------------------------ 9. acilista calisan gorev
  Adim 9 'Acilista kendiliginden calisma ve ekrani kullanma ("eli kolu")'
  $calis = "$Kok\program\calis.cmd"
  $ay = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) `
        -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew -Priority 4
  $kullanici = "$env:USERDOMAIN\$env:USERNAME"
  Not_ 'Asistan iki turlu calisabilir:'
  Not_ '  OTURUMDA: ekrani gorur, programlari kullanir (tiklar, yazar); bilgisayar acilinca kendiliginden oturum acilir.'
  Not_ '  ARKADA: oturum acilmadan calisir ama ekrani goremez (yalniz dosya, komut, tarayici).'
  if (Sor 'Asistan OTURUMDA calissin mi (ekrani gorsun, programlari kullansin)?' 'E') {
    $eylem = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ("-NoProfile -WindowStyle Hidden -Command `"& '{0}'`"" -f $calis) -WorkingDirectory "$Kok\program"
    $tet = New-ScheduledTaskTrigger -AtLogOn -User $kullanici
    $tet.Delay = 'PT20S'
    $kim = New-ScheduledTaskPrincipal -UserId $kullanici -LogonType Interactive -RunLevel Highest
    Register-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -Action $eylem -Trigger $tet -Principal $kim -Settings $ay -Force | Out-Null
    Iyi "Gorev 'Bilgin\BilginEkip' kuruldu: oturum acilinca 20 sn sonra, gorunmez pencerede baslar"
    $wl = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon'
    $oto = (Get-ItemProperty -Path $wl -Name AutoAdminLogon -ErrorAction SilentlyContinue).AutoAdminLogon
    if ($oto -eq '1') { Iyi 'Kendiliginden oturum acma zaten acik' }
    elseif (-not $Sessiz -and (Sor 'Bilgisayar acilinca kendiliginden oturum acilsin mi? (Windows parolanizi bir kez SIZ yazarsiniz; ekranda gorunmez, kaydedilmez)' 'E')) {
      $sp = Read-Host '   Windows parolaniz' -AsSecureString
      $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sp)
      try {
        Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
public static class BilginLsa {
  [StructLayout(LayoutKind.Sequential)] struct US { public ushort Length; public ushort MaximumLength; public IntPtr Buffer; }
  [StructLayout(LayoutKind.Sequential)] struct OA { public int Length; public IntPtr RootDirectory; public IntPtr ObjectName; public uint Attributes; public IntPtr SecurityDescriptor; public IntPtr SecurityQualityOfService; }
  [DllImport("advapi32.dll")] static extern uint LsaOpenPolicy(IntPtr SystemName, ref OA ObjectAttributes, uint DesiredAccess, out IntPtr PolicyHandle);
  [DllImport("advapi32.dll")] static extern uint LsaStorePrivateData(IntPtr PolicyHandle, ref US KeyName, ref US PrivateData);
  [DllImport("advapi32.dll")] static extern uint LsaClose(IntPtr h);
  [DllImport("advapi32.dll")] static extern int LsaNtStatusToWinError(uint s);
  public static int Yaz(string ad, IntPtr veri, int uzunluk) {
    OA oa = new OA(); IntPtr h; uint r = LsaOpenPolicy(IntPtr.Zero, ref oa, 0x00000020, out h);
    if (r != 0) return LsaNtStatusToWinError(r);
    US k = new US(); k.Buffer = Marshal.StringToHGlobalUni(ad); k.Length = (ushort)(ad.Length * 2); k.MaximumLength = (ushort)(k.Length + 2);
    US d = new US(); d.Buffer = veri; d.Length = (ushort)(uzunluk * 2); d.MaximumLength = (ushort)(d.Length + 2);
    r = LsaStorePrivateData(h, ref k, ref d); LsaClose(h); Marshal.FreeHGlobal(k.Buffer);
    return LsaNtStatusToWinError(r);
  }
}
"@
        $sonuc = [BilginLsa]::Yaz('DefaultPassword', $bstr, $sp.Length)
      } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr); $sp.Dispose() }
      if ($sonuc -eq 0) {
        New-ItemProperty -Path $wl -Name AutoAdminLogon -Value '1' -PropertyType String -Force | Out-Null
        New-ItemProperty -Path $wl -Name DefaultUserName -Value $env:USERNAME -PropertyType String -Force | Out-Null
        New-ItemProperty -Path $wl -Name DefaultDomainName -Value $env:USERDOMAIN -PropertyType String -Force | Out-Null
        Remove-ItemProperty -Path $wl -Name DefaultPassword -ErrorAction SilentlyContinue      # duz yazi parola kalmasin (sifreli kasada)
        Iyi 'Kendiliginden oturum acma acildi (parola Windows''un sifreli kasasinda; duz yazi degil)'
      } else { Uyari "Kendiliginden oturum acma ayarlanamadi (kod $sonuc). Bilgisayar acilinca bir kez oturum acmaniz gerekir." }
    } else { Not_ 'Kendiliginden oturum acma kapali: bilgisayar acilinca bir kez oturum acmaniz gerekir.' }
    # masaustu araci (Windows-MCP) Python 3.14 ister
    $py314 = $null
    if (Get-Command py -ErrorAction SilentlyContinue) { $o = Calistir 'py' @('-3.14', '-c', 'import sys;print(sys.executable)'); if ($LASTEXITCODE -eq 0 -and $o -match '^[A-Za-z]:\\') { $py314 = $o.Trim() } }
    if (-not $py314 -and (Get-Command winget -ErrorAction SilentlyContinue)) {
      Yaz '   Masaustu araci icin Python 3.14 kuruluyor (2-3 dk)...'
      $null = Calistir 'winget' @('install', '-e', '--id', 'Python.Python.3.14', '--scope', 'machine', '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
      $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
      $o = Calistir 'py' @('-3.14', '-c', 'import sys;print(sys.executable)'); if ($LASTEXITCODE -eq 0 -and $o -match '^[A-Za-z]:\\') { $py314 = $o.Trim() }
    }
    if ($py314) {
      Push-Location "$Kok\program"; & $vpy -m bilgin_ekip masaustu-ac --python314 $py314; $sm = $LASTEXITCODE; Pop-Location
      if ($sm -eq 0) { Iyi 'Masaustu araci acildi (tiklama / yazma gibi her adimda telefona onay gelir)' } else { PyHata; Uyari 'Masaustu araci kurulamadi; asistan dosya / komut / tarayiciyla calismaya devam eder.' }
    } else { Uyari 'Python 3.14 kurulamadi; masaustu araci kapali kaldi.' }
  } else {
    $eylem = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument ("/c `"{0}`"" -f $calis) -WorkingDirectory "$Kok\program"
    $tet = @((New-ScheduledTaskTrigger -AtStartup), (New-ScheduledTaskTrigger -AtLogOn -User $kullanici))
    $tet[0].Delay = 'PT30S'
    $kim = New-ScheduledTaskPrincipal -UserId $kullanici -LogonType S4U -RunLevel Highest
    Register-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -Action $eylem -Trigger $tet -Principal $kim -Settings $ay -Force | Out-Null
    Iyi "Gorev 'Bilgin\BilginEkip' kuruldu (ARKADA: parola istemez; bilgisayar acilinca 30 sn sonra baslar)"
  }

  # ------------------------------------------------------------ 9a. ucretsiz bulut havuzu (FreeLLMAPI; yalniz gizli olmayan isler)
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    $fl = Calistir 'winget' @('list', '-e', '--id', 'TashfeenAhmed.FreeLLMAPI', '--disable-interactivity')
    if ($fl -match 'FreeLLMAPI') { Iyi 'Ucretsiz bulut havuzu (FreeLLMAPI) zaten kurulu. Baglamak icin: BULUT-AC.cmd' }
    elseif (Sor 'Ucretsiz bulut havuzu (FreeLLMAPI) kurulsun mu? Haber / genel arastirma gibi GIZLI OLMAYAN isleri hizlandirir; kisisel bilgi oraya gitmez.' 'E') {
      $o = Calistir 'winget' @('install', '-e', '--id', 'TashfeenAhmed.FreeLLMAPI', '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')
      if ($LASTEXITCODE -eq 0) { Iyi 'FreeLLMAPI kuruldu. Sonra: panelde (http://127.0.0.1:3001) kendi saglayici anahtarlarinizi girin, BULUT-AC.cmd ile baglayin.' } else { Uyari "FreeLLMAPI kurulamadi (winget kodu $LASTEXITCODE)" }
    }
  }

  # ------------------------------------------------------------ 9b. Claude ve Gemini (abonelik / Google hesabi; API yok)
  Adim '9b' "Claude'a ve Gemini'ye sorabilme (sizin hesabinizla; API yok)"
  Push-Location "$Kok\program"; & $vpy -m bilgin_ekip dis-akil-kur; $sd = $LASTEXITCODE; Pop-Location
  if ($sd -eq 0) { Iyi 'Claude Code ve Gemini CLI kurulu. Giris icin: CLAUDE-GEMINI-BAGLA.cmd (bir kez)' } else { PyHata; Uyari 'Claude Code / Gemini CLI kurulamadi; CLAUDE-GEMINI-BAGLA.cmd yeniden dener.' }

  # ------------------------------------------------------------ 10. hiz olcumu
  Adim 10 'Hiz olcumu (bu bilgisayarda en hizli ayar)'
  if ((Test-Path $ilk) -and (Sor 'Model ayarlari denenip en hizlisi secilsin mi? (10-25 dk; ekran karti tam calisir)' 'E')) {
    Stop-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -ErrorAction SilentlyContinue
    Push-Location "$Kok\program"; & $vpy -m bilgin_ekip ayar-bul; Pop-Location
    $o = (Get-Content $ayarYol -Raw -Encoding UTF8 | ConvertFrom-Json).olcum
    if ($o) { Iyi ("Secilen: {0}" -f $o.secilen); foreach ($s in $o.sonuclar) { if ($s.uretim_tps) { Not_ ("{0}: uretim {1}/sn, okuma {2}/sn" -f $s.ad, $s.uretim_tps, $s.okuma_tps) } else { Not_ ("{0}: calismadi" -f $s.ad) } } }
    else { Uyari 'Hiz olcumu yapilamadi: model acilamadi. Ayrinti: gunluk\isci.log' }
  } else { Not_ 'Hiz olcumu atlandi (varsayilan ayar kullanilacak).' }

  # ------------------------------------------------------------ 11. baslat ve dene
  Adim 11 'Baslatma ve son kontrol'
  Start-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\'
  if (-not (Test-Path "$Kok\gizli\isci.anahtar")) { Not_ "Ekip kuruldu. Model, BAGLA.cmd ile Depo'ya baglaninca kendiliginden acilir." } else {
  Not_ 'Ekip baslatildi; model 1-2 dakikada yuklenir.'
  $tamam = $false
  for ($i = 0; $i -lt 60; $i++) { Start-Sleep 5; try { if ((Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 'http://127.0.0.1:8090/health').StatusCode -eq 200) { $tamam = $true; break } } catch {} }
  if ($tamam) { Iyi 'Model cevap veriyor (127.0.0.1:8090, yalniz bu bilgisayarin icinden erisilebilir)' } else { Uyari "Model 5 dk icinde hazir olmadi. Ayrinti: $Kok\gunluk\model-sunucu.log" }
  }
  RaporYaz
  # ------------------------------------------------------------ 12. ek denetci (en son: 17 GB)
  Adim 12 'Ek denetci modeli (asistan bu sirada calisir)'
  Yaz '   ASISTAN ARTIK KULLANILABILIR. Simdi ikinci goz (denetci) iniyor; bu saatler surebilir, pencereyi kapatmayin.' 'Green'
  # 2.1 ek denetci: ana modelden FARKLI aile (Google Gemma 4), islemcide calisir. Bellek 60 GB ve ustuyse 26B-A4B (4B etkin, islemcide hizli), degilse 12B.
  $RamGb = [math]::Round($os.TotalVisibleMemorySize / 1MB)
  if ($RamGb -ge 60) { $drepo = 'unsloth/gemma-4-26B-A4B-it-GGUF'; $Dad = 'Gemma-4-26B-A4B' } else { $drepo = 'unsloth/gemma-4-12b-it-GGUF'; $Dad = 'Gemma-4-12B' }
  $Denetci = ''
  try {
    $da = (Invoke-RestMethod -UseBasicParsing "https://huggingface.co/api/models/$drepo/tree/main") | Where-Object { $_.path -match 'UD-Q4_K_XL\.gguf$' -and $_.path -notmatch 'mmproj' } | Select-Object -First 1
    if ($da) {
      $Denetci = "$Kok\modeller\denetci\$(Split-Path $da.path -Leaf)"
      if ((Test-Path $Denetci) -and (Get-Item $Denetci).Length -eq $da.size) { Iyi "Ek denetci zaten inmis ($Dad)" }
      else {
        Yaz ("   Ek denetci modeli: {0} ({1:N1} GB; bellek {2} GB'a gore secildi)" -f $Dad, ($da.size / 1GB), $RamGb)
        New-Item -ItemType Directory -Force -Path "$Kok\modeller\denetci" | Out-Null
        Indir "https://huggingface.co/$drepo/resolve/main/$($da.path)" $Denetci $da.size
        if ($da.lfs -and $da.lfs.oid) {
          Yaz '   dogrulaniyor (SHA-256)...'
          if ((Get-FileHash $Denetci -Algorithm SHA256).Hash.ToLower() -ne $da.lfs.oid.ToLower()) { Remove-Item $Denetci -Force; $Denetci = ''; Uyari 'Ek denetci bozuk indi (silindi); KUR.cmd yeniden calistirilinca tekrar iner.' }
        }
        if ($Denetci) { Iyi "Ek denetci indi ve dogrulandi ($Dad)" }
      }
    } else { Uyari "Ek denetci dosyasi bulunamadi ($drepo); denetim ana modelin iki temiz ornegiyle yapilir." }
  } catch { Uyari ("Ek denetci indirilemedi: {0}. Denetim ana modelin iki temiz ornegiyle yapilir; KUR.cmd yeniden dener." -f $_.Exception.Message); $Denetci = '' }
  if ($Denetci) {
    if (AyarYaz @{ denetci = @{ dosya = $Denetci; ad = $Dad } }) { Iyi 'Ek denetci acildi' } else { Uyari 'Ek denetci ayara yazilamadi' }
  }
  Push-Location "$Kok\program"; $d = (& $vpy -m bilgin_ekip durum) -join "`n"; Pop-Location
  [void]$Satirlar.Add(''); [void]$Satirlar.Add('```'); [void]$Satirlar.Add($d); [void]$Satirlar.Add('```')
  Yaz ''
  Yaz 'KURULUM BITTI. Telefonda Depo -> Asistan sayfasinda "Hazir" gorunmeli.' 'Green'
  Yaz "Rapor: $Rapor" 'Green'
  Yaz 'Ekran karti zaman asimi ayarinin gecerli olmasi icin uygun bir anda bilgisayari bir kez yeniden baslatin.' 'Yellow'
}
catch {
  $script:Durdu = $true
  Uyari ("KURULUM DURDU: {0}" -f $_.Exception.Message)
  [void]$Satirlar.Add(''); [void]$Satirlar.Add('```'); [void]$Satirlar.Add(($_ | Out-String)); [void]$Satirlar.Add('```')
  Yaz "Ne oldugu rapora yazildi: $Rapor  (KUR.cmd yeniden calistirilinca biten adimlari atlar.)" 'Yellow'
}
finally { RaporYaz }
if ($script:Durdu) { exit 1 }
