# Egemen kurulumu — TEK dosya, iki bilgisayarda da çalışır; hangisinde olduğunu kendisi anlar.
#   Sunucu (C:\BilginDepo)  : Depo 2.4.1  → cevabı kaçırmayan hoca, sıcaklık kaydı; telefonu yedekle (iPhone / Android), telefondan güncelleme, fiş hafızası, söz takibi, uygulamalarım, gece işi, yedek denemesi; çelişen notlar, Araçlar, 3 boyutlu dosya
#   Asıl   (E:\BilginEkip)  : Bilgin Ekip 2.5.3 → kaynak denetimi, Windows programı, internetsiz Vikipedi, ürün maliyeti; kesin planlayıcı, şema, toplantı özeti, karşı görüş, sesli özet, boşta uyku; Anayasa'nın dokuz kabiliyeti (kaynak/ANAYASA.md), Excel / Linux / tarayıcı / sanal bilgisayar / 3 boyut uzmanlıkları
# Önce yedek alınır, yeni sürüm yerine konmadan DENENİR, açılmazsa eski sürüm kendiliğinden geri gelir. Soru sorulmaz. Yeniden çalıştırmak zararsızdır.
param([string]$Uzaktan = '', [string]$UzakEkip = '')      # telefondaki «Güncelle» düğmesi: sonuç bu dosyaya yazılır; yönetici izni isteyen parçalar atlanır. UzakEkip: aynı düğmenin Asıl bilgisayar için olanı
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$OutputEncoding = [Text.Encoding]::UTF8
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'
try { Add-Type -Name K -Namespace BilginKonsol2 -MemberDefinition '[DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int h); [DllImport("kernel32.dll")] public static extern bool GetConsoleMode(IntPtr h, out uint m); [DllImport("kernel32.dll")] public static extern bool SetConsoleMode(IntPtr h, uint m);'; $kh = [BilginKonsol2.K]::GetStdHandle(-10); $km = [uint32]0; if ([BilginKonsol2.K]::GetConsoleMode($kh, [ref]$km)) { [void][BilginKonsol2.K]::SetConsoleMode($kh, (($km -bor 0x80) -band 0xFFFFFFBF)) } } catch { }

$PKT = Split-Path -Parent $MyInvocation.MyCommand.Path
$Depo = 'C:\BilginDepo'
$Ekip = @('E:\BilginEkip', 'C:\BilginEkip') | Where-Object { Test-Path ($_ + '\venv\Scripts\python.exe') } | Select-Object -First 1
$basla = Get-Date
$Yonetici = $false
try { $Yonetici = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) } catch { }
$script:LOG = Join-Path $env:TEMP 'egemen-guncelleme.txt'
function Yaz($m, $renk = 'Gray') { Add-Content -LiteralPath $script:LOG -Value ((Get-Date).ToString('HH:mm:ss') + '  ' + $m) -Encoding UTF8; Write-Host ("$m" -replace '✔', '[TAMAM]' -replace '…', '...') -ForegroundColor $renk }      # siyah pencere ✔ yerine ? gösteriyor
function Kos($exe, [string[]]$a) {      # dış program: çıktısı günlüğe, kod $script:KOD'a
  $eski = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  try { $o = & $exe @a 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $eski }
  $script:KOD = $LASTEXITCODE
  if ($o) { Add-Content -LiteralPath $script:LOG -Value ($o -join "`r`n") -Encoding UTF8 }
  return ($o -join "`n")
}
function Surum($p) { $m = Select-String -LiteralPath $p -Pattern '^SURUM = "(.+)"' -ErrorAction SilentlyContinue | Select-Object -First 1; if ($m) { $m.Matches[0].Groups[1].Value } else { '?' } }
function Kopyala($k, $h, [string[]]$ek = @()) { [void](Kos 'robocopy' (@($k, $h, '/E', '/R:3', '/W:2', '/NFL', '/NDL', '/NJH', '/NJS', '/NP', '/XD', '__pycache__') + $ek)); if ($script:KOD -ge 8) { throw "Kopyalanamadı: $h (robocopy $script:KOD)" } }
function Yenile($K) {      # programı yeniden açtırır; ESKİSİNİN kapandığını görmeden sağlık sorulmaz (yoksa eski süreç «çalışıyorum» der)
  $f = Join-Path $K 'gizli\yeniden-baslat'
  New-Item -ItemType File -Force -Path $f | Out-Null
  for ($i = 0; $i -lt 90 -and (Test-Path $f); $i++) { Start-Sleep 1 }
  for ($i = 0; $i -lt 20; $i++) { try { [void](Invoke-RestMethod -UseBasicParsing -TimeoutSec 2 'http://127.0.0.1:5800/saglik'); Start-Sleep 1 } catch { break } }
}
function Saglik($surum, $sn) {
  for ($i = 0; $i -lt $sn; $i++) {
    try { $r = Invoke-RestMethod -UseBasicParsing -TimeoutSec 3 'http://127.0.0.1:5800/saglik'; if ($r.surum -eq $surum) { return $true } } catch { }
    Start-Sleep 1
  }
  return $false
}
$sonuc = New-Object System.Collections.ArrayList
function UzakSonuc($tamam) { [IO.File]::WriteAllText($UzakEkip, (ConvertTo-Json -Compress @{ tamam = $tamam; hedef = (Surum (Join-Path $PKT 'ekip\program\bilgin_ekip\__init__.py')); sonuc = @($sonuc); t = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() }), (New-Object Text.UTF8Encoding $false)) }

