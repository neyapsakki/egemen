# 4 · Kaynaklar ve incelemeler — dizin

Her kaynağın yanında: kim yazdı, ne anlatıyor, ondan ne alındı / ne alınmadı.

> **Not:** Kaynaklardaki bilgiler o günün bilgisidir. Bazı rakamlar (model hızı, başarı oranı) topluluk ölçümleri ya da yapay zekâ araştırmalarıdır; gerçek donanımda henüz doğrulanmadı.

---

## A. Furkan Bey'in Gemini ile hazırlayıp verdiği talimatlar (`talimatlar/`)

**1-Mimari-Anayasa-ve-Gelistirme-Talimati (21.12)**
- **Ne anlatıyor:** Üç katmanlı ekosistemin (telefon + Sunucu + Asıl) anayasası ve Claude'un çalışma kuralları. «Karmaşık olur, yapmayalım» refleksiyle vizyonu budama, kaliteli açık kaynak araçları ekle.
- **Ne alındı:** Katmanlar, kırmızı çizgiler, sırların yerelde kalması.
- **Değerlendirme:** `incelemeler/ANAYASA-DEGERLENDIRME_21-12_1140.md`

**2-Atik-ve-Sonuc-Odakli-Uygulama-Talimati (21.12)**
- **Ne anlatıyor:** Bürokrasi yok; haftalarca ölçüm ve rapor yok; sade, hızlı, ölçülebilir biçimde daha iyi.
- **Ne alındı:** Bilgin Ekip 2.0'ın sadeliği, kısa raporlar.

**3-Coklu-Ajan-ve-Yarismaci-Yontem-Blogu (21.12)**
- **Ne anlatıyor:** Tek ajana mahkûm olmamak; birden çok ajanın yarışarak çözmesi.
- **Ne alındı:** Yalnız kritik işte «ikinci aday» (K11).
- **Ne alınmadı:** Her işte çoklu ajan; GPU ve süre maliyeti yüksek bulundu. Tartışmaya açık.

**4-Gemini-Sentez-Optimizasyon-ve-Yama-Talimati (21.12)**
- **Ne anlatıyor:** Gemini ve ChatGPT derin araştırmalarının mevcut koda göre birleştirilmiş 5 yaması.
- **Ne alındı:** Değerlendirmede tek tek tartıldı (K12).

**7-Kisisel-Universite-ve-Muhendislik-Studyosu-Plani (23.12)**
- **Ne anlatıyor:** Öğretmen, matematik / fen, uygulama, donanım, güvenlik ve çekirdek için altı paket; açık riskler ve sekiz tuzak.
- **Ne alındı:** K34, K35. **Ne alınmadı:** K36. Beş sorusunun cevabı `arastirmalar/Plan-7-Arastirma-Ozeti_23-12.md`.

---

## B. Araştırmalar (`arastirmalar/`)

**Gemini-1 · Yerel Süper-Asistan ve Açık Kaynak Ekosistem Planı (20.12)**
- Furkan Bey'in vizyonu ve Gemini'nin cevabı, derin araştırma komutu.

**Gemini-2 · Yerel Süper-Asistan Mimarisi derin araştırması (20.12, HTML)**
- Ayrıntılı mimari raporu. Claude'un incelemesi: `incelemeler/SUPER-ASISTAN-RAPORU-INCELEME_20-12_2125.md`.

**Arastirma-Komutu-1 · Çaba kalibrasyonu (21.12)**
- Furkan Bey'in yazdığı komut: modelin ne kolaya kaçması ne gereksiz uzun düşünmesi, hedeften sapmaması.

**Arastirma-Komutu-2 · Enerji, süre, kalite ve hedef kilidi (21.12)**
- Kodlanmış gerçek sisteme göre derin teknik araştırma komutu.

**ChatGPT derin teknik araştırması (21.12)**
- **Ne anlatıyor:** «Doğrulanmış iş başına enerji, süre ve hedefe bağlılık.» İlk canlı yapılandırma adayı, ölçüm planı.
- **Ne alındı:** K12'deki maddeler.
- **Değerlendirme:** `incelemeler/CHATGPT-INCELEMESI-DEGERLENDIRME_21-12_1905.md`

