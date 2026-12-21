# Bilgin Ekip — 6. tur raporu (platform: beceriler, hazır araçlar, kod ajanı, göz/kulak)

Teslim: 21.12.2026 06:10 · Hazırlayan: Claude · Önceki raporlar: BILGIN-EKIP-RAPOR_21-12_0055 … _0120

## Kısa özet (önce bunu okuyun)

- **Ne istendi (21.12 01:18–01:40):** Videoyu Claude gibi incelesin (görüntü + ses + ekrandaki yazılar), hiçbir yer atlanmasın. Claude'un kullandığı
  beceriler (skill), GitHub'daki hazır araçlar ve komutlarla gelen yetenekler de sisteme girsin: sadece bir yapay zekâ değil, «platform» olsun.
  Önce araştırılsın, sonra gerçek verilerle defalarca denensin.
- **Ne yapıldı:** Araştırma bitti. Sonra 4 yeni parça yazıldı ve hepsi denendi:
  1. **Beceriler**: açık standart; Word, Excel, PowerPoint, PDF ve 4 beceri daha
  2. **Hazır araçlar (MCP)**: git ve web getir
  3. **Kod ajanı (OpenCode)**
  4. **Göz/kulak iyileştirmesi**: yazı okuyucu (OCR), sahne bulma, uzun video
- **Sonuç:** Bütün testler hatasız geçti. Tek bir test düştü, o da çok küçük deneme modelinin kalitesi yüzünden (ayrıntısı aşağıda).
  Gerçek bilgisayarda büyük model (Qwen4-35B, RTX 4090) çalışacak.
- **Canlıya hiçbir şey kurulmadı.** Sunucu'daki `guncelleme-1.9.0.zip` yalnız yenisiyle değiştirildi (kurulmadı). Kurulum düğmesine siz basacaksınız.

**Kurulum kararı:** Kurulabilir: `C:\BilginDepo\GUNCELLE-1.9.0.cmd` (Depo 1.9.0) ve Asıl bilgisayarda `BilginEkip-1.0.0_21-12_0610.zip` → `KUR.cmd`

---

## 1. Araştırmanın sonucu (sade)

- **Beceri (skill)** artık herkese açık bir standart. Bir beceri bir klasördür, içinde `SKILL.md` dosyası durur. Aynı klasörü Claude,
  OpenCode, Codex gibi başka araçlar da okuyabilir.
- **Anthropic'in belge becerileri** (Word, Excel, PowerPoint, PDF) Kasım 2026'dan beri **Apache-2.0** lisanslı. Yani ücretsiz ve
  kişisel kullanıma serbest. Bunları aldım ve sürümlerini sabitledim (commit `c82f95bc…`, 04.12.2026).
- **MCP**, başkalarının yazdığı araçları sisteme takmanın standart yoludur. Yerel model aynı anda 10–15'ten fazla araç görünce yanlış araç seçiyor.
  Bu yüzden her uzmana yalnız kendi araçları veriliyor; en çok 10 tane.
- **Kod işlerinde** en iyi sonucu «tek güçlü kod ajanı + test eden denetçi» düzeni veriyor. Bizim yapı zaten bu düzende. Kod ajanı olarak OpenCode seçildi:
  açık kaynak (MIT), aynı yerel modeli kullanıyor, internete para ödemiyor.
- **Güvenlik:** topluluk becerilerinin yaklaşık üçte birinde açık, %13'ünde kritik sorun bulunmuş. Bu yüzden her beceri kurulmadan önce lisans
  ve güvenlik taramasından geçiyor ve sürümü kilitleniyor.

## 2. Yapılanlar (Asıl bilgisayar programı — Bilgin Ekip 1.0.0)

### 2.1 Beceriler (yeni)
- `beceri.py` yeniden yazıldı. Becerilerin önce yalnız adı ve kısa açıklaması modele gider. Model işe uyan beceriyi «beceri_ac» ile açar,
  tam talimatı o zaman okur. Böylece bağlam dolmuyor.
