@echo off
chcp 65001 >nul
title Kendiliginden calismasin - geri al
fltmc >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0kendiliginden.ps1" -Geri
echo.
echo Pencereyi kapatmak için Enter'a basın.
pause >nul
