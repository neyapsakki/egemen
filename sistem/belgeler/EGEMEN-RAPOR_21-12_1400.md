# Egemen + Depo 2.0 + PostgreSQL + GitHub — Rapor

**Tarih:** 21.12.2026
**Hazırlayan:** Claude
**Bu dosya kimin için:** Önceki sohbeti okumamış biri (yazılım ekibi ya da başka bir yapay zekâ) de anlayabilsin diye yazıldı.

---

## Kurulum kararı

- **Sunucu:** Kurulabilir. Paket: `guncelleme-2.0.0.zip`. Başlatmak için `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.0.cmd`.
- **Telefon:** Kurulabilir. Dosya: `Egemen-1.0.3.apk`. Bağlantısı bu belgenin «3. Telefon» bölümünde.
- **Asıl bilgisayar:** Kurulabilir. Paket: `BilginEkip-1.1.0` (KUR.cmd ile).

---

## 1. İstenenler (kısa)

- Videolardaki gibi bir «JARVIS» telefon uygulaması:
  - konuşunca ekranda canlı yazı çıksın;
  - cevap hem yazılı hem sesli gelsin;
  - görüntüsü güzel olsun;
  - internetsiz de çalışsın;
  - Depo'daki notlarla eşleşsin.
- Adı **Egemen** olsun (21.12 11:39).
- Ücretsiz bulut havuzu (FreeLLMAPI) telefon, Sunucu ve Asıl bilgisayarda kullanılsın.
- Depo **PostgreSQL**'e geçsin. Sorunsuz olsun, «yağ gibi aksın» (11:30, 11:34).
- Gizlilik esnek olsun, hantallaştırmasın. Silen ya da değiştiren sesli komutlar onay istesin.
- Gece eğitimi en son faz olarak kalsın.
- Her şey tek pakette olsun.
- Bütün sistem GitHub'da herkese açık dursun (12:04–12:06).

---

## 2. Yapılanlar

### A) Depo 2.0 — Egemen ekranı (Sunucu)

Menüde yeni **Egemen** sayfası var. Görünüm her temada koyu ve resmî: buz mavisi vurgu, sese tepki veren halka. Titreşim yok.

