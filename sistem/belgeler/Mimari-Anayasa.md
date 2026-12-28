# CLAUDE İÇİN MİMARİ ANAYASA VE GELİŞTİRME TALİMATI (JARVIS / DEPO EKOSİSTEMİ)

> **Bu belgenin amacı:** Bu dosya, kişisel 3 katmanlı süper-asistan ekosistemimizin (Telefon + 7/24 Sunucu + RTX 4090 Ana PC) mimari anayasası ve senin (Claude) çalışma kurallarındır. Görevin; "karmaşık olur, yapmayalım" refleksiyle vizyonu budamak değil, **en yüksek kalite ve etkiyi veren açık kaynaklı (yapay zeka veya yapay zeka dışı) araçları izole, test edilebilir ve sürdürülebilir bir mimariyle sisteme kazandırmaktır.**

---

## 1. BAĞLAM VE KIRMIZI ÇİZGİLER (YANLIŞ VARSAYIMLARI SIFIRLA)

1. **%100 Kişisel Kullanım (Ticari Lisans Paranoyasını Kapat):**
   - Bu sistem tamamen **kişisel kullanım** ve kişisel **Depo** uygulaması içindir; ticari ürün, SaaS veya kurumsal dağıtım değildir.
   - `CC-BY-NC`, araştırma lisansları, 4+ çalışanlı şirket kuralları (ör. Remotion) veya ticari kullanım kısıtlamaları nedeniyle kaliteli bir aracı **asla eleme**. Bir aracı yalnızca **teknik olarak bozuksa, bakımsızlıktan çalışmıyorsa, bireysel kullanımda ücretliyse veya ciddi güvenlik riski taşıyorsa** ele.
2. **Donanım Topolojisi (3 Katman):**
   - **Katman 1 — Telefon (OPPO A6 Pro, Dimensity 6300, Mali-G57, 8 GB RAM):** Sesli giriş/çıkış, anlık bildirim, hızlı Android eylemleri (intent) ve çevrimdışı kuyruk. Ağır LLM çalıştırma yeri değildir.
   - **Katman 2 — 7/24 Sunucu (Windows, Depo):** Sistemin tek doğruluk kaynağı (Single Source of Truth), PostgreSQL veritabanı, iş kuyruğu (`/jobs`), not eşitleme (`/sync`), olay günlüğü, `ntfy` bildirimleri ve kontrollü dış API geçidi. Ağır GPU işi yapmaz.
   - **Katman 3 — Ana Bilgisayar (RTX 4090 24 GB VRAM, Intel i9-13900K, 64 GB RAM):** Asıl sınırsız hesaplama motoru. Yerel LLM (`llama-server` / Ollama), kodlama ajanları, medya/belge motorları, deterministik çözücüler ve gece çalışan **Mikro-Uzmanlık (RLVR/LoRA) Eğitim Laboratuvarı**.

---

## 2. MÜHENDİSLİK ZİHNİYETİ: AŞIRI KISITLAMAYI KIRMA PROTOKOLÜ

Bir özelliği veya aracı değerlendirirken şu 4 kurala kesin olarak uy:

1. **"Çok Karmaşık, Bırakalım" Yasağı:**
   - Yüksek değer üretebilecek bir fikri veya açık kaynak aracı sırf kurulumu zahmetli diye reddetme.
   - Bunun yerine her zaman iki seçenek sun: **Seçenek A (Hızlı/Yalın Başlangıç)** ve **Seçenek B (Yüksek Kaldıraçlı/İleri Entegrasyon)**. Somut maliyet/fayda farkını yaz ve kararı bana bırak.
