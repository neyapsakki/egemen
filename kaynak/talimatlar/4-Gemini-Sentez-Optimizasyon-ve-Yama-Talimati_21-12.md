# CLAUDE İÇİN UYGULAMA TALİMATI: CANLI ÖNCESİ YÜKSEK KALDIRAÇLI OPTİMİZASYON YAMALARI

> **Bağlam:** İki ayrı derin teknik araştırmanın (Gemini + ChatGPT Deep Research) mevcut `Bilgin Ekip 2.0.0` kod tabanımızla çarpıştırılmış, doğrulanmış ve bürokrasiden arındırılmış ortak sentezidir.
> **Hedef:** Tek RTX 4090 + Windows 10/11 üzerinde **"doğrulanmış iş başına en düşük enerji/süre, sıfır sessiz çökme, sıfır hedef sapması"** dengesini en az kodla kurmak.
> **Çalışma Kuralı:** Mevcut mimariyi baştan yazma; aşağıda belirtilen 5 nokta atışı yamayı mevcut dosyalara temiz ve geri alınabilir biçimde uygula.

---

## 1. İKİ ARAŞTIRMANIN ORTAKLAŞTIĞI 4 KRİTİK BULGU (HEMEN DÜZELTİLECEK)

1. **`draft-mtp` derinlik ≥ 2 çökme riski (`llama.cpp#33673`):** Windows + RTX 4090'da Qwen4-35B-A3B üzerinde `--spec-draft-n-max >= 2` CUDA bellek çökmesi üretebiliyor. Canlı başlangıçta `--spec-type none` (kapalı) olmalı; MTP ancak 1. gün stabilite testinden sonra 1 derinlikle denenmeli.
2. **Güvenli VRAM ve KV-Cache tabanı:** `-c 131072` ile başlamak Windows WDDM'de sessiz sistem RAM'ine taşmaya (2–4 tok/sn çakılmasına) yol açar. 35B-A3B hibrit modelde `32.768` bağlam + `F16` KV yalnızca ~0,63 GiB yer tutar. İlk canlı taban `-c 32768 -np 1 -fa on --jinja -ctk f16 -ctv f16 --cache-reuse 0 --spec-type none` olmalı; OpenCode'un `limit.context` ayarı da etkin slot sınırıyla (`32768`) birebir eşlenmeli. (32K yetmezse ikinci basamak `65536 + q8_0`.)
3. **Proxy (`kodcu.Vekil`) örnekleme ve bütçe boşluğu:** OpenCode yolunda örnekleme değerleri düşüyor ve düşünme bütçesi yok; ayrıca `1800 sn` LLM çağrı timeout'u `1200 sn` ajan süresini aşıyor. `llama.cpp` `server-common.cpp` önce `reasoning_budget_tokens` okuyor.
4. **Kod dışı "kendi kendini onaylama" açığı:** Sadece dosya varlığı, sözdizimi veya aynı yerel modelin olumlu JSON yanıtı tek başına `dogrulandi` vermemeli. Zorunlu deterministik kapı yoksa durum `dogrulanamadi` / inceleme olarak işaretlenmeli.

---

## 2. CANLIYA ALMADAN ÖNCE YAPILACAK 5 AZ KODLU YAMA

### Yama 1 — Güvenli `llama-server` Başlangıç Tabanı + NVML Enerji Telemetrisi
* **Başlangıç bayrakları (`ayar.py` / başlatıcı):**
  - Güvenli taban: `-c 32768 -np 1 -fa on --jinja --load-mode mmap --lazy-mode auto -ctk f16 -ctv f16 --cache-reuse 0 --spec-type none`.
  - `-ot per_layer_token_embd=CPU` bayrağını yalnızca GGUF tensör listesinde gerçekten eşleşiyorsa koru; eşleşmiyorsa kaldır.
  - Başlangıçta `llama-server --version`, GGUF adı, etkin bayraklar ve VRAM durumunu logla.
* **Enerji ölçümü (ilk gün güç limiti oynama, sadece ölç):**
  - `nvidia-ml-py` (`pynvml`) ile iş başında/sonunda NVML enerji sayacını (`mJ` → `Wh`) oku; destek yoksa 1 sn aralıklı güç integraliyle hesapla.
  - Sonucu yeni tablo açmadan mevcut `ekip_olay` / `ekip_is.motor` JSON'una `gpu_wh`, `tepe_vram_mb`, `sure_sn`, `uretilen_token` olarak yaz. (Güç limiti taraması — ör. 320W — 1. gün baz ölçümünden sonra 2. fazda yapılacak.)

