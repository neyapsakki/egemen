@echo off
chcp 65001 >nul
title Egemen telefona kuruluyor
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0telefona-kur.ps1"
echo.
echo Pencereyi kapatmak için Enter'a basın.
pause >nul
