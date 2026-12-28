@echo off
chcp 65001 >nul
title Bilgin Ekip - kaldir

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo Bilgin Ekip'in acilis gorevi kaldirilacak ve ekip durdurulacak. Dosyalar (model, isler, beceriler) SILINMEZ.
echo Devam etmek icin E yazip Enter'a basin; vazgecmek icin pencereyi kapatin.
set /p cevap=Devam? (E/H): 
if /i not "%cevap%"=="E" exit /b
schtasks /End /TN "\Bilgin\BilginEkip" >nul 2>&1
schtasks /Delete /TN "\Bilgin\BilginEkip" /F
taskkill /IM llama-server.exe /F >nul 2>&1
echo Kaldirildi. Yeniden kurmak icin KUR.cmd.
pause
