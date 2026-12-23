# KİŞİSEL ÜNİVERSİTE VE ÇOK DİSİPLİNLİ MÜHENDİSLİK STÜDYOSU: ŞEFFAF DEĞERLENDİRME VE UYGULAMA TASARIMI

> **Claude İçin Bağlam Notu:** Bu belge bir emir listesi değil; tek RTX 4090 (24 GB VRAM), i9-13900K (64 GB RAM) ve 7/24 Windows sunucu (`Bilgin Depo` + `Bilgin Ekip`) üzerinde kurduğumuz sistemi bireysel öğrenme ("Kişisel Üniversite") ve çok disiplinli yazılım/donanım üretimine ("Mühendislik Stüdyosu") genişletmek üzere yaptığımız 6 eksenli araştırmanın **şeffaf mühendislik değerlendirmesidir**. Amacımız; abartıları ve kırılgan bağımlılıkları baştan eleyip mevcut çekirdeğe en az kodla, tek tek açılıp kapatılabilen modüller hâlinde neler eklenebileceğini birlikte netleştirmektir.

---

## 1. ŞEFFAF GERÇEKLİK KONTROLÜ: ÖN KOŞUL, GÜÇLÜ YANLAR VE 6 DÜRÜST ŞERH

### 1.1 Değişmez Ön Koşul (Faz 0 Önceliği)
Mevcut teknik özete göre canlı sunucuda hâlâ ajan modülü olmayan `Bilgin Depo 1.8.4` çalışmakta; `Depo 2.0.1`, `Bilgin Ekip 2.0.0`, `Egemen APK 1.0.3` ve `olc.py` henüz gerçek Windows + RTX 4090 donanımında koşmamıştır. Bu belgedeki 6 disiplin paketi **Faz 0 canlı kurulumunu ve taban ölçümünü geciktirmemeli**, Faz 0 geçildikten sonra mevcut çekirdeğin üzerine tek tek takılan bağımsız profiller olarak ele alınmalıdır.

Ayrıca tüm değişmez sabitlerimiz geçerlidir:
- "Bitti" kararını model değil deterministik test verir.
- Gizli test ajana gösterilmez.
- Tek yazıcı ajan (*single-writer*) korunur.
- Docker veya ağır orkestratör (LangGraph / CrewAI / Kubernetes) eklenmez.
- İstek başına ücretli bulut API kullanılmaz.
- `Korgun`, `Kasa` ve `İşbaşı` dokunulmaz kalır.

