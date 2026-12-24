@echo off
chcp 65001 >nul
title Bilgin Ekip - telefonla konusma karti (bir kez)

echo ESP32 kartini USB kablosuyla bu bilgisayara takin, telefonun Bluetooth'unu acin.
echo.
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check "pyserial>=3.5" "esptool>=4.8,<6"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip telefon-koprusu
echo.
if /i not "%~1"=="/sessiz" pause
