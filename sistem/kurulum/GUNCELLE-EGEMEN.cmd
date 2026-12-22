@echo off
chcp 65001 >nul
title Egemen güncellemesi (Depo 2.1 + Bilgin Ekip 2.2)
fltmc >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0guncelle.ps1"
echo.
echo Pencereyi kapatmak için Enter'a basın.
pause >nul
