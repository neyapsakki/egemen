# İşlem logu — Egemen uzmanlık paketi (22.12.2026, 08:07–12:30)

Saatler yaklaşıktır. Bütün işlemler deneme ortamında yapıldı; canlı bilgisayarlarda program değiştirilmedi.

- **08:07** «başla» alındı. Değişiklik öncesi testler koşuldu (motor 72 ✔, beceri 26 ✔, eski motor testi 23 ✔ / 8 ✘).
- **08:09** Asıl'daki model indirmesine bakıldı (yalnız okuma).
- **08:15** Ders defteri yazıldı; beceri seçimi motora bağlandı; Python ortamı düzeltildi.
- **08:17** Makro (VBA) üretici yazıldı. İlk denemede sıkışmayan veride hata çıktı, düzeltildi. Ayrı bir okuyucu (olevba) dosyayı okudu.
- **08:17** Excel denetçisi yazıldı. Makro denemesi önce «yanlış» döndü; nedeni LibreOffice'in görünüm istemesi ve hatayı sessizce yutmasıydı. İkisi de çözüldü.
- **08:19** Linux belgeleri dizini: Arch Wiki 34.644, komut örnekleri 7.888, VirtualBox 983 parça. Kalıp indirici 10 kalıbın adresini buldu; Fedora ilk denemede bulunamadı (tanıtım başlığı düzeltildi).
- **08:21** Tarayıcı, 3 boyut, betik ve alıntı denetçileri yazıldı; motorun son kapısına bağlandı.
- **08:26** Uzmanlık metni sistem mesajına alındı. Motor testi 71 ✔ / 1 ✘: test, kod işinde internet aramasını kapalı bekliyordu; bilerek açıldığı için test güncellendi. Gerçek OpenCode ile 6 ✔.
- **08:30** Tarayıcıda Linux kalıbı üretildi ve açıldı (ilk açılış 20–23 sn, ikinci 1–2 sn). C derleyici eksiği ve dosya listesi hatası düzeltildi.
- **08:38** Kitaplıksız Excel okuyup yazan tarayıcı iskeleti; 20 bin satır 0,6 sn.
- **08:41** Fotoğraftan 3 boyut işlemcide denendi: 3 fotoğraf, her biri 58 sn, üçü de su geçirmez.
- **08:44–08:54** Görüntü üretici büyük modelde takıldı (10 dk kayıp); nedeni bulundu, 1,4 sn'ye indi.
- **08:55** Ölçülü parça kitaplığı; kutu ile kapak çakışması 0 mm³.
- **08:56–09:04** Dokuz uzmanlık ve ek dosyaları yazıldı; örnekleri çalıştırıldı. Excel tablo başvurusu ve «formül / form» karışması düzeltildi. 47 ✔.
- **09:05–09:15** Depo 2.1: takip, anlamıyla arama, Linux sayfası, 3 boyut izleyici, Araçlar ekranı. SQLite ve PostgreSQL'de denendi.
- **09:15** 9 mağaza sitesine birer kez bakıldı; 7'si geri çevirdi, dolanılmadı.
- **09:17** Egemen'e «takip et» komutu eklendi.
- **09:19–09:29** Tek kurulum dosyası yazıldı ve benzetimle denendi. İki gerçek hata bulundu, düzeltildi; bozuk ve çöken sürümde geri dönüş çalıştı.
- **09:30** Yük testi: 50 eşzamanlı, 600 not; veri tam.
- **09:35** Bütün testler son hâliyle yeniden koşuldu; hatasız.
- **09:36** Asıl'daki indirmeye bakıldı (yalnız okuma): ana modelin iki parçası 20,5 GB + 11,3 GB.
- **09:37** Paket, rapor ve log hazırlandı; GitHub'a gönderildi.

**Dışarıdan indirilenler (deneme ortamına):** Alpine paketleri, v86, xterm, three.js, TripoSR, isnet, e5-small, Arch Wiki paketi, tldr, VirtualBox kılavuzu, PowerShell. Lisansları MIT / BSD / Apache / GPL / GFDL / CC BY; her biri raporda ve kodda anıldı.

