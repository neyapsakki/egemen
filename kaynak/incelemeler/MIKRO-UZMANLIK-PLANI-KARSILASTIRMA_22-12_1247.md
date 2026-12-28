# Mikro-Uzmanlık planı — bizde ne var, ne eksik?

**22.12.2026 12:47** · Karşılaştırılan: Bilgin Ekip 2.2.2 ve Depo 2.1.0 kodu.
Plan: `kaynak/talimatlar/5-Mikro-Uzmanlik-ve-Harness-Plani_22-12.md`

Yalnız kod okunarak hazırlandı. **Hiçbir şey kodlanmadı.** Plandaki hazır projeler (repo) indirilmedi, denenmedi.
«Var» = kodda var ve deneme ortamında test edildi. Asıl bilgisayarda gerçek işle sınanması daha başlamadı.

---

## Faz 1 — çekirdek

- **Dosyayı satır işaretiyle düzenleme:** YOK
- **Model ayarları, düşünme süresi, hedefi unutmama:** VAR. Eksik: model aynı şeyi tekrar edip durursa içeriğe bakarak kesme (şimdi yalnız süreye bakıp kesiyor)
- **Büyük çıktıyı diske yazma:** KISMEN. Uzun metinler kısaltılıyor; tamamı dosyaya yazılıp yolu verilmiyor
- **Testi gevşeterek geçmeyi yakalama:** VAR
- **Aynı yerde dönüp durmayı fark etme:** VAR (yalnız kaydediyor, durdurmuyor; plan da ilk aşamada böyle istiyor)
- **İşe göre araç açma ve beceri dosyaları:** VAR. Fark: plan 3–4 araç diyor, bizde işe göre 8–13
- **Windows'ta arkada süreç bırakmama:** VAR
- **Ekran kartı bellek sınırı:** VAR. Plan sıkıştırmasız kipte 32–49K diyor; bizde 64K gerçek kartta açıldı, 1,3 GB boş kaldı. Düşürmek için şimdilik neden yok

## Faz 2 — uzmanlıklar

- **Hafıza:** VAR. Eksik: çelişen iki notu yakalama
- **Kod haritası (neyi değiştirirsem ne bozulur):** YOK
- **PDF / Word / Excel okuma ve denetleme:** VAR. Eksik: çok büyük tabloda kesin hesap (DuckDB)
- **Temiz web okuma:** VAR (kendi okuyucumuz). Plandaki araçla karşılaştırılmadı
- **Türkçe ses:** VAR, ekran kartı kullanmıyor
- **Telefona bildirim:** VAR (Depo üzerinden)
- **Video kesme:** ffmpeg kurulu; asistana ayrı araç olarak verilmedi

## Faz 3 — ileri işler

- **Sayfa ve fiyat takibi:** VAR (Depo 2.1; Sunucu'ya daha kurulmadı)
- **Bilgisayar ekranını kullanma:** VAR; 2.2.2 ile açılması bekleniyor
- **Yerel resim üretme (ComfyUI):** YOK
- **Tekrarlayan işten beceri çıkarma:** KISMEN. Hatadan ders çıkarıyor; başarılı işten beceri üretmiyor

---

## Gerçekten eksik kalanlar

1. Satır işaretli düzenleme
2. Büyük çıktının tamamını diske yazma
3. Tekrara giren modeli içerikten yakalayıp kesme
4. Çelişen notları yakalama
5. Kod haritası
6. Büyük tabloda kesin hesap
7. Başarılı işten beceri üretme
8. Video kesme aracı
9. Yerel resim üretme

## Dikkat

- Plan «Faz 1'den doğrudan kodla» diyor. Furkan Bey «yaparız, hatırlat» dedi; «başla» demedi. Bu yüzden başlanmadı.
- Var olan parçaların yerine yeni proje takmak düzen bozabilir. Önce eksikler, sonra ölçerek karşılaştırma önerilir.

## Tamamlananlar
- Plan kaydedildi, yapılacaklar listesine kondu, kodla karşılaştırıldı.

## Açık kalanlar
- Yukarıdaki dokuz eksik.
- Asıl bilgisayarda 2.2.2'nin kurulması ve telefona bağlama.

## Benden beklenen karar
- Sözünü ettiğiniz ikinci dosyayı göndermek. Bu planla birlikte değerlendirilecek, tek liste çıkarılacak, «başla» deyince kodlanacak.
