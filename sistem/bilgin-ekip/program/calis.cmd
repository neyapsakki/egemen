@echo off
rem Bilgin Ekip isci baslaticisi (zamanlanmis gorev bunu calistirir). Kapanirsa 30 sn sonra yeniden acilir.
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set PLAYWRIGHT_BROWSERS_PATH=%~dp0..\tarayici
:dongu
"%~dp0..\venv\Scripts\python.exe" -m bilgin_ekip.iyilestir bekci
"%~dp0..\venv\Scripts\python.exe" -m bilgin_ekip calis
if %errorlevel%==2 exit /b 0
echo Bilgin Ekip kapandi (kod %errorlevel%); 30 saniye sonra yeniden acilacak.
timeout /t 30 /nobreak >nul
goto dongu
