# Egemen uzmanlık paketi — açıklamalı rapor

**Teslim:** 22.12.2026 12:30 · **Sürümler:** Bilgin Ekip 2.2.2 (Asıl bilgisayar) + Depo 2.1.0 (Sunucu)
**Paket:** `EGEMEN-KURULUM_22-12_1230.zip`

**Canlıda durum (12:29):** Asıl bilgisayarda Bilgin Ekip 2.2.1 kurulu ve ana model gerçek ekran kartında çalışıyor. Denetçi modeli iniyor (%26). Telefona henüz bağlanmadı. 2.2.2 kurulmayı bekliyor. Sunucu'da hiçbir şey değişmedi.

> **Bugünkü önceki bütün paketlerin yerine geçer.** Onlar kullanılmamalı; nedeni 0. bölümde.

---

## 0. Asıl bilgisayardaki kurulum

### 12:28 kontrolü — model çalışıyor

- 2.2.1, 11:34'te kuruldu, 14 dakika sürdü. **Ana model RTX 4090'da ölçüldü:** saniyede 190 parça yazıyor, 9.278 parça okuyor. Kartta 22,2 GB yer kaplıyor, 1,3 GB boş kalıyor.
- Altı ayar denendi; aradaki fark ölçüm oynaması kadar olduğundan en sade ayar seçildi.
- Claude, Gemini ve bulut havuzu programları bu kez kuruldu.
- **Kalan hata (Claude'un):** Ekranı kullanma aracı kuruldu ama açılmadı. Aracın yeni sürümü komutun sonunda «serve» kelimesini istiyor; bizde yoktu. **2.2.2** bunu düzeltir. Açılamayan araç artık «açık» görünmez.
- Kurulum penceresindeki «?» işaretleri hata değildi; pencere ✔ gösteremiyor. Artık [TAMAM] yazıyor.

### 11:23 kontrolü — kurulum geçti, model kapalı kalıyordu

- 10:40'ta başlayan kurulum 11 adımı geçti; 12. adımda 17 GB'lık denetçi modeli iniyor.
- **Bulunan hata (Claude'un):** Ana model 6 saniyede açılıyor, sonra program kendi denetimi yüzünden onu kapatıyordu. Denetim, model programının günlüğünde ekran kartı yazısı arıyordu; kurulu sürüm (b13029) bu yazıyı yazmıyor. Hız ölçümü de bu yüzden boş kaldı.
- **Modelin kartta olduğunun işareti:** aynı günlükte «no layer has all of its experts in host memory» yazıyor; yani hiçbir katmanın uzmanlarının tamamı ana bellekte değil. 12:28 kontrolündeki ölçüm bunu doğruladı.
- **Çözüm (2.2.1):** Denetim artık ekran kartının kendi doluluğuna bakıyor. Gerçekten işlemciye düşen modeli yine yakalıyor.
- **İnmeyen üç parça:** 11:00 dolayında Python 3.14, bulut havuzu ve Claude / Gemini programları kurulamadı. Bulut havuzunun hata kodu «internet adı çözülemedi»; ötekilerin nedeni yazılmamıştı. Yeni kurulum bunları üçer kez dener ve nedeni günlüğe yazar.
- Yeni kurulum, öteki pencere inerken çalıştırılabilir; ona dokunmaz.

### Önceki durmalar

### İkinci durma — 10:19 (09:49 paketiyle)

- 09:40'taki hatanın düzeltmesi gerçek bilgisayarda çalıştı: göz dosyası (0,9 GB) indi. Kurulum bir sonraki adımda, ayar dosyasını yazarken durdu.
- **Neden:** Kurulum dosyasındaki hata (Claude'un). Windows, programdan programa aktarılan metnin başına görünmez bir işareti (BOM) iki kez koyuyor. 09:49 paketi yalnız birini temizliyordu. Furkan Bey'in 10:37 ekran görüntüsü bunu kesinleştirdi: «Unexpected UTF-8 BOM».
- **Çözüm:** Ayar artık aktarılmıyor; dosyaya yazılıp dosyadan okunuyor. Aynı yöntemi kullanan iki adım daha (bağlantı denetimi, ek denetçi) aynı biçimde değiştirildi.
- **Neden önceden yakalanmadı:** 09:49 denemesinde iç kurulum dosyası (`kur.ps1`) taklit edilmişti; gerçek adımları koşmamıştı. Artık dosyanın kendisi 12 adım boyunca koşturuluyor: `sistem/testler/kurulum/kur_benzetim.sh`.
- **Ek:** Bir Python adımı hata verirse nedeni artık kurulum raporuna da yazılıyor; ekran görüntüsü gerekmez.

### İlk durma — 09:40

- 22.12 09:40'ta ana model tamamen indi ve doğrulandı (32 GB). Hemen sonraki adımda kurulum **hata verip durdu**. 
- **Neden:** Kurulum dosyasındaki hata (Claude'un). Windows'un kendi PowerShell'i internetten gelen dosya listesini tek parça veriyor; satır bunu hesaba katmıyordu. Eski KUR.cmd'ye yeniden basılsa aynı yerde yine durur.
- **Çözüm:** Düzeltildi. Aynı hata burada birebir taklit edildi: eski satır aynı iletiyle durdu, yeni satır geçti.
- Aynı inceleme iki hata daha buldu: ayar dosyası boş yazılabilirdi; 09:37 paketi Asıl'da ve Sunucu'da Windows'un tırnak kuralı yüzünden kurulmadan «açılamadı» derdi. İkisi de düzeltildi.
- **Yeni sıra:** 17 GB'lık denetçi modeli artık en sonda iner. Asistan yaklaşık 2 saatte açılır, gerisi arkadan sürer.

---

## 1. Ne istendi?

22.12 08:07'de onaylanan yedi iş:

1. Fiyat / sayfa takibi
2. Yazarak 3 boyut
3. Ölçülü parça
4. Fotoğraftan 3 boyut
5. Notlarda anlamıyla arama
6. Daha derin araştırma
7. Hatalarından ders çıkarma

Ek istek: Yerel yapay zekâ Excel'i, tarayıcı programı yapmayı, tarayıcıda işletim sistemi çalıştırmayı, Linux'u ve sanal bilgisayar kurmayı çok iyi bilsin; örneklerle sınırlı kalmasın. Hepsi tek pakette olsun.

---

## 2. Önce bulunan ve düzeltilen hatalar

Eski kod incelenirken çıkanlar:

- **Beceriler hiç kullanılmıyordu.** Kurulu Word / Excel becerileri yalnız eski düzende okunuyordu; 2.0'dan beri yeni motor onları görmüyordu.
- **Doğru iş «kaldı» görünebiliyordu.** Denetim, gerekli parçaları olmayan başka bir Python'u kullanıyordu.
- **Uzun işte bilgi kayboluyordu.** Model belleği dolunca kabul listesi ve talimat yeni oturuma geçmiyordu.
- **Çok uzun istek Windows'ta çökebilirdi.** Komut satırı 32 bin harfle sınırlı; uzun istek artık başka yoldan gidiyor.
- **Excel denetimi kördü.** Yeni üretilen dosyada formül hatasını hiç göremiyordu.

---

## 3. Yeni neler var?

### Excel
- Formüllü tablo, pano, rapor; var olan dosyayı inceleyip düzeltme.
- Düğmeli, makrolu Excel programı. Bilgisayarda Microsoft Excel olması gerekmez.
- Teslimden önce her formül yeniden hesaplanır, makro gerçekten çalıştırılır. Hata varsa iş teslim edilmez.

### Tarayıcı programı
- Çift tıklayınca açılan, telefonda da çalışan, internet istemeyen tek dosya.
- Excel'den veri alır, Excel'e verir.
- Teslimden önce telefon ve bilgisayar boyunda açılır, düğmelerine basılır, taşma aranır.

### Tarayıcıda Linux
- Depo → **Araçlar → Linux**. Telefonun içinde çalışan gerçek Linux (Alpine).
- **Sade** sürüm hızlı açılır; **Tam** sürümde Python, C derleyici, git ve kılavuz sayfaları var.
- Kaldığı yerden sürer. Bozulursa «Sıfırla» ilk hâline döndürür. `yardım` yazınca dokuz konuluk Türkçe öğretici çıkar.
- İnternete, eve ya da bilgisayara erişemez; yalnız sayfanın içinde yaşar.

### Linux ve sanal bilgisayar bilgisi
- Yapı, dağıtımlar, paketler, servisler, disk, ağ, çekirdek, kaynak kodun yeri ve derlenmesi, kendi Linux'unu yapma, sorun çözme.
- Arch Wiki, komut örnekleri ve VirtualBox kılavuzu bilgisayara iner; internetsiz aranır. Model ezberden değil belgeden konuşur.
- Hyper-V, VirtualBox ve WSL için tek tıklık kurulum dosyası hazırlar.
- Kurulum kalıbını resmî yerinden indirir, bozuk olup olmadığını denetler (10 dağıtım kalıbı).

### 3 boyut
- **Ölçülü parça:** kutu, kapak, vida deliği, flanş, Türkçe kabartma yazı. Ölçüsü ve basılabilirliği denetlenir.
- **Fotoğraftan:** tek fotoğraftan renkli model; bilgisayarda yaklaşık 1 dakika. Ekran kartına dokunmaz.
- Dosyaya dokununca telefonda döner.

### Fiyat ve sayfa takibi
- Depo → **Araçlar → Fiyat ve sayfa takibi**, ya da Egemen'e: «şunun fiyatını takip et https://…».
- Değişince ya da hedef fiyata inince telefona bildirim gelir. Yanlış alarm olmasın diye iki kez bakar.

### Anlamıyla arama
- Üstteki arama kutusu, kelimesi geçmeyen ama anlamı yakın notları da bulur.
- Örnek: «ekmek ücretini ne zaman artırmıştık» → içinde «zam yaptık» yazan not.
- Yazılarınız dışarı çıkmaz.

### Derin araştırma
- En çok üç tur; sonunda kendi sonucunun tersini de arar.
- Her önemli iddianın kaynağındaki cümle yeniden aranır. Orada yoksa rapora giremez.

### Ders defteri
- Kesin denetimde kalan işten ders çıkarır, benzer işte hatırlar. İşe yaramayan ders kendiliğinden emekli olur.

---

## 4. Testler ve sonuçları

- Motor: **72** denetim, hatasız
- Gerçek ajan programıyla (OpenCode) bağlantı: **6**, hatasız
- Beceriler: **26**, hatasız
- Uzmanlık seçimi ve örneklerin çalışması: **47**, hatasız
- Takip, güvenlik ve anlamıyla arama: **60**, hatasız
- Telefon boyunda ekranlar, PostgreSQL ile: **16**, hatasız
- Egemen, eklenti, asistan ve işçi eski testleri: hatasız
- **Veri kaybı / çakışma:** 50 eşzamanlı kullanıcı, 600 not + 1.800 satır → **tam**, kayıp yok
- **Tepki süresi:** tek kullanıcıda arama 7–11 ms. 50 kişi aynı anda yüklenince orta 1,4 sn, en kötü 2,9 sn
- **Gerçek kurulum dosyası, 12 adım (22.12 10:38):** 4 deneme beklendiği gibi: sorunsuz kurulum; ses modeli inemezse devam; ayar yazılamazsa durup nedenini yazma; kullanıcının kendi ayarının korunması
- **Ekran kartı denetimi (11:31):** 6 denetim, hatasız. Eski kodla aynı test, canlıdaki hatayı birebir tekrarladı
- **11:30 durumunun benzetimi:** öteki pencere inerken kurma, ikinci kez basma, model açılamazsa bildirme. İlk koşuda yeni kodda bir hata yakalandı (bir işlev kendini çağırıyordu), düzeltildi; sonra üçü de beklendiği gibi
- **Kurulum denemesi:** eski sürümün üstüne kurma, ikinci kez çalıştırma, bozuk paket, açılınca çöken sürüm. Son ikisinde eski sürüm yerinde kaldı ya da kendiliğinden geri geldi

**Testte yakalanıp düzeltilen kurulum hataları:**
- Bozuk paketi «sağlam» sanıyordu.
- Program yeniden açılırken eski kopyanın cevabını yenisi sanabiliyordu.

---

## 5. Doğrulanamayanlar (açıkça)

- **Ekranı kullanma aracı gerçek Windows'ta henüz açılmadı.** Burada aynı kuralı uygulayan sahte bir paketle denendi (5 denetim, hatasız). Kurulum gerçek aracı açıp sonucu yazar.
- Sunucu tarafı Windows'ta denenmedi. PostgreSQL kurma adımı hiç denenemedi; olmazsa Depo şimdiki veritabanıyla çalışmaya devam eder.
- **Gerçek Microsoft Excel'de denenmedi.** Makrolar LibreOffice'te çalıştı, dosya biçimi ayrı bir okuyucuyla doğrulandı.
- **Ana modelin (Qwen) ne kadar iyileştiği ölçülmedi.** Burada RTX 4090 yok; hız ölçüldü, iş başarısı ölçülmedi. Uzmanlık metni modele ulaşıyor ve denetçiler çalışıyor; başarı artışını asıl bilgisayardaki sınav gösterecek.
- **Hyper-V / VirtualBox / WSL dosyaları** yalnız yazım denetiminden geçti, çalıştırılmadı.
- **iPhone'da Linux sayfası** denenmedi; Chrome ile telefon boyunda denendi.
- **Eski motor testinde 8 farklı beklenti** var (2.0'dan kalma). Bu paketten önce de böyleydi; 2.1'in kendi testi hatasız.

### Bilinen sınırlar
- **Bazı mağazalar takibe izin vermiyor.** Denediğimiz 9 siteden yalnız Hepsiburada'da fiyat okunabildi. Trendyol, n11, MediaMarkt, Vatan, Teknosa, Amazon ve Koçtaş buradan geri çevirdi; IKEA'da denenecek ürün sayfası bulunamadı. Ev internetinden sonuç farklı olabilir. Program engeli dolanmaz, «izin vermiyor» der.
- Fotoğraftan modelde görünmeyen arka taraf tahmindir. Ölçülü parça için uygun değildir.
- Tarayıcıdaki Linux gerçek bilgisayardan çok daha yavaştır; masaüstü (pencereli) Linux için sanal bilgisayar gerekir.
- Excel'de açılır form penceresi (UserForm) üretilmez; yerine giriş sayfası + düğme yapılır.

---

## 6. Değişen yerler

- **Asıl:** `program\bilgin_ekip` → `motor, beceri, dersler, araclar, kontrol, kodcu, bilgin_mcp`; yeni `uzman\` ve `yetenekler\`; yeni `FOTO-3B-KUR.cmd`
- **Sunucu:** `depo` → yeni `takip, anlam, linuxs, tarayici_linux, linux.html, uc.js`; değişen `web, jarvis, vt, dosya, uygulama.js / css`
- Görünüm ayarları, düğme yerleri ve adları korunur. Menüye yalnız **Araçlar** eklendi (Ayarlar → Görünüm'den gizlenebilir). Dokuzuncu düğme sığsın diye telefonda alt menü yazıları bir punto küçüldü.

---

## 7. Kurulum

1. **Asıl bilgisayarda:** Öteki pencereyi kapatmadan `E:\EgemenAI-kaynak\EGEMEN-KURULUM` klasöründeki **EGEMEN-KUR.cmd**'ye çift tıklayın, izin sorusuna «Evet» deyin. Yaklaşık 2-5 dakika.
2. **Sunucu'da:** ZIP'i açın, aynı **EGEMEN-KUR.cmd**'ye çift tıklayın.

Soru sorulmaz. Açık kalan indirme Asıl'da yaklaşık 18 GB (öteki pencerede), Sunucu'da en çok 0,6 GB.
Eski `KUR.cmd` ve `GUNCELLE-2.0.2.cmd` artık gerekmez.

---

## Tamamlananlar
- Yedi işin yedisi ve ek uzmanlıklar kodlandı, denendi, tek pakete kondu.
- GitHub ve karar kaydı güncellendi (K22, K23).

## Açık kalanlar
- GitHub'da `windows-deneme` adlı deneme dalı kaldı; silme isteği reddedildi. Zararsız, gizli bilgi yok.
- Asıl'da 2.2.2'nin kurulması, denetçi modelinin inmesi, Sunucu'ya kurulum, ilk deneme.
- 2.2.2 kurulunca telefondan 8 haneli bağlantı kodu (`E:\BilginEkip\BAGLA.cmd`, bir kez).
- Asıl'da ILK-GUN raporu; model başarısının ölçülmesi.
- Daha kaliteli fotoğraftan 3 boyut modeli (TRELLIS.2): ekran kartı belleği ana modelle paylaşılamadığı için ertelendi.

## Benden beklenen karar
1. Kurulum düğmesine basmak (yukarıdaki 7. bölüm).
2. **Soru:** GitHub'dan kaldırılan güvenlik bilgileri, sitenin eski sürüm geçmişinde hâlâ duruyor. Geçmişten de silinsin mi? Bu işlem geri alınamaz.
3. **Soru:** Bilgin Kaydet (Firefox eklentisi) sürsün mü, iptal mi?
