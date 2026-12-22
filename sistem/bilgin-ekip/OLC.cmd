@echo off
chcp 65001 >nul
title Bilgin Ekip - tek gecelik olcum (2.1: low / high / eski)

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo YENI motor (hafif ve derin dusunme) ile ESKI zincir, 8 zor gorevde 3'er kez yarisir (gizli testle puanlanir).
echo Bir gece surebilir; bilgisayar acik kalsin. Yarida kalirsa yeniden calistirin, kaldigi yerden devam eder.
echo Claude / Gemini kullanilmaz (kotaniz harcanmaz). Rapor: BilginEkip klasorundeki olcum klasoru.
schtasks /End /TN "\Bilgin\BilginEkip" >nul 2>&1
cd /d "%~dp0program"
set PLAYWRIGHT_BROWSERS_PATH=%~dp0tarayici
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip olc
schtasks /Run /TN "\Bilgin\BilginEkip" >nul 2>&1
echo.
echo Bitti. Pencereyi kapatabilirsiniz.
if /i not "%~1"=="/sessiz" timeout /t 86400 >nul
