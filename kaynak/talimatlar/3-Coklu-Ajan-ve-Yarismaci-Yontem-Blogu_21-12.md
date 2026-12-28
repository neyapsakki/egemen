# CLAUDE İÇİN EK TALİMAT: ÇOKLU AJAN VE YARIŞMACI YÖNTEM BLOĞU (EXECUTION ENGINE)

> **Bu belgenin amacı:** Bu dosya, mevcut Depo + RTX 4090 Ana PC mimarimizin **Çalışma / Yöntem Bloğuna** eklenecek yeni bir yürütme (execution) modelini tanımlar. Senden (Claude) beklenen; bu yöntemi elimizdeki mevcut tek-ajanlı akışla **gerçekçi verilerle kıyaslaman**, mevcut yöntemden gerçekten daha faydalı olacağını doğruladığın kısımları mimariye dahil etmen ve darboğaz oluşturacak yerleri somut gerekçeyle optimize etmendir.

---

## 1. TEMEL FELSEFE: TEK AJANA MAHKÛM OLMAMAK

Tek bir yapay zekâ oturumuna (tek bağlam, tek deneme) güvenmek yerine, işin önem derecesine göre **3 kademeli bir Yöntem Bloğu** kuruyoruz. Amaç "her iş için binlerce ajan açmak" değil; **doğru iş için doğru yürütme stratejisini** seçerek 24 GB VRAM'den maksimum kaliteyi almaktır.

### Kademe 1 — Hızlı Tekli Mod (Standart İşler)
* **Ne zaman:** Günlük sorular, hızlı not özetleri, basit komutlar.
* **Nasıl:** Tek çağrı, doğrudan yanıt. Ekstra gecikme veya kaynak tüketimi yok.

### Kademe 2 — Parçala, İzole Üret ve Denetle (Büyük / Çok Parçalı İşler)
* **Ne zaman:** Çok dosyalı kodlama, uzun belge/log analizi, video/medya kurgusu.
* **Nasıl:**
  1. **Planlayıcı:** Büyük işi ortak bir sözleşmeye (`spec.json`) bağlayıp 5–10 küçük, bağımsız alt-işe böler (`parent_job_id`).
  2. **Temiz Bağlamlı Alt-İşçiler:** Ana PC her alt-işi **KV-cache sıfırlanmış (temiz bağlamla)** sırayla çözer. 24 GB VRAM'deki ~32K bağlam penceresi hiç şişmediği için yerel modelin dikkati dağılmaz.
  3. **Bağımsız Denetçi (12. Ajan Mantığı):** Üreticiyle hiçbir ortak sohbet geçmişi olmayan ayrı bir denetçi, çıktıyı yalnızca `spec.json` ve deterministik testlere göre inceler; hatalıysa en fazla **2–3 tur** geri yollar.

### Kademe 3 — Yarışmacı "Fason Firma" Kümeleri / Best-of-N (Kritik ve Mühim İşler)
* **Ne zaman:** Kullanıcının telefonda/Depo'da **"Çok Mühim / Kritik"** olarak işaretlediği mimari kararlar, zor kod modülleri, önemli metinler veya kritik analizler.
* **Mantık:** Aynı iş tek bir ajana değil, **birden fazla bağımsız adaya (fason firmaya)** verilir. Çıktılar nesnel hakemden geçirilir, en iyi çözüm seçilir (veya en iyi iki adayın güçlü yanları birleştirilir).

---

## 2. RTX 4090 (24 GB VRAM) İÇİN GERÇEKÇİ VERİLER VE KURALLAR

Bu yöntemin kağıt üzerinde kalmayıp 4090'da gerçekten verimli çalışması için şu somut sınırlar esas alınmalıdır:

1. **Paralellik Değil, Asenkron Sıralı Kuyruk:**
   - Tek bir RTX 4090'da aynı anda 10 model paralel koşamaz. Ancak Depo İş Kuyruğu zaten asenkron (gece veya arka planda) çalıştığı için, adaylar **sırayla** üretilir. Kalite kazancı paralelle birebir aynıdır; tek bedeli süredir (ör. tek deneme 45 saniyeyse, 3 aday + 1 hakem ~3–4 dakika).
2. **İdeal Aday Sayısı ($N$ Değeri):**
   - Araştırmalar ve pratik testler, Best-of-N yaklaşımında kalite sıçramasının büyük kısmının **$N = 3$ ile $N = 5$** arasında gerçekleştiğini gösterir.
   - Bu yüzden varsayılan kritik işlerde **$N = 3$** (gece çalışan çok ağır işlerde en fazla **$N = 5$**) uygulanır.
