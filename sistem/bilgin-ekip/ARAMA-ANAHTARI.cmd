@echo off
chcp 65001 >nul
title Bilgin Ekip - ARAMA-ANAHTARI
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip.arama anahtar
echo.
if /i not "%~1"=="/sessiz" pause
