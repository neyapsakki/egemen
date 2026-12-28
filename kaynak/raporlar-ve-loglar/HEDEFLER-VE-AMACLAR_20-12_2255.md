# Hedeflerimiz ve amaçlarımız (yaşayan belge)

**Son güncelleme:** 20.12.2026 · 22:55 (danışma döngüsü eklendi). Bu belge fikirler geliştikçe güncellenecek.

## Dört ana hedef (dördü de bir numara; hepsi yapılacak)
1. **Düşünme ortağı:** Depo'da not tutarken notlarıma soru sorabileyim. Fikirlerimi geliştirsin, birlikte düşünelim.
2. **Bağımsızlık:** Hiçbir şirkete, aboneliğe, sınıra ya da tek bir modele bağlı olmayayım. Verilerim evimden çıkmasın.
3. **Bilgisayara iş yaptırmak:** Telefondan, Depo'dan söyleyeyim, Asıl bilgisayarım yapsın. Bilgisayarımı uzaktan yöneteyim.
4. **Kendi gelişen sistemim:** Zamanla büyüyen, gelişen, tamamen bana ait bir yapay zekâ ve araç düzeni.

## Kalite çıtası (sizin sözünüzle)
- **«En az senin (Claude'un) kadar kaliteli iş yapması lazım; senden de kaliteli yapabilmesi lazım.»**
- Özellikle **kod yazmada**: Python'ı çok iyi bilmeli. C++, C# ve diğer dillerle karşılaştığında da hepsini güzelce yapabilmeli.
- **Yöntemi uygulama becerisi:** Bir yöntemi kendisi bulamasa bile, ben ona Gemini'den ya da başka bir yerden aldığım bir yöntemi verdiğimde, onu çok iyi anlayıp hemen ve kaliteli şekilde uygulamalı.

## İlkeler
- **Yalnız yapay zekâ değil:** Windows'ta binbir türlü yöntem var. Yapay zekâ şart değil; amaca ulaştıran her yöntem olur (programlar, otomasyon, betikler, donanım ayarları...).
- **Tek modele ya da araca bağımlı kalmamak.**
- **Örnekler örnektir:** Gönderdiğim videolar ve belgeler «tam olarak bu yöntem» demek değil. Türevleri ve daha iyileri de olur; önemli olan amaca ulaşmak.
  - Örnek fikir: büyük ve kaliteli bir modeli 24 GB'lık ekran kartıma (yaklaşık 20 GB'a) sığdırmak.
- **Başkaları yapabiliyorsa biz de yapabiliriz:** İnsanlar bugün Hermes Agent, OpenClaw gibi araçlarla, API üzerinden ya da tıklayarak kendi hesaplarını ve işlerini yönetebiliyor. Aynı bağımsızlığı kendi bilgisayarımda kurmak istiyorum.
- **Önce düşünce, sonra iş:** «Problemi anlamak çözmenin yarısıdır.» Önce kafamızda tasarlarız, fizibiliteyi yaparız; «başla» denmeden kurulum yok.
- **Bir kez adam akıllı kurulsun, ömürlük kalsın.**
- **Bana koşul dikte edilmesin:** Bekleme süresi gibi sınırları ben koymuyorum. Amaç, sistemi geliştirip bu sınırları ortadan kaldırmak.

## Donanım
- **Asıl bilgisayar:**
  - i9-13900K, RTX 4090 (24 GB), 64 GB RAM, 2 × 2 TB NVMe SSD, ASUS ROG Maximus Z790 Hero;
  - Windows 10 Pro.
- **Sunucu (laptop):**
  - 7/24 açık; Depo ve Korgun burada;
  - GTX 1060;
  - 10 TB disk.
- **Telefon:** Android. Depo üzerinden yönetim.

