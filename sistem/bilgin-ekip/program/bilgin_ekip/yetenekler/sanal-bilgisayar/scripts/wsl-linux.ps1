# WSL2 + Linux kurar (kur.ps1 adıyla, calistir.cmd'nin yanına).
$Dagitim = 'Debian'
$BellekGB = 6; $Cekirdek = 4
$ErrorActionPreference = 'Stop'

function De($m) { Write-Host "• $m" }
$env:WSL_UTF8 = '1'
try {
    $var = @(wsl.exe -l -q 2>$null | ForEach-Object { "$_".Trim() } | Where-Object { $_ })
    if ($var -contains $Dagitim) { throw "$Dagitim zaten kurulu; dokunulmadı. Açmak için: wsl -d $Dagitim" }
    $ayar = Join-Path $env:USERPROFILE '.wslconfig'
    if (-not (Test-Path -LiteralPath $ayar)) {
        De "Bellek sınırı yazılıyor ($BellekGB GB)"
        [IO.File]::WriteAllText($ayar, "[wsl2]`r`nmemory=${BellekGB}GB`r`nprocessors=$Cekirdek`r`n")
    } else { De 'Var olan .wslconfig ayarınıza dokunulmadı.' }
    De "$Dagitim kuruluyor (indirme birkaç dakika)…"
    wsl.exe --install -d $Dagitim
    if ($LASTEXITCODE -ne 0) { throw "wsl --install hata verdi ($LASTEXITCODE). BIOS'ta sanallaştırma açık mı bakın." }
    Write-Host "`nYeniden başlatma istenirse bilgisayarı yeniden başlatın. Açılan siyah pencerede kendi kullanıcı adınızı ve parolanızı yazın (parola yazarken görünmez)." -ForegroundColor Yellow
} catch {
    Write-Host "`nOLMADI: $($_.Exception.Message)" -ForegroundColor Red
}
