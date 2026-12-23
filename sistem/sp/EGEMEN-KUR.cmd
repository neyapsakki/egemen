@echo off
chcp 65001 >nul
title Egemen kurulumu - Sunucu
if not exist "%~dp0egemen-paket.zip" (echo egemen-paket.zip bu klasörde yok. & pause & exit /b 1)
echo Paket açılıyor...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $z='%~dp0egemen-paket.zip'; if ((Get-FileHash -LiteralPath $z -Algorithm SHA256).Hash -ne 'E3E0B709F11E40B29DD442604CB6EF8913C548737D2A1DEC85DA9CB9074C3A54') { Write-Host 'Paket eksik ya da bozuk. Hicbir sey degistirilmedi.'; exit 1 }; Expand-Archive -LiteralPath $z -DestinationPath '%~dp0EGEMEN-KURULUM' -Force"
if errorlevel 1 (echo Kurulum başlamadı. Bu pencereyi kapatabilirsiniz. & pause & exit /b 1)
call "%~dp0EGEMEN-KURULUM\EGEMEN-KUR.cmd"
