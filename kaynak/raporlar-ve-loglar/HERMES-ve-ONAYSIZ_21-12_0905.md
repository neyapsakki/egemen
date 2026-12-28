# Hermes Agent ve «onay sormasın» — 21.12.2026 09:05

## 1. «Onay sormasın, ama ne yaptığını ve faydasını söylesin» — YAPILDI

- Depo → **Ayarlar → Asistan → «Onay sormadan çalışsın»** anahtarı eklendi. **Açık** geliyor.
  - Asistan artık hiçbir adımda telefona onay sormuyor: komut, dosya taşıma, masaüstünde tıklama ya da yazma, notlara yazma.
  - Yaptığı her adım işin geçmişine «▶ Yapıldı» diye yazılıyor.
- **Tek istisna:** para gönderme, satın alma, ödeme. Bunlar geri alınamaz ve dışarıya para çıkar; o yüzden yine sorulur.
  İstemezseniz bunu da kaldırabilirim; söylemeniz yeterli.
- Kapatmak isterseniz aynı anahtarı kapatın; asistan eskisi gibi önemli adımlarda sorar.
- **Her işin sonunda** artık şunlar yazıyor:
  - **Ne yaptım:** asistanın kendi anlatımı. Örnek: «12 PDF'i aylara göre 3 klasöre taşıdım».
  - **Kayıtlı işlemler:** programın gerçekten kaydettiği işlemler. Hangi dosya yazıldı, hangi komut çalıştı, hangi adım onay sorulmadan yapıldı.
    Bu listeyi model uyduramaz.
  - **Size faydası:** örnek: «elle 20 dakika sürecek işi 1 dakikada yaptı».
- Bu cevaplar Depo'da işi açtığınızda görünür; Telegram bağlıysa oraya da gelir.
- Testler: onaysız çalışma ve rapor 10/10; akış 32/32; Depo API ve tanıtım ekranı hatasız.
- Sunucu'daki güncelleme paketi yenilendi (kurulmadı). Geri okunup karşılaştırıldı: aynı.

## 2. «OpenClaw'u niye kurduruyorsun?»

Kurdurmuyorum. Tam tersine, **OpenClaw'u kurmayın** dedim: ciddi güvenlik açıkları ve yüzlerce zararlı eklentisi çıktı.
Sistemde OpenClaw yok.

## 3. «Herkes Hermes daha iyi diyor, niye onu kullanmıyoruz?»

Hermes Agent gerçekten iyi bir program: ücretsiz, açık kaynak, Windows'ta çalışıyor, kendi yerel modelinizle çalışabiliyor.
Telegram ve WhatsApp gibi kanalları var; yaptığı işlerden kendine yeni beceri çıkarabiliyor.

Neden henüz kurmadım:
- Sizde aynı işleri yapan bir sistem zaten kurulu. İki ayrı asistan aynı bilgisayarı yönetirse çakışırlar.
- Hermes çok sık güncelleniyor. Bu, sık bakım demek; siz «bir kez kurulsun, ömürlük olsun» demiştiniz.
- Topluluk beceri pazarı, OpenClaw'daki gibi zararlı beceri riskini taşıyor.

**Ama tercih sizin.** İki yol var:

- **Yol 1 — Hermes'in iyi yanlarını kendi sisteminize almak (bugünkü yol).**
  Telegram, zamanlanmış görev, hafıza ve kendi kendine beceri çıkarma zaten eklendi.
  - Artısı: tek sistem, tek ekran (Depo), az bakım.
  - Eksisi: Hermes'in hazır 20'den fazla kanalı (WhatsApp vb.) yok.
- **Yol 2 — Hermes'i de kurmak; aynı yerel modeli ve aynı becerileri kullansın.**
  Hermes Telegram/WhatsApp'tan konuşur, işleri sizin sisteme ya da kendisi yapar.
  - Artısı: Hermes'in topluluğu ve hazır kanalları.
  - Eksisi: iki program, iki ayar, daha çok bakım ve güncelleme. Hermes'in beceri pazarını kapalı tutmak gerekir.

**Önerim:** Yol 1'de kalalım. Hermes'i ayrı bir «deneme» klasörüne kurup bir hafta yan yana deneyelim.
Daha iyi bulursanız tamamen ona geçeriz. İki yapay zekâ aynı anda bilgisayarı yönetmesin.

## Sorularım

1. Hermes için hangisi: **Yol 1** (önerim, deneme kurulumuyla) mı, **Yol 2** mi?
2. Para / satın alma onayı kalsın mı? Önerim: **kalsın**.
3. Hermes'te WhatsApp'tan iş vermek ister misiniz? WhatsApp resmî olmayan yollarla bağlanıyor, hesabınız kapatılabilir; önerim **Telegram**.

## Hatırlatma

- **Bilgin Kaydet** (Firefox eklentisi): Mozilla'da imzalatma sizi bekliyor (bir kez, ~10 dk).
