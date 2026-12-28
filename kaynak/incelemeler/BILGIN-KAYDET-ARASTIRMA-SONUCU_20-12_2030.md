# Araştırma sonucu, sade Türkçe (20.12.2026 · 20:30)

## 1. Samsung S27 Ultra ve tabletler
- **S27 Ultra henüz yok.** Samsung tanıtmadı. Yalnız söylentiler ve sertifika kayıtları var; Ocak–Şubat 2027'de çıkması bekleniyor.
- **Şu an en yeni telefon: Galaxy S26 Ultra** (Mart 2026). **En yeni tablet: Galaxy Tab S11 Ultra.** Tab S12 Ultra da satışta görünüyor ama tam doğrulanamadı.
- **Önemli olan:** Söylenen yeni özelliklerin hiçbiri bu işi değiştirmiyor. Yeni telefon beklemeye gerek yok; bugünkü cihazlarla aynen çalışır.

## 2. Yol A (Firefox eklentisi) doğru seçim mi?
**Evet.** Telefonda paragrafları ve resimleri tek tek seçip kendi sunucunuza gönderen hazır bir araç yok. Bu, bizim yolun asıl farkı.

Araştırmadan çıkan 4 düzeltme:
1. **Eklenti ince olacak, ağır işi Depo yapacak.** Sayfanın tamamını ayıklamak, resim indirmek ve MD dosyası üretmek Depo'da olacak. Böylece bir hata çıkarsa Depo'da düzeltilir; telefona yeniden eklenti kurmak gerekmez.
2. **Resimleri önce Depo indirecek.** Olmazsa eklenti indirecek. Bu daha hızlı ve sağlam.
3. **Güncelleme adresi ilk sürüme konacak.** Sonradan eklenemiyor. Telefon güncellemeyi kendisi bulabilir. Android'de bunun çalıştığı kesin değil; çalışmazsa nadiren elle yeniden kurulur.
4. **Mozilla'nın «hangi veriler gidiyor» beyanı** dürüstçe yapılacak: «sayfa içeriği ve adresi». Kurarken bir kez «Kabul» dersiniz.

## 3. Samsung ile daha da geliştirebiliriz: «Paylaş → Bilgin Depo»
Bu, araştırmanın en faydalı bulgusu.
- Depo'yu **Samsung Internet** tarayıcısından bir kez telefonun ana ekranına eklerseniz, telefonun **her yerinde** «Paylaş» listesinde **«Bilgin Depo»** çıkar.
- Firefox bunu yapamıyor; Samsung'un tarayıcısı yapabiliyor. Gezinmeye yine Firefox'tan devam edersiniz.
- Bununla Depo'ya gönderebilecekleriniz:
  - **S Pen ile seçtiğiniz alan** (ekranın bir parçası),
  - **ekran görüntüsü**,
  - **Circle to Search** (daire çizip arama) sonuçları,
  - **galerideki fotoğraflar**,
  - YouTube, WhatsApp gibi **herhangi bir uygulamadan link**.
- Hepsi aynı «hangi not → kaydet» ekranından geçer.

## 4. İşe yaramayanlar (dürüst)
- **Samsung Internet'in kendi eklentileri:** Yalnız Samsung'un onayladıkları kurulabiliyor. Bizimki orada çalışmaz.
- **Galaxy AI sayfa özeti:** Yalnız Samsung Internet'te çalışıyor ve sayfayı Samsung'un sunucusuna gönderiyor. Bunun yerine ileride Depo'daki kendi «Sor / Özetle» düğmeniz daha iyi.
- **Tablette DeX:** Firefox orada da telefon sürümü olarak çalışıyor. Eklenti aynen çalışır; ekstra bir fayda yok, yalnız pencereler yan yana açılır.

## 5. Sizin bir kerelik işleriniz (toplam yaklaşık 30 dk)
1. Mozilla hesabı açmak ve 6 haneli kodu Google Authenticator ile açmak (Google hesabıyla yedekli). **Kurtarma kodlarını kâğıda yazmak.**
2. Mozilla geliştirici sözleşmesini kabul etmek.
3. Mozilla sitesinde **«API anahtarı»** oluşturmak.
   - Bu anahtarları **siz** Sunucu'daki bir ayar penceresine yapıştırırsınız; ben görmem.
   - Bundan sonra imzalama Sunucu'da kendiliğinden olur; sizden bir daha 6 haneli kod istenmez.
4. Her telefon ve tablette bir kez: Firefox → Ayarlar → Firefox hakkında → logoya 5 kez dokunma → **«Dosyadan eklenti yükle»** → dosyayı seçip **Ekle**.
5. Her cihazda bir kez: Depo'nun «Bağla» sayfasını Firefox'ta açıp **Bağla**.
6. Her cihazda bir kez: Depo'yu **Samsung Internet**'te açıp menü → **«Ana ekrana ekle»**.

Ben her adımı resimli ve sırayla anlatacağım.

## 6. Riskler
- **Kurtarma kodları ve telefon birlikte kaybolursa** eklentiyi bir daha güncelleyemeyiz. Kâğıda yazılan kodlar bu yüzden şart.
- **Otomatik güncelleme Android'de çalışmayabilir.** Eklenti ince olduğu için güncelleme çok nadir gerekir. Gerekirse 4. adım tekrarlanır.
- **İnternet ya da Sunucu kesikse** kayıt kaybolmaz; telefonda bekler, sonra gider.

## Sorularım
1. Plan böyle uygun mu? Firefox eklentisi ve Samsung «Paylaş → Bilgin Depo» birlikte.
2. Hangi cihazlarda kullanacaksınız? Telefonunuzun ve tabletinizin modeli nedir? (Ayarlar → Telefon hakkında'da yazar.)
3. Depo'nun yeni görünümü (DEPO-GORUNUM-ONERI_20-12_1932.md) de aynı Depo sürümüne girsin mi? Tek kurulum olur.

Siz «başla» demeden başlamıyorum.

## Başlıca kaynaklar
- Mozilla, Android eklenti rehberi: https://extensionworkshop.com/documentation/develop/developing-extensions-for-firefox-for-android/
- Mozilla, dosyadan eklenti kurma: https://extensionworkshop.com/documentation/publish/install-self-distributed/
- Mozilla, geliştiricilere 6 haneli kod zorunluluğu: https://blog.mozilla.org/addons/2021/03/11/two-factor-authentication-required-for-extension-developers/
- Mozilla, veri beyanı kuralı (Kasım 2025): https://blog.mozilla.org/addons/2025/10/23/data-collection-consent-changes-for-new-firefox-extensions/
- Samsung Internet eklentileri: https://developer.samsung.com/internet/android/extensions-dev-overview.html