- Açılan beceri, uzun işlerde bağlam sıkıştırılırken silinmez.
- Telefondan `/xlsx …` gibi yazarsanız o beceri baştan açılır.
- Öğrenilen beceriler (talimatla başarılan işler) de artık aynı standartta saklanıyor. Eski tek dosyalık beceriler okunmaya devam ediyor.
- **Bilgin Pazar** (`pazar.py`) beceri kurar, günceller, kaldırır ve denetler.
  - Her beceri kurulmadan önce iki şey denetlenir: lisansı ve tehlikeli içerik. Tehlikeli içerik: internetten indirip çalıştırma, gizlenmiş
    komut, toplu silme, kayıt defteri, gizli dosyalar, talimat ele geçirme, uzak kabuk, bilinmeyen sunucuya veri yollama.
  - Güvenilmeyen kaynaktan kurmak için **KABUL** yazmanız gerekir. Tescilli lisanslı beceri kurulmaz.
  - Her becerinin kaynağı, commit'i ve her dosyasının SHA-256 özeti `beceriler\beceriler.lock`'a yazılır. Sonradan değişen dosya
    **BECERILER.cmd**'de görünür.
  - Kaldırılan ya da yeniden kurulan beceri silinmez, çöpe taşınır.
- Kurulu gelen 8 beceri:
  - docx (Word), pdf, pptx (PowerPoint), xlsx (Excel)
  - skill-creator (beceri üretici), mcp-builder (MCP üretici)
  - webapp-testing (web uygulaması testi), frontend-design (ön yüz tasarımı)
  - Hepsi Apache-2.0. Taramada bulgu çıkmadı (bir yanlış alarm vardı, düzeltildi; aşağıda).

### 2.2 Hazır araçlar — MCP (yeni)
- `mcp_kopru.py` resmî Python SDK'sıyla çalışıyor. Her araç sunucusu kendi ayrı Python ortamında, sürümü sabit kurulu. Böylece birbirlerini
  ve asistanı bozmuyorlar.
- Açık gelenler:
  - **git**: kod uzmanına verilir. Kayıt, dal değiştirme, geri alma gibi işlemler telefondan onay ister.
  - **web getir**: araştırma uzmanına verilir. Sayfayı temiz metin olarak getirir.
- Kurulu ama **kapalı** gelen: **Windows masaüstü** (program aç, tıkla, yaz). İki nedeni var:
  - Asistan oturum açılmadan çalışıyor, o yüzden masaüstünü göremez.
  - Bu araç Python 3.14 istiyor.
  - Bu araç varsayılan olarak kullanım verisi gönderiyor; bizde bu kapatıldı.
- Bir araç sunucusu çökerse kendiliğinden yeniden bağlanır. Açılamazsa iş durmaz, «şu an kullanılamıyor» der.

### 2.3 Kod ajanı — OpenCode 1.19.6 (yeni)
- **Kurulum:** Node.js gerekmiyor. Kurulumda npm deposundaki hazır Windows dosyası indirilir ve **SHA-512 imzası doğrulanır**.
  Kendiliğinden güncelleme kapalı.
- **Nasıl çalışır:** Kod uzmanı büyük kodlama işini «kod_ajani» aracıyla OpenCode'a verir. Sonucu kendisi test eder, ardından denetçi bir kez daha doğrular.
- **Güvenlik:**
  - İndirilen bir projenin içindeki OpenCode ayarları **okunmaz**. Denemede kötü niyetli bir ayar dosyası koydum; okunmadı.
  - Yalnız işin klasöründe çalışır. Biçimlendirme, kayıt defteri, kapatma, toplu silme, `git push` gibi komutlar **kesin yasak**.
- **Bulunan ve giderilen sorun:** OpenCode, model sunucusuna «içeriği boş» bir mesaj yolluyordu; Qwen'in sohbet şablonu bunu
  kaldıramayıp 500 hatası verdi ve ajan ikinci adımda durdu. Araya, yalnız bu bilgisayarın içinden erişilen (127.0.0.1) küçük bir
  **aktarıcı** koydum. Aktarıcı mesajı düzeltiyor, yalnız kod ajanı çalışırken açık oluyor, iş bitince kapanıyor.
  Yeniden denendi: 500 hatası yok, ajan işi bitirdi.

### 2.4 Göz / kulak iyileştirmeleri
- **Yazı okuyucu (OCR, RapidOCR, Apache-2.0):** resimlerdeki, video karelerindeki ve taranmış PDF sayfalarındaki yazıları **harfi harfine** okur.
  - Türkçe harfleri tanıyor; denemede «ŞEKERLİ ÇÖREK», «Günlük üretim: 450 ekmek» okundu.
  - Görme modeli yazıları bazen uyduruyordu. Artık yazılar OCR'dan alınıyor, model yalnız «ne görünüyor» kısmını anlatıyor.
  - Görme modeli yokken de yazılar okunuyor.
