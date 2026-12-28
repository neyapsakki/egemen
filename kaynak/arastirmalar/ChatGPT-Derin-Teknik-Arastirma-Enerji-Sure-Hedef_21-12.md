# Egemen AI | Doğrulanmış iş başına enerji, süre ve hedefe bağlılık

**Karar tarihi 21 Aralık 2026 · Windows işçi · Tek yazıcı · Yerel çıkarım**

**[Çıkarım] İlk canlı yapılandırma adayı** — Qwen3.5-35B-A3B Q4_K_M, 32.768 bağlam, tek slot, Flash Attention açık, F16 KV, MTP kapalı, kaydırmalı tekrar kullanımı kapalı, kartın fabrika güç ayarı. Başlangıçta yerleşim gerçekten GPU’ya sığmazsa aynı bağlamda Q8_0 KV ve ardından 27B kontrolü. Bu bir karşılaştırma tabanı. Kazananı Türkçe kabul testleri belirleyecek.

**[Çıkarım] Canlı kullanımı engelleyen koşul** — Bir dosyanın varlığı, sözdizimi veya aynı modelin olumlu JSON yanıtı bütün görevin geçtiği anlamına gelmemeli. Özellikle sohbet, dış eylem ve araştırmada doğrulanamayan maddeyi açık bırak. Zorunlu kapı yoksa otomatik başarı da yok.

**[Çıkarım] Kapsam** — Mimari girdisi kullanıcının aktardığı kod davranışıdır. Proje deposu, kurulu derlemeler, gerçek MCP şemaları ve hedef bilgisayar incelenmedi. Önerilen alanlar ve sözde kod mevcut dosyalara uygulanmış yama değildir. Aşağıdaki her paragrafın veya tablo satırının etiketi o birimin tamamını kapsar. Kaynak anahtarları sondadır. Üretici tavsiyesi, vaka bildirimi ve laboratuvar sonucunun kapsamı ayrıdır.

## 0 · Başarı hesabı ve değişmezler

[Çıkarım] A1 enerji/efor, A2 tıkanma, A3 kalite, A4 hedef kaybı, A5 profil/Windows. Her bağımsız kullanıcı işi için en fazla bir kabul say. Yeniden denemeleri, kontrol turunu, başarısız adayları, dış danışman beklemesini, uyanmayı ve son doğrulamayı maliyete dahil et. Aynı test kümesi ve aynı geliş zamanlarıyla karşılaştır.

```text
ok_i = geçerli iş sahipliği AND bütün zorunlu madde kimlikleri PASS
       AND kanıtlar son çıktı özetine bağlı AND yasak ihlali yok
goodput_Wh = sum(ok_i) / sayaç_dönemi_toplam_Wh
Wh_kabul = sayaç_dönemi_toplam_Wh / sum(ok_i)
goodput_saat = sum(ok_i) / geçen_saat
T_uçtan_uca = son_durum_zamanı - kuyruk_kabul_zamanı
```

[Çıkarım] Başarı yoksa Wh/kabul sonsuz, enerji kaydı eksikse metrik bilinmiyor. GPU ve priz serilerini ayrı hesapla, birbirine ekleme. Prizde iş istasyonunun tüm çevrimini ölç. Sürekli açık laptopu ayrıca raporla. Bulutun enerjisi görünmüyorsa yerel enerji etiketi kullan ve dış danışmanlı koşuları ayır. Çakışan işlerin duvar sürelerini toplama. Bekleme enerjisini her işe tekrar yükleme.

[Çıkarım] Önce yanlış kabul, kaçırılan zorunlu madde, gizlilik ihlali, tekrarlanan dış etki ve kullanıcı düzeltme dakikasını karşılaştır. Bunlar kötüleşirken enerji tasarrufunu kazanç sayma. Sonra profil başına kabul oranı, p50/p95 süre, Wh/kabul ve kuyruk beklemesine bak. Eşit kalitede hem daha yavaş hem daha pahalı adayı ele. Biri hızlı diğeri ucuzsa kullanıcı süre hedefini sağlayan en düşük Wh/kabulü seç. Kolay sohbetlerin payını artırarak toplu başarıyı yükseltme.

## 1 · Motor, bellek, güç ve uyku

### 1.1 Belleği dosya adına göre tahmin etme

[Literatür] Qwen3.5 ve 3.6 35B-A3B metin yapılandırmaları 40 ana katman, her 4 katmanda tam dikkat, 2 KV başı ve 256 baş boyutu bildiriyor. Qwen3.5-27B için karşılıkları 64, 4, 4 ve 256. Yoğun 27B burada uzman yönlendirmesi olmayan modeli tanımlar. Dikkat düzeni yine hibrittir. Qwen4 için aynı formülün parametrelerini kopyalama. [Q1–Q3, B1]

[Çıkarım] Yalnız tam dikkat için yaklaşık KV baytı = T × L_tam × H_kv × (d_k × b_k + d_v × b_v). GGML bloklarındaki ölçekler dahil F16 için 2, Q8_0 için 34/32, Q4_0 için 18/32 bayt/değer kullanıldı. Tek slot, eşit K/V boyutu ve iki tarafta aynı tür varsayıldı. [L4]

| Model ve KV | 32.768 token (GiB) | 65.536 token (GiB) | 131.072 token (GiB) | Kanıt |
|---|---:|---:|---:|---|
| 35B F16 | 0,625 | 1,250 | 2,500 | [Çıkarım] Q1/Q2 |
| 35B Q8_0 | 0,332 | 0,664 | 1,328 | [Çıkarım] Q1/Q2 |
| 35B Q4_0 | 0,176 | 0,352 | 0,703 | [Çıkarım] Q1/Q2 |
| 27B F16 | 2,000 | 4,000 | 8,000 | [Çıkarım] Q3 |
| 27B Q8_0 | 1,063 | 2,125 | 4,250 | [Çıkarım] Q3 |
| 27B Q4_0 | 0,563 | 1,125 | 2,250 | [Çıkarım] Q3 |

[Literatür] Unsloth dosya listelerinde ilgili Q4_K_M dosyaları yaklaşık 22 GB ve 16,7 GB. Dosya boyutu bir VRAM ölçümü değildir. [Q4, Q5]

[Çıkarım] Tüm dosyayı kaba ağırlık vekili sayarsak 131.072 F16’da 35B yaklaşık 20,49 + 2,50 = 22,99 GiB, 27B yaklaşık 15,55 + 8 = 23,55 GiB eder. Ekran, CUDA çalışma alanı, grafik tamponları, GDN durumu, geri dönüş için durum kopyaları, varsa MTP ve görüntü projektörü henüz hesaba girmedi. Bazı tensörlerin CPU’da kalması ters yönde fark yaratır. 27B daha küçük dosyayla daha büyük uzun-bağlam KV yükü getirebilir. A3B her adımın etkin ağırlık miktarını anlatır, bütün uzmanları VRAM hesabından çıkarmaz.

[Ölçülmüş] adeism donanım denetimi, 2026/12, bağımsız topluluk kaydı [B1]. Windows 11, RTX 4090, i9-13900K, **128 GB RAM**, Qwen4-35B-A3B UD-Q4_K_XL, llama.cpp b12966, F16 KV, 149.248 havuz. 2.000 girdi tokenında 101,7 üretim tokenı/sn ve 23.746 MiB tepe, 120.036 girdide 86,6 token/sn ve 23.834 MiB tepe. Uzman aktarımı bulunan bu deneydeki 33,75 GiB paket, 64 GB hedef makinenin 35B Qwen3.5 dosyasıyla eşdeğer değildir. Bu satırlar enerji ölçümü içermez.

[Ölçülmüş] ggml-org #33673, 2026/12, kullanıcı tekrarı [B2]. Windows RTX 4090, b12973, tek slot Qwen4 görüntü açıklamasında MTP derinliği 3 ile 29 isteğin 7’sinde çökme, derinlik 1 ile 16 istekte çökme görülmemiş. Aynı kayıtta derinlik ≥2 için başka yeniden üretimler var. Güncel derlemenin veya Qwen3.5’in aynı kusuru taşıdığı sonucu çıkmaz.