**Konuşma**
- Mikrofona dokunun, konuşun. Söyledikleriniz ekranda canlı yazıya döner (Sunucu'daki Whisper).
- 1,6 saniye susunca kendiliğinden gönderilir.

**Yazarak kullanım**
- Alttaki kutuya yazıp gönderin.

**Cevap**
- Yazılı gelir.
- Ses açıksa telefonun Türkçe sesiyle okunur. Üstteki 🔊 düğmesiyle açılıp kapanır.

**Komutlar** (yapay zekâya sorulmadan, kuralla ve hatasız yapılır):
- «yarın 7'de su faturasını hatırlat» → Depo hatırlatması kurulur, telefona bildirim gelir.
- «not al: un siparişi 40 çuval» → «Egemen notları» notuna eklenir.
- «bilgisayarı uyandır» → Asıl bilgisayar açılır.
- «bilgisayara iş ver: …» → Asistan'a iş olarak gider.
- Şunlar **iki dokunuşlu onay** ister:
  - «son hatırlatmayı sil»
  - «son eklediğin notu sil»
  - «bilgisayarı uyut»
  - «bilgisayara iş ver»
  - İlk dokunuşta «Emin misiniz?» çıkar, ikinci dokunuşta yapılır.

**Beyin seçimi** (esnek gizlilik):
- Genel sorular → ücretsiz bulut (hızlı).
- IBAN, TC, telefon, e-posta, parola, kart ya da «notlarım / dosyalarım» geçen sorular → yalnız Asıl bilgisayar.
- Bulut hata verirse ya da kotası biterse → kendiliğinden Asıl bilgisayar.
- Asıl bilgisayar kapalıysa soru sırada bekler ve «uyandır» önerilir.

**Kayıt defteri**
- Her istek, hangi beyne gittiği, süresi ve hatası kaydedilir.
- Sorun bulmak için. İleride gece eğitimi yapılırsa onun verisi de olur.

**Gizle / göster**
- Ayarlar → Görünüm'den şunlar gizlenebilir: Egemen menüsü, durum şeridi, hızlı düğmeler, mikrofon.

**Ayarlar → Egemen kartı**
- Bulut adresi ve anahtarı (anahtar ekranda gösterilmez).
- «Telefon bağla» (QR).
- Bağlı telefonlar listesi ve «Kaldır» (iki dokunuşla).

### B) Telefon kapısı (`/v1`)

Egemen uygulaması Depo'ya **cihaz anahtarıyla** bağlanır.
- Anahtar yalnız bir kez QR olarak gösterilir.
- Depo'da anahtarın yalnız özeti saklanır.
- Kaybolan telefon tek dokunuşla kaldırılır.
- Telefondan gelen komutlar da aynı şekilde çalışır. Silme komutlarında Egemen «Onaylıyorsanız evet deyin» diye sorar.

### C) Depo'nun KENDİ PostgreSQL'i

- **Neden ayrı:** Sunucu'daki PostgreSQL fırının canlı veritabanı. Ona **hiç dokunulmadı**.
- **Kurulan:** Depo için ayrı bir PostgreSQL 18.7.
  - Program: `C:\BilginDepo\pgsql`
  - Veri: `C:\BilginDepo\pgsql-veri`
  - Hizmet: BilginDepoVT, bilgisayar açılınca kendiliğinden başlar.
  - Yalnız bilgisayarın içinden erişilir (127.0.0.1:5433).
- **Parola:** Kurulumda program kendisi üretir ve Depo'nun gizli kasasına yazar. Siz hiç görmezsiniz.
- **Taşıma:**
  - Program yeniden açılırken, daha kimse yazmıyorken yapılır.
  - Her tablonun satır sayısı ve içerik özeti (SHA-256) karşılaştırılır.
  - Tek fark varsa hiçbir şey açılmaz; program eskisi gibi SQLite ile devam eder.
- **Eski SQLite dosyaları:** Silinmez, yedek olarak durur.
- **Gece yedekleri:** Yine SQLite dosyası olarak 10 TB diske yazılır. Disk başka bilgisayara takılsa da açılır.
- **Geri dönüş:**
  - `sunucu-denetim\GERI-AL-SQLITE.cmd` → PostgreSQL'deki son veri SQLite'a yazılır, hiçbir kayıt kaybolmaz.
  - `sunucu-denetim\GERI-AL-<eski sürüm>.cmd` → önce veri SQLite'a yazılır, sonra eski kod konur.

### D) Telefon uygulaması Egemen

- Temeli PocketPal AI (MIT lisanslı). Programı GitHub kendi bilgisayarlarında derler.
- Bu sürümde değişenler:
  - ad: Egemen;
  - renkler: koyu tema, buz mavisi ve kehribar;
  - dil: Türkçe varsayılan;
  - titreşim tamamen kapalı (izni de kaldırıldı);
  - Depo QR'ı okununca anahtar kendiliğinden yazılır;
  - yapay zekâ motoru telefonun işlemcisine (Dimensity 6300) göre derlendi.
- Hazır gelen özellikler:
  - internetsiz küçük model,
  - Whisper ile sesle yazma,
  - sesli okuma,
  - uzak sunucuya (Depo) bağlanma.
- İmza anahtarı GitHub'da şifreli duruyor. Sonraki sürümler eskisinin üzerine kurulur, verileriniz kalır.

### E) GitHub — her şey açık

github.com/neyapsakki/egemen
- **Kök klasör:** telefon uygulaması.
- **`sistem/` klasörü:**
  - `depo` (Sunucu)
  - `bilgin-ekip` (Asıl bilgisayar)
  - `bilgin-kaydet` (Firefox eklentisi)
  - `kurulum`, `testler`, `tanitim`
  - `belgeler` (Mimari Anayasa, değerlendirmeler)
  - `SISTEM.md` (genel harita)
- **Taranıp konmayanlar:** parola, anahtar, gizli dosya, müşteri ya da kişi bilgisi. Testlerdeki parolalar sahtedir.

### F) Bilgin Ekip 1.1.0 (Asıl bilgisayar)

- Egemen soruları için **hızlı yol**: yönetici / uzman / denetçi zincirine girmeden tek model çağrısı.
- Egemen soruları iş sırasında öne alınır.
- İşçi Depo'ya en geç 3 saniyede bir bakar (önce 6 saniyeydi).

---

## 3. Sizin yapacaklarınız (sırayla)

### Sunucu (yaklaşık 10 dakika; çoğu indirme beklemesi)

1. `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.0.cmd` dosyasına çift tıklayın.
2. «Bu uygulamanın değişiklik yapmasına izin verilsin mi?» sorusuna **Evet**.
   - Bu soru Windows'un kendi ekranında çıkar. Telefondan bağlıysanız Moonlight ekranında görürsünüz.
3. Açıklama çıkınca **Enter**.
4. PostgreSQL indirilir (yaklaşık 300 MB). Pencere kendi kendine ilerler.
5. «Ücretsiz bulut kurulsun mu?» sorusu çıkar.
   - **E** + Enter: kurulur.
   - **H** + Enter: atlanır.
6. Pencerede `SONUC: TAMAM` ve `=== Bitti … Depo: CALISIYOR ===` yazınca **Enter**.
7. Telefonda Depo'yu yenileyin.
   - Menüde **Egemen** görünür.
   - Ayarlar → Sürüm: **2.0.0** olur.

Bir şey ters giderse pencerenin ekran görüntüsünü gönderin. Kurulum yarıda kalsa da veri bozulmaz.

### Telefon

1. Bağlantıyı telefonda açın: **github.com/neyapsakki/egemen/releases**
2. En üstteki **Egemen-1.0.3.apk** dosyasına dokunun ve indirin.
3. İndirme bitince dosyayı açın. «Bilinmeyen uygulamalar» izni sorulursa tarayıcıya izin verin. **Kur**'a basın.
4. Depo'yu açın → **Ayarlar → Egemen → Telefon bağla** → ad olarak «Telefonum» → **Tamam**. Ekranda bir QR kodu çıkar.
5. Egemen uygulamasında **Modeller** → **+** → **Uzak Model Ekle** → **Sunucu QR kodunu tara** → QR'ı okutun → çıkan **egemen** modelini seçip kaydedin.
6. İnternetsiz kullanım için **Modeller**'den küçük bir model indirin. Wi-Fi'deyken indirin.
   - Önerilen: Qwen3 0.6B ya da 1.7B, Q4.
   - 4B ve üstü bu telefonda yavaş kalır.
7. ColorOS ayarları (bir kez):
   - Ayarlar → Pil → Egemen → «Arka planda çalışmaya izin ver».
   - «Otomatik başlatma» açık olsun.

### Asıl bilgisayar

- Ekteki `BilginEkip-1.1.0_21-12_1300.zip`'i açıp `KUR.cmd`'ye çift tıklayın (önceki kurulumla aynı).
- Daha önce kurduysanız da aynı şekilde üzerine kurulur; ayarlarınız korunur.

### Ücretsiz bulut (isteğe bağlı)

1. Sunucu'da FreeLLMAPI'yi açın.
2. Gemini, Groq ve OpenRouter anahtarlarınızı **birer tane** girin.
3. Uygulamanın verdiği birleşik anahtarı Depo → Ayarlar → Egemen → «Birleşik anahtar» kutusuna yapıştırın → **Kaydet ve dene**.

---

## 4. Testler (hepsi bu çalışma ortamında; canlı sisteme bir şey kurulmadı)

**Egemen komut çözücü:** 27/27.
- Örnekler: «yarın 7'de», «10 dakika sonra», «akşam 8'de», «Cuma 9'da», «yarım saat sonra», «pazar öğlen».
- Kişisel bilgi ayırma 6/6.

**Egemen API:** 33/33. Kapsananlar:
- hatırlatma, not;
- onay (yanlış anahtar reddedilir, aynı onay iki kez kullanılamaz);
- bulut (anahtar ekranda görünmez; kişisel soru buluta gitmez);
- bulut hata verince Asıl bilgisayara geçme;
- Asıl bilgisayar cevabının ekrana gelmesi;
- telefon kapısı:
  - anahtarsız / yanlış anahtar / kaldırılmış telefon giremez;
  - akışlı ve akışsız cevap;
  - «evet» onayı;
- kayıt defteri.

**Asıl bilgisayar hızlı yolu:** 7/7. Tek model çağrısı, zincire girmiyor.

**Egemen ekranı** (telefon 390 px ve masaüstü 1280 px): hatasız.
- Yazılar taşmıyor (uzun kelime ve 9999 denendi).
- İki dokunuşlu onay çalışıyor.
- QR çiziliyor.

**PostgreSQL taşıma:**
- **Birebir aynı:** notlar, satırlar, aramalar (ç / Ç / c farkı olmadan), hatırlatmalar, işler, kullanıcılar, telefonlar, üyenin notları.
- **PostgreSQL'de yazma:** çalışıyor; aramada bulunuyor.
- **Gece yedeği:** SQLite dosyası olarak çıkıyor; denetimden (quick_check) geçti.
- **Geri dönüş:** birebir aynı.
- **Açılışta taşıma ve açılışta geri dönüş:** ikisi de birebir.

**PostgreSQL kipinde eşzamanlı yazma:**
- 20 kişi × 15 satır = 300 satır yazıldı. Kayıp yok, çift kayıt yok.
- Ortalama cevap 69 ms; %95'i 84 ms'nin altında.

**Eski özellikler (gerileme yok):**
- Asistan akışı: hatasız.
- Onaysız kip: hatasız.
- Asistan API: hatasız.
- Bilgin Kaydet API: hatasız.

**Telefon APK derlemesi (GitHub):**
- 2. derleme başarılı: 47 dakika, APK derlendi. Ama imza anahtarı kaydedilemediği için o APK dağıtılmadı.
- 3. derleme başarılı: imzalı Egemen-1.0.3.apk (198 MB) yayımlandı.

---

## 5. Doğrulanamayanlar (dürüstçe)

- **Sunucu kurulum betiği gerçek Windows'ta çalıştırılmadı.**
  - Sözdizimi denetlendi.
  - PostgreSQL dosyasının imzası EDB'nin resmî sayfasından alındı; betik indirdiği dosyayı bu imzayla karşılaştırır.
- **Canlı veride taşıma yapılmadı.** Gerçekçi deneme verisiyle yapıldı. Canlıda tek fark çıkarsa taşıma kendini iptal eder.
- **APK gerçek telefonda denenmedi.** Telefonda şunlar ilk kez sizde görülecek:
  - Egemen'in Türkçe sesli okuması,
  - QR okutma,
  - internetsiz model hızı.
- **Egemen ekranında mikrofon:** Bu ortamda Whisper modeli yok, o yüzden yalnız düğmeler denendi. Canlıda mevcut sesle not altyapısını kullanıyor.
- **Telefon uygulamasının JavaScript tür denetimi (typecheck) çalıştırılmadı.** Derleme başarılı oldu.

---

## 6. Süreler

- Kodlama: yaklaşık 70 dakika.
- Testler: yaklaşık 30 dakika.
- Toplam: yaklaşık 100 dakika.
- GitHub'daki telefon derlemesi: her biri yaklaşık 47 dakika. Biz çalışırken arka planda koştu.

---

## Tamamlananlar

- Depo 2.0 (Egemen ekranı, telefon kapısı, kayıt defteri, kendi PostgreSQL'i, taşıma ve geri dönüş).
- Sunucu kurulum paketi Sunucu'ya kondu ve doğrulandı (dosyalar birebir aynı).
- Telefon uygulaması Egemen (GitHub'da derleniyor / yayımlandı).
- Bilgin Ekip 1.1.0.
- Bütün sistem GitHub'da açık.

## Açık kalanlar

- Telefonda internetsiz komutlar (alarm, not), uygulamanın kendi Egemen ana ekranı (halka) ve sesle anında yazma (sherpa-onnx). Sıradaki telefon sürümünde.
- Korgun Ekmek programının ayrı bir proje olarak GitHub'a konması (siz «sonra koyarız» dediniz).
- Gece eğitimi: en son faz, şimdilik yapılmadı.
- **Bilgin Kaydet:** Mozilla hesabı ve imzalama sizi bekliyor.

## Benden beklenen karar

- Sunucu kurulumunu ne zaman çalıştıracağınız. Kurulum düğmesine siz basarsınız.
- Telefonun sıradaki sürümünde öncelik hangisi olsun:
  - (a) internetsiz alarm / not komutları,
  - (b) Egemen ana ekranı (halka),
  - (c) sesle anında yazma?
