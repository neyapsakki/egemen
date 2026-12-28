@echo off
chcp 65001 >nul
title Egemen: bilgisayar ve telefon güncelleniyor
fltmc >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
echo 1 / 2  Bilgisayardaki yapay zeka güncelleniyor...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0egemen-kur.ps1"
echo.
echo 2 / 2  Telefondaki Egemen güncelleniyor. Telefon kabloyla takılı olsun.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0EGEMEN-TELEFON\telefona-kur.ps1"
echo.
echo Pencereyi kapatmak için Enter'a basın.
pause >nul
