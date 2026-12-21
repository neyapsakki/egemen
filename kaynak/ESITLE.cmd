@echo off
chcp 65001 >nul
title EgemenAI-kaynak - GitHub ile esitle
cd /d "%~dp0.."
where git >nul 2>&1
if errorlevel 1 (
  echo Git bulunamadi. Claude'a haber verin.
  pause
  exit /b 1
)
echo 1/3 GitHub'daki yenilikler aliniyor...
git pull --rebase --autostash
echo.
echo 2/3 Buradaki degisiklikler kaydediliyor...
git add -A
git commit -m "Esitleme %date% %time%" >nul 2>&1
echo.
echo 3/3 GitHub'a gonderiliyor (ilk seferde GitHub girisi ister)...
git push
echo.
echo BITTI. Pencereyi kapatabilirsiniz.
pause
