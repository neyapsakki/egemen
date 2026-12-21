# Mimari Anayasa — Değerlendirme ve Sorular

**Tarih:** 21.12.2026, 11:40
**Kaynak:** «Claude İçin Mimari Anayasa ve Geliştirme Talimatı (JARVIS / DEPO)» (11:27'de gönderildi)
**Durum:** Hiçbir şey kodlanmadı, hiçbir yere kurulmadı. Bu belge yalnız inceleme ve sorudur.
**Paralel iş:** Telefon JARVIS'i için başlattığım derin araştırma hâlâ sürüyor. Sonucu gelince bu belgedeki kararlarla birleştireceğim.

---

## 1. Kısa özet (sade dille)

- Belgenin büyük kısmı zaten yaptığımız yönde. Doğru ve faydalı buluyorum.
- **6 madde** şu anki düzenle çakışıyor ya da önceki bir kararınızı değiştiriyor. Bunlarda sizin kararınız gerekiyor (Bölüm 3).
- Belgedeki bazı model / araç adlarını henüz doğrulayamadım (Bölüm 4). Doğrulamadan kurmayacağım.

---

## 2. Zaten uyumlu olanlar (değişiklik gerekmez)

- **Ayrı modül kuralı:** Bilgin Ekip işçisi Depo'dan ayrı çalışıyor, kendi Python ortamı var. MCP araçları, OpenCode ve FreeLLMAPI ayrı servis. Hepsi tek komutla sökülebilir.
- **Açık port yok:** Asıl bilgisayardaki işçi işleri Depo'dan kendisi çekiyor. Dışarıdan ona bağlanılmıyor.
- **«Bitti» yalanı yok:** Denetçi + çıktı bekçisi var; boş klasöre «bitti» diyemiyor. Belgedeki «test çıkış kodu 0 değilse bitmedi» kuralını buna eklerim (Ruff, Pytest).
- **Kodlama ajanı:** OpenCode zaten birincil.
- **Telefonda küçük model:** Telefondaki küçük model yalnız alarm / not / hatırlatıcı gibi işleri yapar, zor soruyu kuyruğa alır. Benim önerimle aynı.
- **Lisans:** Kişisel / hobi kullanım olduğunu 20.12'de söylemiştiniz. Ticari lisans yüzünden hiçbir aracı elemiyorum. Lisansı yalnız bilgi olarak yazıyorum.

---

## 3. Kararınız gereken 6 madde

### Soru 1 — Veritabanı: SQLite kalsın mı, PostgreSQL'e mi geçilsin?

Belge, Sunucu'daki Depo için PostgreSQL istiyor. Depo bugün SQLite kullanıyor. Notlarınız, dosya kayıtlarınız ve asistan işleri onun içinde.

- **Seçenek A (önerim):** SQLite kalsın.
  - Belgedeki «tek olay günlüğü» (events) tablosu SQLite'a eklenir.
  - Veri taşıma yok, kayıp riski yok. Bugünkü 3 kişilik kullanım için yeterli.
- **Seçenek B:** PostgreSQL'e geçilsin.
  - Sunucu'ya yeni bir veritabanı servisi kurulur ve bütün Depo verisi taşınır.
  - Taşıma ve test birkaç saat sürer. Taşıma sırasında veri riski vardır, geri dönüş yedeği şarttır.
  - Faydası: çok büyüyünce daha güçlü, EgemenAI ile aynı tür veritabanı.

**Sorum:** A mı, B mi?

### Soru 2 — Gizlilik: varsayılan «tamamen yerel» olsun mu?

- **Bugünkü düzen:** Kişisel bilgi (IBAN, TC, telefon, e-posta, parola, kart) içermeyen işler ücretsiz bulut havuzuna (FreeLLMAPI) gidebiliyor.
- **Belgenin istediği:** Her şey varsayılan olarak yerelde kalsın. Bulut yalnız «Dış araştırma / genel bilgi» diye işaretlenen, kişisel bağlam eklenmemiş çıplak sorulara gitsin.
- **Önerim:** Belgenin dediği olsun. Daha güvenli.
- **Bir sonucu var:** Asıl bilgisayar 7/24 açık değil (14.12 kararınız). O kapalıyken telefondan gelen kişisel istekler kuyruğa alınır. Bilgisayar açılınca (ya da Wake-on-LAN ile uyandırılınca) yapılır.

**Sorum:** Belgedeki gibi «varsayılan yerel» olsun mu?

### Soru 3 — Ağ: Tailscale eklensin mi?

Belge, telefon ↔ Sunucu ↔ Asıl bilgisayar arasında Tailscale (özel ağ) istiyor. Bugün Cloudflare tüneli var. 08.12'de Cloudflare Zero Trust'ı «olmuyor» diye iptal etmiştiniz.

- **Seçenek A (önerim):** Cloudflare tüneli kalsın.
  - Depo'ya her cihaza özel, istenince iptal edilebilen bir anahtar eklenir. Telefon uygulaması bu anahtarla girer.
  - Yeni program yok, yeni bakım yok.
- **Seçenek B:** Tailscale da kurulsun.
  - Üç cihaza Tailscale uygulaması kurulur ve bir kez hesapla giriş yapılır.
  - Faydası: cihazlar birbirini doğrudan, internete açılmadan görür.
  - Bedeli: bir program daha ve bir hesap daha. Ara sıra yeniden giriş isteyebilir.

**Sorum:** A mı, B mi?

### Soru 4 — Telefondan gelen komutlarda onay

- 08:23'te «hiçbir işte onay istemesin» dediniz. Asıl bilgisayarda onaysız mod açık; yalnız ödeme / satın alma soruyor.
- Belge ise şunu istiyor: telefondan serbest sesle verilen ve bir şeyi değiştiren / silen komut, yapılmadan önce telefona **çift dokunuşlu onay kartı** düşürsün (irsaliyedeki «emin misiniz?» düzeni).
- **Önerim:** İkisini birleştirelim.
  - Hızlı düğmeler (Kod, Belge, Seslendirme, Görsel, PC Uyandır) onaysız çalışsın.
  - Serbest sesli komut bir şey silecek ya da değiştirecekse çift dokunuşla onay istesin. Ses yanlış anlaşılabildiği için bu önemli («Firefox» → «Firebox» örneği).

**Sorum:** Böyle olsun mu?

### Soru 5 — Gece eğitimi (kendi kendini geliştiren küçük uzmanlar)

- Belge 4 küçük uzman model istiyor: Türkçe niyet çevirici, gizlilik hakemi, ses düzeltici, kod uzmanı. Bunlar gece Asıl bilgisayarda eğitilecek.
- Bunun için Asıl bilgisayarın gece açık olması (ya da Wake-on-LAN ile uyanması) gerekir. Wake-on-LAN, BIOS'ta bir ayar ister; o ayarı bir kez sizin yapmanız gerekebilir.
- Belgenin kendi sırasında bu son aşama (Faz 3).
- **Önerim:**
  - Önce veri toplama altyapısını kuralım. Sesli komut düzeltmeleriniz ve yanlış yönlenen işler kaydedilmeye başlasın.
  - Eğitim, yeterli veri birikince (birkaç hafta) başlasın.
  - Boş veriyle eğitim fayda getirmez.

**Sorum:** Böyle mi olsun, yoksa eğitim altyapısı da hemen kurulsun mu?

### Soru 6 — «Tek seferde kurulum» ile «faz sırası»

- Siz «her şeyi tek seferde, adım adım yapma» dediniz. Belge ise Faz 0 → 1 → 2 → 3 sırası istiyor.
- **Önerim:** Tek kurulum paketi olsun. İçinde fazlar kendiliğinden sırayla kurulur ve her faz kendi testinden geçmeden sonrakine geçilmez. Siz yalnız bir kez çift tıklarsınız; kırmızı çıkan olursa paket durur ve nedenini yazar.

**Sorum:** Böyle olsun mu?

---

## 4. Henüz doğrulayamadığım adlar (kurmadan önce kontrol edeceğim)

Bu adlar belgede geçiyor. Gerçekten var olduklarını, Türkçe desteklerini ve Windows / Android'de çalıştıklarını doğrulamadan kullanmayacağım:

- **Konuşma → yazı:** `whisper-large-v3-turbo-turkish`, `nemotron-3.5-asr-streaming`, `qitv-asr-tr-conformer`
- **Yazı → ses:** `VoxCPM2`, `Trendyol-TTS`, `Supertonic` (Türkçe)

Bunların yerine geçebilecek, doğrulanmış seçenekler de var:
- Konuşma → yazı: Asıl bilgisayarda faster-whisper; telefonda whisper.rn.
- Yazı → ses: Piper Türkçe sesleri (fahrettin, dfki, fettah).

---

## 5. Ne olacak (siz cevap verince)

1. Derin araştırma sonucu ile bu belgeyi birleştiririm.
2. Seçtiklerinize göre tek paket hazırlarım:
   - telefon uygulaması (APK),
   - Sunucu'daki Depo güncellemesi,
   - Asıl bilgisayardaki işçi güncellemesi.
3. Paketi test eder, rapor + işlem logu ile teslim ederim.

**Kolay cevap:** «Hepsi önerine göre» yazarsanız 6 sorunun hepsinde önerdiğim seçenekle ilerlerim.

---

## Tamamlananlar

- Anayasa belgesi okundu; mevcut sistemle karşılaştırıldı.
- Son iki video incelendi (yazıya döküldü, kareleri bakıldı).
- Telefon JARVIS'i için derin araştırma başlatıldı.

## Açık kalanlar

- Derin araştırma sonucu bekleniyor.
- Telefon uygulaması, Sunucu ve Asıl bilgisayar paketi henüz yapılmadı (kararlarınızı bekliyor).
- Depo 1.9.0 Sunucu'ya henüz kurulmadı.
- **Bilgin Kaydet** (Firefox eklentisi): Mozilla hesabı ve imzalama sizi bekliyor. Unutmayın.

## Benden beklenen karar

- Soru 1–6'ya cevap (ya da «hepsi önerine göre»).
