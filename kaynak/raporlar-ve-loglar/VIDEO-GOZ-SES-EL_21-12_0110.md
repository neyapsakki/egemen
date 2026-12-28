# Video: «Claude'a göz, ses ve el» — kendi uygulamamızda işe yarar mı?

21.12.2026 01:10

## Videoda ne var

Claude Code'a iki ek takılıyor:

1. **Gemini ekleri (gemini-mcp):**
   - **Göz:** YouTube videosunu izleyip zaman damgalı özet çıkarır.
   - **Çizer:** resim üretir.
   - **Konuşur:** yazıyı sese çevirir (30 farklı ses).
   - Google'dan ücretsiz bir anahtar alınıyor; ama ücretsiz kullanım sınırlı. Resim ve ses üretimi ücretli olabilir.
2. **Playwright (Microsoft):** gerçek bir tarayıcı açar; sayfaya girer, tıklar, form doldurur, ekran görüntüsü alır.
   Ücretsiz, anahtar istemez.

## Kısa cevap

**Evet, faydalanırsınız. Birinin tam karşılığı zaten sizde var.**

- **El (Playwright): zaten var.** Bilgin Ekip'teki «tarayıcı eli» aynı Playwright'tır, aracı (MCP) olmadan doğrudan kullanılır.
  Gerçek tarayıcıda denendi, 10 / 10 geçti: sayfa açma, yazma, tıklama, ekran görüntüsü.
  Sizin için ek güvenlik de var: parola kutusuna yazmaz, «Gönder / Satın al» düğmesine basmadan önce telefona sorar.
- **Göz, ses ve çizim: kendi bilgisayarınızda da yapılabilir, ücretsiz.**
  - **Resme bakıp anlamak:** Qwen4 modelinin «göz» dosyası var (0,9 GB). Eklenirse ekip ekran görüntüsüne,
    fotoğrafa, taranmış belgeye bakıp anlar.
  - **Video izleme:** videonun sesi yazıya çevrilir, belli aralıklarla kareler alınır, model ikisine birlikte bakıp
    özet çıkarır. Bu videoyu az önce tam bu yolla inceledim.
  - **Seslendirme:** yerel Türkçe ses modelleri var (kişisel kullanımda serbest olanlar).
  - **Resim üretme:** RTX 4090'da yerel resim modelleri rahat çalışır.

## Tek istisna: YouTube

YouTube videosunu yerelde «izlemek» için önce indirmek gerekir. Kuralımız gereği YouTube'dan indirme yapmıyoruz.
Gemini ise videoyu Google'ın kendi tarafında izliyor; indirme yok. Bu yüzden **yalnız YouTube özeti için** Gemini'nin
ücretsiz anahtarı mantıklı bir seçenek:

- Danışmandaki gibi **kapalı gelir**. Açarsanız anahtarı Asıl bilgisayardaki ayara siz yapıştırırsınız; ben görmem.
- Yalnız ücretsiz kullanım açılır. Resim ve ses üretimi kapalı kalır, yani para çıkmaz.
- Bilmeniz gereken: Google'ın ücretsiz katmanında gönderilen içerik Google tarafından işlenir.

## Önerim

1. Tarayıcı eli: hiçbir şey yapmanız gerekmiyor.
2. Ekibe **göz** (resim / ekran anlama) ve **video özeti** (sizin bilgisayarınızda, ücretsiz) ekleyeyim.
3. **Seslendirme** ve **resim üretme** ikinci adımda gelsin.
4. **YouTube özeti** için Gemini'yi kapalı bir seçenek olarak koyayım; açıp açmamak sizde.

## Sizden beklenen karar

Hangilerini yapayım?

- 2: göz + video özeti
- 3: seslendirme + resim üretme
- 4: Gemini YouTube seçeneği

«Başla» demeden başlamıyorum.
