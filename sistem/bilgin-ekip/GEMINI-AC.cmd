@echo off
chcp 65001 >nul
title Bilgin Ekip - YouTube ozeti (Gemini) ac / kapat
cd /d "%~dp0program"
echo Anahtari Google AI Studio'dan ucretsiz alin: aistudio.google.com/apikey  ("Create API key")
echo.
"%~dp0venv\Scripts\python.exe" -m bilgin_ekip gemini
if /i not "%~1"=="/sessiz" pause
