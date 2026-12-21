"""KORGUN-YEDEK klasörüne tek tıkla açma dosyalarını yazar: KORGUN-BASLAT.cmd + korgun-baslat.ps1 + BENI-OKU.md.

KORGUN-BASLAT.cmd (başka bir Windows bilgisayarda çift tıklanır):
  1. Eski laptop hâlâ çalışıyor mu? (korgunekmek.com cevap veriyorsa DURUR ve uyarır: iki Korgun aynı anda satış yazmasın)
  2. Son sağlam yedeğin saatini gösterir, «Bu yedekten açılsın mı? (E/H)» diye sorar.
  3. program\\ klasörünü C:\\guncel-firin-app'e kopyalar (hedefte çalışan Korgun varsa hiçbir şeyin üzerine yazmaz).
  4. Korgun açılınca veritabanı kümesini kendi tam yedeğinden + işlem günlüğünden KENDİSİ kurar (Korgun'un yerleşik onarımı).
     Küme kurulamazsa Korgun'un kendi kurtarma aracı en yeni veri yedeğiyle (veri-*.db.gz) çalışır.
  5. Windows açılışında kendiliğinden başlama görevi kurulur, Korgun başlatılır.
  6. İnternet adresi (tünel): yedekte tünel anahtarı varsa o bilgisayarda tünel hizmeti kurulur (yönetici izni ister)."""
import os

CMD = r"""@echo off
chcp 65001 >nul
title KORGUN - YEDEKTEN ACMA
echo.
echo  ==========================================================
echo   KORGUN EKMEK - YEDEKTEN BU BILGISAYARDA ACMA
echo  ==========================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0korgun-baslat.ps1"
echo.
pause
"""

PS1 = r"""# KORGUN - yedekten açma (Bilgin Depo yazdı; her yedekte yenilenir)
$ErrorActionPreference = 'Continue'      # dış programların uyarıları durdurmasın; her adım ayrıca denetlenir
$Yedek = $PSScriptRoot
$Kaynak = Join-Path $Yedek 'program'
$Hedef = 'C:\guncel-firin-app'
function Yaz($m, $r = 'Gray') { Write-Host "  $m" -ForegroundColor $r }

if (-not (Test-Path (Join-Path $Kaynak 'baslat.bat'))) { Yaz 'HATA: yedek klasöründe program bulunamadı.' Red; exit 1 }

# 1) Eski laptop çalışıyor mu?
Yaz 'Eski laptop hâlâ çalışıyor mu diye bakılıyor...'
$calisiyor = $false
foreach ($u in 'https://korgunekmek.com/surum604.js', 'https://bilgin.korgunekmek.com/surum604.js') {
  try { $r = Invoke-WebRequest -Uri $u -UseBasicParsing -TimeoutSec 8; if ($r.StatusCode -eq 200) { $calisiyor = $true } } catch { }
}
if ($calisiyor) {
  Yaz 'DUR: Korgun şu an internette çalışıyor (eski laptop açık görünüyor).' Red
  Yaz 'İki Korgun aynı anda açılırsa satışlar iki ayrı yere yazılır.' Red
  Yaz 'Önce eski laptopu kapatın, sonra bu dosyayı yeniden çalıştırın.' Yellow
  $z = Read-Host '  Yine de devam etmek için büyük harfle EVET yazın (vazgeçmek için Enter)'
  if ($z -ne 'EVET') { Yaz 'Vazgeçildi. Hiçbir şey değişmedi.' Green; exit 0 }
}

# 2) Son sağlam yedek
$son = Join-Path $Yedek 'SON-SAGLAM-YEDEK.txt'
if (Test-Path $son) { Get-Content $son -Encoding UTF8 | ForEach-Object { Yaz $_ Cyan } }
$cev = Read-Host '  Korgun bu yedekten bu bilgisayarda açılsın mı? (E / H)'
if ($cev -notin @('E', 'e', 'evet', 'EVET', 'Evet')) { Yaz 'Vazgeçildi. Hiçbir şey değişmedi.' Green; exit 0 }

# 3) Hedefte çalışan Korgun varsa üzerine yazılmaz
if (Test-Path (Join-Path $Hedef 'pgveri\PG_VERSION')) {
  $p = Get-NetTCPConnection -State Listen -LocalPort 5000 -ErrorAction SilentlyContinue
  if ($p) { Yaz "DUR: bu bilgisayarda çalışan bir Korgun var ($Hedef). Hiçbir şeyin üzerine yazılmadı." Red; exit 1 }
  $eski = $Hedef + '-eski-' + (Get-Date -Format 'yyyyMMdd-HHmm')
  Yaz "Bu bilgisayarda eski bir Korgun klasörü var; silinmez, adı değiştirildi: $eski" Yellow
  try { Rename-Item $Hedef $eski -ErrorAction Stop } catch { Yaz "DUR: eski klasörün adı değiştirilemedi: $($_.Exception.Message)" Red; exit 1 }
}

# 4) Kopyala
Yaz 'Program ve veriler kopyalanıyor (birkaç dakika sürebilir)...'
robocopy $Kaynak $Hedef /E /R:2 /W:2 /MT:8 /NP /NDL /NFL /NJH | Out-Null
if ($LASTEXITCODE -ge 8) { Yaz "HATA: kopyalama tamamlanamadı (kod $LASTEXITCODE). Hiçbir şey silinmedi." Red; exit 1 }
Yaz 'Kopyalandı.' Green

# 5) Açılışta kendiliğinden başlama + başlat
schtasks /Delete /TN 'Korgun Ekmek 58' /F 2>$null | Out-Null
schtasks /Create /TN 'Korgun Ekmek 58' /TR "`"$Hedef\baslat.bat`"" /SC ONLOGON /RU $env:USERNAME /DELAY 0000:20 /F | Out-Null
if ($LASTEXITCODE -eq 0) { Yaz 'Windows açılınca Korgun kendiliğinden başlayacak.' Green } else { Yaz 'Kendiliğinden başlama görevi kurulamadı (Korgun yine de şimdi açılır).' Yellow }

# 6) Tünel (internet adresi)
$tnl = Join-Path $Yedek 'tunel\cloudflared-hizmet.txt'
if (Test-Path $tnl) {
  Yaz 'İnternet adresi (tünel) bu bilgisayara kuruluyor; yönetici izni penceresinde EVET deyin...' Cyan
  try { Start-Process -FilePath (Join-Path $Yedek 'tunel\TUNEL-KUR.cmd') -Verb RunAs -Wait } catch { Yaz 'Tünel kurulamadı; korgunekmek.com bu bilgisayara bağlanmadı. Dükkân içinden 5000 kapısıyla girilebilir.' Yellow }
} else { Yaz 'Yedekte tünel bilgisi yok: korgunekmek.com bu bilgisayara bağlanmadı. Dükkân Wi-Fi''sinden girilebilir.' Yellow }

Yaz 'Korgun başlatılıyor. Veritabanı ilk açılışta yedekten kurulur (1-3 dakika). Siyah pencereyi KAPATMAYIN.' Green
Start-Process -FilePath (Join-Path $Hedef 'baslat.bat') -WorkingDirectory $Hedef
Yaz 'Tamam. Birkaç dakika sonra telefondan / kasadan eskisi gibi girin. Kullanıcı adları ve şifreler aynı.' Green
"""