## Kaynak belgeler
- Yerel_Süper-Asistan_ve_Açık_Kaynak_Ekosistem_Planı.md (Gemini'nin cevabı ve Deep Research komutu)
- YerelSüperAsistanMimarisi.html (ayrıntılı mimari raporu)
- Video (20.12): «Colibri». Büyük uzman-karışımı (MoE) modellerin sık kullanılan kısımlarını ekran kartında ya da RAM'de, kalanını SSD'de tutarak kişisel bilgisayarda çalıştırılması.

## Ana mimari (20.12, 22:45): yönetici + uzmanlar
- Siz yalnız **yöneticiyle** konuşursunuz.
- Yönetici işi böler, **uzmanlara** verir.
- Her uzman kendi konusunda profesyoneldir. Konular: kod, Windows, belge, not, araştırma, ses ve video, denetçi.
- Uzmanlar işi yapar, yöneticiye **kısa rapor** verir.
- **«Bitti» kararını denetçinin testi verir.**
- Ayrıntı: YONETICI-VE-UZMANLAR-DUZENI_20-12_2245.md

## Danışma döngüsü (20.12, 22:55): API yok
- Varsayılan tamamen yerel; **API kullanılmaz** (iş başına para çekmesin).
- Yerel sistem zorlanınca bir **«Danışma dosyası»** (.md) hazırlar.
- Siz bu dosyayı Claude'a, Gemini'ye ya da başka bir yapay zekâya verirsiniz; gelen **«Talimat dosyası»**nı (.md) Depo'ya yüklersiniz.
- Yerel sistem talimatı uygular ve test eder.
- Başarılı talimatlar **beceri dosyası** olarak saklanır; sistem zamanla danışmadan yapmayı öğrenir.
- Ayrıntı: DANISMA-DONGUSU_20-12_2255.md

## Araştırmadan çıkan sonuçlar (20.12, 21:50)

### Kalite çıtasına dürüst cevap
- **«Bu yöntemi uygula» işleri** (net tarif, küçük ve orta iş; Python, C# ve C++ dahil): Yerel sistem bugün **Claude'a yakın.**
  - En yeni yerel model Qwen4-35B-A3B (Aralık 2026) tek 4090'da saniyede 150'den fazla kelime parçası üretiyor.
  - Bağımsız bir testte 12 küçük işin 12'sini geçti.
- **Uzun, kendi başına, çok dosyalı projeler:** Claude hâlâ belirgin önde. Bağımsız ölçümlerde yaklaşık 20 puan fark var.
- **«Claude'dan daha iyi»:** Zekâda bugün yerelde gerçekçi değil. Ama gizlilik, sınırsız kullanım, maliyet, ses ve belge işlerinde yerel zaten daha iyi.
- **Kaliteyi en çok artıran şey:** modelin etrafındaki düzen ve **testle doğrulama.**
  - Aynı model yalnız araç düzeni değişince 25 puandan 65 puana çıkabiliyor.

### Videodaki yöntem (Colibri)
- Gerçek ve popüler bir proje; Windows'ta çalışıyor.
- Dev modelleri SSD'den çalıştırınca saniyede yaklaşık 1 kelime çıkıyor. Bu, iş yapan yapay zekâ için çok yavaş.
- **Sonuç:** Yan deney olarak denenebilir; ana sistem olmaz.
- Asıl işe yarayan «büyük modeli sığdırma» yolları:
  - **Qwen4-35B-A3B:** tamamen ekran kartına sığıyor, çok hızlı.
  - **Qwen3.8-Flash-Next 125B:** ekran kartı ve RAM birlikte kullanılıyor; topluluk ölçümlerine göre saniyede 40–110 kelime.
  - **DeepSeek V4.1-Flash** (açık modellerin en güçlülerinden): ancak **128 GB RAM** ile kullanılır hızda (saniyede yaklaşık 27–41).

### Bilgisayara iş yaptırmak
- **Önce yapay zekâsız Windows yolları:** PowerShell betikleri, Görev Zamanlayıcı, resmî API'ler. Yapay zekâ yalnız bunlardan **hangisini çağıracağını seçen beyin** olur.
- **Ekrana bakıp tıklayan yapay zekâ** hâlâ işlerin yaklaşık yarısında başarısız oluyor. Yalnız son çare olarak kullanılmalı.
- **Her yeni iş zamanla sabit bir betiğe dönüşür:** yapay zekâ bir kez çözer, sonra çözüm kaydedilip yapay zekâsız tekrar kullanılır. «Binbir Windows yöntemi» fikrinizle birebir uyumlu.
- **Instagram ve TikTok:** Resmî API serbest. Şifreyle giriş yapıp tıklayan bot hesap kapattırır.
- **Güvenlik:** Bir web sayfasına gizlenmiş talimat yapay zekâyı kandırabilir. Silme, gönderme ve para işleri telefondan onaysız yapılmaz.

### Notlarla düşünme ortağı
- Türkçe not aramada en iyi açık model ailesi **Qwen3-Embedding.**
- Türkçe incelikte **Gemma 4** güçlü.
- Her cevap hangi nottan geldiğini gösterir; böylece uydurma hemen fark edilir.

### Gelişen sistem
- **Görev hafızası:** her işin kaydı tutulur.
- **Beceri dosyaları:** başarılı işlerin adımları yazılıp saklanır (Claude'daki skill gibi).
- **Kendi sınav setiniz:** 20–50 gerçek iş. Her değişiklikten sonra çalışır; puan düşerse değişiklik geri alınır.
- **İnce ayar (LoRA):** 4090'da mümkün, ama yalnız dar ve tekrarlanan işlerde (sizin kod stiliniz gibi) işe yarar. Genel zekâyı artırmaz.

### Önerilen tasarım
- **Sunucu = merkez:** Depo, iş listesi ve bilgisayarı uyandırma burada.
- **Asıl bilgisayar = işçi:**
  - modelleri işe göre değiştiren tek kapı;
  - kod yazan program;
  - Windows betik kütüphanesi;
  - doğrulayıcı.
- **Telefon:** Sonucu «✅ Doğrulandı / ⚠️ Doğrulanamadı / ❌ Başarısız» diye gösterir. Tehlikeli işlerde onay ister.
- **İsteğe bağlı «danış» düğmesi:** Zor işte dışarıdan yalnız plan alınır; uygulama ve test yine evde yapılır.

### İlk adım («başla» denince): Aşama 0, para harcamadan fizibilite testi
- 15–20 gerçek iş:
  - 6 «verilen yöntemi uygula» işi (Python, C#, C++);
  - 4 hata düzeltme;
  - 3 Türkçe not sorusu;
  - 2–3 Windows işi.
- Aynı işler hem yerel sisteme hem Claude'a verilir.
- «Yöntemi uygula» işlerinin **en az %80'i** testten geçer ve siz «yakın» derseniz sonraki aşamaya geçilir.
- Sonraki aşamalar:
  1. model kapısı ve kod yazan program;
  2. Depo bağlantısı ve bilgisayarı uyandırma;
  3. Windows betik kütüphanesi;
  4. not ortağı;
  5. gelişen sistem.

### Donanım tavsiyesi
- **Önce hiçbir şey almadan Aşama 0.** Belki bugünkü makine yeter.
- Yetmezse en etkili tek yükseltme: **RAM'i 128 GB'a çıkarmak.** Böylece DeepSeek V4.1-Flash gibi en güçlü açık modeller açılır.
  - Bellek fiyatları şu an çok yüksek.
- İkinci el RTX 3090 eklemek ikinci seçenek.
- RTX 5090 ve Gen5 SSD fiyatına değmiyor.

## Durum
- Araştırma tamamlandı (20.12, 21:50).
- «Başla» denmeden hiçbir kurulum yapılmayacak.
- Asıl bilgisayarın açılış sorunu Aşama 0'dan önce çözülmeli.

## Yapılacaklar listesinde bekleyen
- **Bilgin Kaydet** (Firefox eklentisi).