### 1.2 Araştırmanın En Sağlam ve Hemen Değer Üreten 5 Bulgusu
1. **Windows ~23,0 GiB Gerçek VRAM Tavanı ve WDDM Tuzağı:** Windows DWM yaklaşık 1,0 GiB VRAM tükettiğinden güvenli tavan ~23,0 GiB'dir. Fiziksel VRAM 300 MB bile aşılırsa Windows WDDM süreci çökertmek yerine ağırlıkları sessizce sistem RAM'ine (Shared GPU Memory) taşır ve hız 40–70 tok/s bandından 2–4 tok/s'ye çöker. Koddaki mevcut `-c 131072` ayarı `Qwen4-35B-A3B` (`UD-IQ4_XS`) üzerinde `f16` KV ile ~299 MiB taşma (OOM) üretirken, 49K `f16` KV (**21,05 GiB**, 151,9 tok/s) veya 128K `q8_0` KV (**22,31 GiB**, 147,7 tok/s) bu tavanın içinde kalır. Görsel inceleme (`mmproj-F16.gguf`, 0,84 GiB + ~0,60 GiB tampon) 128K ile GPU'da 23,75 GiB'e taşacağından kesinlikle `--no-mmproj-offload` ile CPU'da tutulmalıdır (0 MiB ek VRAM).
2. **Türkçe Token Vergisi ve Araç Şeması Bütçesi:** `Qwen3.8-27B` üzerinde ölçüldüğü üzere Türkçe kelime başına 2,23 token (İngilizce 1,25; içerik eşdeğerinde yaklaşık 1,4–1,5 kat) tüketir. Yani 49.152 tokenlık bağlam penceresi İngilizcede ~39.322 kelime taşırken Türkçede ~22.041 kelime taşır. Bu nedenle her işe 15+ aracın tamamını yüklemek yerine görev profiline göre yalnızca 4–6 araç açmak hem bağlamı hem araç seçim doğruluğunu doğrudan korur.
3. **Kodla Üretimde "Önce Deterministik Kapı":** `BenchCAD 2.0/2.1` kıyaslamalarında öncü bulut modelleri bile düşük çabada 0,06–0,14 bandına düşmekte ve IoT Analytics anketinde CAD kullanıcılarının en fazla %3'ü AI çıktısına tam güvenmektedir; `Vericoding` kıyaslamasında ise genel LLM'ler Lean 4'te yalnızca %27 başarı sağlamıştır. Yerel modelin gerçek gücü tek atışta kusursuz çıktı vermesi değil; `lake build --wfail`, `kicad-cli`, `ngspice -b`, `gmsh` + `scikit-fem --convergence`, `godot --headless` ve `opengrep` gibi deterministik hakemlerin önünde sıfır marjinal maliyetle düzeltme döngüsü yapabilmesidir.
4. **Sokratik Öğretmenlikte Prompt Tek Başına Yetmiyor:** Harvard Fizik RCT'sinde (Kestin vd., *Scientific Reports*, Haziran 2025, N=194) pedagojik iskeleli yapay zekâ öğretmen medyan son-test puanını 2,75 tabanından 4,50'ye çıkarırken (aktif sınıf 3,50; 49 dk vs 60 dk), 2026 sızıntı testlerinde korumasız 7B–8B modeller manipülasyon altında ortalama %74 oranında (5,13 turda) nihai cevabı ifşa etmiştir. Khan Academy'nin Ağustos 2026 üretim deneyinde yapılandırılmış kilit/denetçi katmanı bu sızıntıyı %85,5 ile %96,7 arasında düşürmüştür. Yani öğretmenlik kalitesi prompt metninden değil, **iki aşamalı durum makinesinden** gelir.
5. **Uzman Model Seçiminde Ezber Kırıcı Kanıtlar:**
   - **Tıp (Türkçe):** `MedGemma-27B` İngilizce MedQA'da %87,7 alsa da HAI-DEF lisanslıdır, klinik-düzey değildir ve Poyrazer vd.'nin (*Scientific Reports*, Ağustos 2026) kör endokrinolog Türkçe tiroid kanseri eğitim değerlendirmesinde genel amaçlı `GPT-OSS-20B` tarafından geçilmiştir. Türkçe fen/tıp öğreniminde ek model yüklemeden `Qwen4-35B-A3B` veya `Gemma 4 26B-A4B` + `BioMCP` + çevrimdışı `OpenZIM` (WikiMed) kullanmak daha isabetlidir.
   - **Formal İspat (Lean 4):** `DeepSeek-Prover-V2` için sıkça anılan %88,9 MiniF2F puanı 671B küme modelinin `pass@8192` koşusuna aittir; 7B yerel sürüm orta bütçede ~%76–78 verirken, **`Goedel-Prover-V2-8B`** (Apache-2.0, Q8 ~9,5 GiB) `pass@32`'de **%84,6** ile daha güçlü ve hafiftir.

### 1.3 Rapora Düşülen 6 Şeffaf Mühendislik Şerhi (Açık Riskler)
Claude'un bunları gizli varsayım olarak değil, açık risk olarak görüp tasarım kararını ona göre vermesi gerekir:

