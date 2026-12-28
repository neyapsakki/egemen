# CLAUDE UYGULAMA PLANI (DALGA 2): "KÖR NOKTA" SÜPER GÜÇLERİ VE KESİN ÇÖZÜCÜLER

> **Bağlam:** 1. Dalga çekirdek harness (`hashline.py`, `kodcu.Vekil`, `motor.py`, profil bazlı `bilgin_mcp.py`) ve temel mikro-uzmanlıkların **üzerine** eklenecek 2. Dalga yetenek planıdır.
> **Kural:** Ağır orkestratör, Docker zorunluluğu ve ücretli API **YASAK**. `Korgun`, `Kasa`, `İşbaşı` dokunulmaz. Her modül tek başına açılıp kapatılabilir, izole test edilmiş ve **deterministik doğrulama kapılı** olmalıdır.

---

## 1. ELENEN TUZAKLAR (SAKIN KURMA / ŞİMDİ UĞRAŞMA)

Araştırmada kulağa havalı gelip pratikte tek RTX 4090 + Windows bireysel kurulumunda bakım yükü veya kalite düşüşü yaratan şu 4 başlık **bilinçli olarak elenmiştir**:
1. **Control Vectors / Activation Steering:** Qwen MoE/hibrit mimarilerde kırılgan, sürüm değişiminde bozuluyor. Bunun yerine `kodcu.Vekil` üzerinden sabit kısıt ve gramer kilidi kullan.
2. **7/24 Sürekli Ekran Kaydı (Screenpipe vb.):** Diski ve CPU'yu boğar, mahremiyet riski taşır. Bunun yerine yalnızca kullanıcının telefondan/PC'den bilinçli attığı fotoğraf, sesli not ve belgeleri indeksle.
3. **Otomatik Gece QLoRA Eğitimi:** Yeterli temiz veri birikmeden (en az 500+ doğrulanmış görev kaydı olmadan) yapılan ince ayar modeli bozar (catastrophic forgetting). 3. Faza ertelendi.
4. **7/24 GPU Yakan RTSP/VLM Döngüleri:** Ana PC 7/24 açık değil (Wake-on-LAN). Görsel analiz yalnız talep anında (on-demand) veya kısa CPU/ONNX tetiklemesiyle çalışmalı.

---

## 2. 2. DALGA İLK 5 SÜPER GÜÇ (ÖNCELİK SIRASIYLA KODLA)

