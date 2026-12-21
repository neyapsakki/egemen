# Mevcut sistem: teknik özet (21.12.2026 18:25)

Kod okunarak ve cihazlara bakılarak doğrulandı. **Önemli ayrım:** aşağıdaki ajan sisteminin hiçbir parçası henüz canlıda çalışmıyor.

- **Canlıda çalışan:**
  - Sunucu'da (frkn) Bilgin Depo **1.8.4**: not, dosya, ses, video, blog. Ekip / ajan modülü yok.
  - Korgun 78.6.
- **Kodlanmış, sandbox'ta test edilmiş, kurulmamış:**
  - Depo 2.0.1 paketi (`C:\BilginDepo\guncelleme-2.0.1.zip` yerinde bekliyor).
  - Bilgin Ekip 2.0.0 (Asıl PC frknb; hiç kurulmadı).
  - Egemen APK 1.0.3 (yayımlandı).
  - Kaynak: `github.com/neyapsakki/egemen` → `sistem/`.

---

## 1. Mimari (kodlanmış hâli)

**Telefon / Web**
- **Depo web arayüzü** (`statik/uygulama.js`): Asistan sayfası (iş gir, ek yükle, «Kritik») ve Egemen sayfası (`#egemen`: ses, sohbet, iki dokunuşla onay).
- **Egemen APK:** PocketPal AI 1.25.1 çatalı. Cihaz içinde llama.rn ile model çalıştırır. Ayrıca Depo'nun `/v1/chat/completions` kapısına `egm_…` cihaz anahtarıyla bağlanır (OpenAI uyumlu, SSE).

**Sunucu (Depo, Starlette)**
- **Veritabanı:**
  - Kendi PostgreSQL 18.7 kümesi: hizmet `BilginDepoVT`, 127.0.0.1:5433, şema `depo` ve üye başına `uye_<id>`.
  - Uyarlayıcı `pgvt.py` (sqlite3 benzeri).
  - Gece yedeği SQLite dosyası.
  - Korgun'un PostgreSQL'ine dokunulmaz.
- **Kuyruk tabloları:**
  - `ekip_is`: durum, tur, metin, talimat, danisma, kritik, motor (JSON), isci_id, iptal.
  - `ekip_olay`, `ekip_onay`, `ekip_isci`, `olay_defteri` (Egemen).
- **Yönlendirme** (`jarvis.py`): kurala dayalı niyet ayrımı (hatırlat / not / sil / uyandır / iş / soru).
  - Kişisel veri yerelde kalır.
  - Geri kalan için seçenek ücretsiz bulut (FreeLLMAPI) ya da Asıl PC'ye `tur=sohbet` işi.
- **Uyandırma:** Wake-on-LAN (`ekip.uyandir`).

**Asıl PC (Bilgin Ekip işçisi)**
- **İş alma** (`isci.py`):
  - Depo'yu HTTP ile 3 sn aralıkla yoklar (`/api/ekip/isci/al`, nabız).
  - Adres: Cloudflare tüneli ya da yerel ağ adresi.
  - Sohbet işleri öne alınır.
- **Model sunucusu:** yerel llama-server 127.0.0.1:8090.
- **Bitmemiş işler:**
  - Gönderilemeyen sonuç `bekleyen-sonuc.json` dosyasına yazılır.
  - İşçi yeniden başlayınca yarım işe kaldığı yerden devam eder.

---

## 2. Model ve yürütme akışı

**Çıkarım motoru:** `llama-server`. Ayarlar (`ayar.VARSAYILAN`):
- **Model:** `Qwen4-35B-A3B` (GGUF dosyası ayarda boş, kurulumda seçilir). İkinci model ayarı boş.
- **Bağlam ve slot:** `-c 131072`, `-np 1`.
- **Bayraklar:** `-fa on --jinja --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU --spec-type draft-mtp --spec-draft-n-max 2 --cache-reuse 256`.
- **Bekleme:** `bosta_bosalt_dk=0` (model hep yüklü).