### Yama 2 — `kodcu.Vekil` (Proxy): Ortak Örnekleme, Dinamik Düşünme Bütçesi ve Süre Kilidi
* Doğrudan çağrı ve OpenCode yolu aynı hazırlık fonksiyonunu kullansın:
  - `fast`: `temp=0.7, top_p=0.80, top_k=20, presence_penalty=1.5`, `enable_thinking=False`, `reasoning_effort="none"`, `reasoning_budget_tokens=0`.
  - `deep` (genel): `temp=1.0, top_p=0.95, top_k=20, presence_penalty=1.5`, `enable_thinking=True`, `reasoning_effort="high"`.
  - `code_deep` (kod): `temp=0.6, top_p=0.95, top_k=20, presence_penalty=0.0`, `enable_thinking=True`, `reasoning_effort="high"`.
* **Düşünme bütçesi (`reasoning_budget_tokens`):**
  - Çakışan `thinking_budget_tokens` alanını temizle; bütçeyi `min(hedef_butce, cap - cevap_rezervi)` olarak ayarla (standart plan/kod: `1024–2048`, zor hata/Kademe 3: `4096`).
  - OpenCode'un arka plan başlık (`title`) çağrılarını yakalayıp `fast` + `max_tokens=256` ile sınırla.
  - Sohbet yolundaki `1.500` token üst sınırını Türkçe kesilmeyi önlemek için `3.072`'ye çıkar.
* **Timeout tutarlılığı:** Tek LLM çağrısının HTTP timeout'u asla kalan ajan süresini (`900/1200 sn`) geçmesin; `1800 sn` değerini kalan süreye dinamik daralt.

### Yama 3 — Sıkıştırmadan Bağımsız Hedef Kilidi (`Constraint Pinning`) ve Şemalı Devir
* **Dış kilit dosyası:** İşin asıl isteğini, `must` (zorunlu maddeler) ve `forbid` (yasaklar: Korgun/Kasa/İşbaşı dokunulmazlığı, çalışma alanı dışı yazma vb.) listesini ajan yazma alanı dışında salt-okunur `HEDEF_KILIDI.json` olarak sakla.
* **Proxy sabitlemesi:** `kodcu.Vekil`, bu kısa (~50–100 token) hedef/yasak bloğunu her çağrıda sistem mesajının sonuna **byte-birebir sabit** (tek kez) eklesin. Sıkıştırma (`compaction`) isteğini ayrıca tanı; özetleme talimatını bozma, bir sonraki normal çağrıda kilidi yeniden doğrula.
* **Kademe 3 katı devir notu:** Yeni oturuma geçerken önceki ajanın serbest özetini sistem talimatı yapma. `motor.py`, geçti/açık kalan maddeleri (`passed` / `open`), son başarısız genel testleri ve kalan bütçeyi katı bir JSON olarak kendisi üretip devretsin.

### Yama 4 — MCP Görev Profili Filtreleme + Native Windows Zırhı
* **MCP profil filtresi (`bilgin_mcp.py`):**
  - 15 aracın tamamını her görevde yükleme. İşçi, görev türüne göre (`kod`, `belge`, `medya`, `arastirma`, `bilgisayar`) izinli 2–4 araçlık alt kümeyi geçirsin; `tools/list` ve `tools/call` bu izin listesini uygulasın. Sade `sohbet` işinde MCP hiç başlamasın.
  - Dış danışmanı (`claude -p` / Gemini CLI) normal MCP araç listesinden çıkar; yalnızca son çare Kademe 5'te işçi tarafından, kişisel veri sızdırmadan çağrılsın.
* **Native Windows süreç ve kodlama güvenliği:**
  - `opencode.exe` ve Python MCP çağrılarını tam yol + argüman listesiyle (`shell=False`), `-X utf8 -u`, `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8` ile başlat; MCP logları yalnız `stderr`'e gitsin, `stdout`/`stderr` eşzamanlı tüketilsin.
  - İşe özel süreç ağacını (`opencode` + alt MCP/shell süreçleri) Windows **Job Object (`KILL_ON_JOB_CLOSE`)** içine al (paylaşılan `llama-server` hariç). İptalde zombi PID kalmadığını ve slotun boşaldığını doğrula.

