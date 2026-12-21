# Bilgin Depo 2.0.0 - Sunucu guncellemesi (tek seferde)
#  1) Depo'nun KENDI PostgreSQL 18'i: C:\BilginDepo\pgsql (program), C:\BilginDepo\pgsql-veri (veri), yalniz 127.0.0.1:5433,
#     hizmet adi BilginDepoVT. Firinin (Korgun) PostgreSQL'ine HIC dokunulmaz.
#  2) Depo 2.0.0 kodu (Egemen ekrani, telefon kapisi /v1, ...); eski kod yedege alinir.
#  3) Program yeniden acilirken notlar / kullanicilar / gecmis PostgreSQL'e birebir tasinir (SQLite dosyalari silinmez).
#  4) Istege bagli: ucretsiz bulut (FreeLLMAPI).
# Parola hicbir yerde ekrana yazilmaz; Depo'nun gizli kasasinda durur.
$ErrorActionPreference = 'Stop'
$K = 'C:\BilginDepo'
$PKT = Split-Path -Parent $MyInvocation.MyCommand.Path
$DEN = Join-Path $K 'sunucu-denetim'
New-Item -ItemType Directory -Force -Path $DEN | Out-Null
$LOG = Join-Path $DEN 'GUNCELLE-2.0.0-gunluk.txt'
$basla = Get-Date
function Yaz($m) { $s = (Get-Date).ToString('HH:mm:ss') + '  ' + $m; Add-Content -Path $LOG -Value $s -Encoding UTF8; Write-Host $m }
function Dur($m) { Yaz ('HATA: ' + $m); Yaz 'Hicbir veri degismedi. Bu pencerenin goruntusunu Claude''a gonderin.'; Read-Host 'Kapatmak icin Enter'; exit 1 }
$PY = Join-Path $K 'venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
Set-Location $K
Yaz '=== Bilgin Depo 2.0.0 kurulumu basladi ==='

# --- 0) on kontrol
if (-not (Test-Path $PY)) { Dur "Depo'nun Python'u bulunamadi ($PY)." }
if (-not (Test-Path (Join-Path $PKT 'depo\vt_tasi.py'))) { Dur 'Paket eksik (depo klasoru yok).' }
$bos = (Get-PSDrive C).Free / 1GB
Yaz ('C: bos alan: {0:N1} GB' -f $bos)
if ($bos -lt 1.5) { Dur 'C: diskinde en az 1,5 GB bos yer gerekli.' }
$eskiSurum = (Select-String -Path (Join-Path $K 'depo\ayar.py') -Pattern '^SURUM = "(.+)"').Matches[0].Groups[1].Value
Yaz "Su anki surum: $eskiSurum"

# --- 1) PostgreSQL surucusu (internetsiz, paketten)
Yaz '1/6 PostgreSQL surucusu (psycopg) kuruluyor...'
& $PY -m pip install --no-index --find-links (Join-Path $PKT 'tekerlek') psycopg psycopg-binary --quiet --disable-pip-version-check
if ($LASTEXITCODE -ne 0) { Dur 'psycopg kurulamadi.' }

# --- 2) PostgreSQL 18 programi (ayri klasor; Korgun'a dokunmaz)
$PG = Join-Path $K 'pgsql'
if (-not (Test-Path (Join-Path $PG 'bin\pg_ctl.exe'))) {
  Yaz '2/6 PostgreSQL 18.7 indiriliyor (yaklasik 300 MB, internet hizina gore 1-10 dakika)...'
  New-Item -ItemType Directory -Force -Path (Join-Path $K 'kur') | Out-Null
  $zip = Join-Path $K 'kur\postgresql-18.7-4-windows-x64-binaries.zip'
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  $ProgressPreference = 'SilentlyContinue'
  if (-not (Test-Path $zip)) { Invoke-WebRequest -UseBasicParsing -Uri 'https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip' -OutFile "$zip.yarim"; Move-Item "$zip.yarim" $zip }
  $h = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
  if ($h -ne 'c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347') { Remove-Item $zip; Dur "Indirilen dosyanin imzasi tutmadi ($h). Dosya silindi; tekrar calistirin." }
  Yaz '   dosya dogrulandi (SHA-256). Aciliyor...'
  $gec = Join-Path $K 'kur\pg-ac'
  if (Test-Path $gec) { Remove-Item -Recurse -Force $gec }
  Expand-Archive -Path $zip -DestinationPath $gec -Force
  Move-Item (Join-Path $gec 'pgsql') $PG
  Remove-Item -Recurse -Force $gec
} else { Yaz '2/6 PostgreSQL programi zaten var.' }
$surum = & (Join-Path $PG 'bin\postgres.exe') -V 2>$null
if (-not $surum) {
  Yaz '   Microsoft C++ calisma dosyalari eksik; kuruluyor...'
  winget install --id Microsoft.VCRedist.2015+.x64 -e --silent --accept-package-agreements --accept-source-agreements | Out-Null
  $surum = & (Join-Path $PG 'bin\postgres.exe') -V 2>$null
  if (-not $surum) { Dur 'PostgreSQL calistirilamadi (C++ calisma dosyalari).' }
}
Yaz "   $surum"