### Süper Güç 1 — Nöro-Sembolik Kesin Çözücü (`bilgin_mcp.py` → `cozucu` Profili)
* **Neden Büyük Fark Yaratır:** Yerel 35B modelin en zayıf olduğu çizelgeleme, rota, bütçe/nakit akışı, stok, enerji/yük dengeleme ve karmaşık kısıt matematiğinde LLM'i yalnızca **"problemi formüle eden tercüman"** yapıp kesin çözümü matematiksel motorlara devreder.
* **Kurulacak Hafif Araçlar:** Saf Python `ortools` (Google OR-Tools CP-SAT / LP), `sympy` ve gerekirse `z3-solver`.
* **Entegrasyon:** `bilgin_mcp.py` içine tek bir `kesin_coz` aracı ekle. Model kısıtları ve hedef fonksiyonunu Python/JSON olarak verir; araç izole süreçte (timeout'lu) çözer ve kesin sonucu + kısıt ihlali olup olmadığını döner.
* **Deterministik Kapı:** Çözücü `OPTIMAL` veya `FEASIBLE` dönmeden ve tüm kısıtlar sayısal olarak doğrulanmadan (`assert`) sonuç `dogrulandi` sayılmaz.

### Süper Güç 2 — Yerel "Claude Artifacts": İnteraktif Mikro-Uygulamalar ve Teknik Şema (`Bilgin Depo` + `bilgin_mcp.py`)
* **Neden Büyük Fark Yaratır:** Karmaşık bir maliyet karşılaştırması, kredi/amortisman hesabı, takip tablosu veya teknik şema istendiğinde sadece düz metin üretmek yerine; ajan **tek dosyalık interaktif HTML/JS/Plotly mikro-uygulaması** (veya `D2`/`Mermaid` teknik şeması) üretip 7/24 Starlette sunucusunda anında telefondan açılabilir canlı link verir.
* **Entegrasyon:**
  - `Bilgin Depo` (Starlette) tarafına salt-okunur, izole CSP başlıklarıyla çalışan `/araclar/<slug>` servis yolu ekle (dışa kapalı, yalnızca kullanıcının oturumu/anahtarıyla erişilir).
  - `bilgin_mcp.py` içine `mikro_uygulama_yayinla` ve `sema_uret` (D2 / Mermaid → SVG/PNG) aracını ekle.
* **Deterministik Kapı:** Üretilen HTML/JS dosyasında sözdizimi hatası olmaması, dış kırık CDN bağımlılığı taşımaması (gömülü/yerel asset) ve başsız tarayıcı/HTTP kontrolünde `200 OK` + sıfır konsol hatası dönmesi.

### Süper Güç 3 — Yerel Türkçe "NotebookLM" (Sesli Brifing) ve Konuşmacı Ayrımlı Toplantı Özeti
* **Neden Büyük Fark Yaratır:** Uzun PDF'leri, teknik raporları veya gece yapılan otonom araştırmaları yolda/arabada dinlenebilecek **akıcı Türkçe sesli brifinge (MP3)** dönüştürür; uzun ses kayıtlarından "kim ne söz verdi, hangi tarih verildi?" listesi çıkarır.
* **Kurulacak Hafif Araçlar:** Mevcut `ahenk-turkish-tts` (`trnorm` + 34 MB CPU `Ahenk Cep` — sıfır VRAM) + `sherpa-onnx` (yerel CPU/GPU hızlı STT ve konuşmacı ayrımı) + `ffmpeg`.
* **Entegrasyon:** `ses` / `medya` profiline iki tekil araç ekle:
  1. `sesli_brifing_uret(metin_veya_dosya)`: Metni konuşma diline sadeleştirir → `trnorm` ile Türkçe sayıları/kısaltmaları düzeltir → CPU'da MP3 üretip Depo'ya (telefona) gönderir.
  2. `toplanti_coz(ses_dosyasi)`: Konuşmacı ayrımlı transkript + "Kararlar / Verilen Sözler / Tarihler" tablosu üretir.
* **Deterministik Kapı:** `ffprobe` ile çıktı MP3'ünün bozuk olmadığı, süresinin 0'dan büyük olduğu ve sessizlik/kırpılma hatası içermediği doğrulanır.

### Süper Güç 4 — Bilişsel Zırh: "Şeytanın Avukatı" (Premortem) Kapısı + Otomatik Yedek Kurtarma Testi
* **Neden Büyük Fark Yaratır:** Önemli teknik mimari kararları, sözleşmeler, teklifler veya büyük satın almalarda modelin seni onaylama (yağcılık) eğilimini kırar; ayrıca 7/24 sunucudaki yedeklerin gerçekten geri yüklenebildiğini her hafta sessizce kanıtlar.
* **Entegrasyon:**
  1. **Premortem Kapısı (`motor.py` / `kritik=1`):** Kritik karar/teklif/sözleşme işlerinde ana üretim bittikten sonra, üretim sohbetini hiç görmemiş **temiz bağlamlı** tek bir geçiş yalnızca şu 4 soruyu tarar: *Gizli maliyet, eksik garanti/şart, tek hata noktası, en olası başarısızlık senaryosu*. Çıktı rapora ayrı bir "Risk & Karşı Görüş" kutusu olarak eklenir.
  2. **Otomatik Yedek Kurtarma Testi (7/24 Depo bakım görevi):** Haftada bir gece alınan SQLite/PostgreSQL yedeğini geçici bir klasöre geri yükleyip (`pg_restore` / `PRAGMA integrity_check`) satır sayılarını doğrulayan, hata varsa telefona anında `ntfy` uyarısı atan hafif Python betiği.
* **Deterministik Kapı:** Yedek testinde geri yükleme çıkış kodu `0` ve tablo bütünlük kontrolü `ok` olmalı; Premortem çıktısı zorunlu 4 risk başlığını boş bırakmadan (GBNF/JSON şemasıyla) doldurmalı.

### Süper Güç 5 — Sıfır Kayıplı Kişisel Yaşam & Fotoğraf Hafızası (On-Demand VLM + Yerel Görsel İndeks)
* **Neden Büyük Fark Yaratır:** Telefondan çekip attığın bir makine arızası, sigorta panosu, parça etiketi, seri numarası, fiş veya 10 saniyelik Türkçe sesli notu otomatik sınıflandırır; *"6 ay önce çektiğim şu motor etiketi / şu fatura"* dediğinde buluta çıkmadan saniyede bulur.
* **Entegrasyon:**
  - `Bilgin Depo` fotoğraf/ses yükleme akışına hafif bir indeksleme kuyruğu ekle.
  - Ana PC uyandığında yeni fotoğrafları tek geçişte yerel OCR (`PaddleOCR`) + kısa yapısal etiketleme (tarih, nesne, seri no, kategori) ile mevcut yerel SQLite/vektör hafızasına (`AIngram` / FTS5) işler; gerekirse yerel `SigLIP2` ONNX embedding'i ile görsel arama ekler.
  - Arıza/teşhis istendiğinde yalnızca o an (on-demand) yerel VLM ile adım adım kontrol listesi üretir.
* **Deterministik Kapı:** İndekslenen her fotoğraf/sesli not için dosya hash'i, tarih ve en az bir yapısal etiket/metin kaydının veritabanına yazıldığı geri okuma ile doğrulanır.

---

## 3. ÇIKARIM KALİTESİ İÇİN EK TEK SATIRLIK YÜKSELTME (GBNF / JSON ŞEMA KİLİDİ)
`kodcu.Vekil` ve `motor.py` içindeki tüm yapısal JSON çıktı bekleyen kapılarda (Premortem, doğrulama JSON'u, `HEDEF_KILIDI`, çözücü girişi) `llama-server`'ın yerleşik **`response_format: {type: "json_schema", ...}` (GBNF/LLGuidance)** kilidini kullan. Böylece bozuk JSON yüzünden boşa giden yeniden denemeler sıfırlanır.

---

## 4. SENDEN İSTEDİĞİM İLK ADIM

Uzun teorik özet yazma. Mevcut 1. Dalga yapısını bozmadan doğrudan **Süper Güç 1 (Nöro-Sembolik Kesin Çözücü)** ve **Süper Güç 2 (Yerel İnteraktif Mikro-Uygulama `/araclar/<slug>`)** ile başla:
1. Hangi dosyalara dokunacağını 5–6 satırda özetle,
2. Önce **Süper Güç 1 (`kesin_coz` MCP aracı + deterministik doğrulama testi)** kodunu doğrudan yaz ve test komutunu ver.