# Bilgin Ekip 2.0 «yeni motor» + Depo 2.0.1 — Rapor

**Teslim:** 21.12.2026 15:27
**Kurulum kararı:** **Kurulabilir.** Paketler şunlar: `GUNCELLE-2.0.1.cmd` (Sunucu) ve `BilginEkip-2.0.0.zip` (Asıl bilgisayar).

---

## 1. Talep (özet)

- 14:16 — Gemini'nin «Atik ve Sonuç Odaklı» talimatını gönderdiniz. Bürokrasi yok, hızlı ve kaliteli sonuç istediniz.
- 14:17 — Araştırmaya dayanarak bütün yazılımın gerekiyorsa sıfırdan tasarlanmasını istediniz.
- 14:45 — «Güvenliği boşver, etkili, sağlıklı, faydalı olsun. Başla.»

## 2. Ne değişti, size faydası ne

**Asıl bilgisayardaki yapay zekâ ekibi artık tek ve çalışkan bir ajan.**

Eskiden 4 rol vardı ve birbirine iş devrediyordu (yönetici → uzman → denetçi → danışman). Araştırmaya göre bu düzen sonucu kötüleştiriyordu. Yerine hazır, bakımı başkalarınca yapılan bir ajan (OpenCode) geldi.

**«Bitti» sözüne güvenilmiyor; test karar veriyor.**

1. Ajan işi yapar.
2. Zorunlu kontrol turu: isteğin her maddesini kendisi kanıtlar.
3. Ajanın göremediği kesin kontroller çalışır:
   - istenen dosyalar var mı;
   - kod ya da JSON bozuk mu;
   - talimattaki «## Doğrulama» komutları;
   - projedeki testler.
4. Test yoksa ayrı bir inceleme yapılır. Bu inceleme ajanın sözlerine değil, üretilen dosyalara ve gerçekten çalışan komutların çıktısına bakar.

**Geçmezse sırayla şunlar denenir:**
1. Aynı yerde en çok 3 düzeltme.
2. «Derin düşünme» kipinde temiz sayfayla en çok 2 deneme.
3. **Kritik** işaretli işte bağımsız ikinci çözüm; testi geçen seçilir.
4. Son çare Claude / Gemini'ye danışma.

**Sert frenler:**
- Aynı adım 4 kez ya da aynı hata 3 kez tekrarlanırsa o deneme durur.
- İş başına süre sınırı: normal 40 dk, kritik 70 dk.
- Model düşerse bir kez yeniden başlatılır; bu «başarısız» sayılmaz.
- «Durdur» 1 saniyede işler.

**Ajanın elindeki araçlar:** dosya, komut ve internet araçlarının yanında Bilgin'in kendi araçları da var: PDF / Word / Excel okuma, resme bakma, video özeti, seslendirme, web arama, notlarınız, Claude / Gemini'ye sorma.

**Depo (telefon) tarafı:**
- Asistan ekranında yeni **«Kritik»** düğmesi var. Önemli işte iki çözüm dener, daha uzun sürer. Ayarlar → Gizle / Göster'den gizlenebilir.
- Her işin sonunda tek satır görünür: süre · kademe · kaç deneme · test sonucu.

**OLC.cmd (yeni):** Tek gece bırakırsınız. Yeni motorla eski zinciri 8 zor görevde 3'er kez yarıştırır, gizli testle puanlar ve sonunda tek satır karar yazar. Claude / Gemini kotası harcanmaz. Yarıda kalırsa kaldığı yerden devam eder.

## 3. Testler ve somut sonuçlar

Testlerin hepsi sandbox'ta yapıldı. Canlı sisteme dokunulmadı.

- **Motor birim testleri** (sahte ajanla, 11 senaryo): **31/31 geçti.** Kapsanan durumlar:
  - basit iş;
  - test kalır → düzeltme;
  - düşünme kipi;
  - döngü freni;
  - aynı hata freni;
  - bozuk kod;
  - eksik dosya;
  - doğrulama komutu;
  - kritik ikinci aday;
  - model düşmesi;
  - Durdur;
  - süre freni.
- **Gerçek ajan + gerçek küçük model** (Qwen3-1.7B, ekran kartı yok): **7/7 geçti.** En önemli kanıt bu:
  - İlk denemede model **bozuk kod yazıp «çalıştı, çıktı 4» diye yalan söyledi.**
  - Eski düzende bu iş «doğrulandı» geçiyordu; ilk denememde de bağımsız inceleme bunu kaçırdı.
  - Kesin sözdizimi kontrolünü ekledim, ikinci koşu yaptım. Yeni kapı hatayı yakaladı, ajan düzeltti, kod gerçekten çalıştı ve doğru sonucu verdi (5).
  - Süre: 8 dk (CPU'da; sizin RTX'te çok daha hızlı olur).
