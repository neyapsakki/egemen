# ChatGPT'nin «Egemen AI» incelemesi: değerlendirme ve birleştirme

**Tarih:** 21.12.2026 19:05

**Karşılaştırılanlar:**
- ChatGPT raporu (`EgemenAI-Derin-Teknik-Arastirma-2026-12-21.md`).
- Bizim Deep Research raporumuz (bugün 18:2x).
- Gerçek kodumuz (`motor.py`, `kodcu.py`, `bilgin_mcp.py`, `ayar.py`).

ChatGPT'nin en kritik iki kaynağını kendim açıp okudum: llama.cpp #33673 hata kaydı ve RTX 4090 Qwen4 ölçüm deposu.

---

## 1. Kısa hüküm

- **Faydalı ve ciddi bir inceleme.**
  - Yaklaşık yarısı bizim raporu doğruluyor.
  - Yaklaşık dörtte biri bizde olmayan, gerçekten değerli bilgi.
  - Kalanı fazla bürokratik ya da genel.
- **Bizim rapordan güçlü olduğu yer:** Asıl modelimiz (Qwen4-35B-A3B) için **RTX 4090 + Windows'a özel gerçek kayıtlar** buldu. Bizim rapor bunları kaçırmış.
- **Zayıf yeri:**
  - Kodu görmeden yazılmış; kendisi de söylüyor.
  - Bazı önerileri tek kişilik ev sistemi için ağır (her yerde kira / hash / UNKNOWN onayı).
  - Bizim raporun bulduğu bazı hayati ayarları atlamış: hibrit modelde `--cache-reuse`'un yok sayılması ve `--ctx-checkpoints`, «Prefer No Sysmem Fallback», sunucu tarafı `--reasoning-budget`.
- **Sonuç:** İki rapor birbirini tamamlıyor. Birleştirilmiş liste aşağıda.

---

## 2. Kaynağını açıp doğruladığım, kesin alınacak bulgular

### 2.1 Bizim ayar Qwen4 + MTP derinlik 2 ile RTX 4090 Windows'ta çöküyor

- llama.cpp #33673 açık kayıt; Aralık 2026 itibarıyla düzeltilmemiş.
- Qwen4-35B-A3B'de `--spec-draft-n-max 2–3` ile «CUDA illegal memory access» çöküşü oluyor.
- Windows 11 + RTX 4090 kullanan iki kişi bildirmiş. Birinde Windows tamamen çökmüş (VIDEO_TDR_FAILURE).
- **Derinlik 1 bütün raporlarda temiz.** Bedeli yaklaşık %4–15 daha yavaş üretim.
- **Bizim kod:** `ayar.py` → `--spec-draft-n-max 2`. **Bu 1'e inmeli.** Ya da MTP kapalı başlanıp ölçülmeli.

### 2.2 Doğru model dosyası: Q4_K_XL değil IQ4_XS

Kaynak: adeism ölçümü. Donanım bizimkiyle aynı: RTX 4090, i9-13900K, Windows 11. Tek fark RAM'in 128 GB olması.
- **UD-Q4_K_XL (33,75 GiB) 24 GB'a sığmıyor.**
  - Uzmanlar PCIe üzerinden akıyor.
  - 120K bağlamda 86,6 token/sn.
- **UD-IQ4_XS (29,84 GiB) sığıyor.**
  - Yaklaşık 19,2 GB ağırlık VRAM'de kalıyor.
  - Çok daha hızlı.
- **Bizim kod:** `model.dosya` ayarda boş. Kurulumda **IQ4_XS** seçilmeli.

### 2.3 `-ot per_layer_token_embd=CPU` Qwen4'te gerçekten gerekli

- Qwen4'te yaklaşık 11 GB'lık «katman başına token gömme» tablosu var. Bu bayrak onu CPU'da tutuyor.
- **Bizim raporun «Qwen'de eşleşmeyebilir» dediği yer Qwen4 için yanlış.** ChatGPT'nin «açılış logunda eşleşme sayısını kontrol et» önerisi doğru.
- **Bizim kod:** Bayrak zaten var. Kalsın.

### 2.4 `--load-mode mmap` yerine `none` önerisi

- Aynı ölçüm deposu `--load-mode none` öneriyor. Gerekçe: `auto` / `mmap` uzmanları sayfalanabilir RAM'e koyuyor.
- Ayrıca açık bir MoE önbellek boyutu (`--moe-cache-mib`) veriyor.
- **Bizim kod:**
  - `--load-mode mmap` kullanıyor; ölçümle `none` ile karşılaştırılmalı.
  - `ayar-bul` zaten `--moe-cache-mib` yazacak şekilde hazırlanmış.

### 2.5 KV önbelleği: int8 / q8, f16'dan hızlı çıktı

- Ölçüm deposuna göre int8 / q8 KV, bu kurulumda f16'dan hızlı. Sebebi uzman önbelleğine yer açması.
- Bizim rapor da `-ctk q8_0 -ctv q8_0` öneriyordu. **İki kaynak aynı yönde.**