1. **`llama-swap` Windows Olgunluğu:** `mostlygeek/llama-swap` (MIT, 3.000+ yıldız, tek Go `windows-amd64.exe`) model değiştirme ve `ttl` boşaltmada çok temiz bir çözüm; ancak geliştiricinin kendisi geçmiş kayıtlarda (`#57`) Windows test makinesi olmadığını ve Windows desteğinin Unix'e göre daha deneysel kaldığını belirtmiştir. Bu yüzden körü körüne `llama-swap`'e kilitlenmek yerine, yalnız GGUF değiştirilecekse `llama-server` yerleşik **Router Mode** (`--models-dir --models-max 1`) ile `llama-swap` Windows süreç kapatma davranışını 1. günde kıyaslamak daha sağlıklıdır.
2. **`draft-mtp` Stabilite Testi:** `Qwen4-35B-A3B`'de yerleşik `MTP-2` (`--spec-type draft-mtp --spec-draft-n-max 2`) 8K hızını 115,1'den 165,8 tok/s'ye (+%44) taşısa da, `llama.cpp` geçmişinde farklı arka uç ve soğuk yükleme kenar hataları görülmüştür. Canlı Windows + RTX 4090'da `MTP=0 -> 1 -> 2` sırasıyla doğrulanarak açılmalıdır.
3. **Küçük ve Genç MCP Repolarına Bağımlılık Riski:** Araştırmada çıkan bazı çok işlevsel araçlar küçük/genç depolardır (`zainkhalid91/spyglass` 16 yıldız, `us-all/android-mcp-server` 16 yıldız, `Vollkorn-Games/godot-mcp` 2 yıldız, `calculix-mcp-rs` henüz yalnız Linux/macOS'ta test edilmiş). Bunları çekirdeğe sıkı gömmek yerine **önce kararlı ham CLI aracını (`gradlew.bat`, `adb`, `godot --headless`, `kicad-cli`, `ccx.exe`) ince bir Python fonksiyonuyla sarmalamak**, MCP sunucusunu ise yalnızca gerçek etkileşim ihtiyacı doğduğunda tak-çıkar olarak eklemek bakım borcunu sıfıra yakın tutar.
4. **`Opengrep` Windows Duman Testi Şartı:** `Semgrep CE` native Windows'ta çalışmadığı ve ücretsiz sürümde çapraz-fonksiyon taint analizi sunmadığı için `Opengrep` (LGPL-2.1, imzalı `opengrep.exe`) doğru adaydır; ancak erken sürümlerde Windows çökme kayıtları (`#17`, `#82`) bulunduğu için `motor.py`'ye bağlamadan önce 30 saniyelik yerel duman testi yapılmalıdır.
5. **`Goedel-Prover-V2-32B` Q4 Niceleme Belirsizliği:** 32B sürümün %90,4 skoru 2xA100 üzerinde alınmıştır; tek RTX 4090'da Q4_K_M nicelemesinin formal ispat doğruluğunu ne kadar etkilediği ölçülmediğinden başlangıç noktası neredeyse kayıpsız **8B Q8_0 (~9,5 GiB)** olmalıdır.
6. **Yerel Model Tavanı Gerçekliği:** 24 GB yerel modeller çok dosyalı dev yazılım mimarilerinde bulut öncülerinin (Claude Opus 5: 84,6–89,1 vs `Qwen3.8-27B` bağımsız %44,7–58,8) yerini tutmaz. Ayrıca sıralı işlerde çoklu ajan bölmek performansı %39–70 düşürür. Bu stüdyo "her şeyi tek tıkla sıfırdan kusursuz yazan mucize" değil; sınırsız deneme, deterministik doğrulama, çevrimdışı bilim ve disiplinli öğrenme motorudur.

---

## 2. MEVCUT KOD TABANINA SIFIR YENİDEN YAZIMLA OTURAN YAPILABİLİR MİMARİ

Bu tasarımın en büyük avantajı **mevcut `sistem/` mimarisini hiç bozmamasıdır**. 6 disiplini ayrı ayrı projeler gibi kurmak yerine, mevcut dosyalara eklenen tek bir **Profil İskeleti (~100–150 satır)** bütün laboratuvarları tek standartla çalıştırır:

| Mevcut Bileşen | Eklenecek Minimal Genişletme | Neyi Çözer? |
| :--- | :--- | :--- |
| `ayar.py` + model sunucusu | 49K `f16` (21,05 GiB) veya 128K `q8_0` (22,31 GiB) + `--min-p 0` + `--no-mmproj-offload`; `llama-server` Router Mode veya `llama-swap` (`ttl: 900`) | WDDM RAM taşmasını, `bosta_bosalt_dk=0` VRAM kilidini ve GPU simülatör çakışmasını çözer. |
| `kodcu.Vekil` | OpenCode yoluna eksik örnekleme bloğunu (`temp`, `top_p`, `top_k`, `min_p: 0.0`, `presence_penalty`), `reasoning_effort` (`low`/`high`; `"medium"` yok), `max_tokens=32000`, `preserve_thinking=false` ve profilin `model` adını enjekte eder | Örnekleme düşmesini, kaçak 40K+ düşünme döngülerini ve bağlam şişmesini engeller. |
| `isci.py` | Bekleyen kuyrukta aynı `model_id` gerektiren işleri arka arkaya kümeler; harici GPU işi (`Blender Cycles`, `Genesis`) başlamadan önce LLM'i VRAM'den boşaltır | Model değişim kaybını saatte 6 değişimde %0,9–2,2 bandında tutar (soğuk ~13 sn, 64 GB RAM sıcak ~5,5 sn). |
| `bilgin_mcp.py` | `BILGIN_PROFILE` ortam değişkenine göre `PROFILE_TOOLS` haritasından **yalnızca 4–6 araç** yayınlar (varsayılan 15+ aracın tamamı yüklenmez) | Türkçe bağlam penceresinde araç şeması vergisini keser ve yanlış araç seçimini azaltır. |
| `motor.py` (`Motor.kapi`) | Sabit zincir yerine `DOGRULAYICILAR[profil]` kayıt defteri ekler; her paket kendi deterministik CLI çıkış kodu ve kural denetimini kaydeder | Kod dışı alanlarda "aynı modelin kendi bozuk çıktısını onaylaması" açığını kapatır. |
| `skills/<profil>.md` | Her disiplinin `SKILL.md` çalışma kurallarını, araç kullanım sırasını ve varsa Sokratik 2-turlu akış kurallarını düz Markdown olarak tutar | Yeni bir "profesör" veya "stüdyo" eklemek çekirdek kod değiştirmeden tek dosya + tek doğrulayıcı işlevine iner. |

### Somut Klasör ve Profil Sözleşmesi (Minimal İskelet)

```text
sistem/
  profiller/
    kayit.py                  # PROFILLER sözlüğü: model_id, mcp_araclari, skill_yolu, dogrulayici
  skills/
    uni_mat_fizik.md          # Sokratik kural + SymPy/Lean/arXiv/OpenZIM akışı
    uni_fen_tip.md            # RDKit/Biopython/BioMCP/OpenZIM + akademik eğitim sınırı
    fabrika_uygulama.md       # Web/Android/Flutter/C++/C#/Godot CLI-öncelikli kurallar
    muh_donanim.md            # KiCad/atopile/ngspice/Renode + build123d/Gmsh/scikit-fem
    guvenlik_lab.md           # Yalnız 127.0.0.1/yerel lab, salt-okuma RE, Unicode/CSP hijyeni
  dogrulayicilar/
    mat_fizik.py              # lake build --wfail + #print axioms (sorryAx==0) + SymPy check
    fen_tip.py                # RDKit SMILES geçerliliği + PMID/DOI araç-çıktısı eşleşmesi
    uygulama.py               # playwright test / gradlew test / flutter test / ctest / dotnet test / godot GUT
    donanim_cad.py            # kicad-cli ERC+DRC / ngspice yakınsama / build123d manifold+mm / skfem --convergence
    guvenlik.py               # opengrep SARIF + bandit JSON + SHA-pinli trivy + Unicode Tag temizliği
```

### İki Aşamalı Sokratik Öğretmen Durum Makinesi (Kişisel Üniversite Çekirdeği)

Korumasız promptların %74 cevap sızdırmasını engellemek ve Khan Academy'nin ölçtüğü "aşırı katı kilitte bilişsel katılım düşüşü (-%18,09)" dengesini kurmak için, öğretmenlik akışı prompta değil `motor.py` / Depo oturum durumuna bağlanır:

```text
[1. Konu / Soru]
   -> Arka Plan Hazırlık (Öğrenciye gizli): SymPy / Lean / RDKit / OpenZIM ile kesin çözüm + 3 kademeli ipucu üretilir ve oturum JSON'una kaydedilir.
[2. Öğrenci Deneme Aşaması (durum = "deneme_bekleniyor")]
   -> Öğretmen bağlamına HAM ÇÖZÜM VERİLMEZ; yalnızca kavram haritası ve 1. ipucu verilir (SocraticAI: düşün -> ifade et -> yansıt).
[3. Teşhis ve Geri Bildirim (öğrenci cevabını gönderdikten sonra)]
   -> Arka plan teşhis turu öğrencinin cevabını kesin çözümle karşılaştırıp kavram yanılgısını çıkarır; öğrenci dilerse çözüm açılır.
[4. Kalıcılık Kaydı (PostgreSQL append-only)]
   -> Ünite sonunda 2-3 izomorfik hatırlama sorusu FSRS-6 (py-fsrs / ts-fsrs) tablosuna yazılır.
   -> Kural: Yalnız >= 12 saat aralıklı nesnel testler unutma eğrisini günceller; aynı oturum içi tekrarlar ve öz-puanlar kalibrasyondan dışlanır.
```

*(Not: Bu durum makinesi tamamen metin ve PostgreSQL tabanlıdır; 0 GiB ek VRAM kullanır ve mevcut Starlette + PWA arayüzüne birkaç uç noktayla oturur.)*

---

## 3. ALTI MODÜLER PAKETİN PRATİK YÖNTEMLERİ (TEK TEK, KABUL TESTİYLE)

Her paket bir öncekinin kabul testi geçtikten sonra isteğe bağlı olarak eklenir. Hiçbiri tek seferde bütün SDK'ları kurmayı gerektirmez.

### Paket 1 — Çekirdek Orkestratör ve Profil İskeleti (`cekirdek`) [Önce Bu]
* **Ne Yapar:** Tek RTX 4090'da uzman modeller arası güvenli geçiş, `kodcu.Vekil` örnekleme/bütçe yaması ve `BILGIN_PROFILE` araç filtrelemesini kurar.
* **Çekirdek Model Kadrosu (Tümü Apache-2.0, 24 GB VRAM uyumlu):**
  - **Varsayılan Ana Omurga:** `Qwen4-35B-A3B` (`UD-IQ4_XS`, 49K FP16 21,05 GiB / 151,9 tok/s veya 128K `q8_0` 22,31 GiB / 147,7 tok/s; `-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on --min-p 0 --no-mmproj-offload`). Günlük `reasoning_effort="low"`, zor kurtarma/Kademe 3 `"high"`, `max_tokens=32000`, `preserve_thinking=false`.
  - **Zor Bilim/Görsel-Matematik (opsiyonel 2. model):** `Qwen3.8-27B` (`UD-Q4_K_XL`, 65K ~19,8 GiB, 90,9 tok/s, MathVision %94,6, LiveCodeBench %90,3).
  - **Uzun Metin/Literatür Sentezi (opsiyonel 3. model):** `Gemma 4 26B-A4B` (`UD-Q4_K_XL`, 196K %100 GPU ~17,5 GiB, 182,7 tok/s; teknik diyagram incelemesinde değil metin sentezinde kullanılır).
  - **Formal İspat (Paket 2 ile):** `Goedel-Prover-V2-8B` (Q8_0, ~9,5 GiB, MiniF2F `pass@32` %84,6).
* **Yöntem:** Önce `llama-server` Router Mode (`--models-dir --models-max 1`) ile `llama-swap.exe` (`ttl: 900`) Windows üzerinde duman testinden geçirilir. `isci.py` kuyruğu `model_id` bazlı kümeler.
* **Kabul Testi:** 49K ve 128K `Qwen4` koşularında Görev Yöneticisi `Shared GPU Memory` artışı = 0 MB, `--no-mmproj-offload` ile görsel istekte VRAM artışı = 0 MB ve `BILGIN_PROFILE` değiştiğinde `tools/list` çıktısının yalnız o profilin 4–6 aracını döndürmesi.

### Paket 2 — Matematik, Fizik ve Formal İspat Kürsüsü (`uni_mat_fizik`)
* **Ne Yapar:** Denklem/birim hatası yapmayan sembolik-sayısal öğretmenlik, Lean 4 formal teorem doğrulaması, ham TeX akademik makale okuma, çevrimdışı ansiklopedi ve isteğe bağlı Manim ders animasyonu.
* **Hafif Araçlar (0 GiB Ek VRAM):**
  - **SymPy / SciPy:** Ayrı MCP gerekmez; OpenCode Python aracından doğrudan çalışır.
  - **Lean 4 (v4.36.0, Apache-2.0):** `oOo0oOo/lean-lsp-mcp` (589 yıldız, MIT) + `cameronfreer/lean4-skills` (`draft -> prove -> review -> checkpoint`); Windows `elan-init.ps1` sonrası `lean --version` kontrolü ve ~5,2 GB Mathlib önbelleği (`lake update`).
  - **Akademik & Çevrimdışı Bilgi:** `Eganchiyu/arXiv-Research-MCP-Server` (sıfır `pip` bağımlılığı, `/e-print/` ham TeX formül/tablo, Windows `msvcrt` 3,1 sn kilidi, SQLite FTS5) + `cameronrye/openzim-mcp` (170 yıldız, MIT, Simple Mode tek araç `zim_query`; `python-libzim` v4.1.0 resmî `win_amd64` tekerleği; OpenStax + Vikipedi `nopic`/`mini` ZIM).
  - **Görsel Ders (İsteğe Bağlı):** `abhiemj/manim-mcp-server` (674 yıldız, MIT, MiKTeX + `dvisvgm`).
* **Deterministik `motor.py` Kapısı:** Lean'de `lake build --wfail` (sıfır uyarı) VE `#print axioms` çıktısında `sorryAx` bulunmaması; matematik/fizik çözümlerinde SymPy + boyutsal birim sağlaması; Manim'de önce Python AST güvenlik denetimi (`os`/`subprocess` yasağı) + düşük çözünürlüklü tek kare (`manim -ql -s`) kontrolü.

### Paket 3 — Çok Dilli Uygulama, Web ve Oyun Üretim Fabrikası (`fabrika_uygulama`)
* **Ne Yapar:** Sıfırdan derlenen ve otomatik testten geçen Web (PWA/React/Starlette), Android (Kotlin/Flutter), Windows masaüstü (C/C++/C#/Python/SQL) ve 2B/3B oyun (Godot 4) projeleri üretir.
* **Hafif Araçlar (CLI Öncelikli, 0 GiB Ek VRAM):**
  - **Web Stüdyosu:** Etkileşimli hata ayıklamada `ChromeDevTools/chrome-devtools-mcp --slim` (yalnız 3 araç / 1.028 B vs varsayılan 29 araç / 23.245 B; Windows 11'de `cmd /c npx` + `SystemRoot`/`PROGRAMFILES` + `startup_timeout_ms=20000`) veya `Browser Harness` CLI+skill (eşleştirilmiş testte 2,1M vs 4,4M–6,7M girdi tokenı). Sürüm kapısı her zaman deterministik `npx playwright test`.
  - **Android & Çapraz Platform:** Android SDK CLI + JDK 17 + `gradlew.bat`; Flutter'da yerleşik resmî `dart mcp-server` (Dart 3.12.2 Windows URI düzeltmeli, `analyze_files`, `run_tests`, `hot_reload`); Compose'da emülatörsüz görsel kontrol için `zainkhalid91/spyglass` (MIT, `@Preview` -> PNG) ve ADB logcat/crash için `us-all/android-mcp-server` (MIT, salt-okuma varsayılan) veya doğrudan `adb` CLI. Başsız emülatör gerekirse `-gpu swiftshader_indirect` (0 VRAM). *iOS sınırı:* Xcode 27.3 yalnız macOS 26.6+ / M1+ ister; geliştirme Windows+Android/Web'de yapılır, iOS paketi yalnız `git tag` ile Codemagic (aylık 500 ücretsiz M2 dk) veya GitHub Actions (10x çarpanlı ~200 dk M1 uyarısıyla) üzerinden alınır.
  - **C/C++/C#/SQL:** Varsayılan olarak `cmake --build && ctest`, `dotnet build -warnaserror && dotnet test` (Apache-2.0 Roslyn analizörleri) ve `pytest`/`ruff`. LSP yalnızca büyük çok dosyalı depolarda talep üzerine (`oraios/serena` 32k yıldız, SolidLSP MIT / uygulama GPL-3.0; küçük projelerde gürültülü LSP teşhisleri bağlamı kirletebilir). Sandbox DB analizi için `bytebase/dbhub` veya `crystaldba/postgres-mcp`.
  - **Oyun (Godot 4):** Ana omurga `godot --headless` + GUT birim testi CLI'ı; etkileşimli sahne düzenleme gerekirse `Vollkorn-Games/godot-mcp` (MIT, `MCP_TOOLSETS` filtresi, 184 gerçek başsız test; ekran görüntüsü yerine metinsel `game_state`/`get_runtime_errors` öncelikli) veya `wgt19861219/godot-mcp-enhanced` (108 yıldız, MIT). 3B Python/ECS prototipleri için `pybevy` (MIT/Apache-2.0, hazır Windows tekerleği, dahili fizik yok).
* **Deterministik `motor.py` Kapısı:** Hedef dilin derleme + birim test + lint çıkış kodu = 0 (`npx playwright test`, `gradlew.bat testDebugUnitTest lintDebug`, `flutter analyze && flutter test`, `ctest`, `dotnet test`, Godot GUT).

### Paket 4 — Elektronik, PCB, Gömülü ve Mekanik CAD/FEA Atölyesi (`muh_donanim`)
* **Ne Yapar:** Koddan elektrik kuralları doğrulanmış PCB, SPICE devre simülasyonu, donanımsız gömülü yazılım testi, imalata hazır STEP 3B parça ve ağ-yakınsamalı yapısal mukavemet analizi (FEA) üretir.
* **Hafif Araçlar (CPU 0 VRAM Öncelikli):**
  - **Elektronik & PCB:** `atopile` (~4k yıldız, MIT, Python, native Windows) ile kod-olarak-PCB + `kicad-cli` başsız doğrulama; canlı KiCad 9/10 düzenleme gerekirse `mixelpixx/KiCAD-MCP-Server` (~1,2k yıldız, MIT, SWIG'siz resmî IPC `kipy`). Analog simülasyonda Windows'ta `ngspice.dll error 0x7e` veren `PySpice` shared kipi yerine doğrudan **`ngspice_con.exe -b`** alt süreci.
  - **Gömülü & Robotik:** `PlatformIO CLI` + %100 çevrimdışı **`Renode`** (native Windows MSI / `tool-renode`, STM32 ve RISC-V ESP32-C3 çevre birimi simülasyonu; Xtensa ESP32/S3 kart desteği önceden teyit edilmeli). Robotikte hazır Windows tekerlekli ve 0 VRAM **`MuJoCo`** CPU (GPU paralel MJX WSL ister; `PyBullet` modern Python Windows tekerleği eksikliği nedeniyle dışarıda). Çoklu-fizik GPU simülasyonu (`genesis-world` v1.7.0, Apache-2.0) yalnızca öncesinde LLM VRAM'den boşaltılarak çalışır.
  - **Mekanik CAD & FEA:** Kesin B-rep ve STEP ihracı için **`build123d`** (v0.15.0) / **`CadQuery`** (OCCT, 0 VRAM; `OpenSCAD` yalnızca STL/mesh verir, STEP vermez). Teknik resim/montajda `freecadcmd.exe` veya `neka-nat/freecad-mcp` (3,7k yıldız, MIT; `FREECAD_MODE=embedded` Windows'ta çöktüğü için kullanılmaz). Görsel 3B render'da `dcc-mcp/dcc-mcp-blender` (93 yıldız, Blender 4.5/5.2 `--background`; Cycles GPU öncesi LLM unload şart). FEA için 1. kademe **`Gmsh` (4.15, GPL-2+) + `scikit-fem` (12.0, BSD-3)** hazır Windows tekerlekleri; 2. kademe doğrusal-olmayan analiz için native Windows **`CalculiX` (`ccx.exe`)** / `PrePoMax` v3.0.
* **Deterministik `motor.py` Kapısı:** Diskten bağımsız `kicad-cli sch erc` + `kicad-cli pcb drc` (0 hata, 0 kopuk hat); `ngspice` yakınsama ve hedef gerilim aralığı; `pio run` + Renode UART beklenen çıktı; CAD'de su geçirmez (manifold) katı + mm sınır kutusu toleransı + STEP dosya doğrulaması + 4 açı PNG (CPU `mmproj` ile görsel kontrol); FEA'da **`--convergence`** ağ inceltme testiyle gerçek gerilme vs keskin köşe tekilliği ayrımı.

### Paket 5 — Etik Kod Güvenliği ve İzole Öğrenme Laboratuvarı (`guvenlik_lab`)
* **Ne Yapar:** Kendi yazdığımız uygulamaların kod/bağımlılık açıklarını teslim öncesi otomatik tarar ve siber güvenlik öğrenimini ana Windows makinesine zarar vermeden izole laboratuvarda yürütür.
* **Hafif Araçlar (0 GiB Ek VRAM):**
  - **SAST / SCA / Ağ / RE:** `Opengrep` (3,3k yıldız, LGPL-2.1, imzalı `opengrep.exe`, Semgrep YAML/SARIF uyumlu — önce duman testiyle) + `Bandit` 1.9.4; `Trivy` (Mart 2026 `CVE-2026-33634` tedarik zinciri saldırısı nedeniyle kesinlikle SHA-256 sabitli temiz Windows arşivi); yalnız `127.0.0.1`/yerel lab CIDR kilidiyle `Nuclei`; `tshark` tabanlı `0xKoda/WireMCP` (MIT); tersine mühendislikte bakımsız `LaurieWired/GhidraMCP` yerine hafif **`radareorg/radare2-mcp`** (402 yıldız, BSD-3, `-R` salt-okuma, `-T` toplu, Windows CI) ve derin analizde **`bethington/ghidra-mcp`** (6,5k yıldız, Apache-2.0, mutlak yol ile).
  - **İzolasyon & Ajan Öz-Savunması:** Native Windows kabuklarında yerleşik sandbox yoktur. Güvenilmeyen Windows ikilileri için ağsız (`<Networking>Disable</Networking>`) **Windows Sandbox `.wsb`** (yalnız Pro/Enterprise; VMware ile çakışır; Win 11 24H2 `KB5051987` yavaşlamasında `VerifiedAndReputablePolicyState=0` geçici çözümü gerekir), Linux araçları ve yerel zafiyet hedefleri için ağsız **WSL2** kullanılır. Tüm harici metinlerden görünmez `U+E0000-U+E007F` Unicode Tag karakterleri deterministik temizlenir ve PWA HTML önizlemelerinde `srcdoc` ilk etiketi olarak katı `<meta>` CSP başlığı zorlanır (`EchoLeak` / Firefox iframe `csp` açığına karşı).
* **Deterministik `motor.py` Kapısı:** Tüm uygulama teslimlerinde `opengrep --sarif` + `bandit` + `trivy fs` High/Critical = 0 (veya açık insan onayı); `nuclei` hedef doğrulayıcısı yerel ağ dışı IP/domain'i kod seviyesinde reddeder.

### Paket 6 — Kimya, Biyoloji ve Biyomedikal Akademik Kürsü (`uni_fen_tip`)
* **Ne Yapar:** Molekül/reaksiyon doğrulamalı kimya, sekans analizli biyoloji ve kaynak doğrulamalı biyomedikal öğrenimi sağlar *(yalnızca akademik eğitim amaçlıdır, klinik tanı/tedavi kararı vermez)*.
* **Hafif Araçlar (0 GiB Ek VRAM, İzole Python 3.11/3.12 `venv-science`):** `RDKit` ve bilimsel yığın Python 3.13/3.14 tekerlek eksiği nedeniyle Python 3.11/3.12'de sabitlenir. `RDKit` (SMILES geçerliliği, MW, SMARTS reaksiyon) + `Biopython` 1.88 (FASTA/hizalama) doğrudan `bilgin_mcp.py` fonksiyonları olarak sarılır; literatür için `genomoncology/biomcp` (~690 yıldız, MIT), `pubmed-mcp-server` (178 yıldız) ve çevrimdışı `openzim-mcp` (WikiMed + OpenStax + Türkçe Vikipedi) bağlanır.
* **Deterministik `motor.py` Kapısı:** Her SMILES çıktısı `Chem.MolFromSmiles() is not None` kontrolünden geçer; her PMID/DOI atfının oturum içi araç çıktısında gerçekten yer aldığı doğrulanır.

---

## 4. HIZLI "KAÇINILACAK 8 TUZAK" KONTROL LİSTESİ

| Tuzak | Ölçülmüş / Belgelenmiş Sonuç | Temiz Alternatif |
| :--- | :--- | :--- |
| `Qwen4` 128K FP16 KV veya GPU `mmproj` | ~299 MiB OOM veya 23,75 GiB -> Windows WDDM RAM taşması (2–4 tok/s) | 49K FP16 (21,05 GiB) veya 128K `q8_0` (22,31 GiB) + `--no-mmproj-offload` |
| Türkçe tıpta `MedGemma-27B` seçmek | Kör Türkçe tiroid çalışmasında genel modelin gerisinde kaldı; klinik değil | `Qwen4-35B-A3B` / `Gemma 4 26B` + `BioMCP` + `OpenZIM` |
| `Wokwi CLI`'ı sınırsız çevrimdışı sanmak | Bulut token + 30 günde 50 dk / oturumda 5 dk sınır; offline ücretli Pro'da | Birincil `Renode` (STM32 + ESP32-C3); Wokwi yalnız kısa Xtensa testi |
| `Playwright`/`DevTools MCP` tam şema açmak | Görev başı 4,4M–6,7M girdi tokenı (72 araçta 46,7 KB şema) | `chrome-devtools-mcp --slim` (3 araç / 1.028 B) + `npx playwright test` |
| `PySpice` DLL, `PyBullet`, `Semgrep CE`, `FreeCAD embedded` | Windows DLL `0x7e`, wheel yok, WSL şart, Win çökmesi | `ngspice -b`, `MuJoCo` CPU, `Opengrep`, `freecadcmd` / GUI MCP |
| `OpenSCAD` STEP veya `Fusion 360 Personal` | OpenSCAD STEP vermez; Fusion 10 belge sınırı, FEA yok, başsız CLI yok | `build123d` / `CadQuery` + `Gmsh`/`scikit-fem` + `CalculiX` |
| `Trivy` değişken tag veya `LaurieWired/GhidraMCP` | Mart 2026 `CVE-2026-33634` saldırısı; `LaurieWired` Haz 2025'ten beri donuk | SHA-256 sabitli `Trivy` + aktif `bethington/ghidra-mcp` / `radare2-mcp -R` |
| Sokratik öğretmeni yalnız promptla korumak | Manipülasyonda %74 cevap sızıntısı; tek başına prompt yetmiyor | 2 aşamalı durum makinesi (ham çözümü deneme öncesi gizle) + FSRS >= 12 sa |

---

## 5. CLAUDE'DAN BEKLENEN BAĞIMSIZ DEĞERLENDİRME VE ORTAK KARAR

Bu tasarımı doğrudan kodlamaya geçmeden önce mevcut `sistem/` kaynak kodunla karşılaştırıp şu 5 başlıkta kendi dürüst mühendislik görüşünü paylaşmanı istiyorum:

1. **Mevcut Kodla Uyum:** Paket 1 iskeletinin (`PROFILLER` haritası, `kodcu.Vekil` örnekleme/bütçe/model enjeksiyonu, `BILGIN_PROFILE` araç filtrelemesi ve `Motor.kapi` doğrulayıcı kayıt defteri) mevcut `sistem/` dosyalarımıza en az kodla ve geri alınabilir biçimde nasıl oturacağını nasıl görüyorsun?
2. **`llama-swap` vs `llama-server` Router Mode:** Native Windows kararlılığı açısından ilk adımda hangisi daha az sürpriz çıkarır (`llama-swap` Windows deneysel uyarısı göz önünde bulundurularak)?
3. **CLI Sarmalayıcı vs Üçüncü Parti MCP:** Yukarıdaki genç MCP depolarından hangilerini ilk aşamada hiç kurmayıp doğrudan `bilgin_mcp.py` içinde ince `subprocess` CLI sarmalayıcısı olarak yazmak sence daha temiz olur?
4. **Öncelik Seçimi:** Faz 0 canlı kurulumu ve `olc.py` taban ölçümü tamamlandıktan sonra, ilk somut kanıt (PoC) olarak hangi **2 paketi** (ör. Paket 1 + Paket 2 `uni_mat_fizik` veya Paket 3 `fabrika_uygulama`) açmamızı önerirsin?
5. **Minimal Başlangıç Teklifi:** Hemfikir olduğun kapsamda, mevcut yapıyı bozmadan Paket 1 iskeleti için dokunulacak dosyaları ve 1. gün kabul testini kısa ve somut bir liste olarak çıkarabilir misin?