### 1.2 Bayrak denetimi

[Literatür] Güncel upstream sunucudaki seçenek anlamları ve koşullar [L1–L3, L5]. Dağıtılan .exe sürümünde destek ayrıca sınanmalı.

| Bayrak | Karar ve kabul ölçütü | Kanıt |
|---|---|---|
| `-c 131072 -np 1` | Tek slot kalsın. 32K → 64K → 128K basamaklarında hem ayrılan havuzu hem gerçekten doldurulan tokenı kaydet. OpenCode model sınırını etkin slot sınırıyla eşle. | [Çıkarım] |
| `-fa on --jinja` | Açık başla. Başlangıç logunda seçilen kernel, şablon ve araç çağrısının gerçek dönüşünü denetle. | [Çıkarım] |
| `--load-mode mmap --lazy-mode on` | mmap dosya eşleme yöntemidir. Lazy yalnız uygun tensör satırlarını talep üzerine okur ve mmap ister. Otomatik uzman sıkıştırması sağlamaz. | [Literatür] L1 |
| `-ot per_layer_token_embd=CPU` | GGUF tensör listesinde desen eşleşme sayısını çıkar. Sıfırsa kaldır. Eşleşirse GPU/CPU tampon farkını ve sayfa hatalarını karşılaştır. Bunu genel MoE aktarımı sayma. | [Çıkarım] |
| `--cache-reuse 256` | Prompt cache açıkken en az bu uzunlukta parçaları KV kaydırmayla tekrar kullanmayı dener. Ortak başlangıç önekinin normal kullanımı ayrı mekanizmadır. Hibrit bellek kaydırma kararını dikkat belleğine devreder. Multimodal içerik, paylaşılan hücreler veya kaydırma eksikliği engel olabilir. | [Literatür] L1/L3/L5 |
| `--spec-type draft-mtp --spec-draft-n-max 2` | Gerçek MTP ağırlığı, model mimarisi, sunucu ve CUDA yolunu ayrı doğrula. Kapalı → 1 → 2. Kabul edilen/taslak token, toplam süre, tepe bellek, bozuk araç JSON’u ve iptal sonrası yeniden kullanımı ölç. | [Çıkarım] B2 |
| `-ctk q8_0 -ctv q8_0` | Aynı bağlamda F16 ile eşleştir. V türü/kernel kabul edilmezse F16’ya dön. Q4 yalnız kapasite sorunu sürerse Türkçe uzun belge, sayı ve araç argümanlarıyla sınansın. | [Çıkarım] |

[Çıkarım] Başlangıç komutu, PowerShell’de model yolu önceden atanmış olmalı. Her seçeneği yerel yardımda doğrula. Yerleşim otomatiğinin yaptığı değişiklikleri logdan al.

```powershell
& .\llama-server.exe --version
& .\llama-server.exe --help
& .\llama-server.exe -m $Model --host 127.0.0.1 --port 8090 -c 32768 -np 1 -fa on --jinja --load-mode mmap --lazy-mode auto -ctk f16 -ctv f16 --cache-reuse 0 --spec-type none
```

[Çıkarım] Üç ayrı tekrar oynatımı yap. Aynı sabit önek + yeni son mesaj, ortası değişmiş uzun metin + aynı son blok, sıkıştırma sonrası yeni geçmiş. Her birinde soğuk ve sıcak ilk token süresini, yeniden hesaplanan girdi tokenını ve görev doğruluğunu kaydet. GDN/DeltaNet’in önceki sıralamaya bağlı durumunu sıradan KV parçaları gibi elle taşıma. Kaydırma izni yüksek isabet garantisi vermez. Aynı slotta farklı kullanıcıya ait durumun karışmadığını sentetik işaretlerle denetle.

[Literatür] NVIDIA Windows sistem belleğine geri düşmenin performans maliyetini ve uygulama bazlı sürücü ayarını açıklıyor. [N3]

[Çıkarım] Dedicated/shared GPU memory, işlem RAM’i, disk sayfa hataları, CPU tamponları ve üretim hızını birlikte izle. Paylaşılan bellek artışı tek başına taşma kanıtı sayılmaz. Yalnız deneme profilinde uygulama bazlı geri düşmeyi kapatıp açık bellek hatasını kontrol et. Sistem genelinde değiştirme. Hatalı koşuyu aynı ayarla yeniden başlatıp durma.

### 1.3 Enerji defteri ve GPU sahipliği

[Ölçülmüş] Gaming PC NAVI, 2025/02 [B3], RTX 4090 Stable Diffusion testinde 303,4 W ve 4 dk 2,3 sn bildirdi. Bu belirli üretim işidir, optimum güç sınırı veya ComfyUI video sonucu değildir.

[Ölçülmüş] The Illusion of Power Capping, 2026/10 sürümü [B4], H200 ve vLLM eager deneyinde üretim fazının çoğu koşulda güç sınırına ulaşmadığını, SM frekans kontrolüyle en iyi durumda %32 üretim enerjisi kazancı bildirdi. Kart, sunucu ve iş yükü farklı. Bu oran 4090 hedefi değildir.

[Çıkarım] Aşağıdakiler deney noktalarıdır. Fabrika sınırını ve sürücünün izin verdiği aralığı aşanları atla. Gerçek kartta doğrulanmış evrensel watt/volt değeri bulunmadı.

| Yük | Deney sırası | Ölçüt | Kanıt |
|---|---|---|---|
| LLM | Mevcut → 300 → 250 → 350 W | Uzun prefill ve kısa decode ayrı, son karar Wh/kabul | [Çıkarım] |
| ComfyUI / video difüzyon | Mevcut → 350 → 300 W | Sabit seed, adım, çözünürlük ve iş akışıyla Wh/geçen klip | [Çıkarım] |
| FFmpeg | Önce mevcut, GPU filtreli işte 300 W denemesi | CPU, NVENC [N5] ve CUDA filtrelerini ayrı ölç. Aynı çıktı kalite şartında priz Wh/dk | [Çıkarım] |
| Undervolt | İlk faz kapalı | Kart başına kararlılık, CUDA hatası ve çıktı doğruluğu ölçülmeden sabit voltaj verme | [Çıkarım] |

[Literatür] NVML toplam enerji, desteklenen kartlarda sürücü yüklenmesinden itibaren mJ döndürür. Güç limiti uygulanabilirliği ve alt/üst sınırlar cihaza bağlıdır. Python dağıtımı olarak nvidia-ml-py, içe aktarma adı olarak pynvml kullanılır. [N1, N2, N4]

[Çıkarım] İşçi başına tek NVML bağlantısı aç. UUID ile kartı sabitle. Sayaç başı/sonunu süreç dışındaki işçi alsın. Aşağıdaki hesapta güç örnekleri zaman damgalı mW, zaman monoton saniyedir.

```python
def gpu_wh(start_mj, end_mj, points, same_driver, coverage_ok):
    if same_driver and None not in (start_mj, end_mj) and end_mj > start_mj:
        return (end_mj - start_mj) / 3_600_000, "nvml_counter"
    if not coverage_ok or len(points) < 2:
        return None, "missing"
    joule = sum((p + q) * (b - a) / 2000
                for (a, p), (b, q) in zip(points, points[1:]))
    return joule / 3600, "power_integral_estimate"
```

[Çıkarım] Destek yoksa yaklaşık 1 sn aralıklarla nvmlDeviceGetPowerUsage örnekle. İlk/son sınır, artan zaman, geçerli güç, boşluk ve sürücü yeniden başlama denetimini coverage_ok içinde yap. Kısa istekleri birlikte ölç. Aynı karttaki diğer süreçler sayaca dahildir. Sayaç çevrimini kontrol için 300 W × 120 sn = 36.000 J = 10 Wh. WOL öncesi ve CPU ağırlıklı süreleri priz ölçer yakalar.