### 2.6 Sessiz CPU'ya düşme

- CUDA 13 çalışma dosyaları PATH'te yoksa llama-server **sessizce CPU'ya düşüyor.**
- İlk gün testine eklenmeli: açılış logunda «CUDA» cihazı görüldü mü.

---

## 3. ChatGPT'den alınacak tasarım fikirleri (doğru ve bizde eksik)

**A. «Yalnız modelin onayı = başarı değil»**
- **Bizim koddaki gerçek açık:** `motor._son` içinde test yoksa ve dosya değiştiyse, yalnız LLM incelemesinin «geçti» demesi işi **«doğrulandı»** yapıyor. Bu bizim 1 numaralı kuralımıza («bitti kararını test verir») aykırı.
- **Öneri:**
  - Kesin kapı yoksa sonuç «doğrulanamadı / taslak» olsun.
  - Kritik işte `ekip_onay` ile telefona sorulsun.

**B. «En iyi hâli dondur»** (aşırı düşünme sonrası bozma, negative flip)
- **Bizde:** Kademe 2 ve 3 dosyaların üstüne yazıyor. İkinci deneme birinciden kötüyse geri dönüş yok.
- **Öneri:**
  - Her kapıdan sonra «şu ana kadarki en iyi hâl» (en çok test geçen) kopyalansın.
  - Sonuç kötüleşirse o hâle dönülsün.

**C. Dış danışman ajanın araç menüsünden çıkmalı** (iki rapor da aynı şeyi söylüyor)
- **Bizde:** `bilgin_mcp.py` içinde `claude_sor` ve `gemini_sor` araçları ajana açık. Ajan kişisel veriyi kendi kararıyla dışarı yollayabilir.
- **Öneri:** Bu iki araç MCP listesinden çıksın. Danışmayı yalnız `motor.py` (Kademe 5) yapsın.

**D. Windows'ta süreç ağacı**
- **Bizde gerçek hata:**
  - `opencode.cmd` → `cmd /c` ile başlatılıyor.
  - `p.kill()` yalnız `cmd`'yi öldürüyor.
  - Asıl OpenCode (node) ve MCP süreçleri **arkada yaşamaya devam ediyor**: «Durdur»dan sonra GPU'yu kullanmayı sürdürebilir.
- **Öneri:**
  - Gerçek `opencode.exe` / node yolu kullanılsın.
  - Süreç **Windows Job Object** içinde başlatılsın; iptalde bütün ağaç ölsün.
  - Yedek olarak `taskkill /T /F`.

**E. Tıkanma bekçisi önce «gölge kip»te**
- İlk hafta yalnız «burada keserdim» kaydı yazılsın, gerçekten kesmesin. Gerçek işlerle eşikler ayarlanınca açılsın.
- Bizim raporun YUMUŞAK → SERT kuralıyla birleşir.
- Render / indirme gibi **ilerleyen bekleme** tıkanma sayılmasın.

**F. Enerji ölçümü**
- NVML sayaç farkı ile iş başına GPU Wh.
- Sayaç okunamazsa saniyelik güç örneklerinden tahmin.
- Sistemin tamamı için bir kez **priz ölçer** kalibrasyonu.
- Uyku eşiği formülü: `başabaş_sn = 3600 × ek_uyanma_Wh / (sıcak_W − düşük_W)`.

**G. Araç şeması maliyetini ölçme yöntemi**
- llama-server `/apply-template` + `/tokenize` ile «15 araç» ve «profil araçları» istemlerini sayıp farkı bulmak.
- Tahmin yerine gerçek sayı verir.

**H. Kod dışı kapılara ekler**
- `qpdf --check`.
- Excel'de bağımsız Decimal toplamı.
- PC otomasyonunda «zaman aşımında önce durumu sorgula, eylemi **tekrar gönderme**».
- Not yazınca geri okuma.

**I. Küçük tutarsızlık**
- `FREN`'de düşünme çağrısı zaman aşımı 1.800 sn, ajan süresi 1.200 sn.
- Çağrı süresi ajan süresini geçmemeli.

---

## 4. İki rapor arasında çelişen noktalar ve önerdiğim karar

**Başlangıç bağlamı: 32K mı, 131K mı?**
- ChatGPT: 32K ile başla, sonra 64K, sonra 128K.
- Bizim rapor: 131K kalsın.
- **Karar:** Ölçüm 32K → 64K → 128K basamaklarıyla yapılsın. Canlıda ölçümün seçtiği değer kullanılsın.

**MTP**
- ChatGPT: kapalı başla.
- Bizim rapor: n-max 2/3.
- **Karar:** Çökme kaydı nedeniyle **en çok 1.** Kapalı ile 1 karşılaştırılsın.

**Güç limiti**
- ChatGPT evrensel bir sayı vermiyor.
- Bizim rapor LLM için 300–320 W diyor, ama satıcı bloglarından.
- **Karar:** Fabrika ayarı → 300 → 250 → 350 W sırasıyla Wh/iş ölçülsün; sonra sabitlensin.

