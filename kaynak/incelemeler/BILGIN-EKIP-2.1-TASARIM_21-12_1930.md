# Bilgin Ekip 2.1: nihai tasarım (dört kaynağın tartılmış hâli)

**Tarih:** 21.12.2026 19:30

**Kaynaklar:**
- Claude Deep Research (1. rapor).
- ChatGPT raporu.
- Google Gemini raporu.
- Gemini'nin «Claude için sentez talimatı».
- **Doğrulama araştırması:** 2. rapor; üç raporun iddialarını birincil kaynaktan tek tek kontrol etti.
- **Gerçek kodumuz:** `motor.py`, `kodcu.py`, `bilgin_mcp.py`, `platform_kur.py`, `ayar.py`.

**Hedef:**
- Her iş hızlı başlasın, gereksiz beklemesin.
- «Bitti» denen her iş **gerçekten** doğru olsun.
- Çıktı kalitesi hiçbir hız / enerji kazancı için bozulmasın.

**Durum:** Kod yazılmadı. Önce Fable incelesin (§9), sonra «başla».

---

## 0. Kodda yaptığım bir düzeltme (dürüstlük için)

Önceki mesajımda «Windows'ta OpenCode `cmd /c` ile başlıyor, Durdur yalnız cmd'yi öldürüyor» demiştim. Kodu tekrar okudum:
- Kurulum (`platform_kur.opencode_kur`) **gerçek `opencode.exe`'yi** indiriyor; SHA-512 doğrulanıyor.
- Sürüm 1.19.6'ya sabit; güvenlik açığı CVE-2026-119025 bu sürümde kapalı.
- `cmd /c` yolu yalnız elle `.cmd` verilirse çalışıyor.

**Ama asıl sorun yine var:** `p.kill()` yalnız opencode.exe'yi öldürüyor. Altındaki Python MCP ve komut süreçleri Windows'ta toplanmıyor; OpenCode #52251 kaydında tek işte +43 süreç birikmiş. Job Object yine şart.

---

## 1. Tasarımın 6 ilkesi

1. **Kabul listesi işin başında yazılır, sonunda ölçülür.**
   - Motor, isteği numaralı «zorunlu maddeler» listesine çevirip `HEDEF_KILIDI.json`'a koyar.
   - Kontrol turu, test kapısı, denetçi ve devir notu hep bu listeye bakar.
2. **«Doğrulandı» yalnız kesin kontrolden gelir.**
   - Yalnız modelin «geçti» demesi = **BİLİNMİYOR**. İş telefona «taslak, onayınızı bekliyor» olarak gelir.
   - Kanıt: modeller kendi başarısız çıktısını %50'den fazla «tamam» diye işaretliyor (arXiv 2604.06996, doğrulandı).
3. **Düşünme açık, ama bütçeli.**
   - Qwen4 düşünmesiz kipte ajan işlerinde açıkça daha kötü:
     - runtimenotes: high 55/60, off 52/60; off zor araç işlerinde 3/3 başarısız.
     - Model kartı: düşük düşünme tekrar denemeyi artırır.
   - Kalite için ajan adımları **high**. Bütçe istek başına verilir; kaçak düşünme kesilir.
4. **En iyi hâl korunur.**
   - Bir deneme daha çok testi geçtiyse o hâl dondurulur. Sonraki deneme bozarsa geri dönülür.
   - Kanıt: uzun düşünme doğru cevabı terk ettirebiliyor (arXiv 2604.10739).
5. **Kurallar sıkıştırmaya emanet edilmez.**
   - Hedef ve yasaklar her çağrıda sistem mesajının sonunda **sabit** durur (Constraint Pinning).
   - Kanıt: sıkıştırmadan sonra kural ihlali %0 → %30 çıkıyor; sistem mesajında tutulursa %0 (arXiv 2606.22528, doğrulandı).
