@echo off
chcp 65001 >nul
title Egemen gece denemesi
fltmc >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
echo 1 / 2  Bilgisayardaki yapay zeka yeni sürüme geçiyor (1-3 dakika)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\EGEMEN-KURULUM\egemen-kur.ps1"
echo.
echo 2 / 2  Gece denemesi başlıyor. Bu pencere açık kalsın, küçültebilirsiniz.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0baslat.ps1"