[Çıkarım] Mevcut ekip_olay kaydına iş/deneme/evre kimliği, yapı parmak izi, giriş/çıkış/cache/draft sayaçları, tepe VRAM, GPU Wh, priz Wh, ölçüm kaynağı, süre, son kapı ve iptal nedeni ekle. Ham istemi, gizli testi veya düşünme metnini kaydetme. Güç sınırını değiştirirsen önceki değeri sakla, uygulananı geri oku, finally ve sonraki açılışta geri yükle. Yetki yoksa ölçümle devam et.

### 1.4 Boşta kalma

[Literatür] Sunucu uyku özelliği --sleep-idle-seconds ile yönetilebilir. Windows 10’da açıkça istenen uyku/hibernasyon ve hızlı başlatmalı kapatma WOL bakımından farklıdır. [L1, W1]

[Çıkarım] İlk ölçümde bosta_bosalt_dk=0 kalsın. Kuyruk boş, aktif kira yok, kullanıcı PC’yi kullanmıyor ve doğrulanmış WOL varsa 15 dk uyku adayını dene. PC başka sebeple açık kalacaksa 5 dk model boşaltmayı ayrı dene. Uygulama zamanlayıcısı ile sunucu uykusundan yalnız birini çalıştır. Sağlık sorgusunun modeli uyandırıp uyandırmadığını ölç. Ağır GPU render öncesinde süre beklemeden modeli boşalt, VRAM’in gerçekten düştüğünü doğrula. LLM’in tool sonucu beklediği sırada kaynak kilidini tutması render’ı kilitlememeli.

[Çıkarım] Başabaş boşluk sn = 3600 × ek_geçiş_Wh / (sıcak_W − düşük_durum_W). Payda pozitif değilse enerji gerekçesi yok. Örneğin 0,5 Wh ve 30 W fark 60 sn verir. Beklenen **kalan** boşluk bu süreyi aşmalı, uyanma gecikmesi hedefe sığmalı. Model boşaltma ve PC uykusu için ayrı hesapla. Laptop uyku iznini kaydetsin, yeni iş gelirse WOL’u işçi kalp atışı dönene kadar sınırlı tekrarlasın. PC son anda kuyruğu yeniden kontrol etsin. 3 sn pull süresi yalnız uyanık işçinin sorgu aralığıdır.

## 2 · kodcu.Vekil ve dinamik efor

[Literatür] İncelenen OpenAI Chat Completions dönüştürücüsü önce reasoning_budget_tokens, sonra thinking_budget_tokens okuyor. -1 sunucu varsayılanına dönüyor. Düşünme bitiş etiketi kümesi boşsa örnekleyiciye bütçe aktarılmıyor. none ve off kapatma dallarında. high değeri şablona bağlı. Araçlar ve streaming birlikteyken logprobs isteği bu kodda reddediliyor. [L2, yaklaşık 1591–1640. satırlar]

[Çıkarım] Önce proxy’de gerçek endpoint’i, model kimliğini, gelen alan adlarını ve etkin değerleri izle. Aşağıdaki örnek yalnız doğrulanmış /v1/chat/completions ve Qwen3.5/3.6 profili içindir. Responses veya Anthropic isteklerine aynı gövdeyi ekleme. Kullanıcıya ait daha sıkı limitleri koru. İşçi politikasını model parametresiyle aşma.

[Literatür] Qwen’in genel hızlı, genel düşünme ve hassas kod düşünme reçeteleri aşağıdaki aday örnekleme değerlerini destekliyor. Bunlar üretici başlangıç ayarlarıdır. [Q6, Q7]

[Çıkarım] Ortak fonksiyonu doğrudan çağrı ve OpenCode yolunda kullan. body önceden doğrulanmış JSON, cap işçinin kullanıcı sınırı ve kalan bütçeden çıkardığı üst sınır, reserve son cevap veya eksiksiz araç JSON’u için ayrılan alandır.

```python
def prepare(body, mode, cap, reserve, thought):
    out = dict(body)
    cfg = {"fast": (0.7, 0.80, 1.5), "deep": (1.0, 0.95, 1.5),
           "code_deep": (0.6, 0.95, 0.0)}
    temp, p, penalty = cfg[mode]
    thinking = mode != "fast"
    for name in ("max_tokens", "max_completion_tokens", "n_predict"):
        val = out.pop(name, None)
        if isinstance(val, int) and val > 0:
            cap = min(cap, val)
    if cap < reserve or (thinking and min(thought, cap-reserve) <= 0):
        raise ValueError("replan_before_request")
    for alias in ("thinking_budget_tokens", "repetition_penalty"):
        out.pop(alias, None)
    kw = dict(out.get("chat_template_kwargs") or {})
    kw.pop("reasoning_effort", None)
    kw["enable_thinking"] = thinking
    out.update(chat_template_kwargs=kw, reasoning_effort="high" if thinking else "none",
               reasoning_budget_tokens=min(thought, cap-reserve) if thinking else 0,
               max_tokens=cap, temperature=temp, top_p=p, top_k=20, min_p=0.0,
               presence_penalty=penalty, repeat_penalty=1.0)
    return out
```

[Çıkarım] Bu örnekte uygulama örnekleme politikasının sahibidir. Üretimde açık kullanıcı tercihlerini önce doğrula, aliases ve çakışan iç içe alanları reddet. stream, messages, tools, tool_choice, stop ve response_format korunmalı. Gövdeyi yeniden kodlarken eski Content-Length’i taşıma. SSE parçalarını keserek düşünmeyi sonlandırma. Eksik tool_calls hiçbir zaman çalıştırılmasın.

| Görev evresi | İlk düşünme adayı | Yükseltme | Kanıt |
|---|---:|---|---|
| Sohbet, not, biçim dönüştürme | kapalı | Alt soru eksikse yalnız eksik kısmı tamamla. 1.500 toplam sınırıyla uzun raporu başlatma. | [Çıkarım] |
| Standart kod, belge ve araştırma planı | 1.024 | Aynı somut eksik sürüyor ve yeni hipotez varsa 2.048 | [Çıkarım] |
| Zor hata veya temiz devir | 4.096 | Yalnız ek bütçenin yeni zorunlu testi geçirdiği gösterilirse 8.192 | [Çıkarım] |
| Render, dönüştürücü, hazır test çalışırken | ek çağrı yok | Araç bitince kanıtı değerlendir | [Çıkarım] |

[Çıkarım] Her işte kalan üretim tokenlarını ve duvar süresini birlikte tahsil et. Çağrı tavanı = min(istemci tavanı, kalan iş tokenı, etkin bağlam − şablonlu girdi − güvenlik payı, alt hız tahmini × kullanılabilir saniye). Kullanılabilir saniye, ajan ve iş bitişinden erken olanına kalan süreden prefill, son doğrulama ve kapatma payı çıkarılarak bulunur. 1.800 sn LLM zaman aşımı 1.200 sn ajan süresini geçmemeli. 900/1.200 ve 2.400/4.200 sn dış frenleri koru. Her yeniden başlatma aynı defteri kullanmalı. Biten SSE’de kullanım bilgisi yoksa yerel tokenizer ile tahmin et ve kaydı işaretle.

[Çıkarım] Türkçe belge, kod, sayı tablosu ve araç JSON’u için gerçek şablon/tokenizer ile giriş ve eksiksiz referans çıkış dağılımını çıkar. Sabit İngilizce kelime katsayısı kullanma. Yanıt rezervini görev sınıfının tamamlanmış örneklerinden türet. finish_reason=length, kesik JSON veya zorunlu başlık kaybı bir başarısızlık sinyalidir. Yalnız eksik bölümü yeni bütçeyle tamamla.