**Düşünme ayarı:** `chat_template_kwargs.enable_thinking` + `reasoning_effort` (`off` / `high`).
- **Hızlı / sohbet / inceleme** (`llm.py` ORNEKLEME): temp 0.7, top_p 0.8, top_k 20, presence 1.5.
- **Düşünme:** temp 1.0, top_p 0.95, top_k 20.
- **Açık nokta:** OpenCode yolunda bu örnekleme değerleri **gönderilmiyor**. Yalnız düşünme bayrağı vekil (`kodcu.Vekil`) ile ekleniyor; geri kalan OpenCode / llama-server varsayılanı.

**Bir işin akışı (`motor.py`, ayar `"motor":"yeni"`):**
1. Depo'dan iş gelir. Ekler indirilir, hafızadan (`hafiza.py`, SQLite anahtar kelime araması) 3 not eklenir.
2. **Kademe 1:** OpenCode headless (`opencode run --format json`) çalışır.
   - Araçlar: dosya, komut, web ve `bilgin_mcp.py` MCP sunucusu (15 araç: PDF/Word/Excel, resim, video, ses, web, notlar, Claude/Gemini'ye sor, tarayıcı).
   - Bağlam sıkıştırmayı OpenCode kendisi yapar; bizde ayrı bir sıkıştırma yok.
3. **Zorunlu kontrol turu:** aynı oturumda «her maddeyi araçla kanıtla».
4. **Test kapısı** (`Motor.kapi`). Sıra:
   - istenen dosyalar var mı;
   - .py / .json / .js sözdizimi;
   - talimattaki `## Doğrulama` komutları;
   - gizli sınav testi;
   - proje testleri (pytest, npm test).
   - Hiçbiri yoksa temiz bağlamlı LLM incelemesi: girdi istek + dosya farkları + gerçekten çalışan komut çıktıları; çıktı JSON `gecti / eksikler`.
5. **Kademe 2:** aynı oturumda en çok 3 düzeltme.
6. **Kademe 3:** düşünme kipi, yeni oturum ve devir notu; en çok 2 deneme.
7. **Kademe 4:** `kritik=1` ve test varsa, işin başındaki hâlin kopyasında ikinci aday.
   - Seçim sırası: hepsi geçti → en çok test → en küçük değişiklik.
8. **Kademe 5:** danışman. `dis_akil.otomatik_danis` → `claude -p` / Antigravity (Gemini), abonelikle. Gelen talimatla son bir deneme.
9. **Bitiş:**
   - `kayit.json` yazılır, hafızaya eklenir.
   - Dosyalar Depo'ya gönderilir.
   - `bitir`: Depo `dogrulandi` durumunu yalnız `dogrulama_gecti=True` ise kabul eder, yoksa `dogrulanamadi`.
   - Olmazsa `DANISMA.md` hazırlanır.

**Onay:**
- «Onaysız kip» varsayılan açık. Adımlar kendiliğinden onaylanır.
- Para / satın alma sözcükleri (`PARA_RX`) telefona sorulur.
- Egemen'de silme / değiştirme komutu iki dokunuşla onaylanır.

**Eski yol** (`motor:"eski"` ya da OpenCode yoksa): `ajan.py` dört rollü zincir (yönetici → uzman → denetçi → danışman). Bu yolda kendi `_sikistir` bağlam sıkıştırması var.

**Sohbet yolu** (`isci.sohbet_yap`): tek çağrı, düşünme kapalı, en çok 1.500 token, 300 sn, hafıza 3 not. Doğrulama yok.

---

## 3. Görev türleri ve «doğru bitti» kontrolü

Depo'da tanımlı türler: `otomatik, kod, bilgisayar, belge, not, arastirma, medya, ses, sohbet`. Yeni motor türe göre ayrı yol izlemez; bütün türler aynı merdivenden geçer.

- **Kod:** sözdizimi, proje testleri, `## Doğrulama` komutları. En güçlü kontrol burada.
- **Dosya / belge / Excel / PDF:**
  - istenen dosya var mı (`beklenen_ciktilar`);
  - JSON sözdizimi;
  - geri kalanı LLM incelemesi (belge metni `belge_metni` ile okunur).
- **Araştırma / not / medya / video / ses:** yalnız LLM incelemesi. Kesin kontrol yok.
- **Ölçüm** (`olc.py` + `OLC.cmd`):
  - 8 zor sınav görevi × 3 tekrar, yeni ve eski karşılaştırması;
  - gizli testle puanlama, «bitti dedi ama kaldı» sayımı.
  - Gerçek donanımda hiç koşmadı.

---

## 4. Frenler ve açık noktalar

**Koddaki sınırlar** (`motor.FREN`):
- **Ajan çalıştırması başına süre:** hızlı 900 sn, düşünme 1.200 sn.
- **İş başına toplam süre:** normal 2.400 sn, kritik 4.200 sn.
- **LLM çağrı zaman aşımı:** 600 / 1.800 sn.
- **Tekrar sınırları:**
  - aynı araç + aynı girdi 4 kez → durdur;
  - aynı hata 3 kez → durdur.
- **Deneme sayıları:** düzeltme 3, düşünme denemesi 2.
- **Altyapı hatası:** model yeniden başlatılır, 1 kez tekrar edilir, deneme sayılmaz.
- **Durdur:** 1 sn içinde işler.
- **Eski zincir:** adım sınırı 60, denetim turu 2, döngü uyarısı 3, kesme 5.

**Açık noktalar**

*Kolaya kaçma*
- Kod dışı işlerde «bitti» kararını aynı yerel model veriyor (öz-tercih yanlılığı).
- Testte 1,7B model bozuk dosyayı «uygun» buldu; yalnız sözdizimi kontrolü yakaladı.
- Sohbet yolunda hiç kontrol yok.

*Boşa GPU / zaman*
- Düşünme için token bütçesi yok; yalnız duvar saati sınırı var.
- «İlerleme yok» sinyali yok: farklı ama işe yaramayan adımlar (sürekli okuma, ileri geri düzenleme) yakalanmıyor.
- Model hep yüklü, güç sınırı ya da enerji ölçümü yok.
- Kademe 3–4 aynı modeli tekrar koşturuyor.

*Sapma*
- Asıl istek yalnız ilk mesajda duruyor.
- OpenCode'un kendi bağlam sıkıştırmasından sonra kısıtların korunduğu doğrulanmadı.
- Dışarıda tutulan bir durum / kısıt dosyası yok.
- Kontrol turu kısmen telafi ediyor.

*Doğrulanmamış*
- Qwen4-35B-A3B + MTP ayarları RTX 4090 / Windows'ta hiç ölçülmedi.
- OpenCode'un Windows'ta MCP başlatması denenmedi (yalnız Linux).
- Örnekleme ayarları OpenCode yolunda uygulanmıyor (bkz. §2).

---

## 5. Bozulmaması gereken sabitler

- **«Bitti» kararını test verir, model vermez.** Depo `dogrulama_gecti` olmadan `dogrulandi` yazmaz. Gizli testi ajan hiçbir aşamada görmez.
- **Tek yazıcı ajan.** Çoklu ajan zinciri yok; ikinci aday yalnız seçilir, birleştirilmez.
- **İş kaybolmaz:**
  - Depo kuyruğu tek doğru kaynaktır;
  - işçi yarım işi geri alır;
  - gönderilemeyen sonuç diske yazılır;
  - Asıl PC 7/24 açık değildir, Depo kuyruğu ve Wake-on-LAN ile çalışır.
- **Veri sınırları:**
  - Korgun veritabanı, Kasa ve İşbaşı'na dokunulmaz;
  - Depo'nun PostgreSQL'i ayrıdır.
  - Sırlar (anahtar, parola) yerelde kalır; rapora, GitHub'a ve kara kutuya girmez.
- **Para ve hesap kuralları:**
  - İstek başına ücretli API yok (yalnız ücretsiz kotalar ve kullanıcının abonelikleri).
  - Claude OAuth jetonu başka araca verilmez; yalnız resmî `claude -p`.
  - claude.ai / gemini web otomasyonu yok.
- **Onay kuralları:**
  - Para / satın alma her zaman sorulur.
  - Sesle silme / değiştirme iki dokunuşla onaylanır.
- **Değişiklik ve kurulum düzeni:**
  - Kullanıcının ayarları güncellemede korunur.
  - Tek paket.
  - Kurulum düğmesine kullanıcı basar.
  - Geri dönüş dosyası (`GERI-AL-*.cmd`) her sürümde bulunur.
- **Arayüz:** Türkçe arayüz, titreşim yok. Telefonda Esc gerektiren pencere yok.
