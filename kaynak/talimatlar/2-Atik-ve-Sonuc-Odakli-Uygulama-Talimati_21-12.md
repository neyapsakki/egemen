# CLAUDE İÇİN UYGULAMA TALİMATI: ATİK, HIZLI VE SONUÇ ODAKLI YÜRÜTME

> **Ana Kural:** Önceki teknik incelemendeki sağlam mühendislik tespitlerini kabul ediyorum. Ancak bu projede **bürokratik, hantal, haftalarca ölçüm ve rapor üreten akademik bir süreç istemiyorum.** Hedefimiz; vakit kaybetmeden çalışan, ölçülebilir biçimde daha kaliteli sonuç veren, sade ve atik bir sistem kurmak.

---

## 1. ÇALIŞMA PRENSİBİ: SIFIR BÜROKRASİ, YÜKSEK KALİTE

1. **Vakit Kaybına ve Laf Kalabalığına Son:**
   - Her yanıtın doğrudan sonuca odaklı, net, teknik olarak yüksek kaliteli ve hemen uygulanabilir olsun.
   - Uzun teorik girişler, gereksiz çekinceler ve sayfalarca tekrar yazma. Bir şey işe yarıyorsa en temiz ve en kısa yoldan kur; yaramıyorsa tek cümleyle gerekçesini yazıp ele.
2. **Önce Çalışan Değer, Sonra İnce Ayar:**
   - Haftalar süren ön hazırlık ve mükemmeliyetçi test protokolleri yüzünden sistemi kilitleme.
   - En hızlı ve en yüksek etkiyi veren çekirdeği **hemen çalışır hale getir**, gerçek işlerde dene; işe yarayanı tut, yaramayanı acımadan sil.
3. **Karmaşıklık Değil, Keskinlik:**
   - Yeni tablolar, ağır orkestrasyon çerçeveleri veya gereksiz soyutlamalar ekleme. Mevcut `ekip_is` yapısı ve çalışan servisler üzerine minimum, temiz ve sökülebilir eklemeler yap.

---

## 2. KABUL EDİLEN TEKNİK ÇEKİRDEK (DOĞRUDAN UYGULANACAKLAR)

İncelemendeki şu kararları onaylıyorum; tartışmayı kapatıp doğrudan bu mimariyle ilerliyoruz:

1. **Temiz Bağlamlı Denetçi (En Hızlı Kalite Kazancı):**
   - Denetçiye uzmanın sohbet geçmişini verme; yalnızca `spec + diff + test çıktısı` gönder.
   - KV-cache'i silme; ortak sistem istemi ve `spec` öneki önbellekten hızlıca okunsun (`llama-server`, `-np 1` varsayılan).
2. **Sert Güvenlik Frenleri (İlk Günden Aktif):**
   - Bilgisayarın takılıp saatlerce boşa dönmemesi için adım sınırı (30 adım), duvar saati zaman aşımı, tekrar tespiti (aynı hata/eylem 3 kez → dur), 60 sn nabız/kira (lease) ve altyapı hatasını "kaybeden aday" saymama kuralları ilk günden eklensin.
3. **Kademe 3-Lite (Sadece Testli İşlerde Best-of-3):**
   - Deterministik testi olan işlerde mevcut `uzman → denetçi` zincirini izole çalışma klasörlerinde sıralı olarak en fazla `N=3` kez çalıştıran ince bir dış döngü kur.
   - Normal işlerde **ilk geçende dur (erken durma)**, "Kritik" işaretli işlerde 3 adayı tamamla.
   - **Seçim Kuralı:** Önce tüm testleri geçenler → sonra en çok test geçen → beraberlikte en kısa `diff`. İki çözümü birleştirme yok. Persona yerine sade yaklaşım ipucu ("önce test yaz", "en küçük değişiklik") kullan.
4. **Kademe 2 (Sadece Salt-Okuma İşlerde):**
   - Kod yazımında paralel yazıcı ajan yok (tek elden yazım).
   - Parçalama (`divide_review`) yalnızca uzun belge, log ve not araştırması gibi salt-okuma işlerde kullanılacak.
5. **Minimal Veritabanı Genişletmesi:**
   - Ayrı `/jobs` veya `training_candidates` tablosu açma. Mevcut `ekip_is` tablosuna sadece gerekli sütunları (`ust_is_id`, `yurutme_modu`, `aday_grubu_id`, `deterministik_gecti`, `kazanan`, `durma_nedeni`, `egitime_uygun` vb.) ekle.
6. **Ertelediklerimiz (Şimdilik Dokunma):**
   - LLM ikili hakem ve gece LoRA/DPO eğitimi şimdilik kurulmayacak. Sadece deterministik olarak net ayrışan kazanan/kaybeden çiftler `egitime_uygun=evet` bayrağıyla sessizce birikecek (kişisel mikro-uzmanlık potansiyelini ileride kullanmak üzere açık tutuyoruz).

---

## 3. HIZLANDIRILMIŞ UYGULAMA SIRASI (BÜROKRASİSİZ)

Aşağıdaki 3 adımı birbirini bekletmeden, hızlı ve somut çıktılarla ilerlet:

* **Adım 1 (Hemen Şimdi — Hızlı Kazanım):**
  - Mevcut denetçiyi **temiz bağlamlı** hale getir ve **sayısal durma frenlerini** (adım, süre, tekrar tespiti) devreye al.
  - Tüm 24 görevi haftalarca bekletmek yerine, önce en zorlayıcı **5–8 gerçek görevde** (2–3 gizli test ekleyerek) hızlı bir ön ölçüm yapıp farkı anında görelim.
* **Adım 2 (Çekirdek Güç):**
  - `ekip_is` tablosuna minimal sütunları ekle ve testli işler için **Kademe 3-Lite (Best-of-3 + erken durma)** dış döngüsünü bağla.
  - Başarı ölçütü katı "+3 görev" bürokrasisi değil; tekli akışın takıldığı zor gerçek görevleri kurtarıp kurtarmadığı ve sürenin kabul edilebilir kalmasıdır.
* **Adım 3 (Salt-Okuma & Pratik Genişleme):**
  - Uzun belge/log/not işleri için sade harita-indirge (`divide_review`) akışını ekle.
  - Testi olmayan kritik kararlarda (mimari, metin, medya) LLM hakemle uğraşmadan en iyi 2 adayı doğrudan telefona gönder; son kararı ben vereyim.

---

## 4. SENDEN İSTEDİĞİM İLK ÇIKTI

Şimdi uzun bir onay veya özet yazısı yazma. Doğrudan **Adım 1** için:
1. Temiz bağlamlı denetçi + sayısal frenler için mevcut kodda tam olarak hangi dosyalarda, hangi minimal değişiklikleri yapacağını madde madde (en fazla 10 satırda) listele,
2. Hemen uygulanacak kodu / yamayı hazırla.