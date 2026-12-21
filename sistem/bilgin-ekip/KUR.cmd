@echo off
chcp 65001 >nul
title Bilgin Ekip - kurulum (Asil bilgisayar)

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo Bilgin Ekip kuruluyor. 2-3 soru sorulur (E/H ve Depo'daki 8 haneli kod).
echo Model indirmesi uzun surer; o sirada bilgisayarin basindan ayrilabilirsiniz.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0program\kurulum\kur.ps1"
echo.
echo Pencereyi kapatabilirsiniz.
pause
