@echo off
title Apollo - eski ayara don
fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
echo Bu pencere BITTI yazana kadar KAPATILMAMALI.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0apollo-asil-gibi-geri-al.ps1"
echo.
echo Sonuc dosyasi: %~dp0apollo-asil-gibi-sonuc.txt
pause
