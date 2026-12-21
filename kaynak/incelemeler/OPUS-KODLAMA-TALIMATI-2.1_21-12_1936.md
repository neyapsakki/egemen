# Bilgin Ekip 2.1: Opus için kodlama talimatı (nihai)

**Hazırlayan:** Claude (Fable) · 21.12.2026
**Kime:** Kodlamayı yapacak Claude (Opus) ve bu dosyayı okuyan her mühendis / yapay zekâ.
**Durum:** Tasarım kapandı. Kullanıcı «başla» deyince kodlanır.

**Dayanaklar:**
- Gerçek kod: `github.com/neyapsakki/egemen`, kayıt `f13eacd`, klasör `sistem/bilgin-ekip` ve `sistem/depo`.
- Üç araştırma turu (21.12.2026): ilk rapor, doğrulama raporu, 8 soruluk kapanış raporu.
- ChatGPT ve Gemini incelemeleri; Opus'un 2.1 tasarımı; Fable değerlendirmesi (19:13).

Bu dosya öncekilerin yerine geçer. Çelişki olursa bu dosya geçerlidir.

---

## 1. Hedef (tek cümle)

Her iş hızlı başlasın; «doğrulandı» denen her iş **gerçekten** doğru olsun; kalite, hız ya da enerji uğruna bozulmasın.

## 2. Değişmezler (dokunulmaz)

- «Doğrulandı» kararını kesin kontrol verir; model vermez. Gizli test ajana gösterilmez.
- Tek yazıcı ajan. İkinci aday yalnız seçilir, birleştirilmez.
- İstek başına ücretli bulut yok. Kişisel veri ajanın kararıyla dışarı çıkmaz.
- Ağır orkestratör yok. Bugünkü yapı korunur: Depo (Starlette + PostgreSQL) + Python işçi + vekil + OpenCode.
- Korgun veritabanı, Kasa, İşbaşı: dokunulmaz.
- Sırlar rapora, GitHub'a, günlüğe girmez.
- Tek paket; kurulum düğmesine kullanıcı basar; geri dönüş dosyası her sürümde bulunur.
- Arayüz Türkçe; titreşim yok; telefonda Esc gerektiren pencere yok.

---

## 3. Son araştırmanın değiştirdiği kararlar

Fable değerlendirmesinden (19:13) sonra gelen kanıtla **değişen** noktalar. Dürüstlük için kendi düzeltmelerim de burada.

**3.1 OpenCode sürümü: 1.19.6 değil, 1.19.3.**
- Kanıt: OpenCode #59337. 1.19.4'ten beri Windows'ta bütün araç sunucusu (stdio MCP) çağrıları zaman aşımına düşüyor. Bakımcılar düzeltmeyeceklerini, 1.19.3'e sabitlemeyi önerdiklerini yazmış.
- Bizdeki testler Linux'ta yapıldığı için bu hata görünmedi.
- Güvenlik açığı (CVE-2026-119025) 1.18.33'te kapandı; 1.19.3 güvenli.
- V2'ye geçilmez: `--dir` kalkmış, olay biçimi değişmiş (araç adı `bash` → `shell`).

**3.2 Bağlamı motor yönetir; OpenCode'un sıkıştırmasına güvenilmez.**
- Kanıt: OpenCode #53935. V1'de yerel sağlayıcılarda otomatik sıkıştırma hiç tetiklenmiyor.
- Sonuç: uzun oturum bağlam sınırına çarpıp hata verir. Bunu motor önlemeli (§5.7).

**3.3 Kademe 1 düşünme seviyesi: `low`.**
- Kanıt:
  - Saha değerlendirmesi: `low`, araç çağıran ajanlar için en iyi günlük ayar; `high`'dan 3–12 kat hızlı.
  - 8.192 sınırlı testte low 290/300, high 283, xhigh 282.
  - Terminal-Bench: low %11,6, high %11,1, xhigh %21,2. Yani low ≈ high; zor işte fark xhigh'da.
  - `off`: araç durdurma kontrollerinde 0/2; ajan adımında kullanılmaz.