- **Sahne / slayt bulma yeniden yazıldı.** Eski yöntem renkli düz slaytlarda değişimi kaçırıyordu (0 buluyordu). Yeni yöntem iki değişimi
  de buldu (5,5 sn ve 10,5 sn).
- **Görüntü notlarına artık ses karıştırılmıyor.** Önceki denemede model konuşmayı «ekranda yazıyor» diye aktarmıştı. Şimdi görüntü ve ses ayrı
  ayrı çıkarılıyor, özet adımında zamanlarına göre birleştiriliyor.
- **Uzun videolar** (örneğin 2 saat) 20–30 dakikalık parçalar hâlinde özetleniyor, sonra birleştiriliyor. Hiçbir bölüm atlanmıyor; eskiden döküm 60.000
  karakterde kesiliyordu.
- **Aynı videoya ikinci soru** sorulunca ses yeniden dinlenmiyor; önceki döküm anında kullanılıyor.
- **Taranmış fatura / belge** (resim ya da taranmış PDF) «dosya_oku» ile doğrudan yazıya çevriliyor.

### 2.5 Kurulum (KUR.cmd) ve düğmeler
- KUR'a yeni adım eklendi: kod ajanı, hazır araçlar ve beceriler bir kez kuruluyor. Yeniden çalıştırmak zararsız; kurulu olanı atlıyor ve
  sizin açıp kapattığınız ayarları koruyor.
- KUR'a yeni soru eklendi: «Belge araçları (LibreOffice, Pandoc, Node.js; ~1 GB) kurulsun mu?» Bunlar Word/PowerPoint becerileri için gerekli.
  Kurulum `winget` ile yapılıyor; **paket sözleşmelerini kurulum sizin adınıza kabul eder**.
- Yeni düğme **BECERILER.cmd**: kurulu becerileri listeler, değişmiş/bozulmuş beceri olup olmadığını denetler, hazır araçların durumunu gösterir.
- `DURUM.cmd` artık kod ajanını, hazır araçları ve beceri sayısını da gösteriyor.
- `OKU-BENI.md`'ye «Göz, kulak, ses» ve «Beceriler ve hazır araçlar» bölümleri eklendi.

### 2.6 Depo 1.9.0 (Sunucu)
- Bu turda Depo'da yeni kod yok. Önceki turda yapılan **dosya ekleme (📎)** ve **medya** değişiklikleri pakete girdi.
- Sunucu'daki `C:\BilginDepo\guncelleme-1.9.0.zip` yenisiyle değiştirildi (328.087 bayt). Geri okunup karşılaştırıldı: **AYNI**.
- Henüz **kurulmadı**.

## 3. Testler (somut sonuçlar)

- **26/26 ✔** — Beceri çekirdeği + Pazar (lisans, tarama, kilit, zip dışına yazma, değişiklik yakalama)
- **15/15 ✔ (3 kez üst üste)** — MCP köprüsü (deneme sunucusu: onay, red, gizli temizleme, çökme sonrası yeniden bağlanma)
- **5/5 ✔** — Gerçek git + web getir sunucuları (gerçek depoda durum/fark; onaysız kayıt yapılmadı)
- **14/14 ✔** — Platform kurulumu (gerçek OpenCode indirme + imza, gerçek PyPI, 8 beceri, ayar koruma)
- **5/5 ✔** — Aktarıcı (null düzeltme, akış, kapanma)
- **6/7 — aşağıda** — Gerçek OpenCode + gerçek yerel model (Qwen3-1.7B)
- **4/4 ✔** — OCR (fatura resmi, satır sırası, taranmış PDF, göz yokken)
- **✔** — Uzun video parça parça özet (2 saat, sahte model)
- **aşağıda** — Video uçtan uca (Piper sesli 3 slaytlık video, Qwen2.5-VL-3B)
- **32/32 ✔** — Akış testi (işçi + gerçek Depo + sahte model)
- **HATASIZ ✔** — Depo ekip API (ek dosyalar dahil)
- **HATASIZ ✔** — Eklenti API
- **HATASIZ ✔** — Araç sınavı (27) · Tarayıcı (10)

**Düşen test (dürüstçe):** Küçük deneme modeli (1,7 milyar parametre) `topla.py` dosyasını yazdı ama bir parantezi kapatmayı unuttu.
Üstelik «çıktı 5» diye kendini doğruladı, oysa hiç çalıştırmamıştı. Bu bir platform hatası değil, modelin kalitesi. Tam da bu yüzden kod uzmanı
ve denetçi, kod ajanının işini **kendileri çalıştırıp test ediyor**; kanıt yoksa «doğrulandı» denmiyor. Gerçek bilgisayardaki model bu küçük modelden
kat kat güçlü.