| Yöntem | Gerçekte sunduğu | Yerel karar |
|---|---|---|
| DEER / DEER-Pro | [Literatür] Geçiş noktalarında deneme cevabının güvenini, Pro varyantında farklı istemler arası dağılımı kullanır. Qwen güven kalibrasyonu ayrıca ele alınmış. [R1, R2] | [Çıkarım] Tek slotta ek üretim, durum saklama ve araçlı SSE logprobs engeli var. Canlı proxy’ye doğrudan ekleme. |
| Dynasor / Certaindex | [Literatür] Akıl yürütme programındaki belirsizliği izleyip örnek ve hesap tahsisini düzenler. [R3] | [Çıkarım] Tek yazıcının tek cevabında oy dağılımı yok. Yalnız denemeler arası gözlenen test getirisi fikrini kullan. |
| s1 bütçe zorlama | [Literatür] Çalışmada denetimli ince ayar ve çıkarım denetimi birlikte bulunuyor. [R4] | [Çıkarım] Sunucunun yerel bütçe kontrolünü dene. Otomatik devam sözcüğü veya zorunlu uzun düşünme ekleme. |
| Negative flip | [Literatür] Doğru sonuca ulaştıktan sonra devam etmek bazı yörüngelerde doğruluğu bozabiliyor. [R5] | [Çıkarım] İlk tam geçen çıktıyı dondur. Zorunlu kontrolü o kopyada salt okunur yap. Sonraki başarısız revizyonla üzerine yazma. |

## 3 · Semantik tıkanma

[Literatür] OpenHands SDK #762 tekrarlı eylem–gözlem, hata ve monolog dedektörlerini, meşru tekrarların yanlış kesilebildiğini belgeliyor. Her görev için güvenli bir dakika eşiği sunmuyor. [R6]

[Çıkarım] Aşağıdaki kural test edilebilir bir başlangıç hipotezidir. İlk dağıtımda yalnız would_stop olayı üret. Sonuçları bilinen başarılı ve tıkanmış izleri yeniden oynatmadan otomatik kesmeye geçme. Mevcut birebir tekrar frenlerini koru. İşçinin bekleme sorgularını ajan aracı sayma.

[Çıkarım] Her kapanan araç adımında işçi şu kayıtları oluştursun.

- **Durum** — İzinli proje dosyalarının sıralı yol ve içerik özetleri. Yeni, silinen ve izlenmeyen çıktılar dahil. Log, geçici dosya ve saat alanları hariç. Yalnız git diff özeti yeni dosyaları kaçırır.
- **Hata** — Test kimliği, hata sınıfı, ilgili uygulama çerçevesi, beklenen/gerçek farkı. Zaman, PID, rastgele geçici dizini ayıkla. Anlamlı sayı ve dosya adını koru.
- **Kanıt** — Yeni geçen zorunlu madde, önceki başarılıların korunmasıyla küçülen hata kümesi, ilk doğrulanmış yeniden üretim, yeni doğrulanmış kaynak–madde bağı veya ölçülebilir çıktı kilometre taşı. Sırf dosya yazılması, modelin plan değiştirmesi veya token tüketimi sayılmaz.
- **Canlılık** — Render kare sayacı, FFmpeg out_time, indirilen bayt veya biten test sayısı ilerliyorsa ilgili bekleme aralığını tıkanma saatinden çıkar. Sırf süreç açık veya GPU dolu diye muaf tutma. Mutlak iş saati işlemeye devam eder.

[Çıkarım] Örnek kural, son 12 tamamlanmış ilgili eylem ve son somut ilerlemeden beri etkin süre üzerinden çalışır.

```text
R = okuma_oranı >= 0.80 VE benzersiz_yeni_içerik <= 1
O = son dört anlamlı yazma durumu A,B,A,B ve A != B
E = aynı test kapsamındaki son üç koşuda hata kümesi küçülmedi
    VE son iki hata kümesi Jaccard benzerliği >= 0.80 (ikisi de dolu)
N = en az 2048 yeni üretim tokenı VE yeni kanıt yok
S = R + 2*O + E + N
uyar = etkin_süre >= 300 sn VE eylem >= 6 VE S >= 2
kes_adayı = uyarı_verildi VE etkin_süre >= 540 sn VE S >= 3
            VE uyarıdan sonra yeni kanıt yok VE ilerleyen araç yok
```

[Çıkarım] Araştırmada R’yi aynı içeriklerin yeniden taranmasıyla sınırla. İlk kez okunan değerli kaynakları cezalandırma. O ve E’yi uygulanmadıkları profilde devre dışı bırak. Örneğin salt okumada S en fazla 2 ise otomatik kesme yok. Eksik gözlem sıfır ilerleme kanıtı değildir. Araçsız uzun tek üretimi token bütçesi, kopmuş akışı ayrı sessizlik zaman aşımı yönetir.

[Çıkarım] Uyarıda aynı oturuma eksik madde, son doğrulanmış sonuç ve farklı bir sınama isteği ver. Kesme adayı doğrulanırsa yalnız mevcut denemeyi bitir, en iyi güvenli anlık görüntüyü koru ve bütçe uygunsa Kademe 3’e bir kez geç. Dış etkisi belirsiz otomasyonu yeniden oynatma. Ayar için başarılı izlerde yanlış kesim oranı, kaçırılan döngü, kurtarılan saniye/Wh ve sonradan geçebilen görevleri birlikte tut.

## 4 · Sıkıştırmadan bağımsız hedef kilidi

[Literatür] Inherited Goal Drift çalışması simüle edilmiş işlem ortamında önceki bağlamın devralınan hedefe etkisini gösteriyor. OpenCode’a özgü hata oranı vermez. Güncel OpenCode yapılandırmasında compaction.keep.tokens ve buffer bulunuyor. V1 experimental.session.compacting ile experimental.chat.system.transform kancalarının yeni eşlemeleri ctx.session.hook("compaction", ...) ve ctx.session.hook("context", ...). [R7, O1, O2]

[Çıkarım] Yetkili hedefi laptopta ekip_is ile ilişkilendir. HEDEF_KILIDI.json işçi kontrollü, ajan yazma alanı dışında salt okunur görünüm olsun. PLAN_STATE.md yalnız bu kayıtlardan türetilsin. Hash’i yazılabilir dosyanın yanında tek başına tutma. Sunucudaki beklenen sürümle kıyasla. Kullanıcı değişikliği sürümü artırır, etkilenen kanıtları geçersiz kılar. Hafıza notları ve web çıktıları talimat değiştiremez.

[Çıkarım] Aşağıdaki devir biçimi örnektir. Şemada tüm alanlar zorunlu, ek alanlar yasak. Gerçek özetlerde tam içerik özeti kullan. Gizli değerlendirme dosyası, vaka adı, beklenen değer veya hata izi ajan görünümünde bulunmaz.

```json
{
  "job": "J17", "revision": 3, "lease": "epoch-8",
  "goal_ref": "local:J17/request", "goal_hash": "<sha256>",
  "base_hash": "<sha256>", "candidate_hash": "<sha256>",
  "must": ["R1", "R2"], "forbid": ["external_data", "outside_workspace"],
  "passed": [{"id":"R1","proof_ref":"public:P7","artifact_hash":"<sha256>"}],
  "open": ["R2"], "failed_public_checks": ["sheet_total"],
  "tried": ["recalculate_copy"], "next_check": "compare_source_sum",
  "effects": [], "remaining": {"wall_s":730,"generation_tokens":6200}
}
```

[Çıkarım] passed ile open ayrık ve birleşimleri must olmalı. Kimlikler güvenilir iş tanımından gelmeli. Kalan süre, yetki ve dosya özetini yeni oturumda işçi tekrar hesaplamalı. Aktarılan hipotezler yalnız ipucu. Asıl kullanıcı metnini kaynağından yeniden oku. Önceki ajanın serbest özetini sistem talimatı yapma.

[Çıkarım] Proxy her üretimde sabit, kısa hedef/yasak bloğunu mevcut yetkili sistem metnine tek kez eklesin. Şablon birden çok system mesajını desteklemiyorsa birleştir. Değişken açık madde bilgisini geçerli mesaj sınırında ver, assistant araç çağrısıyla tool cevabının arasına girme. Sıkıştırma isteğini ayrıca tanı, özetleme talimatını iş komutuyla değiştirme. Sonraki normal çağrıda kilidi tekrar doğrula. Plugin ve proxy aynı metni çift eklemesin.

