# CLAUDE UYGULAMA PLANI: AMİRAL GEMİSİ HARNESS YÖNTEMLERİ VE MİKRO-UZMANLIK EKOSİSTEMİ

> **Amaç:** `Bilgin Depo` + `Bilgin Ekip` (Windows 10/11, tek RTX 4090 24 GB VRAM, `llama-server`, headless OpenCode, `bilgin_mcp.py`) sistemini; hantallık eklemeden, amiral gemisi yapay zekâların kullandığı **çekirdek mühendislik yöntemleri** ve **6 alandaki en keskin yerel mikro-uzmanlık eklentileriyle** yükseltmek.
> **Kural:** Ağır çerçeve (LangGraph, CrewAI, Docker zorunluluğu) ve ücretli API **YASAK**. `Korgun`, `Kasa`, `İşbaşı` dokunulmaz. Her modül ayrı dalda/izole ortamda kurulup **deterministik testle** kanıtlanmadan ana sisteme alınmaz.

---

## FAZ 1 — ÇEKİRDEK HARNESS YÜKSELTMELERİ (ÖNCE BUNLARI KODLA, HARİCİ REPO GEREKTİRMEZ)

Amiral gemisi ajanların (Claude Code, Codex, Devin) yerel modellerde bile devasa kalite farkı yaratmasını sağlayan 5 çekirdek mekanizmayı mevcut Python katmanına ekle:

1. **Satır-Hash Düzenleyici (`hashline.py`):**
   - Ajanın dosya düzenlerken satır kaydırma veya `str_replace` eşleşme hatası yapmasını bitirmek için her satıra kısa bir hash etiketi (ör. `42:a3f| kod`) üreten ve düzenlemeyi bu hash'e göre doğrulayan hafif bir yardımcı modül ekle.
2. **Proxy Zırhı (`kodcu.Vekil`):**
   - OpenCode'un göndermediği örnekleme ayarlarını (`min_p=0.0`, `fast`/`deep`/`code_deep` profilleri) ve görev zorluğuna göre dinamik düşünme bütçesini (`reasoning_budget_tokens`) enjekte et.
   - Ana hedefi ve kırmızı çizgileri (`HEDEF_KILIDI.json`) her çağrıda sistem mesajına **byte-birebir sabit** (Constraint Pinning) çivile.
   - Kaçak tekrar veya aşırı uzun üretimde devreye giren akış kesiciyi ekle.
3. **Motor Bekçileri (`motor.py`):**
   - **Disk Spooler:** 4 KB'ı aşan büyük araç/komut çıktılarını doğrudan bağlama basıp 32K/49K VRAM'i şişirmek yerine diske yaz; ajana yalnızca ilk/son satırları ve dosya yolunu ver.
   - **Test Zayıflatma Kapısı:** Ajanın testi geçmek için `assert` silmesini, `@pytest.mark.skip` eklemesini veya test dosyasını gevşetmesini `git diff` üzerinden deterministik yakalayıp reddet.
   - **Semantik Tıkanma Bekçisi:** Birebir tekrar dışında `A→B→A→B` dosya salınımını ve ilerlemesiz okuma döngülerini tespit et (ilk aşamada salt gözlem `would_stop` + uyarı).
4. **Profil Bazlı MCP & `SKILL.md` Yükleyici (`bilgin_mcp.py`):**
   - 15 aracın tamamını her görevde yükleme; görev türüne göre (`kod`, `belge`, `medya`, `arastirma`, `bilgisayar`) yalnızca ilgili **3–4 aracı** aç. Sade `sohbet` işinde MCP başlatma.
   - Her uzmanlık alanı için kısa, keskin kurallar içeren modüler `SKILL.md` dosyalarını (ör. "önce planla, gereksiz soyutlama yapma, kanıtlamadan bitti deme") ilgili profilde otomatik yükle.
5. **Native Windows + RTX 4090 Güvenliği:**
   - `opencode.exe` ve Python MCP süreçlerini `shell=False`, `-X utf8 -u`, `PYTHONUTF8=1` ile başlat; işe özel süreç ağacını **Windows Job Object (`KILL_ON_JOB_CLOSE`)** içine al (paylaşılan `llama-server` hariç).
   - `llama-server` başlangıcında güvenli KV-cache sınırını (`32K–49K FP16` veya `64K–128K Q8_0`) ve `limit.context` eşlemesini sabitle.

---

## FAZ 2 — İLK DALGA MİKRO-UZMANLIK EKLENTİLERİ (SIRAYLA İZOLE TEST ET VE EKLE)

