@echo off
chcp 65001 >nul
title Bilgin Ekip - TELEGRAM-AC
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip telegram-ac
echo.
pause