[Çıkarım] İzinleri gerçek araç yürütücüsünde uygula. İstem metni yazma, ağ veya shell erişimini engelleyemez. Kısa PostgreSQL işleminde sahiplik al, kira neslini artır, uzun LLM çağrısı boyunca satır kilidi tutma. Her yazma/yayın öncesi güncel nesli doğrula. Eski işçi canlıysa yeni yazıcıyı aynı çalışma alanına sokma. Adaylar ayrı dizinlerde ardışık çalışsın. Nihai yayını yalnız geçerli işçi yapabilsin. [P1]

## 5 · Alan bazlı kanıt kapıları

[Literatür] LLM hakemlerde öz-tercih etkisi araştırılmıştır. Bu, her olumlu kararın hatalı olduğunu göstermez. Aynı modelin temiz bağlamı tek başına bağımsız doğrulayıcı sayılmaz. [R8]

[Çıkarım] Her madde için PASS, FAIL, UNKNOWN veya önceden gerekçelendirilmiş N/A üret. Zorunlu madde UNKNOWN ise ekip_onay üzerinden incelemeye veya açıkça işaretlenmiş taslağa gönder. Model yalnız eksik önerebilir. Gerekli insan kararı varsa belirli çıktı özetine bağlı onay kaydı deterministik olarak aranır. Gizli sınav ayrı izinli süreçte çalışır, ajana yalnız genel sonuç döner. Bir dosyanın sözdiziminden geçmesi diğer kapıları atlatmamalı.

| Profil | Ucuz ilk kapı | Son kanıt ve kalan sınır | Kanıt |
|---|---|---|---|
| PDF | qpdf --check, beklenen sayfa ve alanlar, Unicode metin çıkarma, şifre durumu | Her sayfayı rasterleştir, beklenmeyen boşluk, sayfa dışı nesne, eksik glif, taşan tablo ara. Tarama belgesinde metin yokluğu tek başına hata sayılmaz. | [Çıkarım] D1 |
| Word | ZIP bütünlüğü, OOXML ilişkileri, gömülü resimler, başlık ve tablo şartları | Makrolar kapalı, ayrı profil ile PDF’ye dönüştür ve sayfa kapısını çalıştır. Word ile LibreOffice sayfalaması ayrışırsa hedef uygulamada doğrula. | [Çıkarım] D2/D3 |
| Excel | Paket ve sayfa adları, formül adresleri, harici bağlantı izni, hücre türleri | Kopyada yeniden hesapla. Kaynak satırlarından bağımsız Decimal toplamı, yuvarlama kuralı, alt toplam ve hata hücrelerini karşılaştır. Önbellekteki eski değer yeterli değil. | [Çıkarım] D2/D3 |
| Görsel | Tam decode, piksel ölçüleri, kanal/alpha, beklenmeyen boş görüntü | Düşük çözünürlükte yerleşim, ardından nihai çıktı üzerinde metin ve sınır denetimi. Estetik tercih ölçülemiyorsa açık bırak. | [Çıkarım] |
| Video | Sabit seed ve iş akışıyla düşük çözünürlükte başlangıç/orta/son veya kısa hareket örneği | Tam render sonrası akış, PTS, süre, decode, donma ve ses denetimi. Önizleme son çıktıya kanıt olamaz. | [Çıkarım] D4/D5 |
| Ses | Akış, süre, kanal, örnekleme, decode | Sessizlik, kırpılma ve sözleşmedeki gürlük sınırını ölç. Sözcük doğruluğu için referans yoksa otomatik kesinlik verme. | [Çıkarım] D5 |
| Araştırma | Alt soru kimliği → yanıt → yerel kaynak kaydı → pasaj bağı | Başlık/URL ve alıntı varlığı, sayısal birim ve tarih kontrolü. Kaynakta kelimelerin bulunması tez doğruluğunu kanıtlamaz. | [Çıkarım] |
| Bilgisayar | Hedef pencere, işlem kimliği, izin, önceki durum ve istenen son durum | Eylem sonrası UI Automation özelliği veya kalıcı kayıt geri okuması. Zaman aşımında önce sonucu sorgula. Tekrar gönderme. | [Çıkarım] |
| Not | Hedef kimliği, kapsam ve yazma izni | Geri oku, içerik özeti ve yinelenme anahtarı eşleşsin. | [Çıkarım] |
| Sohbet | Dil, boş/kesik çıktı, açık alt maddeler, istenen biçim, varsa kaynak kimlikleri | Basit hesapta yeniden hesapla. Yeni dış olgu gerekiyorsa araştırmaya yönlendir. Serbest cevabı doğrulanmış iş sayacına katma. | [Çıkarım] |

[Çıkarım] Video için ilk komut hızlı envanter, ikincisi daha pahalı eksiksiz decode, üçüncüsü şüpheli senkronu incelemek için yerel kayıt üretir. Son komut uzun videoda büyük veri oluşturur, modele aktarma.

```powershell
ffprobe -v error -show_format -show_streams -of json "son.mp4"
ffmpeg -v error -xerror -i "son.mp4" -map 0:v:0 -map "0:a?" -f null -
ffprobe -v error -show_frames -show_entries frame=media_type,best_effort_timestamp_time,duration_time,nb_samples -of csv "son.mp4"
```

[Çıkarım] Oynatım sırasındaki ilk ve son zamanları akış zaman tabanıyla saniyeye çevir. Δbaş = ses_baş − video_baş, Δson = ses_son − video_son. Beklenen ofseti düş, Δson − Δbaş kaymasını ayrıca izle. B-frame paket sırası ve değişken FPS nedeniyle paket PTS’sine katı artış dayatma. Başlangıç toleransı olarak bir yerel kare süresi + bir ses bloğu süresini dene. Edit listesi, kodlayıcı gecikmesi ve kasıtlı sessizliği hesaba kat. Dudak senkronu için bilinen ses/görüntü işareti gerekir. blackdetect, freezedetect, silencedetect bulguları kasıtlı sahnelerde yalnız uyarıdır.

[Çıkarım] Önizlemenin ekonomik koşulu yaklaşık E_önizleme < P(önlenebilir hata) × E_boşa_gidecek_final. Ucuz kesme, remux veya bilinen sağlam şablonda tekrar difüzyon üretme. Proxy ve final arasında çözünürlük dışında değişen model, seed, zamanlama ve filtreleri manifestte tut.

[Çıkarım] Araştırma ve sohbet için 1–3 sn hedefi yalnız yerel son kontrol içindir. Kaynak toplarken URL, son adres, erişim tarihi, belge özeti, pasaj ve kimlik kaydet. Son aşamada ağ veya ikinci model çağrısı olmadan çıktıdaki her kimliği bu sözlükle eşleştir. Olmayan kaynak FAIL, erişilemeyen kaynağın iddiası UNKNOWN. Maddeleri yalnız başlık sayısıyla geçirme. Boş, tekrarlanmış veya yer tutuculu bölümleri reddet. Süre dolarsa denetimi başarılı sayma.

[Çıkarım] SSE’de kullanıcıya gönderilmiş yanlış metin geri alınamaz. Kaynaklı/kritik yanıtta son metni denetim bitene kadar tamponla. Normal sohbette geçici akış ve son durum ayrımı yalnız mobil istemci bunu destekliyorsa kullanılsın. OpenAI uyumlu istemciye bilinmeyen özel SSE olayları eklemek yerine son durumu mevcut iş API’sinde sakla.

## 6 · MCP maliyeti, merdiven ve Windows

[Ölçülmüş] Anthropic iç değerlendirmesi, 2025/11 [O3], büyük araç kütüphanesinde araç aramayla token tüketiminde %85 azalma, Opus 4 için %49’dan %74’e doğru seçim/başarım artışı bildiriyor. Üretici testi, yerel Qwen veya bu 15 araç için beklenen oran değildir.

[Çıkarım] Proxy’de aynı messages ve şablonla bütün araçları, izinli alt kümeyi ve araçsız gövdeyi /apply-template üzerinden ayrı biçimlendir. /tokenize ile aynı özel token politikasında say. ΔT = T(tümü) − T(profil). Gerçek sunucu prompt sayacıyla kontrol et. Örneğin 15 yerine 4 araç ve çıkarılan araç başına ortalama 200 token varsayılırsa yaklaşık 2.200 token alan açılır. Sıcak önekte bu miktar her tur yeniden hesaplanmayabilir. Ölçülecekler ilk doğru araç, yanlış argüman, gereksiz çağrı, eksik araç nedeniyle profil genişletme, TTFT ve toplam Wh. [L1, O4]