- Karar: Kademe 1 `low`, düzeltme `high`, temiz oturum `xhigh`. Kalite kaybı olmadan hız kazanılır; zor iş zaten üst kademeye çıkar.
- Opus'un tasarımındaki «her adım high, bütçe 12.288» kararı ve benim «ölçümle karar» önerim bununla değişti. Ölçüm kolu yine kalır (§8).

**3.4 Düşünceyi geri gönderme: 2.1'de yapılmaz.**
- Kanıt: OpenCode V1 bunu varsayılan olarak yapmıyor; açıldığında bilinen hatalar var (#35689, #28333, #24442). Etkisi ölçülmemiş.
- Karar: vekildeki silme davranışı korunur. Etkisi ilk gün ayrı bir A/B testiyle ölçülür; sonuç iyiyse 2. fazda açılır.

**3.5 Düşünmeyi kapatma biçimi (kendi düzeltmem).**
- 19:13 dosyasında «bugünkü gövde HTTP 500 verebilir» demiştim. Kaynak koda göre bugünkü birleşim (off + off + false) **geçerli**; hata, `off` tek başına gönderilince çıkıyor.
- Yine de sadeleştirilir, çünkü sunucu bayrağı değişince kırılır (§5.2).

**3.6 Bellek (kendi düzeltmem).**
- 19:13 dosyasında «64K + f16'nın payı kanıtsız» demiştim. Aynı donanımda Windows 11 ölçümü bulundu (adeism): 64K → 21.947 MiB, 96K → 22.743 MiB, 128K → 23.555 MiB (kart 24.563 MiB).
- Karar: 64K + f16 ile başlanır; pay yaklaşık 2,6 GiB. KV nicemlenmez (kazanç 0,6 GiB, kalite etkisi ölçülmemiş).

**3.7 Süreler (kendi düzeltmem).**
- 4090'da ölçülen üretim hızı 145–200 token/sn. Tipik araç turu 2–3 sn.
- Bugünkü 900 sn sınırı `low` ile yeterli. Sınırlar ilk gün ölçümüyle ayarlanır (§7).

**3.8 Bağımsız küçük denetçi model: 2. faza.**
- Kanıt: farklı aileden küçük hakemler de hatalı çıktıyı %57–92 kabul ediyor.
- Karar: ek model indirilmez. Denetim §5.5'teki yapıyla güçlendirilir.

**3.9 Türkçede yabancı harf.**
- Kanıt: Qwen4'te Türkçe yanıtların yaklaşık %18'inde sızıntı; düşünme açıkken iki katı. Nicemleme, sıcaklık ve sistem istemi çözmüyor. Aynı istemlerde Qwen3.6-35B-A3B 0/336.
- Üretim sırasında yasaklama llama.cpp'de denenmemiş; toptan yasak yerine İngilizce kelime getiriyor.
- Karar: yakala + yeniden üret (§5.6). Türkçe metin ağırlıklı işlerin model adayı Qwen3.6-35B-A3B.

**3.10 Ajanın kendi testi: bulgu doğrulandı.**
- Kanıt: ölçümlerde ajanlar test dosyasını düzenleyip kendini geçiriyor (belirsiz görevlerde %33–44). Çalıştırılabilir tamamlanma kontrolleri ölçülmüş en büyük kazancı sağlıyor (Mingbird).

---

## 4. Model ve motor ayarları

**Modeller**
- **Ajan modeli (birincil):** Qwen4-35B-A3B, unsloth UD-IQ4_XS.
- **Türkçe metin adayı:** Qwen3.6-35B-A3B (dil sızıntısı temiz, aynı hız sınıfı).
- **Üçüncü aday:** Qwen3.8-27B (talimat izlemede en güçlü; 3,5–3,8 kat yavaş).
- Karar ölçüm aracında verilir (§8). Model yalnız iş sınırında değişir.

**llama-server (ana model)**
```
-c 65536 -np 1 -ub 1024 -fa on --jinja
--load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU
--spec-type draft-mtp --spec-draft-n-max 1
--temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0 --repeat-penalty 1.0
--reasoning-budget -1 --ctx-checkpoints 32 --cache-ram 8192 --metrics
```
- `--cache-reuse` kaldırılır.
- `--reasoning-effort` ve `--reasoning off` bayrakları **verilmez** (istekle çakışıp HTTP 500 verir).
- `--mmproj` ana modele eklenmez (MTP ile sunucuyu düşürür).
- Sürüm tek bir derlemeye sabitlenir: Qwen4'ü destekleyen ve ilk gün testini geçen derleme. Başlangıç adayı b13029.
- CUDA 13 çalışma dosyaları `llama-server.exe` ile aynı klasörde durur.
- Açılışta günlük okunur: CUDA cihazı yoksa model başlatılmaz, açık hata verilir (sessizce işlemciye düşmesin).
- Windows: `llama-server.exe` için NVIDIA «Prefer No Sysmem Fallback» (KUR.cmd bir kez yapar).

**Her modelin kendi bayrak listesi olur.**
- Bugünkü `model.komut` ikinci model için bayrakları süzerken `-fa on` içindeki «on»u da siliyor; komut bozuluyor. Süzme kaldırılır.
- `ayar.json` → `modeller: {ad: {dosya, baglam, bayraklar}}`, ayrıca `ajan_modeli` ve `metin_modeli`.

---

## 5. Kod değişiklikleri

### 5.1 `platform_kur.py`
- `OPENCODE_SURUM = "1.19.3"`. npm'de Windows paketi yoksa 1.19.2. İmza (SHA-512) doğrulaması aynen kalır.

### 5.2 `kodcu.Vekil` ve `llm.py`: tek ortak hazırlık fonksiyonu
Bütün model çağrıları aynı fonksiyondan geçer (OpenCode yolu, sohbet, denetçi, kabul listesi).

**Düşünme gövdesi (yalnız bunlar):**
- Kapalı: `chat_template_kwargs: {enable_thinking: false}`
- Açık: `chat_template_kwargs: {reasoning_effort: "low" | "high" | "xhigh"}` + `reasoning_budget_tokens`
- Üst düzey `reasoning_effort` alanı **her zaman silinir.** «medium», «none» hiç gönderilmez.
- «Conflicting thinking settings» içeren hata yeniden denenmez; ayar hatası olarak kaydedilir.

**Örnekleme (vekil ezer):**
- Düşünmeli: temp 1.0, top_p 0.95, top_k 20, min_p 0, presence 0.
- Düşünmesiz: temp 0.7, top_p 0.8, top_k 20, min_p 0, presence 0.

**Adım tablosu**
- Kademe 1 (ajan): low · düşünme bütçesi 2.048 · en çok 16.384.
- Kademe 2 (düzeltme): high · 8.192 · 16.384.
- Kademe 3 (temiz oturum): xhigh · 12.288 · 16.384. Sınırda kesilirse high.
- Denetçi: high · 4.096 · 8.192.
- Kabul listesi çıkarımı: low · 1.024 · 2.048.
- Sohbet: low · 1.024 · 4.096 (bugünkü 1.500 Türkçede yaklaşık 670 kelimede kesiyor).
- «En çok» değeri düşük tutulmaz: ajan dosya yazarken araç argümanı binlerce token olabilir.

**Korumalar**
- Boş cevap + `finish_reason=length`: bir kez, bir alt seviye ve yarı bütçeyle tekrar.
- Geçmişteki araç çağrısında `arguments` geçerli JSON nesnesi değilse `"{}"` yapılır ve kaydedilir (llama.cpp #35088'e karşı).
- `content: null` → `""` düzeltmesi ve düşünce silme aynen kalır.
- Süre: ilk token 180 sn; akış 90 sn sessizse kes; tek çağrı en çok 900 sn ve kalan iş süresinden uzun olamaz.
- Araç listesi ve `max_tokens` içermeyen istekler «başlık şüphesi» olarak kaydedilir. `--title` her çağrıda verilmeye devam eder (başlık üretimini zaten atlatıyor).

**Kayıt:** her yanıttan istem tokeni, üretim tokeni, düşünme tokeni, `finish_reason`, süre → motora ve `ekip_olay`'a.

**Hedef kilidi bloğu:** sistem mesajının sonuna, iş boyunca bayt bayt aynı (§5.4).

### 5.3 `motor.py`: akış sırası (yeni)
1. İş gelir → kabul listesi ve hedef kilidi yazılır (§5.4).
2. Kademe 1: ajan çalışır.
3. **Kesin kapı** (§5.5) hemen koşar.
   - Bütün maddeler kesin PASS → biter. Kontrol turu **koşmaz**.
   - FAIL var → hata listesi doğrudan Kademe 2'ye.
   - Yalnız kanıtsız madde kaldı → **hedefli kontrol turu**: ajan yalnız o maddeler için kanıt gösterir ve her biri için bir doğrulama komutu + beklenen sonuç verir. Komutu **motor** çalıştırır; ajanın sözüne bakılmaz.
4. Hâlâ kanıtsız madde varsa denetçi (§5.5).
5. Kademe 2 (≤3 düzeltme, high) → Kademe 3 (temiz oturum, xhigh, ≤2) → Kademe 4 (kritik + kesin test; aynı modelle ikinci aday) → Kademe 5 (danışman; yalnız motor çağırır).
6. Sonuç sınıfı (§5.8).

### 5.4 Kabul listesi ve hedef kilidi
- `HEDEF_KILIDI.json`: asıl istek birebir + numaralı maddeler (M1…) + beklenen dosyalar + yasaklar + doğrulama komutları.
- Maddelerin çıkarılması:
  - Kesin kısım: numaralı satırlar, soru işaretleri, adı geçen dosyalar, «## Doğrulama» komutları.
  - Model çıkarımı (tek kısa çağrı): 3–10 madde; her madde mümkünse çalıştırılabilir bir kontrole bağlanır (dosya var mı, şu başlık var mı, komut 0 dönüyor mu).
- Liste iş kartında görünür (Depo). İş bunun için beklemez. Yalnız «Kritik» işte başlamadan tek dokunuşla onay.
- Dosya ajana salt okunur (OpenCode izni + dosya bayrağı).
- Sistem bloğu (yaklaşık 50–100 token): asıl amaç, yasaklar, «bitti kararını dış kontrol verir».
- Denetçi her zaman asıl isteğin birebir metnini de görür; listede olmayan eksikleri de yazar.

### 5.5 Kesin kapı ve denetçi
**Kanıt sınıfları**
- **Kesin:** kullanıcının doğrulama komutları; gizli test; iş başında var olan ve özeti değişmemiş proje testleri; beklenen dosya + biçim kontrolleri (§5.6).
- **Destek:** ajanın o işte yazdığı testler; kontrol turunda verdiği doğrulama komutları (motor çalıştırır).
- **Yok:** yalnız ajanın ya da denetçinin sözü.

**Test oyunu kuralı**
- İş başında bütün test dosyalarının özeti (SHA-256) alınır.
- Var olan bir test değişmiş, silinmiş ya da atlatılmışsa (`skip`, `xfail` eklenmesi dahil) iş **kalır**; fark kullanıcıya gösterilir.
- Ajanın yazdığı test tek başına «doğrulandı» vermez.

**Denetçi (yalnız kanıtsız maddeler için)**
- Aynı model, temiz bağlam. Girdi: asıl istek, madde listesi, dosya farkları, gerçek komut çıktıları, kapı raporu. Ajanın anlatısı verilmez.
- Varsayılan hüküm «karşılanmadı». Maddeler olumlu cümleyle sorulur.
- Her «karşılandı» için çıktıdan birebir alıntı zorunlu. Motor alıntıyı dosyada / çıktıda arar; yoksa madde «karşılanmadı».
- İki örnek alınır. İkisi uyuşmazsa madde «belirsiz».

**En iyi hâli koru**
- İş başında iş klasöründe `git init` + ilk kayıt. Her kapıdan sonra geçen madde sayısı rekor kırdıysa kayıt alınır.
- İş sonunda son hâl rekordan kötüyse rekora dönülür; olay kaydına yazılır.

**İş klasörü dışı**
- Motor, ajanın dokunduğu dış yolları olay akışından toplar; kapı ve denetçi bunları da görür.
- Silme / üzerine yazma öncesi 20 MB'tan küçük dosyaların kopyası iş klasörüne alınır.
- Dışarıda otomatik geri dönüş yapılmaz; her değişiklik sonuç raporunda listelenir.

### 5.6 Tür bazlı ucuz kontroller (hepsi «kesin» sınıfında)
- **Bütün Türkçe çıktılar:** Çince / Japonca / Korece / Kiril harfi varsa FAIL.
  - İstisna: asıl istek ya da girdi dosyaları bu yazıları içeriyorsa (çeviri, Rusça metin vb.) kontrol kapalı.
  - Sohbet ve denetçi yolunda: bir kez yeniden üretim. Ajan yolunda: düzeltme listesine girer.
  - Düşünce metni taranmaz.
- **Boş ya da kesik cevap** (`length`): FAIL.
- **Kod:** sözdizimi (.py / .json / .js), doğrulama komutları, gizli test, proje testleri.
- **PDF:** açılıyor, şifresiz, sayfa sayısı beklenen aralıkta, boş sayfa yok (pypdf).
- **Word:** açılıyor; `{{…}}`, TODO, «eklenecek» kalıntısı yok.
- **Excel:** açılıyor; hata hücresi (`#REF!`, `#DIV/0!` …) yok; talimatta toplam varsa `Decimal` ile bağımsız sağlama.
- **Video / ses:** ffprobe (akış, süre, ses var mı); tam çözme hatasız; siyah / donuk / sessiz bölüm taraması.
- **Araştırma:** çıktıdaki her bağlantı oturumda gerçekten açılmış olmalı; değilse FAIL. Alt soru kapsaması. Tembellik kalıpları.
- **Bilgisayar işi:** eylemden sonra durum geri okunur. Zaman aşımında önce durum sorgulanır; eylem tekrar gönderilmez.

### 5.7 Bağlam yönetimi (motor)
- Vekil her çağrının istem tokenini bildirir.
- İstem, bağlamın %70'ini geçince: süren araç çağrısı bitince oturum kapatılır; motor devir notu yazar; aynı kademede yeni oturum açılır. Bu, kademe yükseltme sayılmaz.
- OpenCode'a `limit.context` gerçek değerin biraz altında verilir (ör. 60.000 / 65.536).

**Devir notu (motor üretir; ham sohbet ve eski düşünceler yok)**
- Asıl istek birebir + özet kimliği.
- Madde durumları (kesin PASS / FAIL / kanıtsız) ve kanıt komutları.
- Değişen dosyalar; son hata imzaları.
- Denenip olmayan yollar (birer cümle); yasak tekrarlar.
- Kalan süre; tek bir sonraki adım.

### 5.8 Sonuç sınıfları (telefon boğulmasın)
- **Doğrulandı:** bütün maddeler kesin PASS. Depo bu durumu yalnız `kanit = kesin` ise kabul eder.
- **Teslim · kesin testi yok** (yeni durum): dosya üreten iş; destek kanıtı + denetçi uygun buldu. Onay sorulmaz; rozetle görünür.
- **Cevap:** bilgi işi (soru, özet, not, araştırma). Rozet «kesin testi yok».
- **Onay bekliyor:** kritik ya da geri alınamaz iş (silme, taşıma, gönderme, para) ve kanıtsız madde var.
- **Danışma:** FAIL kaldı.

### 5.9 Tıkanma bekçisi (gölge kip)
- Bugünkü frenler aynen: aynı araç + girdi 4 kez; aynı hata 3 kez.
- İlk hafta yalnız kayıt (`would_stop`), kesme yok. İki sinyal:
  - Salınım: iş klasörü durumu A → B → A → B.
  - Yakınsamama: son 3 test koşusunda hata kümesi küçülmüyor.
- İlerleyen bekleme sayılmaz (render karesi, ffmpeg zamanı, çalışan test).

### 5.10 `bilgin_mcp.py`
- `claude_sor` ve `gemini_sor` listeden çıkar. Danışmayı yalnız motor yapar.
- `--profil` argümanı: `tools/list` ve `tools/call` aynı izin listesini uygular.
  - kod: notlar, hafıza.
  - belge: dosya okuma, metin işleme, notlar.
  - arastirma: web ara / oku, YouTube, notlar.
  - medya: resim, video, seslendirme (motor önce modeli durdurup belleği boşaltır).
  - bilgisayar: yalnız OpenCode'un komut aracı; MCP yok.
  - sohbet: MCP hiç başlamaz.
- Yanlış profil için tek «araç grubu iste» aracı: işçi onaylarsa yeni oturum geniş profille açılır.
- Ağır kütüphaneler araç içinde yüklenir. Ortam: `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, `PYTHONUNBUFFERED=1`, `-u`. Günlük yalnız stderr.

### 5.11 Windows
- `opencode.exe` askıda başlatılır, kapanınca ağacı öldüren iş nesnesine (Job Object) atanır, sonra sürdürülür. İptalde iş nesnesi kapatılır; yedek `taskkill /T /F`. `llama-server` ağacın dışında.
- OpenCode çıktısı her zaman UTF-8 okunur. Ortamdan `PWD` ve `OPENCODE_SERVER_*` temizlenir.
- Linux'ta bugünkü davranış korunur (testler için).

### 5.12 Enerji ve hız kaydı
- İş başı / sonu NVML enerji sayacı → `gpu_wh`. Okunamazsa «ölçülemedi».
- `ekip_is.motor` JSON'una: `gpu_wh`, tepe bellek, token sayıları, süre, kademe, profil, model, kanıt sınıfı.

### 5.13 Depo 2.0.2
- İş kartında kabul listesi (düzeltilebilir).
- Yeni durum «Teslim · kesin testi yok» ve rozetler.
- Kritik işte liste onayı ve «onay bekliyor» kartı: iki dokunuşlu onay düzeni.
- `bitir`: `dogrulandi` yalnız `kanit = kesin` ise.
- Sunucu'daki 2.0.1 paketi kurulmadı; yerine 2.0.2 konur, 2.0.1 başlatıcısı «eski» uyarısına çevrilir.

### 5.14 Aç / kapa
Her yeni mekanizma `ayar.json`'da tek tek kapatılabilir: kabul listesi, hedefli kontrol turu, denetçi çift örnek, yabancı harf kapısı, bağlam devri, en iyi hâl, tıkanma kaydı, profil filtresi, enerji kaydı.

---

## 6. Testler (sandbox; kodlamadan sonra, hedef yaklaşık 1 saat)

Geçmiş testler yeniden koşulmaz; yalnız değişen yerler.

- **Vekil gövdesi:** kapalı / low / high / xhigh için üretilen gövdede üst düzey `reasoning_effort` yok; çakışan alan yok; bozuk `arguments` onarılıyor.
- **Test oyunu:** ajan kolay test yazıp geçirir → «doğrulandı» **çıkmaz**. Ajan var olan testi değiştirir → iş kalır.
- **Sıra:** kesin kapı geçince kontrol turu koşmuyor; kanıtsız maddede hedefli tur koşuyor; motor komutu kendisi çalıştırıyor.
- **Denetçi:** sahte alıntı → madde düşer; iki örnek uyuşmaz → «belirsiz».
- **Yabancı harf:** çıktıda varsa FAIL; istekte varsa kontrol kapalı.
- **En iyi hâl:** ikinci deneme bozunca rekora dönülüyor.
- **Bağlam devri:** %70'te oturum yenileniyor; devir notu şemaya uygun.
- **Dış klasör:** dışarıda değişen dosya kapıya ve rapora giriyor.
- **İkinci model komutu:** bayraklar bozulmadan üretiliyor.
- **Profil:** izinli olmayan araç `tools/call`'da reddediliyor.
- **Depo:** yeni durum ve rozetler; SQLite ve PostgreSQL kipinde; telefonda 360 px taşma yok.
- **Gerçek küçük modelle uçtan uca** (Qwen3-1.7B): bir iş baştan sona.

**Sandbox'ta sınanamayanlar (açıkça raporlanır):** iş nesnesi, Windows MCP, gerçek model bayrakları, bellek, hız.

---

## 7. İlk gün: `ILK-GUN.cmd` (Asıl bilgisayarda, kurulumdan sonra)

Tek dosya, tek rapor (`ILK-GUN-RAPORU.md`). Kullanıcı çift tıklar; raporu Claude okur, tek satır karar verir.

1. **Açılış:** günlükte CUDA var; paylaşılan GPU belleği 0; 64K'da tepe bellek ve boş pay (hedef ≥ 1 GiB). Sonra 96K denenir.
2. **Kararlılık:** MTP derinlik 1 ile 200 istek, 0 çökme. MTP'siz hızla karşılaştırma.
3. **Düşünme gövdeleri:** dört gövde için HTTP kodu ve düşünce uzunluğu. Bütçe 256'da düşünme kesiliyor mu.
4. **OpenCode + araç sunucusu:** 1.19.3 ile araç 20 kez çağrılır, 20/20. Aynı test 1.19.6 ile de koşulur (yalnız bilgi için).
5. **Durdur:** iş ortasında iptal; 10 sn sonra süreç sayısı başlangıçtaki gibi.
6. **Türkçe:** 50 Türkçe istem; Qwen4 (kapalı ve low) ve Qwen3.6. Yabancı harf oranı.
7. **Düşünce geri gönderimi A/B:** 5 turluk sabit görev, silerek ve koruyarak. HTTP 500 sayısı, yeniden işlenen token.
8. **Süre verisi:** 10 gerçek iş, low ve high. Tur başına düşünme tokeni ve süre (medyan, p95). Süre sınırları p95 × 2 olarak ayarlanır.
9. **Test oyunu:** bilerek çözülemeyen 5 görev; hedef 5/5 «kaldı / belirsiz».
10. **Yükleme kipi:** `mmap` ve `none` hız karşılaştırması.

## 8. Ölçüm aracı (`OLC.cmd`) genişlemesi

- Kollar: yeni motor / eski zincir; Kademe 1 low / high; model: Qwen4 / Qwen3.6 / Qwen3.8-27B.
- 20–30 görev (kod, belge, araştırma, Türkçe metin) × 3 tekrar; gizli test.
- Ölçüler: kesin geçme oranı, «bitti dedi ama kaldı», yabancı harf oranı, bozuk araç çağrısı, geçen iş başına süre ve Wh.
- Kural: Qwen4 Türkçe metinde %5'ten çok sızdırırsa metin profili Qwen3.6'ya geçer. Kalite eşitse hızlı olan seçilir.

---

## 9. 2. faz (şimdi kodlanmaz)

- Düşünceyi geri gönderme (ilk gün A/B sonucuna göre).
- Farklı aileden bağımsız denetçi model.
- Tıkanma bekçisinde gerçek kesme.
- Güç limiti ve uyku eşiği.
- 96–128K bağlam.
- LibreOffice ile Excel yeniden hesaplama; video için 480p ön izleme → onay → tam çıktı.
- Yabancı harfi vekilde tamponlayıp anında yeniden üretme.
- İkinci adayı başka modelle üretme.

---

## 10. Teslim (Opus'tan beklenen)

- `BilginEkip-2.1.0_<tarih_saat>.zip` (Asıl bilgisayar) + `ILK-GUN.cmd` + `OLC.cmd`.
- Depo 2.0.2 paketi Sunucu'ya yerleştirilir (`GUNCELLE-2.0.2.cmd`, `sunucu-denetim` klasöründe).
- Açıklamalı rapor + işlem logu (ayrı .md, saat damgalı); kodlama ve test süreleri; tek satır kurulum kararı.
- GitHub `sistem/` güncellenir (`[skip ci]`).
- Tahmin: kodlama yaklaşık 3 saat, sandbox testleri yaklaşık 1 saat.

---

## Tamamlananlar

- Gerçek kodun incelenmesi; üç araştırma turu; dört incelemenin tartılması.
- Kararların kapanması (bu dosya).

## Açık kalanlar

- Kodlama (Opus).
- Kurulum ve `ILK-GUN.cmd` (kullanıcı, Asıl bilgisayarda).
- Yalnız gerçek donanımda kapanacak sorular: §7'deki 10 test.

## Benden beklenen karar

1. Modeli **Opus**'a çevirip «başla» yazmak.
2. §5.8'deki sonuç sınıfları varsayılan olarak kabul edildi (yanıt gelmediği için). İtirazınız varsa «başla»dan önce yazın.
