@echo off
chcp 65001 >nul
title Sanal bilgisayar kurulumu
net session >nul 2>&1
if errorlevel 1 (
  echo Yönetici izni isteniyor. Çıkan pencerede Evet'e basın.
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kur.ps1"
echo.
echo Bitti. Pencereyi kapatabilirsiniz.
pause >nul