# ==================================================================== SUNUCU: Depo
function DepoGuncelle {
  $K = $Depo; $PY = Join-Path $K 'venv\Scripts\python.exe'
  $DEN = Join-Path $K 'sunucu-denetim'; New-Item -ItemType Directory -Force -Path $DEN | Out-Null
  $script:LOG = Join-Path $DEN 'GUNCELLE-EGEMEN-gunluk.txt'
  if (-not (Test-Path $PY)) { throw "Depo'nun Python'u bulunamadı ($PY)." }
  $yeni = Surum (Join-Path $PKT 'depo\ayar.py'); $eski = Surum (Join-Path $K 'depo\ayar.py')
  Yaz "== Sunucu: Bilgin Depo $eski → $yeni" 'Cyan'
  if ((Get-PSDrive C).Free / 1GB -lt 1.5) { throw 'C: diskinde en az 1,5 GB boş yer gerekli.' }

  Yaz '• Yeni sürüm yerine konmadan deneniyor…'
  $env:PYTHONPATH = $PKT; $env:DEPO_KOK = Join-Path $env:TEMP 'depo-deneme-yok'
  # python -c önce bulunduğu klasöre bakar: yeni paketin içinde çalışmazsa kurulu ESKİ sürümü dener (23.12.2026, 2.4.4)
  Push-Location $PKT
  try { $o = Kos $PY @('-c', 'import sys; from depo import web, anlam, takip, linuxs, celiskiler, celiski, dugme, fis, sozler, uygulamacik, telefon, guncelle, ekran, kisi_sesi, kesin, ogren, asildisk, ayar, farkinda, kur, kanun; web.uygulama()') } finally { Pop-Location }
  Remove-Item Env:PYTHONPATH, Env:DEPO_KOK -ErrorAction SilentlyContinue
  if ($script:KOD -ne 0) { throw "Yeni sürüm bu bilgisayarda açılamadı; hiçbir şey değiştirilmedi. $($o.Substring([Math]::Max(0, $o.Length - 300)))" }

  $yed = Join-Path $K "yedek-$eski"
  if ($eski -ne $yeni -and -not (Test-Path (Join-Path $yed 'depo'))) { Kopyala (Join-Path $K 'depo') (Join-Path $yed 'depo'); Yaz "• Eski sürüm yedeklendi: $yed" }
  Kopyala (Join-Path $PKT 'depo') (Join-Path $K 'depo')
  # eski sürüme dönüş düğmesi
  if ($eski -ne $yeni) {
    # 1.x sürümleri PostgreSQL bilmez: önce son veri SQLite dosyasına yazılır
    $pgGeri = $(if ($eski -match '^1\.') { "if exist `"$K\veritabani.json`" (`r`n  type nul > `"$K\pg-geri.istek`"`r`n  type nul > `"$K\gizli\yeniden-baslat`"`r`n  echo Veri geri yazılıyor, bekleyin...`r`n  powershell -NoProfile -Command `"for(`$i=0;`$i -lt 180;`$i++){ if(-not (Test-Path '$K\veritabani.json')){exit 0}; Start-Sleep 1 }; exit 1`"`r`n  if errorlevel 1 ( echo Veri yazılamadı; hiçbir şey değiştirilmedi. & pause & exit /b 1 )`r`n)" } else { 'rem' })
    $geri = "@echo off`r`nchcp 65001 >nul`r`ntitle Bilgin Depo - $eski sürümüne dön`r`necho Depo $eski sürümüne dönecek. Notlarınız ve dosyalarınız olduğu gibi kalır.`r`necho Devam için Enter, vazgeçmek için pencereyi kapatın.`r`npause >nul`r`n$pgGeri`r`nrobocopy `"$yed\depo`" `"$K\depo`" /E /NFL /NDL /NJH /NJS /NP >nul`r`ntype nul > `"$K\gizli\yeniden-baslat`"`r`necho Tamam. Program 1 dakika içinde $eski ile açılır.`r`npause`r`n"
    [IO.File]::WriteAllText((Join-Path $DEN "GERI-AL-$eski-SURUMUNE.cmd"), $geri, (New-Object Text.UTF8Encoding $false))
  }
  Yaz '• Depo yeniden açılıyor (1 dakika kadar)…'
  Yenile $K
  if (-not (Saglik $yeni 180)) {
    if (Test-Path (Join-Path $yed 'depo')) {
      Yaz '• Yeni sürüm açılmadı; eskisi geri konuyor…' 'Yellow'
      Kopyala (Join-Path $yed 'depo') (Join-Path $K 'depo'); Yenile $K
      $d = Saglik $eski 180
      throw ("Depo $yeni açılamadı, $eski geri kondu ({0})." -f $(if ($d) { 'çalışıyor' } else { 'açılması bekleniyor' }))
    }
    throw "Depo $yeni 3 dakikada açılmadı."
  }
  Yaz "✔ Depo $yeni çalışıyor" 'Green'
  [void]$sonuc.Add("Depo $yeni çalışıyor (önceki: $eski)")
  # Eski güncelleme düğmeleri yanlışlıkla basılıp sürümü geri almasın
  $es = Join-Path $DEN 'eski-dugmeler'
  Get-ChildItem $DEN -Filter 'GUNCELLE-2.0.*.cmd' -ErrorAction SilentlyContinue | ForEach-Object { New-Item -ItemType Directory -Force -Path $es | Out-Null; Move-Item $_.FullName $es -Force; Yaz "• Eski düğme kaldırıldı (eski-dugmeler klasöründe): $($_.Name)" }

  # Araçlar: Linux kalıbı + anlam modeli (olmazsa Depo yine çalışır; telefondan Araçlar → Kur)
  Yaz '• Tarayıcıda Linux ve anlamıyla arama hazırlanıyor (yaklaşık 210 MB, birkaç dakika)…'
  Push-Location $K
  $o = Kos $PY @('-c', 'from depo import linuxs as L, anlam as A; L.kur() if not L.bilgi() else None; A.kur() if not A.kurulu() else None; print(''LINUX'', bool(L.bilgi()), L.IS[''hata'']); print(''ANLAM'', A.kurulu(), A.KUR[''hata''])')
  Pop-Location
  if ($o -match 'LINUX True') { Yaz '✔ Linux sayfası hazır (telefonda: Araçlar → Linux)' 'Green'; [void]$sonuc.Add('Tarayıcıda Linux hazır') } else { Yaz '– Linux inemedi; telefonda Araçlar → Linux → Kur ile yeniden denenir.' 'Yellow' }
  if ($o -match 'ANLAM True') { Yaz '✔ Anlamıyla arama hazır' 'Green'; [void]$sonuc.Add('Anlamıyla arama hazır') } else { Yaz '– Anlam modeli inemedi; telefonda Araçlar → Kur ile yeniden denenir.' 'Yellow' }

  # Kişisel Üniversite: kesin hesap (SymPy) + aralıklı tekrar (FSRS)
  [void](Kos $PY @('-m', 'pip', 'install', 'sympy==1.14.0', 'fsrs==6.3.4', '--quiet', '--disable-pip-version-check'))
  Push-Location $K
  $o = Kos $PY @('-c', 'from depo import kesin as K; import fsrs; r = K.calis({''islem'': ''hesapla'', ''ifade'': ''integrate(sin(x)^2,(x,0,pi))''}, 60); print(''KESIN'', r[''yazi''])')
  Pop-Location
  if ($o -match 'KESIN pi/2') { Yaz '✔ Kişisel Üniversite hazır (telefonda: Araçlar → Öğren)' 'Green'; [void]$sonuc.Add('Kişisel Üniversite hazır') } else { Yaz '– Kişisel Üniversite parçası kurulamadı; bu dosya yeniden çalıştırılınca yeniden denenir.' 'Yellow'; [void]$sonuc.Add('Kişisel Üniversite kurulamadı') }

  # Fiş okuma (RapidOCR; işlemcide, internetsiz). Olmazsa Depo yine çalışır; fişler fotoğraf olarak saklanır.
  Yaz '• Fiş okuma parçası kuruluyor (yaklaşık 90 MB)…'
  [void](Kos $PY @('-m', 'pip', 'install', 'rapidocr>=3.4,<4', 'onnxruntime>=1.20', '--quiet', '--disable-pip-version-check'))
  Push-Location $K
  $o = Kos $PY @('-c', 'from depo import fis; r = fis.kendini_dene(); print(''FIS'', r)')
  Pop-Location
  if ($o -match 'FIS True') { Yaz '✔ Fiş okuma denendi, çalışıyor (telefonda: Araçlar → Fişler)' 'Green'; [void]$sonuc.Add('Fiş okuma denendi: çalışıyor') } else { Yaz '– Fiş okuma kurulamadı; Depo çalışıyor. Bu dosya yeniden çalıştırılınca yeniden denenir.' 'Yellow'; [void]$sonuc.Add('Fiş okuma kurulamadı') }

  Push-Location $K
  $o = Kos $PY @('-c', 'from depo import kisi_sesi as K; K.kur(); import numpy as np; print(''KONUSAN'', len(K.ozet(np.random.default_rng(0).normal(0, .1, 32000).astype(''float32''))))')
  Pop-Location
  if ($o -match 'KONUSAN 256') { Yaz '✔ Konuşanı tanıma hazır (telefonda: Ayarlar → Kimin sesi?)' 'Green'; [void]$sonuc.Add('Konuşanı tanıma hazır') } else { Yaz '– Konuşanı tanıma inemedi; telefonda Ayarlar → Kimin sesi? → Kur ile yeniden denenir.' 'Yellow' }

  try { TelefonKur $K $PY } catch { Yaz ('– Telefon yedeği parçası kurulamadı: ' + $_.Exception.Message + ' Depo çalışıyor; bu dosya yeniden çalıştırılınca yeniden denenir.') 'Yellow'; [void]$sonuc.Add('Telefon yedeği parçası kurulamadı') }

  if (-not (Test-Path (Join-Path $K 'veritabani.json')) -and $Yonetici) {
    try { PostgreKur $K $PY $DEN $yeni } catch { Yaz ("– PostgreSQL bu sefer kurulamadı: {0}  Depo şimdiki veritabanıyla sorunsuz çalışıyor; bu dosya yeniden çalıştırılınca yeniden denenir." -f $_.Exception.Message) 'Yellow'; Remove-Item (Join-Path $K 'pg-tasi.istek') -ErrorAction SilentlyContinue; [void]$sonuc.Add('PostgreSQL kurulamadı (Depo eski veritabanıyla çalışıyor)') }
  }
}

# «iPhone'u yedekle»: ayrı Python ortamı (Depo'nunkine karışmaz) + Apple'ın kendi sürücüsü (iTunes) + Google'ın Android bağlantı aracı
function TelefonKur($K, $PY) {
  $O = Join-Path $K 'telefon-ortami'; $OP = Join-Path $O 'Scripts\python.exe'
  Yaz '• Telefon yedeği kuruluyor (iPhone ve Android; yaklaşık 350 MB)…'
  if (-not (Test-Path $OP)) { [void](Kos $PY @('-m', 'venv', $O)); if ($script:KOD -ne 0) { throw 'ayrı ortam açılamadı.' } }
  [void](Kos $OP @('-m', 'pip', 'install', 'pymobiledevice3==11.82.0', '--quiet', '--disable-pip-version-check')); if ($script:KOD -ne 0) { throw 'iPhone parçası inemedi.' }
  $o = Kos $OP @('-X', 'utf8', '-c', 'from pymobiledevice3.services.mobilebackup2 import Mobilebackup2Service; from pymobiledevice3 import usbmux, lockdown; import pyiosbackup; print(''IPHONE HAZIR'')')
  if ($o -notmatch 'IPHONE HAZIR') { throw 'iPhone parçası bu bilgisayarda açılmadı.' }
  $adb = Join-Path $K 'platform-tools\adb.exe'
  if (-not (Test-Path $adb)) {
    $z = Join-Path $env:TEMP 'platform-tools.zip'; $g = Join-Path $env:TEMP ('pt-' + [guid]::NewGuid().ToString('N'))
    try {
      Invoke-WebRequest -UseBasicParsing -Uri 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile $z
      Expand-Archive -Path $z -DestinationPath $g -Force
      $im = Get-AuthenticodeSignature (Join-Path $g 'platform-tools\adb.exe')
      if ($im.Status -ne 'Valid' -or $im.SignerCertificate.Subject -notmatch 'O=Google LLC') { throw 'Android aracının imzası Google''a ait değil; kullanılmadı.' }
      Move-Item (Join-Path $g 'platform-tools') (Join-Path $K 'platform-tools')
    } catch { Yaz ('– Android aracı kurulamadı: ' + $_.Exception.Message) 'Yellow' }
    finally { Remove-Item $z -Force -ErrorAction SilentlyContinue; Remove-Item $g -Recurse -Force -ErrorAction SilentlyContinue }
  }
  if (Test-Path $adb) { $o = Kos $adb @('version'); if ($script:KOD -eq 0) { Yaz '✔ Android yedeği hazır' 'Green'; [void]$sonuc.Add('Android yedeği hazır') } }
  if (-not (Get-Service 'Apple Mobile Device Service' -ErrorAction SilentlyContinue) -and -not (AppleKapisi) -and $Yonetici) {
    Yaz '• Apple''ın telefon sürücüsü (iTunes) kuruluyor (yaklaşık 200 MB)…'
    foreach ($id in 'Apple.iTunes', 'Apple.AppleMobileDeviceSupport') { [void](Kos 'winget' @('install', '-e', '--id', $id, '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')) }
    if (-not (Get-Service 'Apple Mobile Device Service' -ErrorAction SilentlyContinue)) { Yaz '– Apple sürücüsü kendiliğinden kurulamadı. Microsoft Store''dan «Apple Aygıtları» (Apple Devices) uygulamasını kurup bir kez açın.' 'Yellow' }
  }
  $sv = Get-Service 'Apple Mobile Device Service' -ErrorAction SilentlyContinue
  if ($sv -and $sv.Status -ne 'Running' -and $Yonetici) { Set-Service $sv.Name -StartupType Automatic; Start-Service $sv.Name }
  for ($i = 0; $i -lt 20 -and -not (AppleKapisi); $i++) { Start-Sleep 1 }
  Push-Location $K
  $o = Kos $PY @('-c', 'from depo import telefon as T; k = T.kurulu(); r = T._kos({''is'': ''liste''}, None, 60); print(''TELEFON'', k[''iphone''], k[''surucu''], k[''android''], ''LISTE'', r.get(''tamam''), r.get(''hata''))')
  Pop-Location
  if ($o -match 'TELEFON True True \w+ LISTE True') { Yaz '✔ iPhone yedeği hazır (telefonda: Araçlar → Telefonu yedekle)' 'Green'; [void]$sonuc.Add('iPhone yedeği hazır') } else { Yaz ('– iPhone yedeği: Apple sürücüsü henüz cevap vermiyor. Bilgisayarı bir kez yeniden başlatın. ' + $o) 'Yellow'; [void]$sonuc.Add('iPhone yedeği: bilgisayar bir kez yeniden başlatılmalı') }
}
function AppleKapisi { $t = New-Object Net.Sockets.TcpClient; try { $t.Connect('127.0.0.1', 27015); return $true } catch { return $false } finally { $t.Close() } }

# 2.0'da kararlaştırılan veritabanı (Depo'nun KENDİ PostgreSQL'i; fırınınkine dokunulmaz). Depo çalıştıktan SONRA, ayrı adım.
function PostgreKur($K, $PY, $DEN, $yeni) {
  Yaz "• Depo'nun kendi PostgreSQL'i kuruluyor (yaklaşık 300 MB; fırının veritabanına dokunulmaz)…"
  [void](Kos $PY @('-m', 'pip', 'install', 'psycopg[binary]>=3.2,<4', '--quiet', '--disable-pip-version-check')); if ($script:KOD -ne 0) { throw 'psycopg kurulamadı.' }
  $PG = Join-Path $K 'pgsql'
  if (-not (Test-Path (Join-Path $PG 'bin\pg_ctl.exe'))) {
    New-Item -ItemType Directory -Force -Path (Join-Path $K 'kur') | Out-Null
    $zip = Join-Path $K 'kur\postgresql-18.7-4-windows-x64-binaries.zip'
    if (-not (Test-Path $zip)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip' -OutFile "$zip.yarim"; Move-Item "$zip.yarim" $zip }
    $h = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
    if ($h -ne 'c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347') { Remove-Item $zip; throw 'İndirilen dosyanın özeti tutmadı (silindi).' }
    $gec = Join-Path $K 'kur\pg-ac'
    if (Test-Path $gec) { Remove-Item -Recurse -Force $gec }
    Expand-Archive -Path $zip -DestinationPath $gec -Force
    Move-Item (Join-Path $gec 'pgsql') $PG
  }
  $s = Kos (Join-Path $PG 'bin\postgres.exe') @('-V')
  if ($script:KOD -ne 0) { [void](Kos 'winget' @('install', '--id', 'Microsoft.VCRedist.2015+.x64', '-e', '--silent', '--accept-package-agreements', '--accept-source-agreements')); $s = Kos (Join-Path $PG 'bin\postgres.exe') @('-V'); if ($script:KOD -ne 0) { throw 'PostgreSQL çalıştırılamadı (C++ çalışma dosyaları).' } }
  $D = Join-Path $K 'pgsql-veri'
  Push-Location $K
  try {
    if (-not (Test-Path (Join-Path $D 'PG_VERSION'))) {
      $pw = Join-Path $K 'kur\pg-ilk.tmp'
      [void](& $PY -m depo.pg_kur parola $pw); if ($LASTEXITCODE -ne 0) { throw 'Parola oluşturulamadı.' }
      [void](Kos (Join-Path $PG 'bin\initdb.exe') @('-D', $D, '-U', 'bilgindepo', "--pwfile=$pw", '-E', 'UTF8', '--no-locale', '--auth=scram-sha-256')); $ic = $script:KOD
      Remove-Item -Force $pw
      if ($ic -ne 0) { throw 'initdb başarısız.' }
      Add-Content -Path (Join-Path $D 'postgresql.conf') -Encoding ASCII -Value "`r`nlisten_addresses = '127.0.0.1'`r`nport = 5433`r`nmax_connections = 40`r`nshared_buffers = 256MB`r`nwork_mem = 8MB`r`ntimezone = 'Europe/Istanbul'`r`nlogging_collector = on`r`nlog_directory = 'log'`r`nlog_rotation_age = 7d`r`nlog_truncate_on_rotation = on"
      Set-Content -Path (Join-Path $D 'pg_hba.conf') -Encoding ASCII -Value "host all all 127.0.0.1/32 scram-sha-256`r`nhost all all ::1/128 scram-sha-256"
      [void](Kos 'icacls' @($D, '/grant', '*S-1-5-20:(OI)(CI)F', '/T', '/Q')); [void](Kos 'icacls' @($PG, '/grant', '*S-1-5-20:(OI)(CI)RX', '/T', '/Q'))
    }
    if (-not (Get-Service BilginDepoVT -ErrorAction SilentlyContinue)) {
      [void](Kos (Join-Path $PG 'bin\pg_ctl.exe') @('register', '-N', 'BilginDepoVT', '-U', 'NT AUTHORITY\NetworkService', '-D', $D, '-S', 'auto'))
      [void](Kos 'sc.exe' @('failure', 'BilginDepoVT', 'reset=', '86400', 'actions=', 'restart/5000/restart/10000/restart/30000'))
    }
    if ((Get-Service BilginDepoVT).Status -ne 'Running') { Start-Service BilginDepoVT }
    $hazir = $false
    for ($i = 0; $i -lt 60; $i++) { [void](Kos (Join-Path $PG 'bin\pg_isready.exe') @('-h', '127.0.0.1', '-p', '5433', '-q')); if ($script:KOD -eq 0) { $hazir = $true; break }; Start-Sleep 1 }
    if (-not $hazir) { throw 'PostgreSQL hizmeti açılmadı.' }
    [void](Kos $PY @('-m', 'depo.pg_kur', 'veritabani')); if ($script:KOD -ne 0) { throw 'Veritabanı açılamadı.' }
  } finally { Pop-Location }
  Yaz '• Notlar yeni veritabanına taşınıyor (eskisi silinmez)…'
  New-Item -ItemType File -Force -Path (Join-Path $K 'pg-tasi.istek') | Out-Null
  New-Item -ItemType File -Force -Path (Join-Path $K 'gizli\yeniden-baslat') | Out-Null
  $tasindi = $false
  for ($i = 0; $i -lt 300; $i++) { Start-Sleep 1; if ((Test-Path (Join-Path $K 'veritabani.json')) -and -not (Test-Path (Join-Path $K 'pg-tasi.istek'))) { $tasindi = $true; break } }
  if (-not (Saglik $yeni 120)) { throw 'Depo taşımadan sonra açılmadı; ayrıntı: sunucu-denetim\VERITABANI-SONUC.txt' }
  if (-not $tasindi) { throw 'Taşıma 5 dakikada bitmedi; ayrıntı: sunucu-denetim\VERITABANI-SONUC.txt' }
  Yaz '✔ PostgreSQL hazır, notlar taşındı' 'Green'; [void]$sonuc.Add('PostgreSQL hazır')
}

# ==================================================================== ASIL: Bilgin Ekip
function EkipGuncelle {
  $K = $Ekip; $PY = Join-Path $K 'venv\Scripts\python.exe'
  $script:LOG = Join-Path $K 'gunluk\kurulum-2.2.txt'; New-Item -ItemType Directory -Force -Path (Join-Path $K 'gunluk') | Out-Null
  $yeni = Surum (Join-Path $PKT 'ekip\program\bilgin_ekip\__init__.py'); $eski = Surum (Join-Path $K 'program\bilgin_ekip\__init__.py')
  Yaz "== Asıl bilgisayar: Bilgin Ekip $eski → $yeni" 'Cyan'
  $yarim = -not (Test-Path (Join-Path $K 'ayar.json')) -or -not (Get-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -ErrorAction SilentlyContinue)
  $kur = Get-CimInstance Win32_Process -Filter "Name='powershell.exe' OR Name='pwsh.exe'" | Where-Object { $_.CommandLine -match 'kurulum[\\/]kur\.ps1' }
  $paralel = $kur -and -not $yarim      # öteki pencerede yalnız son büyük indirme kalmış: program şimdi yenilenir, indirmeye dokunulmaz
  if ($paralel) { Yaz '• Öteki pencerede denetçi modeli inmeye devam ediyor; ona dokunulmuyor, o pencereyi kapatmayın.' 'Yellow' }
  elseif ($kur) { throw 'İlk kurulum penceresi hâlâ açık ve çalışıyor. O pencere bitince bu dosyaya yeniden çift tıklayın. Şimdi hiçbir şey değiştirilmedi.' }
  if ((Get-PSDrive $K.Substring(0, 1)).Free / 1GB -lt 5) { throw "$($K.Substring(0, 2)) diskinde en az 5 GB boş yer gerekli." }
  if ($yarim) {      # ilk kurulum yarım kalmış: düzeltilmiş kurulum baştan sona koşar; inmiş model yeniden inmez
    Yaz '• Yarım kalan ilk kurulum tamamlanıyor. İnmiş model korunur. Asistan yaklaşık 2 saatte açılır; kalan indirmeler (yaklaşık 20 GB) arkadan 6-8 saat sürer. Pencereyi kapatmayın.' 'Yellow'
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PKT 'ekip\program\kurulum\kur.ps1') -Sessiz
    if ($LASTEXITCODE -ne 0) { throw "İlk kurulum yine durdu. Ayrıntı: $K\kurulum-raporu.md" }
    Yaz '✔ İlk kurulum tamamlandı' 'Green'; [void]$sonuc.Add("Bilgin Ekip $yeni kuruldu")
    EkipEksikler $K $PY
    EkipYardimcilar $K $PY
    ResimKur $K $PY
    StudyoKur $K $PY
    if (-not (Anayasa $K $PY)) { $script:hata = $true; Yaz 'OLMADI: dokuz kabiliyetin hepsi geçmedi.' 'Red' }
    return
  }
  # süren iş varsa bitmesini bekle (en çok 40 dk)
  for ($i = 0; $i -lt 240; $i++) { $is = Get-Process -Name 'opencode' -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$K*" }; if (-not $is) { break }; if ($i -eq 0) { Yaz '• Bilgin Ekip şu an bir iş yapıyor; bitmesi bekleniyor (pencereyi kapatmayın)…' 'Yellow' }; Start-Sleep 10 }
  if ($is) { throw 'Süren iş 40 dakikada bitmedi; bitince bu dosyaya yeniden çift tıklayın.' }

  Yaz '• Yeni parçalar için Python paketleri kuruluyor (1-3 dakika)…'
  [void](Kos $PY @('-m', 'pip', 'install', '-r', (Join-Path $PKT 'ekip\program\gereksinimler.txt'), '--quiet', '--disable-pip-version-check'))
  if ($script:KOD -ne 0) { throw 'Python paketleri kurulamadı (internet?). Eski sürüm çalışmaya devam ediyor.' }
  Yaz '• Yeni sürüm yerine konmadan deneniyor…'
  $env:BILGIN_EKIP_KOK = $K; $env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $K 'tarayici'; $env:PYTHONPATH = Join-Path $PKT 'ekip\program'
  $o = Kos $PY @('-c', 'from bilgin_ekip import motor, isci, bilgin_mcp, beceri, dersler, uzman; from bilgin_ekip.uzman import excel, vba, html, ucboyut, parca, belge, iso, betik, alinti, foto3b, harita, tablo, video, resim, planlayici, sema; from bilgin_ekip import karsi, toplanti, ozet, okunus, soztarih, uyku; assert planlayici.calis(''siparis'', {''ihtiyac'': [5, 5, 5], ''stok'': 10})[''durum''] == ''en_iyi''; n=len([a for a,x in beceri.katalog().items() if x.get(''tetik'')]); assert n>=26, n; parca.kutu(10,10,10)')
  if ($script:KOD -eq 0) { $o = Kos $PY @('-m', 'bilgin_ekip', 'anayasa') }      # dokuz kabiliyet: biri eksikse bu sürüm yerine KONMAZ
  Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
  if ($script:KOD -ne 0) { throw "Yeni sürüm denemeden geçmedi; hiçbir şey değiştirilmedi. $($o.Substring([Math]::Max(0, $o.Length - 300)))" }

  $gorev = Get-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -ErrorAction SilentlyContinue
  if ($gorev) { Stop-ScheduledTask -InputObject $gorev -ErrorAction SilentlyContinue }
  Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'bilgin_ekip\s+calis' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
  ModelKapat $K
  $yed = Join-Path $K ('program-yedek-' + (Get-Date -Format 'yyyyMMdd-HHmm'))
  Kopyala (Join-Path $K 'program') $yed; Yaz "• Eski sürüm yedeklendi: $yed"
  try {
    Kopyala (Join-Path $PKT 'ekip\program') (Join-Path $K 'program')
    Get-ChildItem (Join-Path $PKT 'ekip') -File | Copy-Item -Destination $K -Force
    Push-Location (Join-Path $K 'program'); $o = Kos $PY @('-c', 'import bilgin_ekip; from bilgin_ekip import motor, isci; print(bilgin_ekip.SURUM)'); Pop-Location
    if ($script:KOD -ne 0 -or $o.Trim() -ne $yeni) { throw 'yerinde açılamadı' }
    if (-not (Anayasa $K $PY)) { throw 'Anayasa denetiminden geçmedi' }
  } catch { Kopyala $yed (Join-Path $K 'program'); if ($gorev) { Start-ScheduledTask -InputObject $gorev }; throw "Yeni sürüm açılmadı, eskisi geri kondu. ($($_.Exception.Message))" }
  if ($gorev) { Start-ScheduledTask -InputObject $gorev }
  if ($eski -notin @($yeni, '2.2.0')) {      # 2.2.0'da model açılamıyordu; ona dönüş düğmesi konmaz
  $geri = "@echo off`r`nchcp 65001 >nul`r`ntitle Bilgin Ekip - $eski sürümüne dön`r`nfltmc >nul 2>&1`r`nif errorlevel 1 ( powershell -NoProfile -Command `"Start-Process -FilePath '%~f0' -Verb RunAs`" & exit /b )`r`necho Bilgin Ekip $eski sürümüne dönecek. Devam için Enter, vazgeçmek için pencereyi kapatın.`r`npause >nul`r`nschtasks /End /TN `"\Bilgin\BilginEkip`" >nul 2>&1`r`nrobocopy `"$yed`" `"$K\program`" /E /NFL /NDL /NJH /NJS /NP >nul`r`nschtasks /Run /TN `"\Bilgin\BilginEkip`"`r`necho Tamam.`r`npause`r`n"
  [IO.File]::WriteAllText((Join-Path $K "GERI-AL-$eski-SURUMUNE.cmd"), $geri, (New-Object Text.UTF8Encoding $false))
  }
  Yaz "✔ Bilgin Ekip $yeni kuruldu" 'Green'; [void]$sonuc.Add("Bilgin Ekip $yeni kuruldu (önceki: $eski)")
  if ($UzakEkip) { UzakSonuc $true }      # telefon «kuruldu»yu yardımcı parçaları beklemeden görsün

  EkipEksikler $K $PY
  if ($paralel) {      # öteki pencerenin indirmesi yavaşlamasın: önce o bitsin
    Yaz '• Program şimdiden kullanılabilir. Resim modeli, öteki penceredeki indirme bitince kendiliğinden inecek; iki pencere de açık kalsın.' 'Yellow'
    for ($i = 0; $i -lt 2880 -and (OtekiPencere); $i++) { Start-Sleep 30 }
  }
  EkipYardimcilar $K $PY
  ResimKur $K $PY
  StudyoKur $K $PY
}

function OtekiPencere { return [bool](Get-CimInstance Win32_Process -Filter "Name='powershell.exe' OR Name='pwsh.exe'" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -match 'kurulum[\\/]kur\.ps1|egemen-kur\.ps1' }) }
function Anayasa($K, $PY) {      # kaynak/ANAYASA.md: dokuz kabiliyet gerçekten çalıştırılarak denenir
  $env:BILGIN_EKIP_KOK = $K
  Push-Location (Join-Path $K 'program'); try { $o = Kos $PY @('-m', 'bilgin_ekip', 'anayasa') } finally { Pop-Location }
  if ($script:KOD -eq 0) { Yaz '✔ Dokuz kabiliyetin hepsi denendi, çalışıyor' 'Green'; if (-not ($sonuc -match 'Dokuz kabiliyet')) { [void]$sonuc.Add('Dokuz kabiliyet denendi: hepsi çalışıyor') }; return $true }
  Yaz $o 'Yellow'; return $false
}
function ResimKur($K, $PY) {      # 9. kabiliyetin modeli (8,5 GB). İnmese de asistan çalışır; yeniden basınca kaldığı yerden sürer.
  $env:BILGIN_EKIP_KOK = $K
  $hz = Join-Path $K 'resim\hazir.json'; $dn = Join-Path $K 'resim\denendi.txt'
  if ((Test-Path $hz) -and (Test-Path $dn)) { return }
  Push-Location (Join-Path $K 'program')
  try {
    if (-not (Test-Path $hz)) {
      Yaz '• Resim üretme modeli iniyor (8,5 GB; bu internetle yaklaşık 2-3 saat). Asistan bu sırada kullanılabilir…'
      for ($j = 1; $j -le 6; $j++) {      # gece internet kesilirse beklenir, kaldığı yerden sürer
      if ($j -gt 1) { Yaz '  internet kesilmiş olabilir; 2 dakika sonra kaldığı yerden sürecek…' 'Yellow'; Start-Sleep 120 }
      & $PY -m bilgin_ekip.uzman.resim kur | ForEach-Object { Write-Host ('  ' + ("$_" -replace '[✔•✘]', '-')) }
      if ($LASTEXITCODE -eq 0) { break } }
      if ($LASTEXITCODE -ne 0) { Yaz '– Resim modeli bu sefer inemedi; EGEMEN-KUR.cmd yeniden çalıştırılınca kaldığı yerden sürer.' 'Yellow'; [void]$sonuc.Add('Resim modeli tam inmedi (yeniden basınca kaldığı yerden sürer)'); return }
    }
    for ($i = 0; $i -lt 360 -and (Get-Process -Name 'opencode' -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$K*" }); $i++) { if ($i -eq 0) { Yaz '• Süren iş bitince resim denenecek…' }; Start-Sleep 10 }
    Yaz '• Resim üretme bu bilgisayarın ekran kartında deneniyor (1-2 dakika)…'
    $gorev = Get-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -ErrorAction SilentlyContinue
    if ($gorev) { Stop-ScheduledTask -InputObject $gorev -ErrorAction SilentlyContinue }
    Start-Sleep 2; ModelKapat $K
    $p = Join-Path $K 'resim\DENEME-RESMI.png'; $t = Get-Date
    try { $o = Kos $PY @('-m', 'bilgin_ekip.uzman.resim', 'yap', 'Freshly baked round bread loaves on a wooden bakery counter, warm morning light, photo', '--cikti', $p, '--boyut', '768x768') } finally { if ($gorev) { Start-ScheduledTask -InputObject $gorev } }
    $s = [int]((Get-Date) - $t).TotalSeconds
    if ($script:KOD -eq 0 -and $s -le 120) { Set-Content -LiteralPath $dn -Value "$s sn" -Encoding ASCII; Yaz "✔ Resim üretme hazır; deneme resmi $s saniyede çıktı: $p" 'Green'; [void]$sonuc.Add("Resim üretme hazır (deneme $s sn)") }
    elseif ($script:KOD -eq 0) { $script:hata = $true; Yaz "OLMADI: resim çıktı ama $s saniye sürdü (ekran kartı kullanılmamış)." 'Red'; [void]$sonuc.Add('Resim üretme çok yavaş') }
    else { $script:hata = $true; Yaz ('OLMADI: resim denemesi geçmedi. ' + $o.Substring([Math]::Max(0, $o.Length - 300))) 'Red'; [void]$sonuc.Add('Resim denemesi GEÇMEDİ') }
  } finally { Pop-Location }
}

function ModelKapat($K) { Get-Process -Name 'llama-server' -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$K*" } | Stop-Process -Force -ErrorAction SilentlyContinue }
function UcKez($is) { for ($i = 1; $i -le 3; $i++) { if (& $is) { return $true }; if ($i -lt 3) { Yaz '  olmadı (internet kesilmiş olabilir); 20 sn sonra yeniden…' 'Yellow'; Start-Sleep 20 } }; return $false }
function WingetKur($id) { [void](Kos 'winget' @('install', '-e', '--id', $id, '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity')); return ($script:KOD -eq 0) }
function Py314 { $o = Kos 'py' @('-3.14', '-c', 'import sys;print(sys.executable)'); if ($script:KOD -eq 0 -and $o.Trim() -match '^[A-Za-z]:\\') { return $o.Trim() }; return '' }

function EkipEksikler($K, $PY) {      # ilk kurulumda olmayan parçalar; tamam olan atlanır, biri olmazsa ötekiler sürer
  $env:BILGIN_EKIP_KOK = $K; $env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $K 'tarayici'
  $ayarYol = Join-Path $K 'ayar.json'
  $a = [IO.File]::ReadAllText($ayarYol) | ConvertFrom-Json
  $gorev = Get-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -ErrorAction SilentlyContinue
  Push-Location (Join-Path $K 'program')
  try {
    if (-not $a.olcum) {
      Yaz '• Model ekran kartında deneniyor ve en hızlı ayar seçiliyor (5-15 dakika)…'
      if ($gorev) { Stop-ScheduledTask -InputObject $gorev -ErrorAction SilentlyContinue }
      Start-Sleep 2; ModelKapat $K
      $o = Kos $PY @('-m', 'bilgin_ekip', 'ayar-bul')
      $s = ($o -split "`n" | Where-Object { $_ -match 'Seçilen' } | Select-Object -Last 1)
      if ($script:KOD -eq 0) { Yaz ("✔ Model çalışıyor. " + ("$s" -replace '✔', '').Trim()) 'Green'; [void]$sonuc.Add('Model ekran kartında denendi, çalışıyor') }
      else { $script:hata = $true; Yaz ("OLMADI: model denenemedi. " + $o.Substring([Math]::Max(0, $o.Length - 300))) 'Red'; [void]$sonuc.Add('Model denemesi GEÇMEDİ') }
      ModelKapat $K
      if ($gorev) { Start-ScheduledTask -InputObject $gorev }
    }
    $a = [IO.File]::ReadAllText($ayarYol) | ConvertFrom-Json
    if ($a.olcum -and -not $a.olcum.mtp -and (@($a.model.bayraklar) -contains '--spec-draft-n-max')) {      # 2.5: bir kez ölçülür; daha hızlı değilse ayar aynı kalır
      Yaz '• Modelin hızlandırıcı ayarı bu ekran kartında bir kez ölçülüyor (3-6 dakika)…'
      if ($gorev) { Stop-ScheduledTask -InputObject $gorev -ErrorAction SilentlyContinue }
      Start-Sleep 2; ModelKapat $K
      $o = Kos $PY @('-m', 'bilgin_ekip', 'mtp-dene')
      $s = ($o -split "`n" | Where-Object { $_ -match 'Seçilen' } | Select-Object -Last 1)
      if ($script:KOD -eq 0) { Yaz ('✔ ' + ("$s" -replace '✔', '').Trim()) 'Green'; [void]$sonuc.Add('Model hızı ölçüldü: ' + ("$s" -replace '✔', '').Trim()) } else { Yaz '– Hız ölçülemedi; eski ayar aynen sürüyor.' 'Yellow' }
      ModelKapat $K
      if ($gorev) { Start-ScheduledTask -InputObject $gorev }
    }
    $sun = Get-ChildItem (Join-Path $K 'llama') -Recurse -Filter 'llama-server.exe' -ErrorAction SilentlyContinue | Select-Object -First 1      # ekran kartı dosyaları her kurulumda denetlenir
    if ($sun -and (Test-Path (Join-Path $sun.DirectoryName 'ggml-cuda.dll')) -and -not (Get-ChildItem $sun.DirectoryName -Filter 'cudart64*.dll')) {
      Yaz '• Modelin ekran kartı dosyaları eksik; indiriliyor…'
      $etiket = $sun.FullName.Substring((Join-Path $K 'llama').Length).Trim('\', '/').Split([char[]]'\/')[0]; $cuda = $(if (Get-ChildItem (Join-Path $K 'llama') -Filter 'llama-*cuda-12*.zip') { '12' } else { '13' })
      $z = Join-Path $K 'llama\cudart.zip'
      $d = UcKez { try { $v = (Invoke-RestMethod -UseBasicParsing -Headers @{ 'User-Agent' = 'BilginEkip' } "https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/$etiket").assets | Where-Object { $_.name -match "^cudart-llama-bin-win-cuda-$cuda\.[0-9.]+-x64\.zip$" } | Select-Object -First 1; Invoke-WebRequest -UseBasicParsing $v.browser_download_url -OutFile $z; Expand-Archive $z -DestinationPath $sun.DirectoryName -Force; [bool](Get-ChildItem $sun.DirectoryName -Filter 'cudart64*.dll') } catch { $false } }
      if ($d) { Yaz '✔ Ekran kartı dosyaları tamamlandı' 'Green'; [void]$sonuc.Add('Eksik ekran kartı dosyaları tamamlandı') } else { Yaz '– Ekran kartı dosyaları inemedi; model işlemcide yavaş çalışır. Bu dosyaya yeniden çift tıklayın.' 'Yellow'; [void]$sonuc.Add('Ekran kartı dosyaları EKSİK') }
    }
    $m = $a.mcp.sunucular.masaustu
    if (-not ($m -and $m.etkin -and ($m.komut -contains 'serve'))) {
      Yaz '• Ekranı kullanma aracı kuruluyor (Python 3.14; 2-3 dakika)…'
      $p = Py314
      if (-not $p) { [void](UcKez { WingetKur 'Python.Python.3.14' }); $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User'); $p = Py314 }
      if ($p) { [void](Kos $PY @('-m', 'bilgin_ekip', 'masaustu-ac', '--python314', $p)) }
      if ($p -and $script:KOD -eq 0) { Yaz '✔ Ekranı kullanma aracı hazır (her adımda telefona onay gelir)' 'Green'; [void]$sonuc.Add('Ekranı kullanma aracı hazır') } else { Yaz '– Ekranı kullanma aracı kurulamadı; bu dosya yeniden çalıştırılınca yeniden denenir.' 'Yellow'; [void]$sonuc.Add('Ekranı kullanma aracı kurulamadı') }
    }
    if (-not ($a.dis_akil.claude_yol -and $a.dis_akil.gemini_yol)) {
      Yaz '• Claude ve Gemini bağlantı programları kuruluyor…'
      $script:dis = ''
      $d = UcKez { $script:dis = Kos $PY @('-m', 'bilgin_ekip', 'dis-akil-kur'); ($script:KOD -eq 0) -and ($script:dis -notmatch '✘') }
      if ($d) { Yaz '✔ Kuruldu. Girişi bir kez siz yaparsınız: CLAUDE-GEMINI-BAGLA.cmd' 'Green'; [void]$sonuc.Add('Claude ve Gemini programları kuruldu') } else { Yaz ('– Tam kurulamadı: ' + $script:dis) 'Yellow'; [void]$sonuc.Add('Claude / Gemini programı tam kurulamadı') }
    }
    $f = Kos 'winget' @('list', '-e', '--id', 'TashfeenAhmed.FreeLLMAPI', '--disable-interactivity')
    if ($f -notmatch 'FreeLLMAPI') {
      Yaz '• Ücretsiz bulut havuzu kuruluyor (yalnız gizli olmayan işler için)…'
      if (UcKez { WingetKur 'TashfeenAhmed.FreeLLMAPI' }) { Yaz '✔ Kuruldu (BULUT-AC.cmd ile açılana kadar kullanılmaz)' 'Green'; [void]$sonuc.Add('Ücretsiz bulut havuzu kuruldu (kapalı)') } else { Yaz '– Kurulamadı; asistan onsuz çalışır.' 'Yellow'; [void]$sonuc.Add('Ücretsiz bulut havuzu kurulamadı') }
    }
  } catch { Yaz ('– Eksik parçalarda hata: ' + $_.Exception.Message) 'Yellow'; [void]$sonuc.Add('Eksik parçaların bir kısmı kurulamadı') }
  finally { Pop-Location }
}

function EkipYardimcilar($K, $PY) {      # biri olmazsa ötekiler sürer
  $env:BILGIN_EKIP_KOK = $K; $env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $K 'tarayici'
  Push-Location (Join-Path $K 'program')
  try {
    Yaz '• Çevrimdışı Linux belgeleri kuruluyor (25 MB)…'
    $o = Kos $PY @('-m', 'bilgin_ekip.uzman.belge', 'kur')
    if ($script:KOD -eq 0) { Yaz '✔ Linux belgeleri hazır' 'Green'; [void]$sonuc.Add('Çevrimdışı Linux belgeleri hazır') } else { Yaz '– Belgeler inemedi; bu dosya yeniden çalıştırılınca yeniden denenir.' 'Yellow' }
    if (-not (Test-Path 'C:\Program Files\LibreOffice\program\soffice.exe')) {
      Yaz '• LibreOffice kuruluyor (Excel dosyalarını yeniden hesaplayıp denemek için; yaklaşık 350 MB)…'
      [void](Kos 'winget' @('install', '-e', '--id', 'TheDocumentFoundation.LibreOffice', '--scope', 'machine', '--silent', '--accept-package-agreements', '--accept-source-agreements', '--disable-interactivity'))
    }
    if (Test-Path 'C:\Program Files\LibreOffice\program\soffice.exe') {
      $d = Join-Path $env:TEMP 'bilgin-ornek.xlsm'
      $env:PYTHONPATH = Join-Path $K 'program'
      [void](Kos $PY @((Join-Path (Join-Path $K 'program') 'bilgin_ekip/yetenekler/excel-program/scripts/ornek_program.py'), $d)); $o = Kos $PY @('-m', 'bilgin_ekip.uzman.excel', 'denetle', $d)
      if ($o -match 'SORUN YOK' -and $o -match 'makro denemesi') { Yaz '✔ Excel ustası bu bilgisayarda denendi: formül ve makro denemesi çalışıyor' 'Green'; [void]$sonuc.Add('Excel denemesi (formül + makro) geçti') } else { Yaz ("– Excel denemesi geçmedi: " + $o) 'Yellow'; [void]$sonuc.Add('Excel denemesi GEÇMEDİ (günlüğe bakılacak)') }
    } else { Yaz '– LibreOffice kurulamadı; Excel dosyaları yeniden hesaplanarak denenemez.' 'Yellow'; [void]$sonuc.Add('LibreOffice kurulamadı') }
    if (-not (Test-Path (Join-Path $K 'foto3b\hazir.json'))) {
      if ((Get-PSDrive $K.Substring(0, 1)).Free / 1GB -ge 12) {
        Yaz '• Fotoğraftan 3 boyut kuruluyor (yaklaşık 2,5 GB; ekran kartına dokunmaz)…'
        & $PY -m bilgin_ekip.uzman.foto3b kur
        if ($LASTEXITCODE -eq 0) { Yaz '✔ Fotoğraftan 3 boyut hazır' 'Green'; [void]$sonuc.Add('Fotoğraftan 3 boyut hazır') } else { Yaz '– Fotoğraftan 3 boyut kurulamadı; sonra FOTO-3B-KUR.cmd ile yeniden denenir.' 'Yellow'; [void]$sonuc.Add('Fotoğraftan 3 boyut kurulamadı') }
      } else { Yaz '– Fotoğraftan 3 boyut atlandı (diskte yer az).' 'Yellow' }
    }
  } finally { Pop-Location }
}

function StudyoKur($K, $PY) {      # 12 alanın araçları (bilim, elektronik, makine, oyun, android, Windows programı, Vikipedi…): biri olmazsa ötekiler sürer; hazır olan atlanır
  $env:BILGIN_EKIP_KOK = $K
  if ((Get-PSDrive $K.Substring(0, 1)).Free / 1GB -lt 35) { Yaz '– Üretim stüdyosu atlandı (diskte 35 GB boş yer gerekli). Yer açınca STUDYO-KUR.cmd''ye çift tıklayın.' 'Yellow'; [void]$sonuc.Add('Üretim stüdyosu atlandı (disk)'); return }
  Yaz '• Üretim stüdyosu kuruluyor: bilim, ders animasyonu, robotik, makine, elektronik, gömülü yazılım, oyun, Android, C/C++, Windows programı, güvenlik, internetsiz Vikipedi (toplam yaklaşık 20 GB; bu internetle 2-4 saat). Asistan bu sırada çalışır, pencere açık kalsın. İnternet kesilirse yeniden basınca kalan yerden sürer.'
  Push-Location (Join-Path $K 'program')
  try {
    & $PY -m bilgin_ekip.uzman.studyo kur hepsi | ForEach-Object { $x = "$_" -replace '[✔•✘]', '-'; Write-Host ('  ' + $x); Add-Content -LiteralPath $script:LOG -Value ('  ' + $x) -Encoding UTF8 }
    $l = (Kos $PY @('-m', 'bilgin_ekip.uzman.studyo', 'liste')) -split "`n"
    $var = @($l | Where-Object { $_ -match '^✔' }).Count; $yok = @($l | Where-Object { $_ -match '^– ' } | ForEach-Object { ($_ -split '\s+')[1] })
    if ($var -and -not $yok.Count) { Yaz "✔ Üretim stüdyosu hazır: $var alanın hepsi kuruldu ve denendi" 'Green'; [void]$sonuc.Add("Üretim stüdyosu hazır ($var alan denendi)") }
    else { Yaz ("– Üretim stüdyosu: $var alan hazır, kurulamayan: " + ($yok -join ', ') + ". Yeniden denemek için STUDYO-KUR.cmd'ye çift tıklayın.") 'Yellow'; [void]$sonuc.Add("Üretim stüdyosu: $var alan hazır, kurulamayan: " + ($yok -join ', ')) }
  } finally { Pop-Location }
}

$hata = $false
try {
  $birsey = $false
  if (-not $UzakEkip -and (Test-Path (Join-Path $Depo 'depo\ayar.py'))) { $birsey = $true; try { DepoGuncelle } catch { $hata = $true; Yaz ("OLMADI (Sunucu): " + $_.Exception.Message) 'Red'; [void]$sonuc.Add('Depo güncellenemedi: ' + $_.Exception.Message) } }
  if ($Ekip -and -not $Uzaktan) { $birsey = $true; try { EkipGuncelle } catch { $hata = $true; Yaz ("OLMADI (Asıl bilgisayar): " + $_.Exception.Message) 'Red'; [void]$sonuc.Add('Bilgin Ekip güncellenemedi: ' + $_.Exception.Message) } }
  if (-not $birsey) { $hata = $true; Yaz 'Bu bilgisayarda ne Bilgin Depo (C:\BilginDepo) ne Bilgin Ekip (E:\BilginEkip) bulundu.' 'Red' }
} finally {
  $sn = [int]((Get-Date) - $basla).TotalSeconds
  Yaz ''
  Yaz '==================== SONUÇ ====================' 'Cyan'
  foreach ($x in $sonuc) { Yaz (' - ' + $x) }
  Yaz (' Süre: {0} dk {1} sn · Günlük: {2}' -f [Math]::Floor($sn / 60), ($sn % 60), $script:LOG)
  if ($Uzaktan) { [IO.File]::WriteAllText($Uzaktan, (ConvertTo-Json -Compress @{ tamam = -not $hata; hedef = (Surum (Join-Path $PKT 'depo\ayar.py')); sonuc = @($sonuc); t = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() }), (New-Object Text.UTF8Encoding $false)) }
  if ($UzakEkip) {
    if (-not (Test-Path $UzakEkip) -or $hata) { UzakSonuc (-not $hata) }
    Unregister-ScheduledTask -TaskName 'BilginEkipGuncelle' -TaskPath '\Bilgin\' -Confirm:$false -ErrorAction SilentlyContinue
  }
  if ($hata) { Yaz ' Bu pencerenin görüntüsünü Claude''a gönderin.' 'Yellow' }
}