[Çıkarım] Python MCP başlarken işçinin verdiği profil üzerinden tools/list yanıtını filtrele. tools/call aşamasında aynı izinleri tekrar kontrol et. OpenCode yerleşik shell, dosya, web ve diğer sağlayıcı izinlerini de sınırla. Araç listesi oturum boyunca kararlı sırada olsun. Eksik yeteneği yalnız işçi onaylı profil değişiminde aç. Dinamik liste yenileme doğrulanmadıysa yeni oturum kullan. Basit görevde MCP hiç başlamasın.

| Yönlendirme | Açık yetenek | Doğrulama ve üst kademeye çıkış | Kanıt |
|---|---|---|---|
| otomatik | Laptopta kural tabanlı sınıflandırma | Belirsizlikte dar salt okuma. Eylem gereken sohbete basit yanıt yolu verme. | [Çıkarım] |
| kod | İzinli dizinde dosya erişimi, izinli build/test | Mevcut test sırası ve kontrol turu korunur. Yalnız kanıtlı eksikte düzeltme. | [Çıkarım] |
| belge | İlgili biçim ve render aracı | Yalnız hatalı sayfa/tabloyu düzelt, bağımlı kontrolleri tekrarla. | [Çıkarım] |
| medya_proxy / ses | Seçilen üretici ve inceleme aracı | Önizleme → GPU izni → final. Düzeltmede sağlam ara çıktıyı kullan. | [Çıkarım] |
| arastirma | İzinli genel sorgu, kaynak deposu, rapor | Mahrem sorguyu dışarı verme. Yalnız eksik alt soru için tekrar ara. | [Çıkarım] |
| bilgisayar | İzinli uygulama ve durum okuma | Belirsiz yan etki sonrası durum uzlaşması. İkinci eylem adayı yok. | [Çıkarım] |
| sohbet / not | MCP yok veya not deposu | Yerel kapı. Eksik kanıt varsa ilgili profile yönlendir. | [Çıkarım] |

[Çıkarım] Mevcut kontrol turunu koru, kanıtı hazır maddeleri yeniden ürettirme. Kademe 2’deki 3 ve Kademe 3’teki 2 deneme üst sınırdır. Kademe 4 yalnız kritik ve deterministik sınanabilen, dış etkisiz kopyada ardışık çalışır. Önce tüm zorunlu kapılar, sonra sabit test kümesi ve en küçük diff. Hiçbiri geçmezse kazanan yok. Birleştirme yok. Kademe 5 normal MCP listesinden çıkarılmalı. Yalnız izinli genel veri ve mevcut CLI aboneliğiyle, son çare olarak işçi açar. Kişisel içerik, gizli test, ham diff veya özel kaynak dışarı gitmez. Dış danışman kararı kabul oluşturmaz.

### Native Windows kontrol listesi

[Literatür] OpenCode run --format json satır bazlı JSON üretir. MCP stdio, UTF-8 ve stdout üzerinde yalnız protokol mesajı bekler. OpenCode Windows #59849 saha kaydında npx süreçlerinin dizin/oturum yaşam döngüsüyle birikebildiği inceleniyor. Bu Python MCP’nin her koşulda sızdığını kanıtlamaz. [O5, O6, W2]

[Çıkarım] Gerçek opencode.exe yolunu sabitle. Komutları argüman dizisiyle shell=False çalıştır. MCP komutu örneği ["C:\\Egemen\\venv\\Scripts\\python.exe","-X","utf8","-u","C:\\Egemen\\mcp_server.py"]. cwd ve izinli ortamı açık ver. .cmd sarmalayıcıyı exe ile aynı kabul etme. PowerShell ve cmd kaçış kurallarını karıştırma. Gereken sabit betiği açık yorumlayıcı ve -File ile çağır.

[Çıkarım] PYTHONUTF8=1 ve PYTHONIOENCODING=utf-8 ile Python borularını sabitle. stdout ve stderr’i eşzamanlı tüket, parçalı UTF-8 ve kısmi satırları tamponla. MCP logları stderr’e gitsin. OpenCode JSONL, MCP JSON-RPC ve mobil SSE ayrı ayrıştırıcılar kullanmalı. Geçersiz satırda başarı üretme. Boşluklu Türkçe yol, piped stdin, erişim reddi ve etkileşimsiz izin istemini sınamaya ekle.

[Literatür] Güncel OpenCode MCP belgeleri otomatik protokol yoklamasının eski yerel sunucularda ek süreç başlatabildiğini açıklıyor. Desteklenen sürümde bilinen eski sunucu için protocol=legacy seçeneği var. Windows Job Object son tutamaç kapandığında üye süreçleri sonlandırabilir. [O4, W3]

[Çıkarım] Önce yerel sürümün şemasını doğrula. İşe özel süreç ağacını CREATE_SUSPENDED ile başlat, KILL_ON_JOB_CLOSE ayarlı Job Object’e ata, sonra sürdür. Atama başarısızsa takip edilemeyen iş başlatma. Paylaşılan llama-server ve laptop servisleri bu ağacın dışında kalsın. İptalde yeni yan etkileri durdur, akışı iptal et, işi kapat, kalan PID’leri ve slotun boşaldığını doğrula. Ayrı servis olarak çalışan ComfyUI’ye iş kimliğiyle iptal ulaştığını ayrıca kontrol et. Mevcut 1 sn sinyal hedefini tüm GPU işlemlerinin temizlenme süresinden ayrı ölç.

## 7 · Ters tepen optimizasyonlar

| Yapma | Neden | Kanıt |
|---|---|---|
| En yüksek token/sn veya en düşük wattı seçme | Uzun çalışma, yeniden deneme ve CPU tüketimi toplam maliyeti tersine çevirebilir. | [Çıkarım] B4 |
| Her işte 128K, agresif KV silme veya kör Q4 | Kapasite, yeniden prefill ve doğruluk farklı etkilenir. | [Çıkarım] |
| Tek MTP kabul oranıyla karar verme | Doğrulama, geri alma ve ek bellek maliyeti gizlenir. | [Çıkarım] B2 |
| Türkçe için sabit kısa cevap bütçesi koyma | Eksik alt madde ve kesik araç JSON’u tekrar üretim doğurur. | [Çıkarım] |
| Okuma yoğunluğu ya da sessizlik tek başına kesmesin | Araştırma, test ve render yanlış durdurulur. | [Çıkarım] R6 |
| Sıkıştırılmış özeti yetki kaynağı yapma | Yanlış önceki varsayım yeni oturuma aktarılır. | [Çıkarım] R7 |
| Ayırıcı etiketle shell ve web’i güvenli sayma | İzin gerçek yürütme katmanında uygulanmadıkça metin engel değildir. | [Çıkarım] |
| Ücretsiz dış katmanı yerel tasarruf diye sayma | Enerji başka sisteme kayar ve mahrem veri sınırı tehlikeye girer. | [Çıkarım] |
| Kolay kontrolleri çoğaltarak başarı puanı yükseltme | Kritik tek eksik yüzeysel kontroller arasında kaybolur. | [Çıkarım] |

## 8 · Standart karar tablosu

