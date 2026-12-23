# Diski VEREN bilgisayar: var olan diskte, doldukça büyüyen disk dosyası (yer kapatmaz) + parolalı özel klasörler. Ayarlar disk-ver.json'da. Yeniden çalıştırmak zararsızdır; var olan disk dosyasına dokunulmaz.
param([string]$Is = 'kur', [string]$Ayar = '')
. (Join-Path $PSScriptRoot 'disk-ortak.ps1')
if (-not $Ayar) { $Ayar = Join-Path $PSScriptRoot 'disk-ver.json' }
$A = [IO.File]::ReadAllText($Ayar, [Text.Encoding]::UTF8) | ConvertFrom-Json
$SON = Join-Path $PSScriptRoot $A.sonuc; $L = New-Object Collections.ArrayList
function Bildir($m, $renk = 'Gray') { Write-Host $m -ForegroundColor $renk; [void]$L.Add((Get-Date).ToString('HH:mm:ss') + ' ' + $m); [IO.File]::WriteAllText($SON, ($L -join "`r`n") + "`r`n", (New-Object Text.UTF8Encoding $true)) }
function OzelListe {      # [ad, yol, hak]
  $l = New-Object Collections.ArrayList
  foreach ($k in $A.ozel) { if (Test-Path -LiteralPath $k.yol) { [void]$l.Add([pscustomobject]@{ ad = $k.ad; yol = $k.yol; hak = $k.hak }) } }
  if ($A.ozelKok -and (Test-Path -LiteralPath $A.ozelKok)) {
    Get-ChildItem -LiteralPath $A.ozelKok -Directory -Force | Where-Object { -not $_.Name.StartsWith('.') } | Sort-Object Name | ForEach-Object { $h = 'ChangeAccess'; if ($A.salt -contains $_.Name) { $h = 'ReadAccess' }; [void]$l.Add([pscustomobject]@{ ad = $_.Name; yol = $_.FullName; hak = $h }) }
  }
  return $l
}
function ParolaAl {
  if ($env:DISK_DENEME_PAROLA) { return $env:DISK_DENEME_PAROLA }
  Write-Host ''; Write-Host $A.parolaSorusu -ForegroundColor Yellow
  while ($true) {
    $p = "$(Read-Host 'Şifre (yazdığınız görünür), sonra Enter')".Trim()
    if ($p.Length -lt 6) { Write-Host 'En az 6 harf ya da rakam olsun, yeniden yazın.' -ForegroundColor Red; continue }
    Write-Host ''; Write-Host "Şifreniz:  $p" -ForegroundColor Cyan
    if ("$(Read-Host 'Doğruysa yalnız Enter. Değiştirmek için H yazıp Enter')".Trim() -eq '') { return $p }
  }
}
try {
  if (-not (YoneticiMi)) { throw 'Yönetici izni gerekiyor. İzin penceresinde «Evet» deyin.' }
  $suruc = [IO.Path]::GetPathRoot($A.diskKlasor); if (-not (Test-Path $suruc)) { throw "$suruc diski takılı değil." }
  if ($Is -eq 'geri') {
    foreach ($n in @($A.diskPaylasim, $A.kurPaylasim) + @(OzelListe | ForEach-Object { $_.ad })) { $e = Get-SmbShare -Name $n -ErrorAction SilentlyContinue; if ($e -and $e.Description -eq $A.isaret) { Remove-SmbShare -Name $n -Force; Bildir "Paylaşım kapatıldı: $n" } }
    HesapSil $A.diskHesap; HesapSil $A.ozelHesap; Get-NetFirewallRule -Name $A.kural -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    Bildir "GERİ ALINDI. Diskin içindekiler $($A.diskKlasor) klasöründe duruyor; hiçbir dosya silinmedi." 'Green'; exit 0
  }
  Bildir '== Disk hazırlanıyor' 'Cyan'
  $di = New-Object IO.DriveInfo $suruc; $bos = [Math]::Floor($di.AvailableFreeSpace / 1GB); Bildir ("{0} boş yer: {1:N0} GB / {2:N0} GB ({3})" -f $suruc, $bos, ($di.TotalSize / 1GB), $di.DriveFormat)
  if ($di.DriveFormat -ne 'NTFS') { throw 'Disk NTFS değil; bu düzen kurulamaz.' }
  $ilk = [int]$A.ilk; if ($bos -lt $ilk + [int]$A.pay) { $ilk = [int][Math]::Floor(($bos - [int]$A.pay) * 0.9); if ($ilk -lt [int]$A.enAz) { throw "Yer yetmiyor: $bos GB boş." } }
  $parola = ParolaAl
  [void](New-Item -ItemType Directory -Force -Path $A.diskKlasor); $kur = Join-Path $A.diskKlasor 'kur'; [void](New-Item -ItemType Directory -Force -Path $kur)
  $anahtar = RastgeleAnahtar; HesapHazirla $A.diskHesap $anahtar 'Yalniz ag diski icin'; HesapHazirla $A.ozelHesap $parola 'Yalniz sifreli klasorler icin'
  KlasorKilitle $A.diskKlasor @("$env:COMPUTERNAME\$($A.diskHesap):(OI)(CI)M", "*$([Security.Principal.WindowsIdentity]::GetCurrent().User.Value):(OI)(CI)M"); KlasorKilitle $kur @("$env:COMPUTERNAME\$($A.ozelHesap):(OI)(CI)RX")
  $yap = DiskDosyasiYap (Join-Path $A.diskKlasor $A.diskDosya) ([int]$A.tavan) $ilk $A.etiket; $sn = Join-Path $A.diskKlasor 'sinir.json'
  if (-not (Test-Path -LiteralPath $sn)) { [IO.File]::WriteAllText($sn, (@{ gb = $ilk } | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding $false)) }
  Bildir ("Asıl'ın alanı: " + $(if ($yap -eq 'VARDI') { 'zaten vardı, içine dokunulmadı' } else { "hazır. Yer kapatılmadı; doldukça büyür, sınırı $ilk GB. Dolarken Depo size sorar" })) 'Green'
  if ((PaylasimAc $A.diskPaylasim $A.diskKlasor $A.diskHesap 'FullAccess' $A.isaret) -ne 'TAMAM') { throw 'Disk paylaşımı açılamadı (aynı adla başka paylaşım var).' }
  if ((PaylasimAc $A.kurPaylasim $kur $A.ozelHesap 'ReadAccess' $A.isaret) -ne 'TAMAM') { throw 'Kurulum paylaşımı açılamadı.' }
  $adlar = New-Object Collections.ArrayList
  foreach ($k in OzelListe) {
    $e = Get-SmbShare -Name $k.ad -ErrorAction SilentlyContinue
    if ($e -and $e.Description -ne $A.isaret) { Bildir "Şifreli klasör atlandı (bu adla eski paylaşım var): $($k.ad)" 'Yellow'; continue }
    $r = PaylasimAc $k.ad $k.yol $A.ozelHesap $k.hak $A.isaret; if ($r -eq 'TAMAM') { [void]$adlar.Add($k.ad) } else { Bildir $r 'Yellow' }
  }
  Bildir ("Şifreyle açılan klasörler: " + ($adlar -join ', ')) 'Green'
  [IO.File]::WriteAllText((Join-Path $kur 'bilgi.json'), (@{ paylasim = $A.diskPaylasim; dosya = $A.diskDosya; hesap = $A.diskHesap; anahtar = $anahtar; ozel = @($adlar) } | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding $false))
  Set-Service LanmanServer -StartupType Automatic; if ((Get-Service LanmanServer).Status -ne 'Running') { Start-Service LanmanServer }
  Get-NetFirewallRule -Name $A.kural -ErrorAction SilentlyContinue | Remove-NetFirewallRule
  [void](New-NetFirewallRule -Name $A.kural -DisplayName $A.kural -Direction Inbound -Protocol TCP -LocalPort 445 -RemoteAddress LocalSubnet -Profile Private, Domain -Action Allow)
  Bildir ('Ağ türü: ' + ((Get-NetConnectionProfile | ForEach-Object { "$($_.InterfaceAlias)=$($_.NetworkCategory)" }) -join ', ') + ' · kablo hızı: ' + ((Get-NetAdapter -Physical | Where-Object Status -eq 'Up' | ForEach-Object { $_.LinkSpeed }) -join ', '))
  $eski = @(Get-SmbShare | Where-Object { -not $_.Special -and $_.Description -ne $A.isaret } | ForEach-Object { $n = $_.Name; "$n -> $($_.Path) [" + ((Get-SmbShareAccess -Name $n | ForEach-Object { "$($_.AccountName):$($_.AccessRight)" }) -join '; ') + ']' })
  Bildir ('Önceden açık paylaşımlar (dokunulmadı): ' + $(if ($eski) { "`r`n   " + ($eski -join "`r`n   ") } else { 'yok' })); $mis = Get-LocalUser | Where-Object { $_.SID.Value -like '*-501' }; Bildir ('Parolasız misafir girişi: ' + $(if ($mis.Enabled) { 'AÇIK' } else { 'kapalı' }))
  if (-not $env:DISK_DENEME_PAROLA -or $env:DISK_DENEME_HIZ) { $z = HizOlc $A.diskKlasor 1024; Bildir "Diskin kendi hızı: okuma $($z.oku) MB/sn, yazma $($z.yaz) MB/sn" }
  Bildir 'SONUÇ: TAMAM' 'Green'; exit 0
} catch { Bildir ('SONUÇ: YAPILAMADI — ' + $_.Exception.Message) 'Red'; exit 1 }