- **Bilgin araçları ajana bağlandı mı:** evet, «bilgin connected».
- **İşçi + gerçek Depo + yeni motor:** 5/5 geçti. İş alındı, kademe 2'de doğrulandı, «Kritik» ve motor kaydı Depo'ya yazıldı, dosya Depo'ya gitti.
- **Depo eski testleri:** ikisi de hatasız, sunucu günlüğünde hata 0.
  - SQLite kipi: akış, onaysız, ekip API, kritik sütunu.
  - PostgreSQL kipi: aynı testler.
- **Telefon ekranı** (360 px): «Kritik» düğmesi sığıyor, ekran yana taşmıyor.
- **Ölçüm aracı (OLC) duman testi:**
  - 2 görev × 2 tekrar × 2 kol koşuldu, rapor oluştu.
  - Yeniden çalıştırınca kaldığı yerden devam ediyor.

## 4. Düzeltilen sorunlar (test sırasında bulundu)

- Küçük model yalan «bitti» dedi → kesin sözdizimi kontrolü eklendi (yukarıda).
- Ajan uzun süre sessiz kalınca «Durdur» 30 sn gecikiyordu → artık 1 sn.
- PostgreSQL kipinde yeni sütun eklenirken çöküyordu → düzeltildi, iki kipte de geçti.
- «Kritik» işte ilk çözüm testleri geçse bile kayıtta «kademe 4» görünüyordu → düzeltildi.
- Ölçümde iki kol da hiçbir şey çözemezse yanlış «yeni kullanılsın» yazıyordu → artık «model / ayar sorunu olabilir» diyor.

## 5. Yerleştirilen dosyalar

**Sunucu** (doğrulandı, birebir aynı):
- `C:\BilginDepo\guncelleme-2.0.1.zip`
- `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.1.cmd`
- `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.0.cmd`: «eski, 2.0.1'i çalıştırın» uyarısına çevrildi. İsterseniz silin.

**Asıl bilgisayar:**
- `BilginEkip-2.0.0.zip` bu mesajla geliyor. Henüz hiçbir şey kurmadığınız için doğrudan bu sürümü kurun; 1.1.0'a gerek yok.

**GitHub (egemen / sistem):** kod, testler ve bu rapor yüklendi.

**Değişen dosyalar:**
- Bilgin Ekip:
  - yeni: `motor.py`, `bilgin_mcp.py`, `olc.py`, `OLC.cmd`;
  - değişen: `kodcu.py`, `isci.py`, `depo.py`, `ayar.py`, `sinav.py`, `__main__.py`, `OKU-BENI.md`.
- Depo: `ekip.py`, `web.py`, `ayar.py`, `uygulama.js`, `uygulama.html`.

## 6. Doğrulanamayanlar

- Sizin asıl modelinizle (Qwen4-35B, RTX) gerçek koşu yapılmadı; burada ekran kartı yok. Gerçek kazancı **OLC.cmd** ölçecek.
- Windows'ta OpenCode'un Bilgin araçlarını başlatması burada denenemedi (Linux'ta çalıştı). Kurulumdan sonra ilk işte görülür.

## 7. Süreler

- Kodlama: yaklaşık 18 dk.
- Testler: yaklaşık 23 dk.
- Toplam: yaklaşık 41 dk (14:45 → 15:26).

---

## Tamamlananlar

- Yeni motor (tek ajan + test kapısı + kademe merdiveni + frenler).
- Bilgin araçlarının ajana bağlanması.
- «Kritik» düğmesi.
- Ölçüm aracı.
- Depo 2.0.1, Sunucu'ya yerleştirildi.
- Testler, GitHub'a yükleme.

## Açık kalanlar

- Sizin bilgisayarınızda bir gece **OLC.cmd** ölçümü.
- Korgun Ekmek'in GitHub'a konması («sonra koyarız» dediniz).
- **Bilgin Kaydet:** Mozilla hesabı + imzalama sizin bir kezlik işiniz, hâlâ bekliyor.

## Benden beklenen karar

Yok. Sırayla yapmanız gerekenler:

1. Sunucu'da `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.1.cmd` dosyasına çift tıklayın.
2. Asıl bilgisayarda `BilginEkip-2.0.0.zip` dosyasını açıp `KUR.cmd`'ye çift tıklayın.
3. Uygun bir gece Asıl bilgisayarda `OLC.cmd`'ye çift tıklayın. Sabah raporu bana verin.