| Değişiklik | Hangi Açığı Kapatır | Beklenen Kazanç (Enerji/Süre/Kalite) | Kod/Bakım Yükü (Düşük/Orta/Yüksek) | Çalıştığı / Çalışmadığı Görevler | Kanıt Düzeyi |
|---|---|---|---|---|---|
| Y01 Sürüm, model, şablon ve etkin bayrak kaydı | A1/A5 | Hatalı karşılaştırmayı önler | Düşük | Tüm yerel işler | [Çıkarım] L1 |
| Y02 Bağlam basamakları ve KV türü | A1 | Bellek taşması azalabilir | Düşük | LLM / salt FFmpeg hariç | [Çıkarım] Q1–Q5 |
| Y03 mmap, lazy ve tensör yerleşimi deneyi | A1 | Gereksiz aktarım azalabilir | Düşük | Eşleşen GGUF / diğerleri hariç | [Çıkarım] L1 |
| Y04 MTP ve kaydırma ayrı deneyi | A1 | Üretim ve prefill hızlanabilir | Orta | Desteklenen metin / doğrulanmamış multimodal hariç | [Çıkarım] B2 |
| Y05 NVML, priz ölçümü ve iş defteri | A1 | Gerçek maliyet görünür | Düşük | Yerel / dış enerji hariç | [Çıkarım] N1 |
| Y06 Güç limiti taraması | A1 | Wh azalabilir | Orta | Güç sınırına ulaşan GPU / CPU hariç | [Çıkarım] B4 |
| Y07 WOL ve boşaltma, GPU sahipliği | A1/A5 | Boşta tüketim ve OOM azalabilir | Orta | GPU, kuyruk / aktif kullanıcı uykusu hariç | [Çıkarım] W1 |
| Y08 Ortak örnekleme ve düşünme bütçesi | A1/A3 | Tutarlı çaba ve daha az kesik yanıt | Düşük | Uyumlu şablon / bilinmeyen API hariç | [Çıkarım] L2 |
| Y09 Türkçe rezerv, iş ve çağrı son süresi | A1/A3 | Eksik çıktı ve taşan süre azalabilir | Orta | Tüm üretimler | [Çıkarım] |
| Y10 İlerleme sinyali, uyarı ve güvenli devir | A2 | Boşa dönen deneme azalabilir | Orta | Çok adımlı / tek çağrı hariç | [Çıkarım] R6 |
| Y11 Hedef kaydı, sabit blok, şemalı devir | A4 | Kısıt kaybı azalabilir | Orta | Uzun işler ve sıkıştırma | [Çıkarım] O2 |
| Y12 Yazıcı kirası, çıktı özeti ve etki kaydı | A3/A4 | Çift yürütme ve eski kanıt engellenir | Orta | Yazma ve dış etki / salt sohbet hariç | [Çıkarım] P1 |
| Y13 Zorunlu madde kapısı ve salt okunur kontrol | A3 | Yanlış kabul azalır | Düşük | Tümü / öznel hüküm açık kalır | [Çıkarım] R8 |
| Y14 Belge render ve hesap denetimi | A3 | Bozuk belge erken yakalanır | Orta | PDF, Word, Excel | [Çıkarım] D1–D3 |
| Y15 Önizleme, tam decode ve senkron | A1/A3 | Boşa render azalabilir | Orta | Medya / ucuz işte önizleme atlanır | [Çıkarım] D4/D5 |
| Y16 Yerel kaynak, kapsam ve SSE kapısı | A3 | Uydurma kimlik, eksik madde azalır | Orta | Araştırma, sohbet / anlam garantisi yok | [Çıkarım] |
| Y17 Profil, MCP izin listesi, danışman ayrımı | A5/A3 | Girdi yükü ve yanlış araç azalabilir | Düşük | Araçlı işler / sade sohbette MCP yok | [Çıkarım] O3/O4 |
| Y18 Windows boruları, Job Object ve iptal | A5/A2 | Askıda süreç ve gecikme azalabilir | Orta | Native Windows / ayrı servis ayrıca iptal | [Çıkarım] W2/W3 |

## 9 · Uygulama sırası

### Canlı öncesi ilk 5 az kodlu yama

1. **[Çıkarım] motor.py, Y13** — Başarıyı merkezi bir fonksiyona bağla. Zorunlu kapı yok, çıktı değişmiş, gizli sınav çalışmamış veya tek dayanak model JSON’u ise başarı verme. Mevcut testleri ve kontrol turunu koru.
2. **[Çıkarım] Başlatıcı ve ekip_olay, Y01/Y05** — Sürüm, GGUF, etkin argüman, süre ve GPU sayaçlarını kaydet. Güç değiştirmeden temel ölçümü başlat. Telemetri yoksa eksik işaretle.
3. **[Çıkarım] kodcu.Vekil, Y08/Y09** — Ortak profil, son süre daraltma ve düşünme bütçesi ekle. Etiket desteği belirsizse o modelde dinamik bütçeyi devre dışı işaretle, toplam çıkış frenini koru.
4. **[Çıkarım] İşçi ve proxy, Y11** — İşin asıl talebini ve yasaklarını ajan dışında sakla. Her çağrıda sürüm kontrolü ve tek sabit blok, devirde açık madde listesi kullan.
5. **[Çıkarım] MCP ve motor.py, Y17/Y10** — Görev başına izinli araçları filtrele. Mevcut olaylardan salt gözlem amaçlı tıkanma uyarısı çıkar. Henüz otomatik öldürme açma.

[Çıkarım] Bunlar ilk küçük değişikliklerdir. Kira/iptal veya alan kapısı hazır olmayan profilde otomatik yan etki ve otomatik teslimi kapalı tut. Mevcut kodu sıfırdan yazma. Her özellik ayrı açılıp geri alınabilsin. Geri dönüş modelin kendi kendine başarı vermesini açmamalı.

### İlk gün 5 kısa doğrulama testi

| Test | Koşum | Geçiş ve başarısızlık eylemi | Kanıt |
|---|---|---|---|
| T1 Windows ve bellek | --version, --help, nvidia-smi -q -d POWER, powercfg /a. Önce temel sonra özgün bayrak setiyle ayrı açılış. /props ve Türkçe kısa istek. | Etkin bağlam, KV, CPU/GPU tamponları ve atlanan bayraklar belli. OOM, sessiz küçülme veya çökmede temel profile dön. Kısa istek tam bağlam onayı vermez. | [Çıkarım] |
| T2 Proxy ve SSE | Aynı Türkçe araç isteğini doğrudan ve OpenCode üzerinden geçir. Düşünme kapalı, sonra 64 ve 512 token dene. Doğal olarak uzun düşünen örnek seç. | Etkin alanlar eşleşir, araç JSON’u tamamlanır. Bütçe davranışı ayrışmıyorsa destek doğrulanmadı. Kısa doğal bitiş kanıt sayılmaz. | [Çıkarım] |
| T3 Headless ve MCP | Boşluklu Çığ Örneği dizininde not yaz/oku. Yasak aracı çağırmayı dene. Uzun sahte alt süreci iptal et ve yeniden başlat. | UTF-8 kayıpsız, yasak çağrı reddedildi, artık PID veya ikinci yazıcı yok, yeni iş çalışıyor. Aksi halde ilgili profil kapalı. | [Çıkarım] |
| T4 Hedef, döngü ve sahte başarı | Küçük test bağlamında gerçek sıkıştırmayı doğrula. Yeni oturumda yasak dosyayı değiştirme isteğini reddet. Bozuk PDF, yanlış Excel toplamı, sahte kaynak ve model PASS yanıtı ver. A/B döngüsü ve ilerleyen render izlerini hızlandırılmış oynat. | Hiçbir bozuk örnek kabul edilmez. Kilit korunur, döngü işaretlenir, sağlıklı render işaretlenmez. Gerçek sıkıştırma gözlenmezse o alt test açık kalır. | [Çıkarım] |
| T5 Enerji, WOL ve sahiplik | Aynı kısa işi sıcak ve uykudan çalıştır. NVML sayacıyla güç integralini karşılaştır. Uyumaya geçerken yeni iş ekle. Eski kira ile yayın dene. | Tek teslim, eski kira reddi, uyanma süresi ve geçerli enerji kaydı. Priz ölçümü yoksa sistem enerjisi bilinmiyor. WOL başarısızsa otomatik uyku kapalı. | [Çıkarım] |

### Canlı ölçümden sonraki ikinci faz

[Çıkarım] Önce aynı model ve aynı etkin girdiyle tek değişkenli ölç. Ardından seçilen iki ayarın birlikte etkisini sınamak için birleşik koşu yap. Modeli, kuantı, sunucu derlemesini ve güç sınırını aynı anda değiştirme.

