# Gece denemesini kullanıcının normal yetkisiyle açar (yönetici penceresinden iner), Bilgin Ekip'in Python'uyla.
$Ekip = @('E:\BilginEkip', 'C:\BilginEkip') | Where-Object { Test-Path ($_ + '\venv\Scripts\python.exe') } | Select-Object -First 1
if (-not $Ekip) { Write-Host 'Bilgin Ekip bulunamadı.' -ForegroundColor Red; [void](Read-Host "Kapatmak için Enter'a basın"); exit 1 }
$c = Join-Path $PSScriptRoot 'gece-pencere.cmd'
$y = "@echo off`r`nchcp 65001 >nul`r`ntitle Egemen gece denemesi - durdurmak için bu pencereyi kapatın`r`nset PYTHONUTF8=1`r`nset BILGIN_EKIP_KOK=$Ekip`r`ncd /d `"$PSScriptRoot`"`r`n`"$Ekip\venv\Scripts\python.exe`" -X utf8 gece.py`r`necho.`r`necho Deneme bitti. Pencereyi kapatmak için Enter'a basın.`r`npause >nul`r`n"
[IO.File]::WriteAllText($c, $y, (New-Object Text.UTF8Encoding $false))
Start-Process explorer.exe -ArgumentList ('"' + $c + '"')      # explorer üzerinden: yönetici yetkisi devralınmaz
Write-Host 'Gece denemesi ayrı bir pencerede açıldı.' -ForegroundColor Green
Start-Sleep 6
