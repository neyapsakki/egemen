---
name: video-kurgu
description: Video ve ses kesme, parçaları birleştirme, sessiz yerleri atma, dikey (telefon) hâle getirme, altyazı gömme, boyut küçültme, ses çıkarma, hızlandırma, kapak karesi alma.
tetik: \b(video|klip|kayıt|film|mp4|mov|mkv|mp3|ses dosya)\w*.{0,60}\b(kes|kırp|birleştir|böl|kısalt|hızlandır|yavaşlat|küçült|sıkıştır|dikey|altyazı|sessiz|sustur|çıkar|kurgu|düzenle|montaj)|\b(kes|kırp|birleştir|kısalt|küçült|altyazı ekle)\w*.{0,40}\b(video|klip|kayıt|mp4)
oncelik: 40
---
# Video kesme ve düzenleme

Tek araç: `bilgin_video_isle`. ffmpeg komutunu elle yazma; araç süreyi, sesi ve dosyanın baştan sona oynadığını kendisi doğrular.

1. Önce `islem: bilgi` (süre, boyut, ses var mı).
2. **Yeri konuşmadan bulunacaksa** («fiyatı söylediği yeri kes»): `bilgin_video_ozetle` → zaman damgalı döküm → o aralık. Başa 0,3 sn, sona 0,5 sn pay bırak; cümle ortasından kesme.
3. Birkaç parça: `parcalar` (`araliklar: ["0:10-0:25","1:02-1:20"]`, yazılan sırayla). Aradan çıkarma: `sil`.
4. Sıra: kes → sessiz_at → birlestir → altyazi → dikey → kucult. Küçültme **en son** (her kodlama kaliteyi biraz düşürür).
5. Telefonda paylaşım: `dikey` (arkası bulanık, görüntünün tamamı görünür; tam doldurmak için `deger: kirp`), sonra gerekirse `kucult` `deger: 15`.
6. Altyazı dosyası yoksa dökümden `.srt` yaz (satır en çok 42 harf, 2 satır, 1–6 sn), sonra `altyazi`.

Özgün dosyaya dokunulmaz. Cevapta: çıkan dosya, süresi, hangi aralıkların alındığı.