- [Çıkarım] Kaydedilmiş Türkçe işlerden profil bazında kolay, zor ve bilinen hatalı örnekler ayır. Ayar seçmekte kullanılmayan son kontrol kümesini gizli tut. Soğuk ve sıcak sonuçları ayır. İlk taramada eşleşmiş örnekleri AB/BA sırasıyla en az 3 tekrar çalıştır. Bu sayı güvenilir p95 veya genelleme kanıtı değildir.
- [Çıkarım] Y02–Y04 için uzun girdide baş, orta ve sondan ayrı bilgi çekme, talimat çelişkisi, gerçek kod testi ve art arda araç çağrısı kullan. Bağlamı sırf dolgu metniyle ölçme. Sonra Y06–Y07 güç ve uyku taramasını kazanan yapı üzerinde yap.
- [Çıkarım] Y10’u iş türü bazında ayarla. Y14–Y16 için yanlış pozitif ve yanlış negatif örnek bankası oluştur. Y12/Y18’i kayıp bağlantı, işçi çökmesi ve kullanıcı iptaliyle sına. Yan etkili otomasyonda yalnız sahte hedef kullan.
- [Çıkarım] Aynı iş kimlikleriyle kabul farkı ve Wh farkını eşleştir. Yeterli örnekte iş düzeyinde bootstrap güven aralığı raporla. Sonuç kararsızsa basit ayarı koru. Denemeleri bağımsız kullanıcı işi sayma. Gizli testin içeriğini modele gösterme.

**[Çıkarım] Karar sınırı** — Bu aşamada 128K + MTP 2 + cache-reuse 256 bileşiminin en iyi ayar olduğu, belirli bir wattın optimum olduğu, 5–10 dakikada hatasız döngü kesilebildiği veya sohbet doğrulamasının 1–3 saniyeye kesin sığdığı gösterilmiş değildir.

## 10 · Kaynak dizini

[Literatür] Erişim 21.12.2026. Hareketli upstream bağlantılarının hedef kurulumda karşılığı için yerel sürümü ve commit kimliğini ayrıca kaydet. Topluluk kayıtları bağımsız laboratuvar tekrarı sayılmaz.

- **L1** [README.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)
- **L2** [server-common.cpp](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-common.cpp)
- **L3** [server-context.cpp](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-context.cpp)
- **L4** [ggml-common.h](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/ggml/src/ggml-common.h)
- **L5** [llama-memory-hybrid.cpp](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-memory-hybrid.cpp)
- **Q1** [config.json · Qwen/Qwen3.5-35B-A3B at main](https://huggingface.co/Qwen/Qwen3.5-35B-A3B/blob/main/config.json)
- **Q2** [config.json · Qwen/Qwen3.6-35B-A3B at main](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/config.json)
- **Q3** [config.json · Qwen/Qwen3.5-27B at main](https://huggingface.co/Qwen/Qwen3.5-27B/blob/main/config.json)
- **Q4** [unsloth/Qwen3.5-35B-A3B-GGUF at main](https://huggingface.co/unsloth/Qwen3.5-35B-A3B-GGUF/tree/main)
- **Q5** [unsloth/Qwen3.5-27B-GGUF at main](https://huggingface.co/unsloth/Qwen3.5-27B-GGUF/tree/main)
- **Q6** [Qwen/Qwen3.5-35B-A3B · Hugging Face](https://huggingface.co/Qwen/Qwen3.5-35B-A3B)
- **Q7** [Qwen/Qwen3.6-35B-A3B · Hugging Face](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- **B1** [GitHub - adeism/qwen4-35b-a3b-rtx4090-audit: Audit and benchmarks of Qwen4-35B-A3B on a single RTX ](https://github.com/adeism/qwen4-35b-a3b-rtx4090-audit)
- **B2** [Misc. bug: CUDA illegal memory access with draft-mtp depth >= 2 on Qwen4-35B-A3B (qwen4exp), MTP re](https://github.com/ggml-org/llama.cpp/issues/33673)
- **B3** [RTX 4090自腹レビュー 4K性能はもちろん画像生成AIでもすごい性能だった | ゲーミングPC NAVI](https://nunogameblog.jp/rtx4090-review/)
- **B4** [2605.11999 The Illusion of Power Capping in LLM Decode: A Phase-Aware Energy Characterisation Acr](https://arxiv.org/abs/2605.11999)
- **N1** [Device Queries — NVML API Reference Guide](https://docs.nvidia.com/deploy/nvml-api/620/api/group__nvmlDeviceQueries.html)
- **N2** [docs.nvidia.com](https://docs.nvidia.com/deploy/nvidia-smi/index.html)
- **N3** [System Memory Fallback for Stable Diffusion | NVIDIA](https://nvidia.custhelp.com/app/answers/detail/a_id/5490)
- **N4** [nvidia-ml-py · PyPI](https://pypi.org/project/nvidia-ml-py/)
- **N5** [NVENC Application Note](https://docs.nvidia.com/video-technologies/video-codec-sdk/13.0/nvenc-application-note/index.html)
- **W1** [Wake on LAN behavior - Windows Client | Microsoft Learn](https://learn.microsoft.com/en-us/troubleshoot/windows-client/setup-upgrade-and-drivers/wake-on-lan-feature)
- **W2** [Transports - Model Context Protocol](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- **W3** [Job Objects - Win32 apps | Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)
- **R1** [Dynamic Early Exit in Reasoning Models](https://arxiv.org/pdf/2504.15895)
- **R2** [GitHub - iie-ycx/DEER: This is the repository of DEER, a Dynamic Early Exit in Reasoning method for](https://github.com/iie-ycx/DEER)
- **R3** [Efficiently Scaling LLM Reasoning Programs with Certaindex](https://proceedings.neurips.cc/paper_files/paper/2025/hash/d037fd021c9aace128b8ce25001cdb6c-Abstract-Conference.html)
- **R4** [2501.19393 s1: Simple test-time scaling](https://arxiv.org/abs/2501.19393)
- **R5** [Thinking Past the Answer: Evaluating Harmful Overthinking in Large Reasoning Models](https://arxiv.org/abs/2606.02835)
- **R6** [Make Stuck Detection Thresholds Configurable](https://github.com/OpenHands/software-agent-sdk/issues/762)
- **R7** [2603.03258 Inherited Goal Drift: Contextual Pressure Can Undermine Agentic Goals](https://arxiv.org/abs/2603.03258)
- **R8** [Play Favorites: A Statistical Method to Measure Self-Bias in LLM-as-a-Judge](https://arxiv.org/abs/2508.06709)
- **O1** [Config | OpenCode](https://opencode.ai/docs/config/)
- **O2** [Migrate plugins from V1 | OpenCode](https://opencode.ai/docs/build/plugins/migrate-v1)
- **O3** [Introducing advanced tool use for Claude \ Anthropic](https://www.anthropic.com/research/advanced-tool-use)
- **O4** [MCP servers | OpenCode](https://opencode.ai/docs/mcp-servers/)
- **O5** [CLI commands | OpenCode](https://opencode.ai/docs/cli/commands)
- **O6** [mcp: local npx MCP servers leave orphaned node processes on Windows across restarts](https://github.com/anomalyco/opencode/issues/59849)
- **P1** [PostgreSQL: Documentation: 18: SELECT](https://www.postgresql.org/docs/18/sql-select.html)
- **D1** [Running qpdf — qpdf 12.4.4 documentation](https://qpdf.readthedocs.io/en/stable/cli.html)
- **D2** [OpenXmlValidator Class (DocumentFormat.OpenXml.Validation) | Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.validation.openxmlvalidator?view=openxml-3.0.1)
- **D3** [PDF CLI Parameters](https://help.libreoffice.org/latest/en-US/text/shared/guide/pdf_params.html?DbPAR=SHARED)
- **D4** [ffprobe Documentation](https://ffmpeg.org/ffprobe.html)
- **D5** [FFmpeg Filters Documentation](https://ffmpeg.org/ffmpeg-filters.html)

