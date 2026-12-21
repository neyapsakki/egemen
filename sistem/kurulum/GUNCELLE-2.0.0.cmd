@echo off
title Bilgin Depo 2.0.0 guncellemesi
net session >nul 2>&1
if errorlevel 1 (
  echo Yonetici izni isteniyor; acilan pencerede "Evet"e basin...
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
if not exist "C:\BilginDepo\guncelleme-2.0.0.zip" (
  echo HATA: C:\BilginDepo\guncelleme-2.0.0.zip bulunamadi. Hicbir sey degismedi.
  pause
  exit /b 1
)
echo Paket aciliyor...
powershell -NoProfile -Command "Expand-Archive -Path 'C:\BilginDepo\guncelleme-2.0.0.zip' -DestinationPath 'C:\BilginDepo\guncelleme-2.0.0' -Force"
if not exist "C:\BilginDepo\guncelleme-2.0.0\kur-2.0.0.ps1" (
  echo HATA: paket acilamadi. Hicbir sey degismedi.
  pause
  exit /b 1
)
echo.
echo Bilgin Depo 2.0.0 kurulacak:
echo  - Egemen: konusarak / yazarak asistan (canli yazi, sesli cevap, hatirlat, not al, bilgisayari uyandir)
echo  - Telefon uygulamasi Egemen icin baglanti kapisi
echo  - Depo'nun KENDI PostgreSQL veritabani (firin programina dokunulmaz)
echo Notlariniz, dosyalariniz, kullanicilar DEGISMEZ; once birebir kopyalanir, eski dosyalar yedek kalir.
echo Devam etmek icin Enter'a basin, vazgecmek icin pencereyi kapatin.
pause >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\BilginDepo\guncelleme-2.0.0\kur-2.0.0.ps1"
