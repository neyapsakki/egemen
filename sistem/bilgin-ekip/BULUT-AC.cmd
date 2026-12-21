@echo off
chcp 65001 >nul
title Bilgin Ekip - BULUT-AC
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip bulut-ac
echo.
pause