BENIOKU = """# KORGUN YEDEĞİ — Laptop bozulursa ne yapılır?

Bu klasör **Bilgin Depo** tarafından her yedekte yeniden yazılır. Elle değiştirmeyin.

## Bu klasörde ne var?

| Klasör / dosya | Ne işe yarar |
|---|---|
| `program\\` | Fırın laptopundaki `C:\\guncel-firin-app` klasörünün birebir kopyası: program, çalıştırıcılar (Python, PostgreSQL), ayarlar, anahtarlar ve Korgun'un kendi veritabanı yedekleri |
| `gecmis\\` | Her yedekte en yeni veritabanı yedeğinin ayrı kopyası (son 2 gün hepsi, 90 gün günlük, sonra aylık) |
| `SON-SAGLAM-YEDEK.txt` | Son sağlam yedeğin saati ve kayıt sayıları |
| `KORGUN-BASLAT.cmd` | **Tek tıkla başka bilgisayarda açma** |
| `kayitlar\\` | Kopyalama kayıtları |

## Laptop bozuldu — adım adım

1. Bu 10 TB diski **çalışan herhangi bir Windows bilgisayara** USB ile takın.
2. Diskte `KORGUN-YEDEK` klasörünü açın.
3. **`KORGUN-BASLAT.cmd`** dosyasına çift tıklayın.
4. Siyah pencere son yedeğin saatini gösterir ve sorar: «açılsın mı? (E / H)». **E** yazıp Enter'a basın.
5. Kopyalama birkaç dakika sürer. Sonra Korgun kendiliğinden açılır. İlk açılışta veritabanını yedekten kurar (1–3 dakika). **Siyah pencereleri kapatmayın.**
6. Telefondan ve kasadan eskisi gibi girin. Kullanıcı adları ve şifreler aynıdır.

## Önemli

* **Eski laptop hâlâ çalışıyorsa başlatıcı durur ve uyarır.** İki Korgun aynı anda açık olursa satışlar iki ayrı yere yazılır.
* Bilgisayarda çalışan bir Korgun varsa hiçbir şeyin üzerine yazılmaz.
* **Disk kaybolur ya da çalınırsa:** Bu klasörde Korgun'un anahtarları da var. Hemen İşbaşı ve Cloudflare anahtarlarını yeniletin; eskileri işe yaramaz hâle gelir.
"""


def yaz(hedef):
    os.makedirs(hedef, exist_ok=True)
    for ad, icerik, bom in (("KORGUN-BASLAT.cmd", CMD, False), ("korgun-baslat.ps1", PS1, True), ("BENI-OKU.md", BENIOKU, False)):
        p = os.path.join(hedef, ad)
        veri = icerik.replace("\r\n", "\n").replace("\n", "\r\n")
        with open(p + ".yeni", "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
            f.write(veri)
        os.replace(p + ".yeni", p)