### Yama 5 — Merkezi Başarı Kapısı + Salt-Gözlem Semantik Tıkanma Bekçisi (`motor.py`)
* **Sahte başarıyı kapat:** `dogrulandi` kararını tek bir merkezi fonksiyona bağla. Zorunlu deterministik kapı yoksa, son çıktı değişmişse, gizli sınav çalışmamışsa veya tek dayanak aynı modelin olumlu JSON yanıtıysa `dogrulandi` verme (`dogrulanamadi` / inceleme). İlk tam geçen çıktıyı dondur; kontrol turunu o kopyada salt-okunur yap.
* **Semantik tıkanma (önce salt gözlem `would_stop`):**
  - Mevcut birebir tekrar frenlerini koru. Ek olarak son 12 adımda şu 4 sinyali hesapla:
    1. `R`: Yazma profilinde okuma oranı ≥ 0.80 ve yeni benzersiz dosya ≤ 1,
    2. `O`: İzinli çalışma alanı durum özetinde (yeni/silinen dosyalar dahil) `A → B → A → B` salınımı,
    3. `E`: Aynı test kapsamında son 3 koşuda hata kümesinin küçülmemesi,
    4. `N`: ≥ 2.048 üretim tokenında yeni somut kanıt (yeni geçen test/madde) olmaması.
  - İlerleyen araçları (FFmpeg `out_time`, render kare sayacı, çalışan test) tıkanma saatinden muaf tut.
  - İlk dağıtımda otomatik öldürme açma; yalnızca `ekip_olay`'a `would_stop` uyarısı yaz ve oturuma tek cümlelik farklı yaklaşım uyarısı ver.

---

## 3. İLK GÜN KOŞULACAK 5 HIZLI DOĞRULAMA TESTİ (CANLI DONANIMDA)

Kurulumdan hemen sonra 15–20 dakikada şu 5 testi koşup sonuçları kaydet:
1. **T1 (VRAM & Bayraklar):** `nvidia-smi -q -d POWER`, güvenli taban (`32K + F16 + MTP off`) ile açılış, `/props` kontrolü ve kısa Türkçe istek. Sessiz RAM taşması (WDDM fallback) olmadığını doğrula.
2. **T2 (Proxy & Bütçe):** Aynı Türkçe araç çağrısını doğrudan ve OpenCode üzerinden geçir; `fast` (0), `64` ve `512` token düşünme bütçelerinin gerçekten ayrıştığını ve araç JSON'unun kesilmediğini gör.
3. **T3 (Windows MCP & İptal):** Boşluklu Türkçe isimli klasörde (`Çığ Örneği`) dosya yaz/oku, yasak bir MCP aracını çağırmayı dene (reddedilmeli), çalışan uzun alt süreci iptal edip artık PID kalmadığını doğrula.
4. **T4 (Kilit & Sahte Başarı):** Küçük bağlamda sıkıştırma sonrası yasak dosyaya dokunma isteğinin reddedildiğini ve bozuk çıktıda modelin `gecti: true` yanıtının `dogrulandi` üretmediğini doğrula.
5. **T5 (Enerji & WOL):** Kısa bir işte NVML `gpu_wh` kaydının oluştuğunu ve uykudan Wake-on-LAN ile iş çekme akışının çalıştığını doğrula.

---

## 4. CANLI ÖLÇÜMDEN SONRAYA BIRAKILACAK 2. FAZ (ŞİMDİ KODLAMA)

Aşağıdakiler ilk gün kurulumunu geciktirmemek için 2. faza bırakıldı:
* **GPU Güç Limiti Taraması (320W / 300W) ve Otomatik Uyku Eşiği:** T1–T5 baz ölçümlerinden sonra tek değişkenli ölçülerek açılacak.
* **Kod Dışı Alan Kapıları (Excel LibreOffice yeniden hesaplama, PDF `qpdf`/raster, Video 480p proxy + `ffprobe` senkron, Araştırma kaynak kimliği eşleştirme):** İlgili görev tipi canlıda kullanılmaya başlandığında tek tek eklenecek.
* **Otomatik Tıkanma Kesici & `64K + Q8_0` / `MTP=1` Yükseltmesi:** Gerçek `would_stop` logları ve 8 görevlik `olc.py` ölçümü görüldükten sonra açılacak.

---

## 5. SENDEN İSTEDİĞİM İLK ÇIKTI

Uzun özet veya teorik açıklama yazma. Doğrudan **Yama 1 → Yama 5** sırasıyla:
1. Mevcut kod tabanında hangi dosyalara dokunacağını 5–10 satırda listele,
2. **Yama 1 + Yama 2**'nin doğrudan uygulanacak kod değişikliklerini üret.