**Video testi (gerçek, 3 slaytlık, Türkçe sesli video):** 10/10 ✔.
- Konuşma zaman damgalı yazıya çevrildi.
- 2 slayt değişimi bulundu.
- OCR üç slaydın yazısını da harfi harfine okudu: «FLOUR 50 BAGS», «OVEN AT 6 AM», «SALES UP 20%».
- Önceki denemedeki uydurma görüntü notu («mutfak, pide») bu kez yok.

**Süreler:** kodlama ~50 dk, testler ~35 dk, toplam ~80 dk.

## 4. Düzeltilen önceki tespitler
- Sahne bulma «0 değişim» buluyordu → yeniden yazıldı, 2/2 buldu.
- Görüntü notlarına ses karışıyordu → ayrıldı.
- Video özetinde sandbox belleği yetmiyordu → testte önce döküm, sonra model. Gerçek bilgisayarda (64 GB) böyle bir sorun yok.
- Güvenlik taramasında yanlış alarm: `self.env` gibi sıradan bir kod satırı «gizli dosya» sanılıyordu → kural düzeltildi.
- Git aracının «ekle / geri al / birleştir» komutları onaysız geçebiliyordu → onaylı listeye eklendi. «address» gibi sözcükler artık yanlışlıkla eşleşmiyor.

## 5. Doğrulanamayanlar
- Windows'ta gerçek kurulum (KUR.cmd) bu sandbox'ta çalıştırılamaz. PowerShell söz dizimi denetimi temiz.
- Gerçek RTX 4090 + Qwen4-35B ile hız ve kalite: ancak sizin bilgisayarınızda ölçülür (SINAV.cmd).
- winget paket adları (LibreOffice, Pandoc, Node.js) Windows'ta denenmedi; kurulamazsa KUR uyarı yazar ve devam eder.
- Windows masaüstü aracı (kapalı) hiç denenmedi.

---

## Tamamlananlar
- Araştırma bitti; önemli 4 bulgu uygulandı.
- Beceri çekirdeği, Bilgin Pazar ve 8 Anthropic becerisi
- MCP köprüsü: git ve web getir açık, masaüstü kapalı
- OpenCode kod ajanı ve aktarıcı
- OCR, yeni sahne bulma, uzun video parça özeti, döküm önbelleği, taranmış PDF okuma
- KUR adımı, BECERILER.cmd, DURUM ve OKU-BENI güncellemesi
- Depo 1.9.0 paketi Sunucu'ya kondu (kurulmadı)

## Açık kalanlar
- Windows masaüstü aracı: asistanın oturum içinde çalışması gerekir; ayrı bir karar konusu.
- Sırada (araştırmanın «sonra» listesi):
  - araç arama (çok araçta en uygununu seçme)
  - daha doğal Türkçe ses
  - resim üretme (Z-Image Turbo)
  - Windows Sandbox
  - 20–30 gerçek işlik kabul sınavı
- Bilgin Kaydet (Firefox eklentisi): Mozilla'da imzalatma sizi bekliyor (yapılacaklar listesinde).

## Benden beklenen karar
1. **Depo 1.9.0'ı kurayım mı diye değil, siz kurun:** Sunucu'da `C:\BilginDepo\GUNCELLE-1.9.0.cmd`'ye çift tıklayın. Geri dönüş için `GERI-AL-1.8.4.cmd` kendiliğinden oluşur.
2. **Asıl bilgisayarda KUR.cmd ne zaman?** (Önceki 4 soru hâlâ açık: şimdi mi kuralım, ne zaman, otomatik uyku, izinli klasörler yeterli mi?)
3. **Belge araçları** (LibreOffice + Pandoc + Node.js, ~1 GB) KUR sırasında kurulsun mu? Önerim: **Evet**. Olmazsa Word/PowerPoint becerileri sınırlı çalışır.
4. **Windows masaüstü aracı** kapalı kalsın mı? Önerim: **şimdilik kapalı**. Açılması için asistanın oturum açıkken çalışması lazım.
5. **Hatırlatma — Bilgin Kaydet:** Firefox eklentisini Mozilla hesabınızla imzalatma işi sizi bekliyor (bir kez, ~10 dk).
