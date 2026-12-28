"""13.12.2026 (işletme sahibi: «kişisel sitede de bir tıkla başka bilgisayarda çalıştırma olsun»): BİLGİN DEPO PROGRAMININ BİREBİR YEDEĞİ.

<10 TB disk>\\BILGIN-DEPO-YEDEK\\
  program\\               : C:\\BilginDepo'nun birebir kopyası (program, Python, venv, ses modeli ayarları, gizli anahtarlar, depo-kok.txt).
                            Verilerin kendisi (notlar, dosyalar, blog, ses, veritabanı) zaten bu diskte (BilginDepo\\ kökünde) durur.
  BILGIN-DEPO-BASLAT.cmd : başka bir Windows bilgisayarda çift tıklanır → programı C:\\BilginDepo'ya kopyalar, açılışta kendiliğinden başlatır, açar.
  BENI-OKU.md
Her gece Korgun yedeğiyle birlikte (aynı saatte) güncellenir. Disk başka harfle takılsa da (E: yerine F:) program diski kendisi bulur."""
import os

KLASOR = "BILGIN-DEPO-YEDEK"

CMD = r"""@echo off
chcp 65001 >nul
title BILGIN DEPO - YEDEKTEN ACMA
echo.
echo  ==========================================================
echo   BILGIN DEPO (kisisel site) - YEDEKTEN BU BILGISAYARDA ACMA
echo  ==========================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0bilgin-depo-baslat.ps1"
echo.
pause
"""

PS1 = r"""# BILGIN DEPO - yedekten açma (Bilgin Depo yazdı; her yedekte yenilenir)
$ErrorActionPreference = 'Continue'
$Kaynak = Join-Path $PSScriptRoot 'program'
$Hedef = 'C:\BilginDepo'
function Yaz($m, $r = 'White') { Write-Host " $m" -ForegroundColor $r }
if (-not (Test-Path (Join-Path $Kaynak 'venv'))) { Yaz 'Yedekte program bulunamadı (program\venv yok).' Red; exit 1 }
try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:5800/saglik' -UseBasicParsing -TimeoutSec 4; Yaz 'Bu bilgisayarda Bilgin Depo ZATEN çalışıyor; hiçbir şey değiştirilmedi.' Yellow; exit 0 } catch { }
Yaz "Program $Hedef klasörüne kopyalanıyor (ilk seferde birkaç dakika sürebilir)..." Cyan
robocopy "$Kaynak" "$Hedef" /E /R:2 /W:2 /MT:4 /NP /NDL /NFL /XJ | Out-Null
if ($LASTEXITCODE -ge 8) { Yaz "Kopyalama tamamlanamadı (robocopy kodu $LASTEXITCODE)." Red; exit 1 }
Yaz 'Windows açılınca kendiliğinden başlama ayarlanıyor...' Cyan
schtasks /Delete /TN 'Bilgin Depo' /F 2>$null | Out-Null
schtasks /Create /TN 'Bilgin Depo' /TR "`"$Hedef\baslat.cmd`"" /SC ONLOGON /RU $env:USERNAME /DELAY 0001:00 /F | Out-Null
Yaz 'Bilgin Depo başlatılıyor (küçültülmüş pencerede; o pencereyi KAPATMAYIN)...' Cyan
Start-Process -FilePath "$Hedef\baslat.cmd" -WorkingDirectory $Hedef -WindowStyle Minimized
Start-Sleep -Seconds 10
try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:5800/saglik' -UseBasicParsing -TimeoutSec 10; Yaz "Çalışıyor: $($r.Content)" Green } catch { Yaz 'Program henüz cevap vermedi; 1 dakika sonra http://localhost:5800 adresine bakın.' Yellow }
Yaz ''
Yaz 'Bu bilgisayarda: http://localhost:5800' Green
Yaz 'Dışarıdan blog.bilgin.biz.tr için Korgun da bu bilgisayarda açılmış olmalı (KORGUN-YEDEK\KORGUN-BASLAT.cmd; tünel ortak).' Green
Yaz 'Wi-Fi hızlı yolu (ev-blog) yeni adresi Cloudflare''e kendisi yazar; DNS için bir şey yapmanız gerekmez.' Green
"""

BENIOKU = """# Bilgin Depo — yedekten başka bilgisayarda açma

1. 10 TB diski açılacak Windows bilgisayara takın.
2. Önce Korgun'u açın (internet adresleri onun tünelinden geçer): `KORGUN-YEDEK\\KORGUN-BASLAT.cmd`.
3. Bu klasördeki **BILGIN-DEPO-BASLAT.cmd** dosyasına çift tıklayın. Program `C:\\BilginDepo` klasörüne kopyalanır, açılışta kendiliğinden başlaması ayarlanır ve açılır.
4. Disk başka bir harfle (ör. F:) görünse de program diski kendisi bulur. Notlarınız, dosyalarınız, blog yazılarınız ve ses kayıtlarınız bu diskte durur; hiçbiri kopyalanmaz, yerinde kullanılır.
5. blog.bilgin.biz.tr adresi değişmez; Wi-Fi hızlı yolu yeni bilgisayarın adresini Cloudflare'e kendisi yazar.

Not: Eski laptop hâlâ açıksa önce onu kapatın; iki bilgisayarda aynı anda çalışmasın.
"""


def yaz(hedef):
    os.makedirs(hedef, exist_ok=True)
    for ad, icerik, bom in (("BILGIN-DEPO-BASLAT.cmd", CMD, False), ("bilgin-depo-baslat.ps1", PS1, True), ("BENI-OKU.md", BENIOKU, False)):
        p = os.path.join(hedef, ad)
        veri = icerik.replace("\r\n", "\n").replace("\n", "\r\n")
        with open(p + ".yeni", "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
            f.write(veri)
        os.replace(p + ".yeni", p)
