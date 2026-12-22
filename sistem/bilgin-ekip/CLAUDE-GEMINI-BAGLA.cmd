@echo off
chcp 65001 >nul
title Bilgin Ekip - Claude ve Gemini baglama (bir kez)
echo Claude aboneliginiz ve Google hesabinizla BIR KEZ giris yapacaksiniz. API anahtari gerekmez.
echo Tarayici acilinca hesabinizla girip izin verin. Parolanizi bu pencereye yazmayin.
echo.
cd /d "%~dp0program"
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip dis-akil-kur
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip dis-akil-bagla
echo.
echo Bitti. Pencereyi kapatabilirsiniz.
if /i not "%~1"=="/sessiz" pause
