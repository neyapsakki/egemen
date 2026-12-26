@echo off
chcp 65001 >nul
title Bilgin Ekip - Depo'ya bagla
cd /d "%~dp0program"
echo Telefonda: Depo - Asistan - sag ustteki ... - "Asil bilgisayari bagla". Cikan 8 haneli kodu yazin.
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip eslestir
if /i not "%~1"=="/sessiz" pause