**Gemini-3 · Yerel Ajan Sistem Optimizasyonu derin araştırması (21.12, HTML)**
- Aynı komuta Gemini'nin cevabı. İki rapor karşılaştırıldı; çelişen noktalar ölçüme bırakıldı.

---

## C. Claude'un değerlendirmeleri ve tasarımları (`incelemeler/`)

- **SUPER-ASISTAN-RAPORU-INCELEME (20.12)** — Gemini raporunun incelemesi; kalite çıtasına dürüst cevap.
- **ANAYASA-DEGERLENDIRME (21.12)** — Mimari anayasanın değerlendirmesi.
- **MEVCUT-SISTEM-TEKNIK-OZET (21.12 18:25)** — Kod okunarak çıkarılan teknik özet; araştırma komutuna esas oldu.
- **CHATGPT-INCELEMESI-DEGERLENDIRME (21.12 19:05)** — Opus'un iki derin araştırmayı karşılaştırması.
- **FABLE-DEGERLENDIRME-2.1 (21.12 19:13)** — Fable'ın kodu ve tasarımı incelemesi (S1–S7, D1–D8).
- **BILGIN-EKIP-2.1-TASARIM (21.12 19:30)** — 2.1 tasarımı.
- **OPUS-KODLAMA-TALIMATI-2.1 (21.12 19:36)** — Fable'ın Opus'a yazdığı kodlama talimatı; 2.1 bu talimata göre yazıldı.
- **BILGIN-KAYDET-ARASTIRMA-SONUCU (20.12)** — Firefox eklentisinin yol seçimi.

---

## D. Raporlar ve işlem logları (`raporlar-ve-loglar/`)

Dosya adındaki tarih ve saat teslim anıdır. Her rapor «Tamamlananlar / Açık kalanlar / Benden beklenen karar» ile biter; her raporun yanında aynı saatli bir işlem logu vardır.

**Sıralı ana teslimler:**
1. `HEDEFLER-VE-AMACLAR_20-12_*` — hedeflerin dört sürümü
2. `YONETICI-VE-UZMANLAR-DUZENI_20-12_2245`, `DANISMA-DONGUSU_20-12_2255`
3. `KARARLAR-ve-2-SORU_21-12_1150`
4. `EGEMEN-RAPOR_21-12_1400` + işlem logu — Depo 2.0 + Egemen APK
5. `BILGIN-EKIP-RAPOR_21-12_*` — 1.x sürümleri (gece boyunca)
6. `MOTOR-2.0-RAPOR_21-12_1527` + işlem logu — Bilgin Ekip 2.0
7. `BILGIN-EKIP-2.1-RAPOR_21-12_2055` + işlem logu — Bilgin Ekip 2.1 + Depo 2.0.2
8. Sunucu Apollo raporu ve işlem logu (21.12 22:30) — yalnız Asıl bilgisayarda: `kaynak/yerel-ozel/guvenlik-ayrintilari/`
9. `EGEMENAI-KALDIRMA-SORULAR_21-12_2250`
10. `EGEMEN-VIDEO-KARSILASTIRMA_22-12_0040`, `EGEMEN-EKRANI-GORME_22-12_0105`

**Fikir ve soru belgeleri (20–21.12):** neden Asıl bilgisayar, kod yazma yerelde, fizibilite, token kullanımı, Claude Code / beceri (skill) notları, Hermes ve onaysız kip, el-kol (ekranı kullanma) planı ve diğerleri.

---

## E. Kod

- Bütün kod bu deponun kendisidir (bkz. `02-MIMARI.md` → «Kod nerede»).
- Commit geçmişi: `git log` ya da GitHub'daki «Commits» sayfası. Her commit mesajı neyin neden değiştiğini kısaca söyler.

---

## F. Yalnız Asıl bilgisayarda duranlar (GitHub'da yok)

`E:\EgemenAI-kaynak\kaynak\yerel-ozel\` klasöründe:
- Korgun Ekmek'in sürüm raporları ve istek notları (müşteri adları geçtiği için).
- Claude'un hafıza notlarının kopyası (Furkan Bey'in bütün istekleri tarih tarih; iletişim bilgileri ve iç ağ adresleri geçtiği için).
- Bu dosyalar yalnız bu bilgisayarda durur; ESITLE.cmd onları GitHub'a göndermez.
