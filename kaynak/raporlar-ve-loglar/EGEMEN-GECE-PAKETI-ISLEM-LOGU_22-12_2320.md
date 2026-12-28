# Gece paketi — işlem logu

**Tarih:** 22.12.2026 · 19:23 – 00:10 · **Sürümler:** Bilgin Ekip 2.4.0, Depo 2.3.0, Egemen telefon uygulaması

| Saat | Ne yapıldı |
|---|---|
| 19:23 | «Başla» |
| 19:58 | Üç tanıtım videosu bitti |
| 20:35 | 12 iş + Excel makro düzeltmesi: kod ve test bitti (K27) |
| 20:37–21:50 | iPhone / Android yedeği, telefondan «Güncelle» (K28, K29). Gerçek Windows'ta denendi |
| 20:54–22:55 | Ekran yardımcısı (K30), konuşanı tanıma (K31) |
| 21:03–22:45 | Araştırma, kişisel üniversite, üretim stüdyosu (K32) |
| 22:00–23:15 | Sanal telefon ve gerçek Windows denemeleri, bulunan hataların düzeltilmesi |
| 23:15 | Eski listeden kalan küçük düzeltmeler |
| 23:35–23:58 | Telefon uygulaması Türkçeye bağlandı, 1.0.7 derlendi ve yayımlandı |
| 00:05 | Yayımlanan 1.0.7 sanal telefonda açıldı: Türkçe, ayar kartı, kurulum sayfası, kenar düğmesi |

## Denemede bulunup düzeltilen hatalar

| Hata | Düzeltme |
|---|---|
| PostgreSQL'de Kişisel Üniversite sayfası açılmıyordu (toplam değeri farklı türde geliyordu) | Depo'nun veritabanı bağlantısında genel çözüm |
| E: sürücüsü olmayan bilgisayarda kurulum çöküyordu | Düzeltildi |
| iTunes, Apple sürücüsünü tek başına kurmuyordu | Sürücü ayrıca kuruluyor |
| Şifreli iPhone yedeği açılınca çözülmüş kopya geçici klasörde kalıyordu | Kendi klasöründe açılıp siliniyor |
| Model hızlı kipteyken resme bakamıyordu, hata da görünmüyordu | Resim gerekince uygun kiple yeniden açılıyor |
| Ekran yardımcısı eski ekranı görüyordu | Her bakışta tazeleniyor |
| Arama kutusuna yazarken gereksiz onay soruyordu | Yalnız telefon / mesaj uygulamasındaki «Ara» onaylı |
| Telefon uygulaması Türkçe ayarlı olduğu hâlde İngilizce açılıyordu (çeviri dosyası bağlanmamıştı) | Bağlandı; eksik 33 yazı çevrildi |
| Makine hesabı kirişte yanlış sonuç veriyordu | Denetim kapısı yakaladı; hesap düzeltildi (2,2017 mm, formül 2,2046 mm) |

## Test sonuçları

| Test | Sonuç |
|---|---|
| Telefon yedeği | 52 / 52 (SQLite ve PostgreSQL) |
| Telefondan güncelleme | 16 / 16 |
| Ekran yardımcısı, Depo tarafı | 38 / 38 (SQLite ve PostgreSQL) |
| Ekran yardımcısı, sanal Android 14 telefon | 31 / 31 |
| Kişisel üniversite | 37 / 37 (SQLite ve PostgreSQL) · kesin hesap 61 / 61 |
| 12 iş | Depo 49 / 49 · Bilgin Ekip 20 / 20 |
| Uzmanlıklar · beceriler · araç sunucusu | 47 / 47 · 26 / 26 · 15 / 15 |
| Anayasa | 43 / 43, dokuz kabiliyetin hepsi |
| Egemen sohbeti | 33 / 33 |
| Telefon uygulaması ayar sayfaları | 164 / 164 |
| Yayımlanan 1.0.7, sanal telefonda | açılış, Türkçe, ayar kartı, kurulum sayfası, düğme, çökme yok |
| Gerçek Windows: Depo kurulumu, PostgreSQL, iPhone ve Android parçaları, güncelleme | hatasız, 20 not yerinde |
| Gerçek Windows: stüdyo | 10 / 10 alan, 12 dakika, 4,8 GB (KiCad hariç) |
| Konuşanı tanıma (40 kişilik ses kümesi) | 2,5 saniyeden uzun temiz seste 30 / 30 doğru; yabancıyı aileden sanma yaklaşık %1–2 |
| Kurulum benzetimleri (Asıl ve Sunucu) | bozuk paket kurulmuyor, eski sürüme dönüyor |

## Çalıştırılmayanlar ve bilinen kalanlar

- Telefon uygulamasının ana testlerinde 39 beklenti geçmiyor. 34'ü önceden vardı (eski ad ve deneme ortamında uygulanmayan yamalar). 5'i Türkçe açılınca eskidi: İngilizce yazı ya da dil listesi bekliyorlar.
- Dış sunucuya bağlanan iki eski araç testi (gerekli örnek dosyalar bu ortamda yoktu). İlgili kod değişmedi.
