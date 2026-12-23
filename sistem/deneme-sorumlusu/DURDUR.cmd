@echo off
chcp 65001 >nul
type nul > "%~dp0dur"
echo Gece denemesi, suren iste en cok 10 saniye icinde duracak.
timeout /t 5 >nul
