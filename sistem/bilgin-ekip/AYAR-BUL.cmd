@echo off
chcp 65001 >nul
title Bilgin Ekip - en hizli ayari bul (10-25 dk)

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo Model birkac ayarla denenip olculur; en hizlisi kaydedilir. Ekip bu sirada durur, sonra yeniden baslar.
schtasks /End /TN "\Bilgin\BilginEkip" >nul 2>&1
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip ayar-bul
schtasks /Run /TN "\Bilgin\BilginEkip" >nul 2>&1
if /i not "%~1"=="/sessiz" pause