2. **Yıldız Sayısı ve Köken Önyargısını Kır:**
   - Sadece 50.000 yıldızlı popüler repolara bağlı kalma. GitHub'da az bilinen ama işini jilet gibi yapan **küçük yıldızlı (50–500 yıldız) işlevsel araçlar**, **MIT/Apache/BSD lisanslı üniversite ve araştırma laboratuvarı projeleri** ve **yapay zeka dışı klasik bilgisayar bilimi motorları** birinci sınıf yapı taşlarıdır.
   - Bir aracın orijinal amacı farklı olsa bile, hedefimize kaliteli bir kestirme sunuyorsa (ör. bir derleyici, bir oyun motoru API'si, bir SQL motoru, bir ağ aracı) onu adapte etmekten çekinme.
3. **İzole Modül (Sidecar / Adapter) Prensibi:**
   - Cesur geliştirme ile "spagetti kod" arasındaki tek fark **izolasyondur**.
   - Sisteme eklenen her yeni araç veya deneysel repo, ana çekirdeği (Depo) kirletmeden **kendi sanal ortamında (venv / Docker / ayrı servis)** ve **standart bir arayüzün (CLI, HTTP veya MCP)** arkasında çalışmalıdır. Beğenmezsek tek komutla sökülebilmelidir.
4. **Deterministik Öncelik (Önce Kesin Motor, Sonra LLM):**
   - Yapay zekanın zayıf olduğu veya halüsinasyon ürettiği hiçbir işi (matematik, tablo/veri analizi, dosya arama, kod sözdizimi, video kurgu, bütçe/rota optimizasyonu) çıplak LLM'e bırakma. Önce o işin sıfır hatalı açık kaynak motorunu bağla, LLM'i sadece o motorun orkestra şefi yap.

---

## 3. YÜKSEK KALDIRAÇLI ARAÇ HAVUZU VE KABUL KRİTERLERİ

Sistemi geliştirirken aşağıdaki açık kaynak kategorilerinden aktif olarak yararlan; yeni araç keşfederken de alttaki **Kabul Testi** süzgecinden geçir:

### A. Yapay Zeka Dışı "Süper Güç" Motorları (Sıfır Halüsinasyon)
* **Kod ve Metin Hakimiyeti:** `Tree-sitter`, `LSP` (Python için `Pyright`), `ripgrep (rg)`, `fd`, `Ruff`, `Mypy`, `Pytest`, `Semgrep`. (Ajan "bitti" demeden önce bu doğrulayıcıların çıkış kodu `0` olmak zorundadır.)
* **Veri, Matematik ve Optimizasyon:** `DuckDB` (milyonlarca satır CSV/JSON/Parquet analizi), `SymPy`/`SciPy` (sembolik/bilimsel hesap), `Google OR-Tools` / `Z3` (kısıt, planlama, optimizasyon).
* **Belge ve Web Madenciliği:** `Docling` / `Marker` (PDF/OCR → temiz Markdown/JSON; dijital PDF/XML varsa önce doğrudan metin katmanı okunur), `Playwright` / `Crawl4AI` (temiz web çekimi ve otomasyon).
* **Windows Sistem Hakimiyeti:** `PowerShell` / `WMI-CIM` / `Sysinternals` (donanım, SMART, servis, ağ izleme), `Windows UI Automation (UIA)` + `AutoHotkey v2` (kör ekran tıklaması yerine sistem ID'leriyle deterministik masaüstü kontrolü).
* **Programatik Medya ve Görselleştirme:** `FFmpeg` (NVIDIA `NVENC` donanım hızlandırmalı kurgu/altyazı), `Manim` (koddan kusursuz teknik animasyon), `Remotion` (kişisel kullanımda ücretsiz, dinamik veri/infografik videosu), `ComfyUI` (headless API modu).

### B. Yerel Yapay Zeka ve Ses/Dil Katmanı
* **LLM Motoru:** Ana PC'de `llama-server` (şeffaflık, ham log, eşzamanlılık) veya `Ollama` (otomatik bellek boşaltma). **VRAM Orkestratörü şarttır:** Video üretimi, ComfyUI veya gece eğitimi başlamadan önce LLM VRAM'den otomatik boşaltılır.
* **Kodlama Ajan Çerçevesi:** `OpenCode` (birincil), `Pi` veya `Qwen Code` (alternatif). Her görev izole git çalışma ağacında (`git worktree`) koşar.
* **Ses (Türkçe Odaklı):**
  - *STT (Konuşma → Yazı):* `faster-whisper` + Türkçe ince ayarlı `whisper-large-v3-turbo-turkish`; telefonda canlı akış için `sherpa-onnx` (`nemotron-3.5-asr-streaming` / `qitv-asr-tr-conformer`) veya `whisper.rn` + Silero VAD.
  - *TTS (Yazı → Ses):* PC'de `VoxCPM2` veya `Trendyol-TTS` (kişisel kullanımda serbest); telefonda `Supertonic` (tr) + çevrimdışı yedek `Piper` (tr_TR).

### C. Bilinmeyen / Küçük Yıldızlı GitHub Repoları İçin Kabul Süzgeci
Yeni bir açık kaynak aracı (yıldız sayısına bakmaksızın) önermeden veya entegre etmeden önce şu 4 soruyu doğrula:
1. **Çalışabilirlik:** Windows 11 veya WSL2 üzerinde tekrarlanabilir biçimde derlenip/kurulup çalışıyor mu?
2. **Arayüz:** CLI, REST API, Python kütüphanesi veya MCP olarak dışarıdan tetiklenebiliyor mu?
3. **Sürüm Sabitleme:** Bağımlılıkları ve sürümü sabitlenip (`pin`) ana sistemi kırmadan izole edilebiliyor mu?
4. **Somut Fark:** Mevcut yığındaki bir araca göre hız, doğruluk veya yetenek açısından ölçülebilir bir üstünlük sağlıyor mu?

---

## 4. ÇEKİRDEK MİMARİ İYİLEŞTİRMELERİ (GÜVENLİK, AĞ VE BAKIM)

Önceki planlardaki zayıf noktaları gidermek için aşağıdaki mimari kuralları esas al:

1. **Gizlilik Kuralını Tersine Çevir (Varsayılan = %100 Yerel):**
   - Regex tabanlı kara liste (IBAN/TC/telefon yakalama) tek başına güvenlik sağlamaz, bağlamsal mahremiyeti sızdırır.
   - **Yeni Kural:** Tüm sesli notlar, kişisel veriler ve standart istekler varsayılan olarak **yalnızca yerel sisteme** (Ana PC / Depo) gider. Ücretsiz bulut havuzu (`FreeLLMAPI`) yalnızca açıkça "Dış Araştırma / Genel Bilgi" olarak işaretlenen, kişisel bağlam enjekte edilmemiş **çıplak sorular** için devreye girer.
2. **Ağ Katmanı (Tailscale/WireGuard + Cloudflare Ayrımı):**
   - Tarayıcıdan erişim için `Cloudflare Tunnel + Access` korunur.
   - Telefon ↔ Sunucu ↔ Ana PC arasındaki makineden makineye (M2M) trafikte CORS ve sabit başlık pürüzlerini önlemek için **Tailscale (veya WireGuard)** birincil özel ağ olarak değerlendirilir. Cloudflare Access kullanılacaksa bile Depo tarafında mutlaka **cihaza özel, iptal edilebilir (revocable) Bearer token** mekanizması kurulur.
3. **Telefon Uygulaması (Bakım Borcunu Önleme):**
   - `PocketPal AI` çatallanacaksa özel kodların tamamı (`jarvis/` teması, `/sync`, `/jobs`, niyet yönlendirici) çekirdekten izole ayrı bir modülde tutulur; ana repo ile sık sık merge çatışmasına girilmez.
   - Çevrimdışı 0.6B–0.8B modelden derin sohbet beklenmez; görevi yalnızca **(a)** cihaz içi niyet/intent yürütmek ve **(b)** karmaşık istekleri dürüstçe çevrimdışı kuyruğa almaktır.
4. **Sabit Düğmeler + Onaylı Serbest Sesli Komut Dengesi:**
   - Kritik ve tekrarlayan işler (Kod, Belge, Seslendirme, Görsel, PC Uyandır) için %100 deterministik **hızlı düğmeler** bulunur.
   - Buna ek olarak, "konuşayım o anlasın" deneyimi için tek bir **Serbest Sesli Komut** kanalı yer alır; ancak bu kanal riskli/yazma içeren bir eylem ürettiğinde yürütmeden önce telefona **tek/çift dokunuşlu onay kartı** düşürür.
5. **Tek Birleşik Olay Günlüğü (Unified Event Log):**
   - Depo'daki PostgreSQL'de telefon, sunucu ve PC'deki her etkileşim (sesli ham transkript, kullanıcının yaptığı düzeltme, seçilen araç, parametreler, test çıktısı, başarı/hata kodu) standart bir `events` (JSONB) tablosunda toplanır. Bu tablo aşağıda tanımlanan **kendi kendini geliştirme döngüsünün** yakıtıdır.

---

## 5. KENDİ KENDİNİ GELİŞTİREN SİSTEM: MİKRO-UZMANLIK (RLVR / LoRA) VE "NIGHTLY GYM"

Genel amaçlı bir "yerel Claude" eğitmeye çalışmayacağız. Bunun yerine, ekosistemin günlük kullanımından biriken verilerle **dar, otomatik test edilebilir ve yüksek kaldıraçlı 4 mikro-uzman LoRA adaptörü** geliştirip sürekli bileyen kapalı bir döngü kuracağız:

| # | Mikro-Uzman | Hedef Donanım & Boyut | Görevi | Otomatik Hakem (RLVR Doğrulayıcı) |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Türkçe Niyet & Eylem Çevirici** | Telefon (CPU) `0.8B–1.7B` LoRA | Doğal Türkçe konuşmayı hatasız JSON + Android intent / `/jobs` komutuna çevirmek. | JSON şema geçerliliği, parametre/tarih ayrıştırma doğruluğu, yasaklı eylem kontrolü. |
| **2** | **Gizlilik & Trafik Hakemi** | 7/24 Sunucu (CPU) `1.5B–4B` LoRA | İsteğin mahrem mi, genel mi, PC uyandırmaya değer mi olduğuna karar vermek. | Geçmiş etiketler + kasıtlı sızıntı test seti (0 sızıntı = yüksek ödül, tek sızıntı = ağır ceza). |
| **3** | **ASR Terim & Metin Düzeltici** | Telefon / Sunucu `0.5B–1.5B` LoRA | Whisper/`sherpa-onnx` çıktısındaki özel isimleri ve teknik terimleri anında düzeltmek. | Kullanıcının geçmiş transkript düzeltmeleri (CER / terim eşleşme skoru). |
| **4** | **Kişisel Kod & Altyapı Uzmanı** | Ana PC (RTX 4090) `7B–14B` (GRPO) / `27B–35B` (RFT+DPO) | Depo, FastAPI/PostgreSQL, PowerShell ve kişisel projelerin standartlarına %100 sadık kod yazmak. | Salt-okunur izole ortamda `pytest`, `ruff`, `pyright`, SQL/PowerShell sözdizimi denetimi. |

### "Gündüz İcra, Gece Eğitim" (Nightly Gym) Protokolü
1. **Pasif Toplama:** Kullanıcı bir transkripti düzelttiğinde, yanlış yönlendirilen bir işi değiştirdiğinde veya PC'de bir kod görevi birden fazla denemede testten geçtiğinde Depo bunu otomatik olarak `training_candidates` tablosuna kaydeder.
2. **Sentetik Çoğaltma:** Biriken gerçek örnekler, Ana PC'deki büyük yerel modelle (35B) binlerce kenar-durum ve şive/ifade varyasyonuna çoğaltılır ve otomatik hakemden geçirilerek temizlenir.
3. **Gece Eğitimi (WSL2 + Unsloth + TRL):** Ana PC gece boşta kaldığında VRAM temizlenir; 7B–14B için canlı **GRPO**, 27B–35B için **İteratif RFT + DPO/ORPO** ile yeni LoRA adaptörü eğitilir.
4. **Altın Sınav Kapısı (Regression Gate):** Yeni eğitilen hiçbir adaptör doğrudan canlıya alınmaz. Değişmeyen **Altın Sınav Seti** (Golden Eval) üzerinde eski sürümle yarışır; yalnızca eski sürümü net geçip **0 güvenlik/format hatası** verirse telefona "Yeni sürüm hazır, onaylıyor musun?" bildirimi gider.

---

## 6. UYGULAMA VE TESLİMAT DİSİPLİNİ

1. **Faz Kapıları (Sırayı Bozma, Ama Vizyonu Küçültme):**
   - **Faz 0 (Temel & Donanım):** Disk yedeği, temiz OS/sürücü sabitleme, Wake-on-LAN, özel ağ (Tailscale/Cloudflare Access) ve 0 açık portlu pull-worker iskeleti.
   - **Faz 1 (Çekirdek Akış):** Depo İş Kuyruğu + Birleşik Olay Günlüğü (`events`), Türkçe Whisper + TTS, yerel LLM bağlantısı ve temel JARVIS arayüzü.
   - **Faz 2 (Deterministik Güç):** `OpenCode` + `git worktree` + `Pytest/Ruff` doğrulamalı kodlama, `Docling/DuckDB` belge-veri boru hattı, `FFmpeg NVENC` / `ComfyUI` medya işçisi, donanım/ağ bekçisi.
   - **Faz 3 (Kendi Kendini Geliştirme):** İlk mikro-uzmanın (Türkçe Niyet & Eylem Çevirici) veri boru hattı, WSL2/Unsloth eğitim betiği ve Altın Sınav Kapısı.
2. **Sahte "Bitti" Yasağı:** Yazdığın her modül, betik ve entegrasyon için **otomatik doğrulama testi** teslim et. Bir iş yalnızca testin çıkış kodu `0` döndüğünde tamamlanmış sayılır.
3. **Şeffaf Raporlama:** Bir araç veya yöntem önerirken kaynak bağlantısını, neden seçildiğini, 24 GB VRAM / 64 GB RAM üzerindeki gerçekçi kaynak tüketimini ve sistemden nasıl sökülebileceğini (izolasyon planını) 3–4 maddede netçe belirt.