@echo off
chcp 65001 >nul
title Bilgin Ekip - sinav (yerel yapay zekanin basarisini olc)

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo 8 gercek gorev (Python, C#, C++, dosya, Excel, PDF, arastirma) yapilip otomatik puanlanir. 20-60 dk surebilir.
echo Ekip bu sirada is almaz, sonra yeniden baslar. Rapor: sinav klasoru.
schtasks /End /TN "\Bilgin\BilginEkip" >nul 2>&1
cd /d "%~dp0program"
set PLAYWRIGHT_BROWSERS_PATH=%~dp0tarayici
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip sinav
schtasks /Run /TN "\Bilgin\BilginEkip" >nul 2>&1
if /i not "%~1"=="/sessiz" pause
