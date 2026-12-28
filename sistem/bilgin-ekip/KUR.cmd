@echo off
chcp 65001 >nul
title Bilgin Ekip - kurulum (Asil bilgisayar)

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo Bilgin Ekip kuruluyor. Hicbir soru sorulmaz; pencereye dokunmaniz gerekmez.
echo Model indirmesi uzun surer; bilgisayarin basindan ayrilabilirsiniz.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0program\kurulum\kur.ps1" -Sessiz
echo.
echo Pencereyi kapatabilirsiniz.
if /i not "%~1"=="/sessiz" pause
