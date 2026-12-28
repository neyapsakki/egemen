@echo off
chcp 65001 >nul
title Bilgin Ekip - ilk gun olcumu (2.1)

fltmc >nul 2>&1
if %errorlevel% neq 0 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)

echo Bilgin Ekip 2.1 ilk gun olcumu: ekran karti, bellek, kararlilik, kod ajani, Turkce, ek denetci...
echo Yaklasik 60-90 dakika surer; bilgisayar acik kalsin. Hicbir ayar degistirilmez, yalniz olculur.
echo Asistan bu sure icinde is almaz; bitince kendiliginden yeniden baslar.
echo Rapor: BilginEkip klasorunde ILK-GUN-RAPORU_tarih.md
schtasks /End /TN "\Bilgin\BilginEkip" >nul 2>&1
cd /d "%~dp0program"
set PLAYWRIGHT_BROWSERS_PATH=%~dp0tarayici
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip ilk-gun
schtasks /Run /TN "\Bilgin\BilginEkip" >nul 2>&1
echo.
echo Bitti. Pencereyi kapatabilirsiniz.
if /i not "%~1"=="/sessiz" timeout /t 86400 >nul