# --- 3) veri klasoru + hizmet
$D = Join-Path $K 'pgsql-veri'
if (-not (Test-Path (Join-Path $D 'PG_VERSION'))) {
  Yaz '3/6 Veri klasoru olusturuluyor...'
  $pw = Join-Path $K 'kur\pg-ilk.tmp'
  & $PY -m depo.pg_kur parola $pw
  if ($LASTEXITCODE -ne 0) { Dur 'Parola olusturulamadi.' }
  & (Join-Path $PG 'bin\initdb.exe') -D $D -U bilgindepo --pwfile=$pw -E UTF8 --no-locale --auth=scram-sha-256 | Out-Null
  $ic = $LASTEXITCODE
  Remove-Item -Force $pw
  if ($ic -ne 0) { Dur 'initdb basarisiz.' }
  Add-Content -Path (Join-Path $D 'postgresql.conf') -Encoding ASCII -Value @"

# --- Bilgin Depo (yalniz bu bilgisayarin icinden erisilir) ---
listen_addresses = '127.0.0.1'
port = 5433
max_connections = 40
shared_buffers = 256MB
work_mem = 8MB
timezone = 'Europe/Istanbul'
logging_collector = on
log_directory = 'log'
log_rotation_age = 7d
log_truncate_on_rotation = on
"@
  Set-Content -Path (Join-Path $D 'pg_hba.conf') -Encoding ASCII -Value "host all all 127.0.0.1/32 scram-sha-256`r`nhost all all ::1/128 scram-sha-256"
  & icacls $D /grant '*S-1-5-20:(OI)(CI)F' /T /Q | Out-Null
  & icacls $PG /grant '*S-1-5-20:(OI)(CI)RX' /T /Q | Out-Null
} else { Yaz '3/6 Veri klasoru zaten var.' }
if (-not (Get-Service BilginDepoVT -ErrorAction SilentlyContinue)) {
  Yaz '   Hizmet kaydediliyor (BilginDepoVT, bilgisayar acilinca kendiliginden baslar)...'
  & (Join-Path $PG 'bin\pg_ctl.exe') register -N BilginDepoVT -U 'NT AUTHORITY\NetworkService' -D $D -S auto | Out-Null
  & sc.exe failure BilginDepoVT reset= 86400 actions= restart/5000/restart/10000/restart/30000 | Out-Null
}
if ((Get-Service BilginDepoVT).Status -ne 'Running') { Start-Service BilginDepoVT }
$hazir = $false
for ($i = 0; $i -lt 60; $i++) { & (Join-Path $PG 'bin\pg_isready.exe') -h 127.0.0.1 -p 5433 -q; if ($LASTEXITCODE -eq 0) { $hazir = $true; break }; Start-Sleep 1 }
if (-not $hazir) { Dur 'PostgreSQL hizmeti acilmadi. Gunluk: C:\BilginDepo\pgsql-veri\log' }
& $PY -m depo.pg_kur veritabani; if ($LASTEXITCODE -ne 0) { Dur 'Veritabani acilamadi.' }
Yaz '   PostgreSQL hazir (127.0.0.1:5433).'

# --- 4) Depo 2.0.0 kodu
Yaz '4/6 Depo 2.0.0 kodu yerlestiriliyor...'
$yed = Join-Path $K ("yedek-" + $eskiSurum)
if (-not (Test-Path (Join-Path $yed 'depo'))) { & robocopy (Join-Path $K 'depo') (Join-Path $yed 'depo') /E /NFL /NDL /NJH /NJS /NP | Out-Null }
& robocopy (Join-Path $PKT 'depo') (Join-Path $K 'depo') /E /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { Dur 'Kod kopyalanamadi.' }
if (-not (Test-Path (Join-Path $K 'veritabani.json'))) { New-Item -ItemType File -Force -Path (Join-Path $K 'pg-tasi.istek') | Out-Null }