3. **VRAM Yükleme Cezasını Önleme (Çeşitlilik Stratejisi):**
   - Her aday için 20 GB'lık farklı bir modeli VRAM'den indirip yenisini yüklemek zaman kaybıdır. Çeşitlilik iki akıllı yolla sağlanır:
     * **Yol A (Strateji Çeşitliliği — Sıfır VRAM Değişimi):** Yüklü olan ana yerel model (ör. 27B/35B) aynı işi 3 farklı mühendislik bakış açısı ve farklı sıcaklık (temperature) ile çözer: *Aday 1 (Minimalist / En Sade)*, *Aday 2 (Savunmacı / Hata ve Güvenlik Odaklı)*, *Aday 3 (Performans / Yaratıcı Odaklı)*.
     * **Yol B (Model Kümelemesi / Batching):** Farklı modeller (ör. Qwen + başka bir açık model + mahrem olmayan işlerde FreeLLMAPI) yarıştırılacaksa, kuyruk işleri **modele göre gruplar**; Model A tüm adaylarını üretir, sonra tek seferde Model B'ye geçilir.

---

## 3. HAKEM VE ELEME MEKANİZMASI (KİME GÖRE "EN İYİ"?)

"10 fason firmadan hangisi daha iyi?" sorusu asla sadece başka bir yapay zekânın keyfine bırakılmamalıdır. İki aşamalı eleme uygulanır:

1. **Aşama 1 — Deterministik Ön Eleme (Sıfır LLM Maliyeti):**
   - Kod işlerinde: `pytest`, `ruff`, `pyright`, derleyici çıkış kodu.
   - Veri/belge işlerinde: JSON şema geçerliliği, aritmetik/KDV sağlaması, dosya bütünlüğü.
   - Bu kapıdan geçemeyen adaylar doğrudan elenir (puan = 0).
2. **Aşama 2 — Bağımsız Kıyaslayıcı (Pairwise Judge):**
   - Ön elemeyi geçen 2 veya 3 aday, geçmişi sıfırlanmış bir Hakem modele **"Aday A vs. Aday B"** şeklinde kör (hangi modelin ürettiği gizlenerek) sunulur.
   - Hakem, `spec.json` kriterlerine göre kazananı seçer ve kısa gerekçesini Depo'ya yazar. Kritik kararlarda son onay için en iyi 2 aday özet halinde kullanıcının telefonuna sunulabilir.

---

## 4. GİZLİ SİNERJİ: MİKRO-UZMANLIK (RLVR / DPO) İÇİN BEDAVA EĞİTİM VERİSİ

Bu "Yarışmacı Fason Küme" yönteminin ekosistemimize sağladığı en büyük yan fayda şudur:
* Her Kademe 3 (Best-of-N) koşusunda elimizde otomatik olarak **1 Kazanan (Chosen)** ve **2–4 Kaybeden (Rejected)** çözüm çifti oluşur.
* Depo veritabanı bu kazanan/kaybeden çiftlerini doğrudan **`training_candidates`** tablosuna kaydeder.
* Böylece gece çalışan **Nightly Gym (DPO / ORPO)** mikro-uzmanlık eğitimimiz için dışarıdan veri aramaya gerek kalmadan, kendi gerçek işlerimizden **yüksek kaliteli tercih (preference) veri seti** kendiliğinden birikir.

---

## 5. DEPO VERİTABANI VE İŞÇİ (WORKER) ENTEGRASYON ÖNERİSİ

Mevcut `/jobs` tablosuna aşırı karmaşa eklemeden şu minimal alanlar yeterlidir:
* `parent_job_id` (UUID, nullable): Alt-işleri üst işe bağlar.
* `execution_mode` (ENUM): `single` | `divide_review` | `best_of_n`.
* `candidate_group_id` (UUID, nullable): Aynı görev için yarışan fason adayları gruplar.
* `deterministic_passed` (BOOLEAN) ve `judge_score` (FLOAT).
* `is_winner` (BOOLEAN): Kazanan adayı işaretler (ve DPO veri hattını besler).

---

## 6. CLAUDE'DAN BEKLENEN DEĞERLENDİRME VE AKSİYON

Bu belgeyi inceledikten sonra doğrudan uygulamaya geçmeden önce şu 4 başlıkta dürüst bir mühendislik değerlendirmesi yap:

1. **Mevcut Yöntemle Kıyas:** Bu 3 kademeli Yöntem Bloğu, şu an kurduğumuz tek-ajanlı iş kuyruğuna göre hangi görev türlerinde somut kalite artışı sağlar, hangilerinde gereksiz yük oluşturur?
2. **En Verimli Başlangıç Noktası:** Tüm kademeleri aynı anda yazmak yerine, önce `divide_review` (Kademe 2) mi yoksa `best_of_n` (Kademe 3, $N=3$) mü Depo'ya eklenmeli?
3. **Maliyet ve Süre Kontrolü:** RTX 4090'da sonsuz döngüye veya saatlerce süren tıkanmalara yol açmamak için hangi zaman aşımı (timeout), maksimum tur ve iptal kurallarını koymalıyız?
4. **Onay Sonrası Plan:** Eğer bu yöntemin mevcut sistemden daha faydalı olduğuna kanaat getiriyorsan, Depo'nun veritabanı şemasına ve Ana PC işçi (worker) servisine nasıl minimum kodla ve temiz biçimde entegre edeceğimizin uygulama planını çıkar.