@echo off
title EgemenAI kaldir (Apollo kalir)
fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
echo Bu pencere BITTI yazana kadar KAPATILMAMALI.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0egemenai-sil.ps1"
echo.
echo Sonuc dosyasi: E:\BilginEkip\egemenai-sil-sonuc.txt
pause