Aşağıdaki 5 mikro-uzmanlığı **tek tek** izole `venv`'de indirip test et; Windows'ta sorunsuz çalışanı `bilgin_mcp.py` içine tek bir temiz araç olarak sar:

1. **Hafıza, Bilgi Grafiği ve Çelişki Tespiti (`hafiza.py` Yükseltmesi):**
   - **Hedef Repo:** `bozbuilds/AIngram` (tek SQLite dosyasında FTS5 + yerel ONNX vektör + bilgi grafiği + çelişki tespiti) veya karar/kısıt takibi için `context-keeper`.
   - **Test Kriteri:** Buluta çıkmadan, Türkçe iki çelişkili notu yerel olarak yakalayabilmesi ve mevcut `hafiza.py` arayüzünü bozmaması.
2. **Kod Zekâsı ve Etki Analizi (`kod` Profili):**
   - **Hedef Repo:** `arbor` veya `Graphify` (LLM yakmadan yerel Tree-sitter / AST ile kod haritası ve etki alanı — blast radius — çıkarımı).
   - **Test Kriteri:** Mevcut repo üzerinde tek çağrıda bağımlılık haritası çıkarıp körlemesine dosya okuma turunu azaltması.
3. **Belge, PDF, Excel ve Deterministik Hesap (`belge` Profili):**
   - **Hedef Repo:** `unpdf` / `microsoft/markitdown` (PDF/Word/Excel → temiz Markdown) + `xlsx-tools-mcp` + `mcp-server-duckdb` (büyük CSV/Excel tablolarında LLM'e tahmin yaptırmak yerine doğrudan SQL ile kesin hesap).
   - **Test Kriteri:** Türkçe karakterli bir PDF ve formüllü bir Excel dosyasında sıfır veri kaybı ve kesin aritmetik doğrulama.
4. **Temiz Web Tarama ve Araştırma (`arastirma` Profili):**
   - **Hedef Repo:** `Crawl4AI` veya `openbrowser-ai` (200K token yiyen ekran görüntüsü yerine temiz DOM/Markdown çıkarımı).
   - **Test Kriteri:** Bir web sayfasını 5 saniyenin altında temiz Markdown olarak dönmesi ve bağlamı şişirmemesi.
5. **Türkçe Ses, Programatik Medya ve Gece Bildirimi (`medya`/`ses` Profili):**
   - **Hedef Repo:** `ahenk-turkish-tts` (`trnorm` + 34 MB CPU `Ahenk Cep` — RTX 4090 VRAM'ini hiç işgal etmeden Türkçe seslendirme) + `kinocut` (FFmpeg ajan köprüsü) + `ntfy` (gece biten işlerin sabah özetini telefona bildirim atma).
   - **Test Kriteri:** VRAM kullanmadan Türkçe ses dosyası üretimi, `ffprobe` doğrulamalı kısa klip kesimi ve telefona test bildirimi.

---

## FAZ 3 — İKİNCİ DALGA PROAKTİF SÜPER GÜÇLER (FAZ 1–2 CANLIDA OTURDUKTAN SONRA)

İlk iki faz canlıda sorunsuz çalıştıktan sonra sırayla değerlendirilecek ileri mikro-uzmanlıklar:
* **`webchanges`:** Belirlenen web sayfaları, fiyatlar veya dokümanlardaki değişiklikleri arka planda izleyip yalnızca gerçek değişiklik olduğunda özet çıkarma.
* **`deskuse`:** Ağır ekran görüntüsü döngüleri yerine Windows UI Automation (erişilebilirlik ağacı) ile hafif masaüstü kontrolü.
* **`comfyui-mcp-server`:** RTX 4090 üzerindeki yerel ComfyUI iş akışlarını (önce `llama-server` VRAM'ini boşaltarak) MCP aracı olarak çalıştırma.
* **`hermes-dojo` / `loop-builder` desenleri:** Tekrarlayan başarılı iş akışlarını otomatik olarak yeni bir `SKILL.md` becerisine dönüştürme.

---

## SENDEN İSTEDİĞİM İLK ADIM

Uzun teorik özet yazma. Doğrudan **Faz 1**'den başla:
1. Mevcut kod tabanında Faz 1 için hangi dosyalara dokunacağını kısa bir liste halinde ver.
2. İlk olarak **Faz 1 / Adım 1 (`hashline.py`) ve Adım 2 (`kodcu.Vekil` proxy zırhı)** değişikliklerini doğrudan kodla ve test komutunu paylaş.