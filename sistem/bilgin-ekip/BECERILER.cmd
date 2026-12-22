@echo off
chcp 65001 >nul
title Bilgin Ekip - beceriler ve hazir araclar
cd /d "%~dp0program"
echo === Kurulu beceriler ===
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip beceri liste
echo.
echo === Degisen / bozulan beceri denetimi ===
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip beceri denetle
echo.
echo === Hazir araclar ve durum ===
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip durum
if /i not "%~1"=="/sessiz" pause
