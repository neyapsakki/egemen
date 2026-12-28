@echo off
chcp 65001 >nul
title Fotograftan 3 boyut - kurulum
set "K=%~dp0"
if "%K:~-1%"=="\" set "K=%K:~0,-1%"
set "BILGIN_EKIP_KOK=%K%"
set "PYTHONUTF8=1"
echo Fotoğraftan 3 boyutlu model yapma bölümü kuruluyor (yaklaşık 2,5 GB iner, 5-20 dakika).
echo Ekran kartına dokunmaz. Kesilirse bu dosyaya yeniden çift tıklayın, kaldığı yerden sürer.
echo.
cd /d "%K%\program"
"%K%\venv\Scripts\python.exe" -m bilgin_ekip.uzman.foto3b kur
if errorlevel 1 (echo. & echo OLMADI. Bu pencerenin görüntüsünü Claude'a gönderin.) else (echo. & echo BİTTİ. Artık telefondan fotoğraf ekleyip "bunu 3 boyutlu yap" yazabilirsiniz.)
echo Kapatmak için Enter'a basın.
if /i not "%~1"=="/sessiz" pause >nul