# geri alma betikleri (sunucu-denetim klasorunde)
Set-Content -Path (Join-Path $DEN 'GERI-AL-SQLITE.cmd') -Encoding ASCII -Value @"
@echo off
title Bilgin Depo - SQLite'a geri don
echo Depo PostgreSQL'den SQLite'a geri donecek. PostgreSQL'deki son veri SQLite'a yazilir; hicbir kayit silinmez.
echo Devam icin Enter'a basin, vazgecmek icin pencereyi kapatin.
pause >nul
type nul > "$K\pg-geri.istek"
type nul > "$K\gizli\yeniden-baslat"
echo Tamam. Program 1 dakika icinde SQLite ile acilir. Sonuc: $DEN\VERITABANI-SONUC.txt
pause
"@
Set-Content -Path (Join-Path $DEN "GERI-AL-$eskiSurum.cmd") -Encoding ASCII -Value @"
@echo off
title Bilgin Depo - $eskiSurum surumune geri don
echo Depo $eskiSurum surumune donecek. Once veri SQLite'a yazilir (kayit kaybolmaz), sonra eski kod konur.
echo Devam icin Enter'a basin, vazgecmek icin pencereyi kapatin.
pause >nul
if exist "$K\veritabani.json" (
  type nul > "$K\pg-geri.istek"
  type nul > "$K\gizli\yeniden-baslat"
  echo Veri SQLite'a yaziliyor, bekleyin...
  powershell -NoProfile -Command "for(`$i=0;`$i -lt 180;`$i++){ if(-not (Test-Path '$K\veritabani.json')){exit 0}; Start-Sleep 1 }; exit 1"
  if errorlevel 1 ( echo Veri yazilamadi; hicbir sey degistirilmedi. & pause & exit /b 1 )
)
robocopy "$yed\depo" "$K\depo" /E /NFL /NDL /NJH /NJS /NP >nul
type nul > "$K\gizli\yeniden-baslat"
echo Tamam. Program 1 dakika icinde $eskiSurum ile acilir.
pause
"@

# --- 5) ucretsiz bulut (istege bagli)
Yaz '5/6 Ucretsiz bulut (FreeLLMAPI): Egemen genel sorulari buradan hizli cevaplar.'
$cev = Read-Host '   Kurulsun mu? E = evet, H = hayir (sonra da kurulabilir)'
if ($cev -match '^[eE]') {
  winget install --id TashfeenAhmed.FreeLLMAPI -e --silent --accept-package-agreements --accept-source-agreements
  if ($LASTEXITCODE -eq 0) { Yaz '   FreeLLMAPI kuruldu. Acip Gemini / Groq / OpenRouter anahtarlarinizi birer kez girin; birlesik anahtari Depo > Ayarlar > Egemen kartina yapistirin.' }
  else { Yaz '   FreeLLMAPI kurulamadi (winget). Depo yine calisir; genel sorular Asil bilgisayara gider.' }
} else { Yaz '   Atlandi.' }

# --- 6) yeniden baslat + tasimayi bekle
Yaz '6/6 Program yeniden aciliyor; veriler PostgreSQL''e tasiniyor...'
$sonucDosya = Join-Path $DEN 'VERITABANI-SONUC.txt'
$once = if (Test-Path $sonucDosya) { (Get-Item $sonucDosya).LastWriteTime } else { Get-Date '2000-01-01' }
New-Item -ItemType File -Force -Path (Join-Path $K 'gizli\yeniden-baslat') | Out-Null
$tamam = $false
for ($i = 0; $i -lt 240; $i++) {
  Start-Sleep 1
  if ((Test-Path $sonucDosya) -and ((Get-Item $sonucDosya).LastWriteTime -gt $once)) { $tamam = $true; break }
  if (-not (Test-Path (Join-Path $K 'pg-tasi.istek')) -and (Test-Path (Join-Path $K 'veritabani.json'))) { $tamam = $true; break }
}
if ($tamam) { Get-Content $sonucDosya -Encoding UTF8 | Select-String 'Tasiniyor|Bitti|SONUC' | ForEach-Object { Yaz ('   ' + $_.Line) } }
else { Yaz '   Program 4 dakikada acilmadi; sonuc dosyasi: sunucu-denetim\VERITABANI-SONUC.txt' }
$saglik = $false
for ($i = 0; $i -lt 60; $i++) { try { $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 'http://127.0.0.1:5800/saglik'; if ($r.StatusCode -eq 200) { $saglik = $true; break } } catch {}; Start-Sleep 1 }
$sure = [int]((Get-Date) - $basla).TotalSeconds
Yaz ('=== Bitti ({0} dk {1} sn). Depo: {2}. Geri almak icin: sunucu-denetim\GERI-AL-{3}.cmd ===' -f [int]($sure/60), ($sure%60), $(if($saglik){'CALISIYOR'}else{'ACILMADI'}), $eskiSurum)
Read-Host 'Kapatmak icin Enter'
