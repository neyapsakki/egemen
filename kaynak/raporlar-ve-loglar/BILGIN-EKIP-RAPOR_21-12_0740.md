# Bilgin Ekip — 7. tur raporu (kabul sınavı, araç arama, iki önemli düzeltme)

Teslim: 21.12.2026 07:40 · Önceki rapor: BILGIN-EKIP-RAPOR_21-12_0610

## Kısa özet

- **Kabul sınavı 8 görevden 24 göreve çıktı.** Yeni görevler:
  - fatura fotoğrafı okuma (OCR)
  - taranmış PDF okuma
  - Word, Excel (formüllü) ve PowerPoint hazırlama
  - PDF birleştirme, CSV temizleme
  - zam hesabı (0,25 TL'ye yuvarlama)
  - git geçmişinde arama
  - Türkçe harf hatası ayıklama
  - video izleyip soruyu cevaplama
  - fiyat tahtası fotoğrafı okuma
  - seslendirme
  - yedek ZIP oluşturma
  - en büyük dosyaları bulma
- Her görevin doğru mu yanlış mı olduğuna model karar vermiyor; **Python denetimi** karar veriyor. Kullanılan bütün adlar ÖRNEK; gerçek müşteri yok.
- Denetimlerin kendisini de sınadım: 16 görevin her biri için hem doğru hem yanlış bir çözüm yazdım. 32 denemenin 32'sinde doğru çözüm geçti, yanlış çözüm kaldı.
- **İki önemli açık bulundu ve kapatıldı** (gerçek model denemesinde):
  1. **Denetçi, boş klasörü görüp «doğruladı» dedi.** Artık işte adı geçen ve henüz olmayan dosyalar «istenen çıktı» sayılıyor. O dosya oluşmamışsa
     denetçinin onayı **geçersiz**: iş yeniden düzeltmeye gidiyor, olmazsa danışmaya düşüyor.
  2. **Model .pptx dosyasının içine düz yazı yazdı** (dosya açılmaz). Artık Word, Excel, PowerPoint, PDF, ZIP, resim ve ses dosyalarına düz yazı
     yazılamıyor. Araç modele «bunu Python programıyla ya da becerisiyle oluştur» diyor.
- **Araç arama (arac_ara):** Hazır araç sayısı artınca model en çok 10 tanesini görüyor. Gerisini gerekince «arac_ara» ile isteyip ekleyebiliyor.
- Küçük düzeltme: ayar dosyasında `"dusunme": "off"` gibi tek bir değer yazılırsa program çöküyordu; artık herkese aynı ayar olarak uygulanıyor.

**Kurulum kararı:** Kurulabilir: `BilginEkip-1.0.0_21-12_0740.zip`. Depo 1.9.0 paketi değişmedi; Sunucu'daki aynen kalıyor.

## Gerçek model denemesi (dürüstçe)

Sınav koşucusunu gerçek bir modelle uçtan uca çalıştırdım. Model, bu bilgisayarın işlemcisinde çalışan küçük Qwen3-1.7B. Sonuç: **0/2**.
Asıl amaç puan almak değil, sınav düzeninin ve ekibin hata davranışının doğru çalıştığını görmekti. Gördüklerim:
- **PowerPoint görevi:** model önce düz yazı yazmaya kalktı (yeni koruma durdurdu), sonra dosyayı hiç oluşturmadı. Denetçi yine de «doğruladı».
  Bu, yukarıdaki 1. açık; düzeltildi. Düzeltmeden sonra aynı görevi yeniden çalıştırdım. Model yine dosyayı oluşturamadı, ama ekibin kararı artık
  «doğrulandı» değil, **«danışma»** oldu. Yani dürüst sonuç verdi.
- **Git görevi:** model var olmayan bir klasör uydurdu (`/workdir/...`). Araçlar «klasör yok» dedi, denetçi doğrulamadı, iş düzeltmeye gitti.
  Yani sistem bu kez doğru davrandı; başarısızlığın nedeni modelin zayıflığı.
- Gerçek bilgisayarda Qwen4-35B (RTX 4090) çalışacak. Puanı orada **SINAV.cmd** ölçecek. Aynı görevler **GOREVLER.md**'de; Claude'a
  da verip karşılaştırabilirsiniz.

## Testler

- Sınav denetçileri, doğru ve yanlış çözümle: **32/32 ✔**. Gerçek seslendirme, gerçek video üretimi ve LibreOffice ile Excel formül hesabı dahil.
- Araç arama: **4/4 ✔**
- Çıktı bekçisi: **3/3 ✔**. Üç durum denendi:
  - dosya hiç yok → doğrulanmadı (danışmaya gitti)
  - dosya ilk turda yok, düzeltmede oluştu → doğrulandı
  - dosya baştan var → ilk turda doğrulandı
- Akış testi (işçi, Depo ve sahte model): **32/32 ✔**.
  - Bir test düzeltildi. Test, önceki koşulardan kalan eski işçi kaydını seçiyordu; şimdi bu koşudakini seçiyor. Programda değişiklik gerekmedi.
- Araç sınavı (27): **HATASIZ ✔**. Bu test, dosya yazma koruması eklendiği için yeniden çalıştırıldı.
- Hatasız geçen öteki testler yeniden koşturulmadı (beceri, MCP, OCR, video, OpenCode): o dosyalara bu turda dokunulmadı.

## Süreler

- Kodlama: yaklaşık 35 dk
- Testler: yaklaşık 30 dk. Çoğu, gerçek modelin işlemcide yavaş çalışmasını bekleyerek geçti.
- Toplam: yaklaşık 65 dk (06:40–07:40)

---

## Tamamlananlar

- 16 yeni kabul görevi (toplam 24) ve hepsinin denetimi sınandı
- Denetçinin dosyasız onayı kapatıldı
- Belge dosyalarına düz yazı yazma kapatıldı
- Araç arama (arac_ara)
- Düşünme ayarındaki çökme düzeltildi

## Açık kalanlar

- Asıl bilgisayarda gerçek sınav puanı: KUR'dan sonra SINAV.cmd ile ölçülecek
- Sıradaki iyileştirmeler:
  - daha doğal Türkçe ses
  - resim üretme
  - Windows Sandbox
  - masaüstü aracı için oturum içi çalışma (sizin kararınız)
- Bilgin Kaydet: Mozilla'da imzalatma sizi bekliyor

## Benden beklenen karar

1. Sunucu'da `C:\BilginDepo\GUNCELLE-1.9.0.cmd`'ye çift tıklamak (Depo 1.9.0).
2. Asıl bilgisayarda `KUR.cmd` ne zaman çalıştırılacak? Kurulumdan sonra **SINAV.cmd**'yi çalıştırırsanız 24 görevlik gerçek puan çıkar.
3. KUR'daki «belge araçları kurulsun mu?» sorusuna önerim: **Evet**. Excel formül görevi ve Word/PowerPoint becerileri bunlarla tam çalışır.
4. **Hatırlatma — Bilgin Kaydet:** Firefox eklentisini Mozilla hesabınızla imzalatmak (bir kez, ~10 dk).