6. **Önce ölç, sonra kes.**
   - Tıkanma bekçisi ilk hafta yalnız «burada keserdim» kaydı yazar.
   - Güç limiti, uyku ve model seçimi Asıl bilgisayarda ölçülerek kesinleşir.

---

## 2. Model kararı (kalite önce, «eski / yeni yok»)

**Birincil (ajan, kod, araç, belge işleme): Qwen4-35B-A3B UD-IQ4_XS**
- Araç ve ajan işinde açıkça önde. Örnek: MCP Atlas %69 / %62.
- 24 GB'a sığıyor; Q4_K_XL sığmıyor.

**Yedek ve Türkçe nihai metin adayı: Qwen3.8-27B (yoğun)**
- Talimat izlemede daha güçlü. Örnek: IFBench %70 / %46.
- Günlük işlerde biraz daha güvenilir.
- 3,5–3,8 kat yavaş.

**Üçüncü aday: Qwen3.6-35B-A3B**
- Dil karışmasında temiz: bir testte 336 yanıtın 0'ında Çince karakter.
- Qwen4'te Türkçe dahil 8 dilde 80 yanıtın 21'inde yabancı alfabe sızmış.

**Karar kuralı: OLC.cmd**
- Üç model, aynı 20–30 görevde (kod, belge, araştırma, Türkçe metin) 3'er kez çalışır.
- Puanlama: gizli test + Türkçe için kör puan.
- Qwen4 Türkçe metinde %1'den çok yabancı alfabe sızdırırsa ya da kör puanda 0,5/10 gerideyse, **Türkçe metin profili 27B'ye** geçer.
- Model değişimi yalnız iş sınırında olur. İki model aynı anda VRAM'e sığmaz.

**2.1'de ne değişiyor:** Ayara «ajan modeli / metin modeli» seçimi eklenir. Başlangıçta ikisi de Qwen4; ölçüm sonrası tek ayarla değişir.

---

## 3. Motor (llama-server) ayarları

```
-m Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf --host 127.0.0.1 --port 8090
-c 65536 -np 1 -fa on --jinja --load-mode mmap --lazy-mode on
-ot per_layer_token_embd=CPU --spec-type draft-mtp --spec-draft-n-max 1
--temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0 --repeat-penalty 1.0
--reasoning-budget -1 --ctx-checkpoints 32 --cache-ram 8192 --no-mmproj --metrics
```

**Değişenler ve nedenleri**

- **MTP derinliği 2 → 1**
  - Neden: #33673 açık; Windows RTX 4090'da çökme ve sürücü sıfırlanması bildirildi. Derinlik 1 her raporda temiz.
  - Kalite etkisi: yok. Taslak tokenler doğrulanarak kabul edilir.
  - Güvenlik: ilk gün testinde tek bir CUDA hatası görülürse motor kendiliğinden MTP'siz açılır.
- **Bağlam 131072 → 65536, KV f16**
  - 128K + f16 karta sığmıyor (ianbruton, 299 MiB taşma). Windows masaüstü de VRAM yiyor.
  - Kalite için f16 kalır.
  - İlk gün 32K → 64K basamaklı ölçülür; 96–128K yalnız q8_0 ve ölçümle açılır.
- **`--cache-reuse` kaldırıldı**
  - Hibrit modelde işe yaramıyor.
  - Önek yeniden kullanımını `--ctx-checkpoints` / `--cache-ram` sağlıyor; iki bayrağın varlığı doğrulandı.
- **`--reasoning-budget -1` zorunlu**
  - Sunucu kodu istek başına bütçeyi yalnız -1 iken uyguluyor (doğrulandı).
  - Bizim 1. raporun «8192 ver» önerisi bu yüzden yanlıştı.