**Model boşta boşaltma**
- İki rapor da şimdilik kapalı kalsın diyor.
- **Karar:** Kapalı. Tasarruf, PC'nin uyku / Wake-on-LAN politikasından alınsın.

**Sıkıştırma kancasının adı**
- ChatGPT: OpenCode V1'de kanca adları değişmiş (`ctx.session.hook("compaction")`).
- Bizim rapor: `experimental.session.compacting`.
- **Karar:** OpenCode sürümü sabitlensin, o sürümün belgesine göre yazılsın. Sıkıştırmadan sonra hedef kilidinin hâlâ bağlamda olduğu ilk gün testinde doğrulansın.

**Örnekleme değerlerinin sahibi**
- ChatGPT: vekil hepsini ezsin (politika bizde).
- Bizim rapor: yalnız eksikleri doldursun.
- **Karar:** **Vekil ezsin.** OpenCode'un ne gönderdiği sürümden sürüme değişiyor; tutarlılık için değerler bizde olsun.

---

## 5. Alınmayacak ya da hafifletilecekler (bürokrasi)

- **Her işe kira nesli / epoch:** tek işçi var. Bugünkü «yarım işi geri al» yeterli. İkinci işçi gelirse yapılır.
- **Her madde için PASS / FAIL / UNKNOWN + UNKNOWN'da insan onayı:** her işte telefona soru yağar. Yalnız **kritik** ya da dış etkili işte uygulansın. Ötekilerde «taslak» olarak teslim yeterli.
- **Her çıktıya SHA-256 bağlama, kanıtı özete bağlama:** kayıt için iyi, ama ilk aşamada gereksiz yük.
- **Undervolt:** ilk aşamada yok. İki rapor da böyle diyor.

---

## 6. Birleştirilmiş «canlıdan önce ilk 6 yama» (öneri; kod henüz yazılmadı)

1. **Motor ayarları:**
   - MTP derinliği en çok 1.
   - Model **IQ4_XS**.
   - `-ctk q8_0 -ctv q8_0`.
   - `--cache-reuse` kaldırılsın, `--ctx-checkpoints` / `--checkpoint-min-step` / `--cache-ram` açıkça verilsin.
   - Güvenlik tavanı olarak `--reasoning-budget`.
   - `--load-mode none` ile `mmap` karşılaştırması ölçülsün.
   - `llama-server.exe` için «Prefer No Sysmem Fallback».
2. **Vekil (`kodcu.Vekil`):**
   - Örnekleme değerleri profil profil gönderilsin.
   - İstek başına düşünme bütçesi.
   - Boş cevap + `finish_reason=length` gelirse düşünmesiz tekrar.
   - Sabit «hedef kilidi» sistem bloğu.
3. **Başarı kuralı (`motor.py`):**
   - Yalnız model onayı «doğrulandı» vermesin.
   - «En iyi hâl» dondurulsun ve gerekirse ona dönülsün.
   - Tür bazlı ucuz kapılar: belge, medya, araştırma, sohbet.
4. **Güvenlik:** `claude_sor` / `gemini_sor` araçları ajandan çıksın; yalnız motor çağırsın.
5. **Windows:**
   - `.cmd` yerine gerçek yürütülebilir dosya.
   - Job Object ile süreç ağacı.
   - Çıktı UTF-8 okunsun.
   - MCP için `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`.
   - OpenCode sürümü sabitlensin.
6. **Ölçüm:**
   - NVML iş başı Wh ve token sayaçları `ekip_olay`'a yazılsın.
   - Tıkanma bekçisi gölge kipte çalışsın.
   - Görev profiline göre araç listesi.

**İlk gün testleri** iki raporun birleşimi. Bu 5 testin hepsi Asıl bilgisayarda kurulumdan sonra koşulur:
1. Açılış logu: CUDA, MTP, PLE ve checkpoint görünüyor mu; paylaşılan GPU belleği yaklaşık 0 mı.
2. MTP kapalı / 1 × güç limiti × Türkçe istemler.
3. Düşünme bütçesi alanı gerçekten işliyor mu.
4. Türkçe adlı dosyada OpenCode + MCP; «Durdur»dan sonra artık süreç sayısı 0.
5. Sıkıştırma sonrası hedef kilidi korunuyor mu; tıkanma bekçisi doğru işaret veriyor mu.

---

## 7. Benden beklenen karar (sorular)

1. Bölüm 6'daki 6 yamanın hepsi Bilgin Ekip **2.1** olarak tek pakette yapılsın mı? Tahmin: kodlama yaklaşık 1,5 saat, test yaklaşık 45 dk.
2. Model dosyası olarak **Qwen4-35B-A3B UD-IQ4_XS** seçilsin mi? Kanıtı en güçlü olan bu. Qwen3.6-35B-A3B yedek kalır.
3. Bölüm 5'te «alınmayacak» dediklerime katılıyor musunuz?
