# Bilgin Ekip — işlem logu (7. tur)

21.12.2026, 06:40–07:40. Bu turda canlıya **hiçbir şey** yazılmadı. Sunucu'daki Depo paketi aynı kaldı (yeniden üretilen paket karşılaştırıldı, içerik aynı).

## Kopya ortamda yapılanlar

1. `sinav.py` incelendi: 8 görev vardı.
2. Yeni dosya `sinav_ek.py`: 16 yeni görev, her biri için hazırlık ve Python denetimi. Hazırlık dosyaları:
   - fatura ve fiyat tahtası resimleri
   - taranmış PDF
   - CSV ve JSON dosyaları
   - git deposu (4 kayıt)
   - Türkçe harfli bozuk program
   - Piper sesli 3 slaytlık video
3. `sinav.py`'ye eklenenler:
   - 16 yeni görev listeye eklendi (toplam 24)
   - «gerekli_py» ve «kosul» denetimi: eksik parça varsa görev «atlandı» sayılıyor
4. Excel denetimi:
   - Formül var ama hesaplanmış değer kaydedilmemişse, kopyası LibreOffice ile hesaplatılıp bakılıyor.
   - LibreOffice yoksa görev «elle bakılacak» sayılıyor.
5. Denetçilerin kendi testi (`denetci_test.py`): her görev için bir doğru, bir yanlış çözüm yazıldı. Sonuç: 32/32. Gerçek seslendirme ve gerçek video üretimi dahil.
6. `ajan.py`'ye «arac_ara» eklendi: gizli kalan hazır araçlar istenince listeye ekleniyor. `_dongu` araç listesini her turda yeniliyor. Test: 4/4.
7. Akış testi tekrar çalıştırıldı:
   - Önce Depo deneme sunucusu kapalıydı (sandbox yeniden başlamıştı); açıldı.
8. Gerçek model (Qwen3-1.7B) ile sınav, 1. deneme:
   - Ayar dosyasına `"dusunme": "off"` yazınca program çöktü. Düzeltildi: tek değer herkese uygulanıyor.
9. Gerçek model ile sınav, 2. deneme (pptx-sunum, git-gecmis). Bulgular:
   - Model `.pptx` dosyasına düz yazı yazdı.
   - Denetçi boş klasörü görüp «doğruladı» dedi.
10. `araclar.py` değişti: `dosya_yaz` artık Word, Excel, PowerPoint, PDF, ZIP, resim ve ses dosyalarına düz yazı yazmıyor; modele doğru yolu söylüyor.
11. Bu sırada bellek doldu (OOM). Araç sınavı aynı anda çalışınca model sunucusu kapandı. Deneme durduruldu, araç sınavı tek başına çalıştırıldı: HATASIZ.
12. Gerçek model ile sınav, 3. deneme (yeni dosya korumasıyla):
    - Koruma çalıştı: «YAPILMADI: sunum.pptx düz yazı dosyası değil…».
    - Ama denetçi yine boş klasörü «doğruladı».
13. `ajan.py`'ye çıktı bekçisi eklendi (`beklenen_ciktilar`, `cikti_var_mi`):
    - İşte adı geçen ve iş başında olmayan dosyalar «istenen çıktı» sayılıyor.
    - Dosya şu yerlerden birinde yoksa denetçinin onayı geçersiz: çalışma klasörü, yazılan dosyalar listesi ya da iş başladıktan sonra değişmiş izinli klasörler (Masaüstü vb.).
14. Akış testi yeniden çalıştırıldı:
    - «komut verildi» testi düştü. Nedeni: test, önceki koşulardan kalan eski işçi kaydını seçiyordu.
    - Test düzeltildi (bu koşunun işçisini seçiyor). Sonuç: 32/32 HATASIZ. Programda değişiklik gerekmedi.
15. Çıktı bekçisi testi (`cikti_bekci_test.py`): 3/3.
16. Gerçek model ile sınav, 4. deneme (pptx-sunum):
    - Model dosyayı yine oluşturamadı.
    - Ekibin kararı artık **danışma**; daha önce «doğrulandı» diyordu.
    - Süre 5 dk 15 sn.
17. Paket yeniden üretildi: `BilginEkip-1.0.0_21-12_0740.zip`. Depo paketi karşılaştırıldı: Sunucu'daki ile içerik aynı.

## Süreler

- Kodlama: yaklaşık 35 dk
- Testler: yaklaşık 30 dk
- Toplam: yaklaşık 65 dk
- Son başarılı tur: denetçi testi (32/32) yaklaşık 3 dk, gerçek model sınav denemesi 5 dk 15 sn
