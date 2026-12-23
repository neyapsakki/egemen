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
# Windows'un «ağdan gelen herkesi misafir say» ayarı (forceguest) açıksa doğru şifre de işe yaramaz: bağlanır ama «erişim reddedildi» der (23.12)
$LSA = 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa'; $ESKI = Join-Path $PSScriptRoot 'disk-ver-eski.json'
function EskiOku { if (Test-Path -LiteralPath $ESKI) { return ([IO.File]::ReadAllText($ESKI, [Text.Encoding]::UTF8) | ConvertFrom-Json) }; return ([pscustomobject]@{ misafir = $null; paylasim = @() }) }
function EskiYaz($e) { [IO.File]::WriteAllText($ESKI, ($e | ConvertTo-Json -Depth 5), (New-Object Text.UTF8Encoding $false)) }
function MisafirKipi { return [int](Get-ItemProperty $LSA -ErrorAction SilentlyContinue).forceguest }
function KimlikDuzelt {
  $v = MisafirKipi; if ($v -eq 0) { return }
  $e = EskiOku; if ($null -eq $e.misafir) { $e.misafir = $v; EskiYaz $e }
  Set-ItemProperty $LSA -Name forceguest -Value 0 -Type DWord; Bildir 'Düzeltildi: Windows ağdan gelen herkesi misafir sayıyordu; artık şifreye bakıyor.' 'Green'
  $mg = (Get-LocalUser | Where-Object { $_.SID.Value -like '*-501' }).Name      # eski «misafir» oturumları kapanır ki yeniden, şifreyle girilsin
  Get-SmbSession -ErrorAction SilentlyContinue | Where-Object { $_.ClientUserName -like "*\$mg" } | Close-SmbSession -Force -ErrorAction SilentlyContinue; Start-Sleep 2
}
function GirisDene($pay, $hesap, $sifre, $dosya) {      # kurulumdan sonra gerçekten giriliyor mu
  $k = "\\$env:COMPUTERNAME\$pay"
  for ($dn = 0; $dn -lt 4; $dn++) { if ($dn) { Start-Sleep 5 }; $m = ''; try { [void](New-SmbMapping -RemotePath $k -UserName "$env:COMPUTERNAME\$hesap" -Password $sifre -Persistent $false); $f = [IO.File]::Open("$k\$dosya", 'Open', 'Read', 'ReadWrite'); $f.Dispose(); return '' } catch { $m = $_.Exception.Message.Trim() }
  finally { Get-SmbMapping -ErrorAction SilentlyContinue | Where-Object { $_.RemotePath -ieq $k } | Remove-SmbMapping -Force -ErrorAction SilentlyContinue } }
  return $m
}
function SifresizSor($eskiler) {      # yalnız «salt» gibi ayarda adı geçen eski paylaşımlar sorulur; kapatılanın tanımı saklanır, dosyalara dokunulmaz
  $eskiler = @($eskiler | Where-Object { $A.sor -contains $_.Name }); if (-not $eskiler) { return }
  $kul = @(Get-SmbOpenFile -ErrorAction SilentlyContinue | Where-Object { $y = $_.Path; $eskiler | Where-Object { $y -like ($_.Path.TrimEnd('\') + '*') } } | ForEach-Object { $_.ClientComputerName } | Select-Object -Unique)
  if ($env:DISK_DENEME_PAROLA) { $c = "$env:DISK_DENEME_KAPAT" } else {
    Write-Host ''; Write-Host ('Şifresiz açık eski klasörler: ' + (($eskiler | ForEach-Object { $_.Name }) -join ', ')) -ForegroundColor Yellow
    Write-Host 'Ev ağındaki her bilgisayar bunları şifresiz açabiliyor. Kapatınca dosyalar silinmez, telefondan girişiniz değişmez.'
    if ($kul) { Write-Host ('DİKKAT: şu an kullanan var: ' + ($kul -join ', ')) -ForegroundColor Red }
    $c = "$(Read-Host 'Kapatmak için K yazıp Enter. Kalsın derseniz yalnız Enter')".Trim()
  }
  if ($c -ine 'K') { Bildir 'Şifresiz eski klasörler olduğu gibi kaldı.' 'Yellow'; return }
  $e = EskiOku; $v = @($e.paylasim | Where-Object { $_ })
  foreach ($x in $eskiler) { $v += [pscustomobject]@{ ad = $x.Name; yol = $x.Path; aciklama = "$($x.Description)"; hak = @(Get-SmbShareAccess -Name $x.Name | ForEach-Object { [pscustomobject]@{ kim = $_.AccountName; ne = "$($_.AccessRight)"; tur = "$($_.AccessControlType)" } }) } }
  $e.paylasim = $v; EskiYaz $e; foreach ($x in $eskiler) { Remove-SmbShare -Name $x.Name -Force; Bildir "Şifresiz klasör kapatıldı (dosyalar duruyor): $($x.Name)" 'Green' }
}
function EskiyeDon {
  $e = EskiOku
  foreach ($x in @($e.paylasim | Where-Object { $_ })) { if (-not (Get-SmbShare -Name $x.ad -ErrorAction SilentlyContinue)) {
    $p = @{ Name = $x.ad; Path = $x.yol }; if ($x.aciklama) { $p.Description = $x.aciklama }; foreach ($h in 'Full', 'Change', 'Read') { $k = @($x.hak | Where-Object { $_.ne -eq $h -and $_.tur -eq 'Allow' } | ForEach-Object { $_.kim }); if ($k) { $p["${h}Access"] = $k } }
    [void](New-SmbShare @p); Bildir "Eski paylaşım geri açıldı: $($x.ad)" } }
  if ($null -ne $e.misafir) { Set-ItemProperty $LSA -Name forceguest -Value ([int]$e.misafir) -Type DWord }; Remove-Item -LiteralPath $ESKI -ErrorAction SilentlyContinue
}
try {
  if (-not (YoneticiMi)) { throw 'Yönetici izni gerekiyor. İzin penceresinde «Evet» deyin.' }
  $suruc = [IO.Path]::GetPathRoot($A.diskKlasor); if (-not (Test-Path $suruc)) { throw "$suruc diski takılı değil." }
  if ($Is -eq 'geri') {
    foreach ($n in @($A.diskPaylasim, $A.kurPaylasim) + @(OzelListe | ForEach-Object { $_.ad })) { $e = Get-SmbShare -Name $n -ErrorAction SilentlyContinue; if ($e -and $e.Description -eq $A.isaret) { Remove-SmbShare -Name $n -Force; Bildir "Paylaşım kapatıldı: $n" } }
    EskiyeDon; HesapSil $A.diskHesap; HesapSil $A.ozelHesap; Get-NetFirewallRule -Name $A.kural -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    Bildir "GERİ ALINDI. Diskin içindekiler $($A.diskKlasor) klasöründe duruyor; hiçbir dosya silinmedi." 'Green'; exit 0
  }
  Bildir '== Disk hazırlanıyor' 'Cyan'
  $di = New-Object IO.DriveInfo $suruc; $bos = [Math]::Floor($di.AvailableFreeSpace / 1GB); Bildir ("{0} boş yer: {1:N0} GB / {2:N0} GB ({3})" -f $suruc, $bos, ($di.TotalSize / 1GB), $di.DriveFormat)
  if ($di.DriveFormat -ne 'NTFS') { throw 'Disk NTFS değil; bu düzen kurulamaz.' }
  $ilk = [int]$A.ilk; if ($bos -lt $ilk + [int]$A.pay) { $ilk = [int][Math]::Floor(($bos - [int]$A.pay) * 0.9); if ($ilk -lt [int]$A.enAz) { throw "Yer yetmiyor: $bos GB boş." } }
  $kur = Join-Path $A.diskKlasor 'kur'; $bj = Join-Path $kur 'bilgi.json'; $eb = $null; $parola = $null
  if ((Test-Path -LiteralPath $bj) -and (Get-LocalUser -Name $A.diskHesap -ErrorAction SilentlyContinue) -and (Get-LocalUser -Name $A.ozelHesap -ErrorAction SilentlyContinue)) {      # daha önce kurulmuş: şifre ve anahtar aynı kalır
    $c = $(if ($env:DISK_DENEME_PAROLA) { "$env:DISK_DENEME_YENI" } else { Write-Host ''; Write-Host 'Daha önce kurulmuş. Şifreniz aynı kalacak.' -ForegroundColor Yellow; "$(Read-Host 'Yalnız Enter. Şifreyi değiştirmek isterseniz H yazıp Enter')".Trim() })
    if ($c -ine 'H') { $eb = [IO.File]::ReadAllText($bj, [Text.Encoding]::UTF8) | ConvertFrom-Json }
  }
  if (-not $eb) { $parola = ParolaAl }
  [void](New-Item -ItemType Directory -Force -Path $A.diskKlasor); [void](New-Item -ItemType Directory -Force -Path $kur)
  if ($eb) { $anahtar = $eb.anahtar } else { $anahtar = RastgeleAnahtar; HesapHazirla $A.diskHesap $anahtar 'Yalniz ag diski icin'; HesapHazirla $A.ozelHesap $parola 'Yalniz sifreli klasorler icin' }
  KimlikDuzelt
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
  $h = GirisDene $A.diskPaylasim $A.diskHesap $anahtar 'sinir.json'; if (-not $h -and $parola) { $h = GirisDene $A.kurPaylasim $A.ozelHesap $parola 'bilgi.json' }
  if (-not $h) { Bildir 'Giriş denemesi: şifreyle giriliyor.' 'Green' } elseif ($h -match '1219|Multiple connections|birden (çok|fazla)') { Bildir "Giriş denemesi yapılamadı (bu bilgisayar kendine zaten bağlı): $h" 'Yellow' } else { throw "Giriş denemesi olmadı: $h" }
  SifresizSor @(Get-SmbShare | Where-Object { -not $_.Special -and $_.Description -ne $A.isaret })
  $eski = @(Get-SmbShare | Where-Object { -not $_.Special -and $_.Description -ne $A.isaret } | ForEach-Object { $n = $_.Name; "$n -> $($_.Path) [" + ((Get-SmbShareAccess -Name $n | ForEach-Object { "$($_.AccountName):$($_.AccessRight)" }) -join '; ') + ']' })
  Bildir ('Şifresiz duran eski paylaşımlar: ' + $(if ($eski) { "`r`n   " + ($eski -join "`r`n   ") } else { 'yok' })); $mis = Get-LocalUser | Where-Object { $_.SID.Value -like '*-501' }; Bildir ('Parolasız misafir girişi: ' + $(if ($mis.Enabled) { 'AÇIK' } else { 'kapalı' }))
  if (-not $env:DISK_DENEME_PAROLA -or $env:DISK_DENEME_HIZ) { $z = HizOlc $A.diskKlasor 1024; Bildir "Diskin kendi hızı: okuma $($z.oku) MB/sn, yazma $($z.yaz) MB/sn" }
  Bildir 'SONUÇ: TAMAM' 'Green'; exit 0
} catch { Bildir ('SONUÇ: YAPILAMADI — ' + $_.Exception.Message) 'Red'; exit 1 }