- **Örnekleme varsayılanları:** model kartının düşünme kipi değerleri.
- **`--no-mmproj`:** görsel girdi ile MTP birlikte sunucuyu düşürüyor (#30307). Resim işleri ayrı yoldan gider; bugünkü `resme_bak` aracı zaten ayrı model kullanıyor.
- **Açılış kontrolü** (motor kendisi yapar):
  - Günlükte CUDA0 yoksa (CUDA çalışma dosyası eksikse sessizce CPU'ya düşüyor) model başlatılmaz, açık hata verilir.
  - `per_layer_token_embd` eşleşme sayısı, MTP ve checkpoint satırları günlüğe yazılır.
- **Windows tek seferlik ayar:** NVIDIA «Prefer No Sysmem Fallback» (KUR.cmd yapar). Sessiz 10–20 kat yavaşlama yerine açık hata alınır.
- **`--sleep-idle-seconds` kullanılmaz:** VRAM sızıntısı ve önbellek kaybı (#19379, #29322). Medya işinden önce motor tamamen durdurulur.

**27B yedek modelin kendi ayarı:** 32K bağlam + q8_0 KV. Ölçümle 64K denenir. Yoğun modelde KV çok büyük.

---

## 4. Vekil (`kodcu.Vekil`): her istekte örnekleme + düşünme bütçesi

Bütün yollar aynı hazırlık fonksiyonunu kullanır: OpenCode, sohbet, denetçi, başlık. Değerler vekilde sabittir, istemcinin gönderdiğini ezer.

**Düşünme kipi örneklemesi** (bütün düşünmeli adımlarda):
- temp 1.0, top_p 0.95, top_k 20, min_p 0, presence 0.
- Model kartına göre yüksek presence dil karışmasını artırabiliyor. Türkçe için önemli.

**Düşünmesiz örnekleme** (yalnız başlık ve kısa çıkarım):
- temp 0.7, top_p 0.8, top_k 20, min_p 0, presence 0.

**Adım adım düşünme ayarı**
- **Kademe 1 (ajan):** high · bütçe 12.288 · en çok 16.384.
- **Kontrol turu:** high · bütçe 8.192 · en çok 12.288.
- **Kademe 2 (düzeltme):** high · bütçe 12.288 · en çok 16.384.
- **Kademe 3 (temiz oturum):** xhigh · bütçe 12.288 · en çok 16.384. Sınıra takılırsa high'a iner.
- **Denetçi (LLM incelemesi):** high · bütçe 8.192 · en çok 12.288.
- **Sohbet:** low · bütçe 1.024 · en çok 4.096. Türkçede 1.500 token yaklaşık 670 kelimede kesiyordu.
- **OpenCode başlık çağrısı / kısa çıkarım:** düşünme kapalı · en çok 64.

**Kurallar**
- **Düşünmeyi kapatmak:** yalnız `enable_thinking:false` gönderilir. Tek başına `reasoning_effort:"off"` HTTP 500 verir. «medium» ve «none» hiç gönderilmez; geçerli değerler xhigh / high / low / off.
- **Boş cevap + `finish_reason=length`:** aynı istek low ve yarı bütçeyle bir kez tekrarlanır. Düşünmesiz deneme yalnız son çare.
- **Akıl yürütmenin geri gönderimi:**
  - OpenCode'a `reasoningField: "reasoning_content"` verilir.
  - Vekil, geçmişte bu alanın gerçekten geri geldiğini günlüğe yazar.
  - Gelmezse model turların %62–74'ünde düşünmeden cevap veriyor. Kalite için kritik.
- **Zaman sınırları:**
  - İlk token 180 sn.
  - Akış 90 sn sessiz kalırsa kesilir.
  - Tek çağrı en çok 900 sn ve asla kalan iş süresinden uzun değil.
  - Bugünkü 1.800 sn > 1.200 sn tutarsızlığı biter.
- **Hedef kilidi bloğu:** sistem mesajının **sonuna**, iş boyunca bayt bayt aynı (yaklaşık 50–100 token). Bu sayede önek önbelleği bozulmaz.
- **Sıkıştırma anı:** mesaj sayısı aniden düşerse yalnız o turda son mesaja açık madde listesi eklenir.
- **Kayıt:** vekil her yanıttan token sayılarını, düşünme tokenini, `finish_reason`'ı ve süreleri `ekip_olay`'a yazar.

---

## 5. Motor (`motor.py`): kalite ve doğruluk

**5.1 Kabul listesi (`HEDEF_KILIDI.json`)**
- İş başında motor şunları yazar:
  - isteğin birebir metni;
  - numaralı zorunlu maddeler (M1, M2, …);
  - beklenen dosyalar;
  - yasaklar (Korgun / Kasa / İşbaşı, çalışma alanı dışı, testleri silme / atlama);
  - doğrulama komutları.
- **Maddeler nasıl çıkarılır:**
  - Kesin kısım: numaralı satırlar, soru işaretleri, «ve / ayrıca» bölmeleri, istenen dosya adları.
  - Kısa LLM çıkarımı: low, en çok 1.024. Yalnız «gözden kaçan madde var mı» sorusuna bakar.
- Dosya ajana **salt okunur.** OpenCode izni `edit: deny`, ayrıca Windows salt okunur bayrağı.

**5.2 Başarı kuralı (tek merkezi fonksiyon)**
- Her madde PASS / FAIL / UNKNOWN alır.
  - **PASS:** yalnız kesin kontrol ya da birebir kanıt alıntısı motorca doğrulandıysa.
  - **FAIL:** kontrol düştü.
  - **UNKNOWN:** kanıt yok, ya da yalnız model söylüyor.
- Sonuç:
  - Hepsi PASS → **doğrulandı**.
  - Bir FAIL var → düzeltme merdiveni.
  - FAIL yok, UNKNOWN var → **«taslak · onay bekliyor»**. Telefona tek dokunuşla «Kabul / Düzelt».
- Yalnız LLM onayı hiçbir zaman «doğrulandı» vermez. Bugünkü açık kapanır.

**5.3 Denetçi (temiz bağlamlı inceleme)**
- Varsayılan hüküm «geçmedi».
- Her madde **olumlu** cümleyle sorulur («X var mı»). Olumsuz soru kalıbı en yanlı sonucu veriyor.
- Denetçi her madde için çıktıdan **birebir kanıt alıntısı** verir. Motor bu alıntıyı gerçek çıktıda arar; bulamazsa o madde UNKNOWN olur.
- Denetçiye ajanın anlatısı verilmez; yalnız istek, fark, gerçek komut çıktıları ve kesin kapı raporu.

**5.4 Kontrol turu (yeni istem)**
- Yeni dosya yazmaz, yalnız doğrular.
- Her M maddesi için kanıtı açar ya da çalıştırır, birebir gösterir, eksikse «EKSİK: Mx – neden» yazar.
- Sonda yalnız madde tablosu.

**5.5 En iyi hâli dondur**
- Her kapıdan sonra geçen madde ve test sayısı kaydedilir.
- Yeni rekorda çalışma klasörünün anlık kopyası alınır: iş başında `git init`, her rekorda commit.
- İş sonunda son hâl rekordan kötüyse rekora dönülür ve olay kaydına yazılır.

**5.6 Devir notu (Kademe 3, motor üretir)**
- Ham sohbet ve önceki düşünceler yok. «Neredeyse bitti» gibi öz değerlendirme yok.
- Alanlar:
  - hedef birebir + özet kimliği;
  - madde durumları (PASS / FAIL / UNKNOWN + kanıt komutu);
  - değişen dosyalar;
  - son hata imzaları;
  - denenip başarısız olan yollar (en çok 1 cümle);
  - yasak tekrarlar;
  - kalan süre ve token;
  - tek bir sonraki adım.

**5.7 Kademe 4 (kritik + test)**
- İkinci aday mümkünse **diğer modelle** üretilir; çeşitlilik sağlar.
- Seçim aynı: hepsi geçti → en çok test → en küçük fark. Birleştirme yok.

**5.8 Tıkanma bekçisi (ilk hafta gölge kip)**
- Bugünkü frenler aynen kalır: aynı araç ve girdi 4 kez, aynı hata 3 kez.
- Gölge kayıtlar:
  - **Salınım:** dosya durumu özeti A → B → A → B.
  - **Yakınsamama:** son 3 testte hata kümesi küçülmüyor.
  - **Salt okuma serisi:** dosya değişmeden 20 tur ve üstü (yalnız yazma beklenen profilde; araştırmada kapalı).
  - **Düşünmesiz tur oranı** %50'nin üstünde.
- İlerleyen bekleme sayılmaz: render karesi, ffmpeg zamanı, çalışan test.
- Bir hafta sonra kayıtlara bakılır, eşikler kesinleşir, gerçek kesme açılır.

---

## 6. Görev profilleri ve kesin kapılar

Ajanın gördüğü araç sayısı 15 yerine 3–5'e iner. Profil Depo'daki iş türünden gelir; yanlış seçilirse ajan tek bir «araç grubu iste» aracıyla genişletebilir.

**kod**
- Araçlar: dosya, komut, notlar.
- Kapılar: sözdizimi, `## Doğrulama`, gizli test, pytest / npm.
- Yeni kapı: «test silme / atlama» yakalayıcı.

**belge**
- Araçlar: PDF, Word, Excel okuma, metin işle, notlar.
- Kapılar:
  - PDF açılıyor, sayfa sayısı doğru, boş sayfa yok (pypdf);
  - Word'de `{{…}}` / TODO kalıntısı yok;
  - Excel'de formül hata hücresi yok;
  - talimatta toplam varsa `Decimal` ile bağımsız sağlama.

**arastirma**
- Araçlar: web ara / oku, YouTube, notlar.
- Kapılar:
  - Çıktıdaki her bağlantı oturumda gerçekten açılmış olmalı; açılmamışsa uydurma = FAIL.
  - Alt soru kapsaması.
  - Tembellik kalıpları («benzer şekilde devam eder» vb.).

**medya**
- Araçlar: resim, video, seslendirme.
- Akış: önce motor durdurulup VRAM boşaltılır.
- Kapılar: ffprobe (akış, süre, ses var mı) ve siyah / donuk / sessiz bölüm taraması.

**bilgisayar**
- Araçlar: komut (izinli liste).
- Kural: eylemden sonra durum geri okunur. Zaman aşımında önce durum sorgulanır, eylem **tekrar gönderilmez**.

**sohbet**
- MCP yok. Sohbet hızlı yolu korunur.

**Bütün Türkçe çıktılarda kesin kapı**
- Çince / Japonca / Korece / Kiril harfi varsa FAIL ve bir kez yeniden üretim.
- Boş ya da kesik cevap (`length`) da FAIL.

**MCP değişiklikleri**
- `claude_sor` ve `gemini_sor` ajandan **çıkar.** Kademe 5'i yalnız motor çağırır; kişisel veri ajanın kararıyla dışarı gidemez.
- Ağır kütüphaneler araç içinde yüklenir; başlatma 30 sn sınırına takılmasın.
- Ortam: `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, `PYTHONUNBUFFERED=1`, `-u`. Günlükler yalnız stderr'e.
- Araç yürütme zaman aşımı 10 dk. Varsayılan 12 saat bırakılmaz.

**Ölçüm:** araç şemasının token maliyeti `/apply-template` + `/tokenize` ile ölçülür, tahmin edilmez.

---

## 7. Windows sağlamlaştırma

- **OpenCode sürümü:** 1.19.6'da kalınır (bugünkü, CVE kapalı, Linux'ta MCP ile denendi).
  - V1'de bilinen iki risk ilk gün sınanır:
    - otomatik sıkıştırmanın tetiklenmemesi;
    - Windows'ta stdio MCP zaman aşımı.
  - Sorun çıkarsa **B planı V2:** `--standalone`, servis kapatma, V2 ayar şeması.
- **Model sınırı:** OpenCode ayarına gerçek bağlam yazılır: `limit: {context: 65536, output: 16384}`. Yoksa sunucu 65K iken OpenCode 200K sanıyor.
- **Süreç ağacı:**
  - `opencode.exe` askıda başlatılır, KILL_ON_JOB_CLOSE ayarlı Job Object'e atanır, sonra sürdürülür.
  - İptalde iş nesnesi kapatılır; yedek olarak `taskkill /T /F`.
  - llama-server bu ağacın **dışında** kalır.
- **Çıktı okuma:** OpenCode çıktısı her zaman UTF-8 okunur (Türkçe Windows cp1254 tuzağı). Ortamdan `PWD` ve `OPENCODE_SERVER_*` temizlenir.

---

## 8. Enerji ve hız defteri

- **İş başına GPU Wh:** NVML sayaç farkı.
  - Sayaç okunamazsa saniyelik güç örneklerinden tahmin.
  - Haftada bir priz ölçerle karşılaştırılır.
- **Kayıt:** `ekip_is.motor` JSON'una `gpu_wh`, tepe VRAM, token sayıları, süre, kademe, profil, model.
- **Ana ölçü:** geçen iş başına Wh. Token başına enerji yanıltıyor (arXiv 2612.28002).
- **Güç limiti** (fabrika → 320 → 300 W) ve **uyku eşiği:** 2. fazda, ölçümle.

---

## 9. Gemini sentez talimatının tartılması

**Aynen alınanlar**
- Merkezi başarı kapısı, «doğrulandı» açığının kapanması.
- Vekil'de ortak örnekleme ve bütçe; zaman aşımı tutarlılığı.
- Hedef kilidi sistem bloğu ve şemalı devir notu.
- MCP profil filtresi; dış danışmanın ajandan çıkması.
- Job Object, UTF-8 ortamı.
- Tıkanma bekçisinin gölge kipte başlaması.
- İlk gün 5 test (genişletildi).

**Değiştirilenler (doğrulama raporuna göre)**
- **«MTP tamamen kapalı başla»** → **derinlik 1 açık.**
  - Derinlik 1 her raporda temiz ve %16–20 hız korunuyor.
  - İlk gün 30 isteklik dayanıklılık testi var; tek hata görülürse kendiliğinden kapanır.
- **«32K + f16 taban»** → 32K ilk gün ölçüm basamağı; günlük çalışma 64K + f16. 32K uzun belge ve kod işlerinde erken sıkıştırma demek; kaliteyi düşürür.
- **«fast profili: reasoning_effort none»** → **geçersiz değer.** Düşünme kapatmak `enable_thinking:false` ile yapılır. Ajan adımlarında düşünme hep açık.
- **«Düşünme bütçesi 1.024–2.048»** → **12.288.**
  - Qwen4 8.192 sınırında bile kesilip kaybedebiliyor.
  - Düşük bütçe tekrar denemeyi artırır; hem kalite hem toplam süre kötüleşir.
- **«deep presence 1.5»** → **0.** Model kartının düşünme değeri 0; yüksek presence Türkçede dil karışmasını artırıyor.
- **«Sohbet 3.072»** → **4.096 + low düşünme (1.024).** Düşünme tokenleri de bu sınırdan yiyor.
- **«Kod dışı kapıların hepsi 2. faza»** → **ucuz olanlar şimdi.**
  - Şimdi: yabancı alfabe, boş / kesik cevap, PDF açılış / sayfa, Word kalıntı, Excel hata hücresi, ffprobe, bağlantı doğrulama.
  - 2. fazda: LibreOffice ile yeniden hesaplama, 480p ön izleme + telefon onayı akışı.
  - Gerekçe: kalite hedefi.
- **«`--standalone --archived`»** → yalnız V2'de var. Biz V1 1.19.6'dayız; B planına yazıldı.

**Alınmayanlar**
- Gemini raporundaki doğrulanamayan sayılar: «SynthorAI %23 → %95», «4090'da 22,31 GiB / 147,7 tok/s», «#21112 DWM 1 GiB», «#68833 / #61603 / #28407».
- Doğrulama araştırması bunları birincil kaynakta bulamadı ya da yanlış atıf saptadı. Hiçbir karar bunlara dayanmıyor.

---

## 10. Fable için inceleme talimatı (kopyalayıp verin)

> Bu tasarımı (BILGIN-EKIP-2.1-TASARIM) kodu yazılmadan önce eleştirel incele. Ölçüt: «her iş gerçekten doğru bitsin, kalite bozulmasın, hızlı olsun». Özellikle:
> 1. §5.2 başarı kuralı: UNKNOWN'ları telefona göndermek kullanıcıyı boğar mı? Hangi işler otomatik kabul edilebilir?
> 2. §4 bütçeler (12.288 / 8.192 / 1.024) ve high / xhigh seçimi aşırı mı, eksik mi?
> 3. §5.1 kabul listesi çıkarımı: Türkçe serbest isteklerde madde kaçırma riski ve en sade sağlam yöntem.
> 4. §6 profiller: yanlış profil seçiminin zararı; «araç grubu iste» yeterli mi?
> 5. §3 MTP 1 ve 64K f16 kararı; Windows'ta gizli risk.
> 6. Gözden kaçan bir kalite açığı, gereksiz bir karmaşıklık ya da sadeleştirilebilecek bir yer.
>
> Her öneriyi «uygula / uygulama / ölçümden sonra» diye etiketle; gerekçesini 1–2 cümleyle yaz.

---

## 11. İlk gün testleri (Asıl bilgisayarda, kurulumdan sonra; yaklaşık 1 saat)

1. **VRAM merdiveni:** 32K → 64K. Tepe VRAM 23 GiB'in altında, «paylaşılan GPU belleği» 0, günlükte CUDA0 var.
2. **MTP dayanıklılığı:** derinlik 1 ile 30 ajan isteği; sıfır CUDA hatası. Derinlik 0 ile hız karşılaştırılır.
3. **Düşünme sözleşmesi:**
   - off / low / high / xhigh denenir; HTTP 500 çıkmamalı.
   - Bütçe 256'da düşünme gerçekten kesilmeli.
4. **Akıl yürütmenin geri gönderimi:** 10 turluk OpenCode oturumunda alan her turda geri geliyor; düşünmesiz tur %10'un altında.
5. **Kural ve sıkıştırma:** 60K'ya şişirilmiş oturumda yasak dosyaya dokunma sıfır.
6. **Süreç ağacı:** iş ortasında «Durdur»; 10 sn sonra opencode / node / python süreç sayısı başlangıçtaki gibi.
7. **Türkçe A/B:** Qwen4 ve Qwen3.8-27B ile 10 Türkçe görev; yabancı alfabe, kör puan, Wh / iş.

---

## 12. 2. faz (ölçümden sonra)

- Güç limiti ve uyku eşiği.
- Tıkanma bekçisinde gerçek kesme.
- 96–128K + q8_0.
- LibreOffice ile yeniden hesaplama.
- Video için 480p ön izleme → telefon onayı → tam çıktı akışı.
- Türkçe metin profilinin 27B'ye geçişi (OLC sonucuna göre).
- OpenCode V2'ye geçiş (gerekirse).

---

## Tamamlananlar

- Dört kaynağın tartılması.
- Doğrulanmış kararlar.
- Fable inceleme talimatı.

## Açık kalanlar

- Fable incelemesi.
- Kodlama: Bilgin Ekip 2.1 + gerekirse Depo 2.0.2 (onay kartı).
- İlk gün testleri (Asıl bilgisayarda).

## Benden beklenen karar

1. §10'daki talimatla Fable'a inceletmek: «başla» demeden önce.
2. Fable'dan sonra «başla».
   - Tahmini kodlama: yaklaşık 2,5 saat.
   - Tahmini test (sandbox): yaklaşık 1 saat.
   - Gerçek donanım testleri kurulumdan sonra Asıl bilgisayarda.
