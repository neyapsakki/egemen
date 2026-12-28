# Bilgin Kaydet: telefona nasıl kurulacak? (20.12.2026 · 20:05)

## Önce bilmeniz gereken (dürüst)
- Gereken şey **Mozilla'dan**. Firefox'u yapan şirket Mozilla. Eklentiyi telefondaki normal Firefox'a kurmak için onların sitesinde (addons.mozilla.org) eklentiyi imzalatmak gerekiyor.
- **Sorun:** Mozilla, eklenti yükleyen herkesten **iki aşamalı doğrulama** istiyor: telefondaki 6 haneli kod. Bu zorunlu.
- 9.12'de EgemenAI için bu kodu «uğraşamam, telefonum kayboluyor» diyerek istememiştiniz. O yüzden size iki yol sunuyorum.

---

## Yol 1 (önerim): Firefox Nightly, hesap yok, kod yok
- Firefox Nightly, Mozilla'nın Play Store'daki resmî, ücretsiz «deneme» sürümü.
- Nightly kendi eklentimizi **imzasız** kurmaya izin veriyor. Hesap, parola ya da 6 haneli kod gerekmiyor.
- **Eksisi:** Nightly her gün güncellenir. Nadiren bir şey bozulabilir. Notlarınız Depo'da durduğu için kayıp olmaz.
- Normal Firefox'unuz da yerinde kalır. Gezinti için Nightly'yi kullanırsınız.

### Şimdi yapacaklarınız (yaklaşık 3 dk)
1. Telefonda **Play Store**'u açın. Aramaya **Firefox Nightly** yazın.
   - Simgesi mor-mavi bir tilkidir. Yayıncısı «Mozilla» olmalı.
2. **Yükle**'ye basın, bitince **Aç**'a basın.
3. Açılış ekranlarını geçin. «Giriş yap» sorarsa **Şimdi değil / Atla** deyin.
4. Sağ alttaki (ya da sağ üstteki) **⋮** menüsü → **Ayarlar**.
5. En alta inin → **Firefox Nightly hakkında**.
6. Ekrandaki **Firefox logosuna art arda 5 kez** dokunun.
   - Altta «Debug menu enabled» (hata ayıklama menüsü açıldı) yazısı çıkar.
7. Geri dönün. Bu kadar.
   - Eklenti dosyası hazır olunca, Ayarlar'da çıkacak «Install extension from file» (Dosyadan eklenti yükle) ile kuracağız. O adımı resimli anlatacağım.

---

## Yol 2: Normal Firefox + Mozilla hesabı (6 haneli kod gerekir)
1. addons.mozilla.org → **Giriş yap** → **Hesap oluştur**. E-posta ve parolayı siz yazarsınız.
2. E-postanıza gelen onay kodunu girersiniz.
3. **İki aşamalı doğrulamayı** açarsınız. Telefona «Google Authenticator» gibi bir uygulama kurulur.
   - Size verilen **kurtarma kodlarını** mutlaka saklarsınız. Mozilla, bu kodlar kaybolursa hesabı geri veremiyor.
4. «Geliştirici Merkezi» → **Yeni eklenti gönder** → **«Kendim dağıtacağım»** (gizli) seçilir. Mozilla'nın sözleşmesini siz kabul edersiniz.
5. Benim hazırladığım dosyayı yüklersiniz. Birkaç dakikada imzalı dosya iner; telefona kurarsınız.
6. Her eklenti güncellemesinde 4–5. adımlar tekrarlanır.

---

## Benden beklenen karar
- **Yol 1 mi (Nightly, hesapsız), Yol 2 mi (normal Firefox, Mozilla hesabı + 6 haneli kod)?**
- Yol 1'i seçerseniz yukarıdaki 7 adımı şimdi yapabilirsiniz.

## Ayrıca
- Eklentinin kendisi iki yolda da aynı. Kodlamaya başladım.
- **Depo görünümü** sorularını (DEPO-GORUNUM-ONERI_20-12_1932.md) ben bitirmeden cevaplarsanız, görünümü de aynı Depo sürümüne koyarım. Tek kurulum olur.

## Tamamlananlar
- Kurulum yolları araştırıldı; Mozilla'nın 6 haneli kod zorunluluğu tespit edildi.

## Açık kalanlar
- Bilgin Kaydet kodlaması (başladı).
- Depo'ya «eklentiden nota kaydet» desteği (aynı paket).
