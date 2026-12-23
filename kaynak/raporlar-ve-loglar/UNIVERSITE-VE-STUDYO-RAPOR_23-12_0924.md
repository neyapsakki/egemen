# Üniversite ve stüdyo güncellemesi — rapor

**Tarih:** 23.12.2026 · **Sürümler:** Bilgin Ekip 2.5.0, Depo 2.4.0. Telefon uygulaması aynı: Egemen 1.0.7.

**İstek:** Furkan Bey «Kişisel Üniversite ve Mühendislik Stüdyosu» dosyasını verdi: «faydalı olabilecek tüm çıktıları al ve yap», «her noktasından fayda sağla», «tüm katkıları kodla». Dosya, derin araştırmayla madde madde denetlendi; faydalı bulunanlar kodlandı.

**Durum:** Paket hazır ve GitHub'da. Sizin bilgisayarlarınıza henüz kurulmadı.

## Yeni gelenler

**Öğretmen (Depo → Araçlar → Öğren)**
- Cevabı ağzından kaçırmaz. Kaçırıp kaçırmadığına ayrı bir program bakar; kaçırırsa yazıyı size göstermeden düzeltir.
- «Nerede yanıldım?» düğmesi: hangi yanılgıya düştüğünüzü söyler, sonraki soruyu ona göre hazırlar.
- «Hepsini karışık çöz»: bütün derslerin zamanı gelen sorularını karıştırır.
- Ekrandaki soruyu konuşur. Önceden başka soruya geçebiliyordu; hataydı, düzeldi.

**Asistan (Asıl bilgisayar)**
- Uydurma kaynağı yakalar: her makaleyi resmî kayıttan sorar; olmayan ya da geri çekilmiş makale raporda kalamaz.
- Sayfaya saklanmış görünmez talimatları siler.
- İşe uygun az sayıda araçla başlar; daha az şaşırır.
- Model ekran kartından taşıp yavaşlarsa kendini tazeler.

**Üretim stüdyosu (12 alan oldu)**
- Windows programı: pencereli .exe yapar, dener.
- İnternetsiz Türkçe Vikipedi: 1.036.886 kayıt, bilgisayarınızda.
- Makine parçasında dayanım: üç ayrı incelikte hesaplar, sonuç oturmadıysa söyler.
- Oyunun ve Android uygulamasının kurallarını da dener.
- Kullanılan hazır parçalarda bilinen güvenlik açığını arar.

**Fırın**
- Reçete ve maliyet: yüzde, 1.000 ekmek için malzeme, tane maliyeti, su sıcaklığı. Tuzun on kat yazılmasını yakalar.
- Sıcaklık kaydı: soğuk oda ya da mayalama dolabı için. Sınır aşılınca telefona haber gelir. Küçük bir kart (ESP32) ve ölçüm ucu gerekir. Kapalı gelir: Ayarlar → Egemen özellikleri.

## Alınmayanlar ve nedeni

- **İkinci ve üçüncü model, tıp modeli, ispat modeli:** kartta aynı anda sığmıyor; daha iyi olduklarına kanıt bulunamadı.
- **llama-swap / Router Mode:** tek model varken işe yaramıyor.
- **Genç MCP depoları:** bakımı belirsiz. Araçlar doğrudan çağrılıyor.
- **Lean, Renode, FreeCAD, CalculiX, Blender, Flutter:** bugünkü işlerinizde karşılığı yok. İhtiyaç doğunca eklenir.
- **Opengrep, Trivy, Nuclei, Ghidra:** Semgrep, Bandit ve pip-audit aynı işi görüyor; ağ tarama ve program sökme sizin işinizde yok.

Dosyadaki beş sorunun cevabı: `arastirmalar/Plan-7-Arastirma-Ozeti_23-12.md`. Kararlar: K34, K35, K36.

## Denenenler

- **Gerçek Windows'ta** (GitHub'ın temiz bilgisayarı): 12 alanın hepsi kuruldu ve denendi; Windows programı açıldı; sıcaklık ölçerinin programı derlendi.
- **Depo 2.4 gerçek Windows'ta:** kuruldu, notları koruyarak kendini telefondan yükseltti.
- **Sıcaklık kaydı:** 50 kişi aynı anda, 200 ölçüm, hata yok. 43.200 ölçümlük bir ay 0,26 saniyede açıldı.
- **Güncelleme benzetimi:** 300 not aynen duruyor. Bozuk sürüm gelirse eskisi geri dönüyor.
- **Dokuz kabiliyet (Anayasa):** dokuzu da yerinde.

## Henüz denenmeyenler

- Öğretmenin anlatımı gerçek yerel modelle (deneme modeliyle denendi).
- Kart bekçisi ve hız ölçümü Asıl'ın ekran kartında (kurulum sırasında ölçülecek).
- Gerçek sıcaklık ölçeri.
- Gerçek iPhone ve Android yedeği; ekran yardımcısı sizin telefonunuzda.

## Tamamlananlar

Kod, testler, paket, belgeler.

## Açık kalanlar

- Kurulum (aşağıda).
- Mikro-Uzmanlık planı ile 2. ve 3. Dalga: kodları bitti; kalan, Asıl'da gerçek işlerle ölçmek.
- Tablette Moonlight.

## Sizden beklenen

1. **Sunucu:** yeni paketteki `EGEMEN-KUR.cmd`'ye çift tıklayın.
2. **Asıl:** `E:\EgemenAI-kaynak\EGEMEN-KURULUM` içinde aynı dosya. Pencere açık kalsın; indirmeler 2-4 saat sürebilir, asistan bu sırada kullanılır.
3. **Bağlama:** telefonda Depo → Asistan → ⋯ → «Asıl bilgisayarı bağla». Kodu `E:\BilginEkip\BAGLA.cmd`'ye yazın.
4. **Telefon:** Egemen 1.0.7 → Ayarlar → Ekran yardımcısı → Kur.
5. **iPhone yedeği:** Sunucu'ya kabloyla takın → Depo → Araçlar → Telefonu yedekle. Sayılar görünmeden eski telefonu silmeyin.

Bekleyen karar yok.