## 09:42 sonrası
- **09:42** Asıl'daki kurulum raporu okundu: 09:40'ta «op_Division» hatasıyla durmuş. Ana model inmiş ve doğrulanmış.
- **09:43** Neden bulundu, düzeltildi. Kurulumun henüz hiç çalışmamış adımları da okundu; ayar yazma hatası bulundu.
- **09:45** Hata taklit edildi: eski satır aynı iletiyle durdu, yeni satır geçti.
- **09:46** Kurulum, Windows PowerShell 5.1'in tırnak kuralı taklit edilerek denendi: yarım kurulum, yeniden durma, ikinci kez çalıştırma. Sonuç beklenen gibi.
- Denetçi modelinin indirmesi en sona alındı.
- **09:49** Yeni paket hazırlandı, `E:\EgemenAI-kaynak\EGEMEN-KURULUM` klasörüne kondu. Kurulum başlatılmadı.

## 10:06 sonrası
- **10:06** Asıl'a bakıldı (yalnız okuma): kurulum 10:02'de başlamış, göz dosyası iniyor.
- **10:28** Yeniden bakıldı: 10:19'da «ayar.json yazilamadi» hatasıyla durmuş. İnen dosyalar sağlam.
- **10:29** Penceredeki hatayı görmek için ekran izni denendi; kurulum penceresi izin listesinde bulunamadı, ekrana bakılmadı.
- **10:30** GitHub'da `windows-deneme` dalı açıldı; gerçek Windows'ta deneme istendi. Makine başlamadı. 10:36'da ikinci kez denendi, yine başlamadı.
- **10:33** Neden denemeyle bulundu: başında iki BOM olan metin aynı hatayı veriyor.
- **10:34** Ayar yazma yolu değiştirildi (`ayar-yaz`, `bagli-mi` komutları); hata nedeni rapora ekleniyor.
- **10:35** Gerçek `kur.ps1`, Windows komutları taklit edilerek 4 kez baştan sona koşuldu; dördü de beklendiği gibi.
- **10:37** Furkan Bey'in ekran görüntüsü nedeni doğruladı.
- **10:38** `windows-deneme` dalını silme isteği reddedildi; dal duruyor.
- **10:38** Yeni paket hazırlandı; Asıl'daki `EGEMEN-KURULUM` klasörü yenilendi. Kurulum başlatılmadı.

## 11:23 sonrası
- **11:24** Asıl'a bakıldı (yalnız okuma): 11 adım geçmiş, denetçi modeli iniyor (0,9 GB).
- **11:24** Günlüklerde modelin açılıp kapatıldığı görüldü; neden bizim ekran kartı denetimimiz.
- **11:27** Denetim, kart doluluğuna bakacak biçimde değiştirildi. Sürüm 2.2.1. Eski kodla test canlıdaki hatayı tekrarladı, yeni kodla 6 denetim geçti.
- **11:27** Tek kurulum dosyasına «eksikleri tamamla» adımı eklendi; öteki pencere inerken çalışabiliyor.
- **11:29** Benzetimde yeni kodda hata bulundu (kendini çağıran işlev), düzeltildi. **11:31** yeniden koşuldu, üç durum da beklendiği gibi.
- **11:30** Asıl'a bakıldı: denetçi modeli 1,26 GB.
- **11:31** Yeni paket hazırlandı; Asıl'daki `EGEMEN-KURULUM` klasörü yenilendi. Kurulum başlatılmadı.

## 12:28 sonrası
- **12:28** Asıl'a bakıldı (yalnız okuma): 2.2.1 kurulmuş, model kartta çalışmış (190 / 9.278). Ekran aracı açılmamış.
- **12:29** Aracın paketi indirilip okundu; «serve» eksiği bulundu, düzeltildi. Sürüm 2.2.2. Sahte paketle 5 denetim ve kurulum benzetimi geçti.
- **12:29** Furkan Bey'in ekran görüntüsünde ✔ yerine «?» çıktığı görüldü; pencere yazısı [TAMAM] yapıldı.
- **12:30** Yeni paket hazırlandı; Asıl'daki `EGEMEN-KURULUM` klasörü yenilendi. Kurulum başlatılmadı.
