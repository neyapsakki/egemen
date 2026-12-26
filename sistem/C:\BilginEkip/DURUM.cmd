@echo off
chcp 65001 >nul
title Bilgin Ekip - durum
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip durum
schtasks /Query /TN "\Bilgin\BilginEkip" /FO LIST
if /i not "%~1"=="/sessiz" pause
