$ProgressPreference='SilentlyContinue'; $e="$env:TEMP\i.exe"; $g='C:\itx'; New-Item -ItemType Directory $g | Out-Null
Invoke-WebRequest -UseBasicParsing -Uri 'https://www.apple.com/itunes/download/win64' -OutFile $e; & "$env:SystemRoot\System32\tar.exe" -xf $e -C $g; "SNC tar $LASTEXITCODE"
Get-ChildItem $g | % { "SNC dosya $($_.Name) $($_.Length) $((Get-AuthenticodeSignature $_.FullName).Status) $((Get-AuthenticodeSignature $_.FullName).SignerCertificate.Subject)" }
