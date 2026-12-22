@echo off
chcp 65001 >nul
title Üretim stüdyosu - kurulum
set "K=%~dp0"
if "%K:~-1%"=="\" set "K=%K:~0,-1%"
set "BILGIN_EKIP_KOK=%K%"
set "PYTHONUTF8=1"
cd /d "%K%\program"
echo.
"%K%\venv\Scripts\python.exe" -m bilgin_ekip.uzman.studyo liste
echo.
echo Başında tire olanlar kurulu değil. Hepsini kurmak için Enter'a basın.
echo Yalnız birini kurmak için adını yazın (örnek: bilim). Vazgeçmek için pencereyi kapatın.
set "P=hepsi"
if /i not "%~1"=="/sessiz" set /p "P=> "
"%K%\venv\Scripts\python.exe" -m bilgin_ekip.uzman.studyo kur %P%
if errorlevel 1 (echo. & echo Bazıları kurulamadı. Bu pencerenin görüntüsünü Claude'a gönderin; bu dosyaya yeniden çift tıklayınca kaldığı yerden sürer.) else (echo. & echo BİTTİ.)
echo Kapatmak için Enter'a basın.
if /i not "%~1"=="/sessiz" pause >nul
