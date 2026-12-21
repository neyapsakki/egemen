# Diğer yapay zekâlara danışma: kişisel yapay zekâ sistemi mimarisi

**Hazırlayan:** Claude (Anthropic) · 20.12.2026, 23:05
**Amaç:** Kullanıcı (Furkan) bu mimarinin faydalı olup olmadığını başka yapay zekâlara da danışmak istiyor. Bölüm 1–2 kullanıcının kendi hedefleri ile soru ve cevapların değiştirilmemiş hâlidir. Bölüm 3 Claude'un önerdiği mimaridir. Bölüm 4 size sorulan sorulardır.

---

## 1. Kullanıcının hedefleri ve amaçları (değiştirilmeden)

### Dört ana hedef (dördü de bir numara; hepsi yapılacak)
1. **Düşünme ortağı:** Depo'da not tutarken notlarıma soru sorabileyim. Fikirlerimi geliştirsin, birlikte düşünelim.
2. **Bağımsızlık:** Hiçbir şirkete, aboneliğe, sınıra ya da tek bir modele bağlı olmayayım. Verilerim evimden çıkmasın.
3. **Bilgisayara iş yaptırmak:** Telefondan, Depo'dan söyleyeyim, Asıl bilgisayarım yapsın. Bilgisayarımı uzaktan yöneteyim.
4. **Kendi gelişen sistemim:** Zamanla büyüyen, gelişen, tamamen bana ait bir yapay zekâ ve araç düzeni.

### Kalite çıtası (kullanıcının sözüyle)
- «En az senin (Claude'un) kadar kaliteli iş yapması lazım; senden de kaliteli yapabilmesi lazım.»
- Özellikle kod yazmada: Python'ı çok iyi bilmeli. C++, C# ve diğer dillerle karşılaştığında da hepsini güzelce yapabilmeli.
- Bir yöntemi kendisi bulamasa bile, Gemini'den ya da başka bir yerden aldığım bir yöntemi verdiğimde, onu çok iyi anlayıp hemen ve kaliteli şekilde uygulamalı.

### İlkeler
- **Yalnız yapay zekâ değil:** Windows'ta binbir türlü yöntem var. Yapay zekâ şart değil; amaca ulaştıran her yöntem olur.
- **Tek modele ya da araca bağımlı kalmamak.**
- **Örnekler örnektir:** Gönderilen videolar ve belgeler «tam olarak bu yöntem» demek değil. Türevleri ve daha iyileri de olur; önemli olan amaca ulaşmak.
- **Başkaları yapabiliyorsa biz de yapabiliriz:** Hermes Agent ve OpenClaw gibi araçlarla insanlar işlerini yönetiyor; aynı bağımsızlığı kendi bilgisayarımda kurmak istiyorum.
- **Önce düşünce, sonra iş:** Problemi anlamak çözmenin yarısıdır. Önce tasarım ve fizibilite yapılır.
- **Bir kez adam akıllı kurulsun, ömürlük kalsın.**
- **Koşul dikte edilmesin:** Bekleme süresi gibi sınırları kullanıcı koymuyor; amaç sistemi geliştirip bu sınırları kaldırmak.
- **API kullanılmasın:** Kullanıma göre ücret alan dış yapay zekâ istenmiyor.

### Donanım
- **Asıl bilgisayar:** Intel i9-13900K, NVIDIA RTX 4090 (24 GB), 64 GB DDR5 RAM, 2 × 2 TB NVMe SSD, ASUS ROG Maximus Z790 Hero, Windows 10 Pro.
- **Sunucu (laptop):** 7/24 açık, GTX 1060, 10 TB disk. Kullanıcının kendi not / dosya uygulaması «Bilgin Depo» burada çalışıyor.
  - Python web uygulaması; telefondan kullanılıyor; canlı sesle not yazma özelliği var.
- **Telefon:** Android. Her şey Depo üzerinden yönetilecek.

---

## 2. Son sorular ve Claude'un cevapları (değiştirilmeden)

### Soru 1 (kullanıcı, 22:40) — bir TikTok videosuyla birlikte
> «Aslında benim hedefim de bu videoydu, biliyor musun? Az çok bu videoydu. Kendi bilgisayarımda bu videoyu şey yapıyordum yani. O agent o konuda bilgili, doğru mu? O konuda profesyonel. Amacımız ne? Profesyonel olduğu konuda iş yapması. Başka bir agent hangi konuda profesyonelse o konuda iş yapması. Üst tarafı da raporlaması. Yani amacımız buydu aslında. Farklı bir şey değil.»

**Videonun içeriği (Claude'un dökümü):**
- Tek bir yapay zekâ her işi kendisi yapınca bağlamı dolar ve yavaşlar.
- Üstte bir yönetici yapay zekâ olur («Fable tarzı»). Yönetici işi alt yapay zekâlara böler: «sen backend'i yap, sen frontend'i yap».
- Her alt yapay zekâ kendi işini yapar ve yöneticiye yalnız özet rapor verir.
- Kullanıcı yalnız yöneticiyle konuşur.

**Claude'un cevabı:**
> Videoyu izledim; tam olarak sizin anlattığınız düzen bu. Siz yalnız üstteki **yöneticiyle** konuşuyorsunuz. Yönetici işi bölüp alttaki **uzmanlara** dağıtıyor, her uzman kendi işini yapıp yöneticiye kısa bir rapor veriyor. Bunu hedeflerimizin ana mimarisi olarak belgeye yazdım.
>
> **Sizin sisteminizde nasıl olur:**
> - **Siz:** Depo'dan yalnız yöneticiyle konuşursunuz.
> - **Uzmanlar:** Kod (Python, C#, C++), Windows işleri, belge, notlarınız, araştırma, ses ve video.
> - **Denetçi:** Her işin gerçekten yapılıp yapılmadığını testle kontrol eder. «Bitti» kararını o verir.
>
> **Bilmeniz gerekenler:**
> - **Uzmanlık çoğu zaman ayrı bir model değil, ayrı bir talimattır.** Videodaki düzende de uzmanlar çoğunlukla aynı modelin farklı talimatla çalıştırılmış hâlleri. Asıl kazanç, her uzmanın aklının yalnız kendi işiyle dolu olması.
> - **Tek ekran kartında uzmanlar aynı anda değil, sırayla çalışır.** Ya da aynı model 2–4 işi birlikte yürütür.
> - **En kritik parça yönetici.** İşi doğru bölmek en çok akıl isteyen kısım ve yerel modelin en zayıf olduğu yer de burası.
>
> Yönetici tamamen yerel mi olsun, yoksa isteğe bağlı olarak videodaki gibi «üstte Fable tarzı» güçlü bir dış model mi? Dış modelde plan dışarıda yapılır, iş ve verileriniz evde kalır.

### Soru 2 (kullanıcı, 22:47)
> «Ya dış modeli ben koysam, şey yapsam. Her API sorusu başına ben para çekecek, doğru mu? API ile iş yaparsak ben bittim abi. Çöktüm ya.»

**Claude'un cevabı:**
> Doğru, API kullandıkça para çeker. Ama endişelenmenize gerek yok, çünkü:
> - **Varsayılan düzen tamamen yerel olacak.** Dış model kapalı kalır, siz açmadıkça tek kuruş gitmez.
> - **Dış model yalnız plan yapar.** Plan kısa bir metin olduğu için genelde birkaç sent tutar. Ağır işin tamamı evde yapılır.
> - **Aylık sınır koyabilirsiniz.** «Ayda en fazla şu kadar» dersiniz, sınır dolunca durur.
>
> En ucuz yol da tamamen bedava: büyük bir iş için planı bu sohbette benden ya da Gemini'den alıp Depo'ya yapıştırırsınız. Bu, zaten ödediğiniz aboneliğin içinde. Planı sizin yerel yöneticiniz ve uzmanlarınız uygular, ek API parası sıfırdır.

### Soru 3 (kullanıcı, 22:48)
> «API kullanmak yerine dediğin gibi zor şeylerde bana Markdown dosyası olarak verir. Ben zorlandım bunu nasıl yapalım, ne edelim diye bana danışır. Ben de Gemini'ye, sana ya da diğer yapay zekalara danışırım. Onun anlayacağı dil Markdown dosyası mı olur? Artık neyse Markdown dosyası şeklinde talimatları veririz. Doğru mu?»

**Claude'un cevabı:**
> Evet, doğru. Markdown da en doğru seçim, çünkü her yapay zekâ en iyi onu anlıyor. Döngü şöyle işleyecek:
> 1. Yerel sistem bir işte takılınca bir **«Danışma dosyası»** hazırlar ve telefonunuza «Zorlandım, danışmam lazım» bildirimi gelir.
> 2. Siz bu dosyayı bana, Gemini'ye ya da başka bir yapay zekâya verirsiniz.
> 3. O yapay zekâ size bir **«Talimat dosyası»** verir.
> 4. Talimat dosyasını Depo'ya yüklersiniz, yerel sistem uygular, test eder ve sonucu size bildirir.
>
> Bunun iki faydası var:
> - **API parası yok.** Her şey zaten kullandığınız sohbetlerin içinde kalır.
> - **Sistem kendini geliştirir.** Başarılı her talimat saklanır, benzer bir iş geldiğinde artık danışmadan kendisi yapar.

### Kullanıcının son notu (22:51)
> «Her defasında talimat dosyası hazırlarsa işimiz kötü.»

---

## 3. Claude'un düşündüğü mimari

### Temel fikir
Tek bir sohbet botu değil, **evde çalışan küçük bir ekip**:
- Kullanıcı yalnız **yöneticiyle** konuşur.
- Yönetici işi **uzmanlara** dağıtır.
- **Denetçi** her işi testle doğrular.
- İşlerin büyük çoğunluğu evde, kendi başına biter. Dışarıya danışmak **istisnadır.**

### Kim nerede?
- **Telefon (Depo):** Kullanıcının tek ekranı. İş verir, sonucu görür, onay verir.
- **Sunucu (laptop, 7/24):** Depo, iş listesi ve «Asıl bilgisayarı uyandır» düğmesi.
- **Asıl bilgisayar (RTX 4090):** Ekibin çalıştığı yer.
  - **Model kapısı:** Her işe uygun modeli kendisi açar (llama.cpp / llama-server + model değiştirici).
  - **Ana model:** Qwen4-35B-A3B (Aralık 2026). Tamamen ekran kartına sığıyor, çok hızlı (saniyede yaklaşık 150 token).
  - **Derin düşünme modeli:** Qwen3.8-27B ya da daha büyük bir model.
  - **Türkçe incelik:** Gemma 4.
  - **Ses, belge ve not arama** için ayrı, küçük modeller.

### Ekip
- **Yönetici:** İşi anlar, adımlara böler, uzmanlara verir, raporları birleştirir.
- **Kod uzmanı:** Python, C#, C++. Kod yazan ajan programıyla çalışır (OpenCode / Pi sınıfı).
- **Windows uzmanı:** Önce hazır betikler (PowerShell, Görev Zamanlayıcı, resmî API'ler); gerekirse Windows'un düğme listesinden (UI Automation) çalışır.
- **Belge uzmanı:** PDF, Word ve Excel okur.
- **Not uzmanı:** Depo notlarında Türkçe arama yapar ve düşünme ortağı olur.
- **Araştırma uzmanı:** Kendi arama motoruyla (SearXNG) internette araştırır, kaynak gösterir.
- **Ses ve video uzmanı:** Yazıyı sese ve videoya çevirir.
- **Denetçi:** Testleri çalıştırır. «Bitti» kararını modelin sözü değil, test verir.

### Talimat dosyasını nadir yapan dört şey (kullanıcının 22:51 endişesine cevap)
1. **Beceri kütüphanesi:** Her başarılı iş adım adım bir beceri dosyasına yazılır. Bir sonraki benzer işte doğrudan kullanılır.
2. **Betik kütüphanesi:** Bir kez çözülen Windows işi sabit betik olur. Bir daha yapay zekâya bile gerek kalmaz.
3. **Kendi kendini düzeltme:** Test geçmezse ekip önce kendisi birkaç farklı yol dener. Ancak hepsi başarısız olursa danışır.
4. **Önceden yükleme:** Kullanıcının sık işleri (Depo kodu, Python, C#, Windows) için hazır beceri dosyaları baştan yüklenir.

- **Sonuç:** Danışma başlangıçta ara sıra olur. Beceriler biriktikçe seyrekleşir.
- **Danışma gerekirse:** Sistem dosyayı kendisi hazırlar; kullanıcı yalnız iletir ve geri yükler.

### Gelişme
- **Kendi sınav seti:** Kullanıcının gerçek işlerinden 20–50 görev. Her değişiklikten sonra çalışır; puan düşerse değişiklik geri alınır.
- **Model güncellemeleri:** Daha iyi bir açık model çıkınca önce bu setle denenir, daha iyiyse geçilir. Böylece tek modele bağımlılık olmaz.
- **İnce ayar:** İleride, kullanıcının sık yaptığı dar işlerde modele kendi verisiyle ince ayar (LoRA) yapılabilir.

### İlk adım: fizibilite
- Para harcamadan ve sistemi kurmadan önce, kullanıcının **15–20 gerçek işi** hem bu yerel düzene hem Claude'a verilir; sonuçlar yan yana karşılaştırılır.
- Kullanıcı «yeterli» derse kurulum aşamalara bölünerek yapılır:
  1. model kapısı ve kod uzmanı;
  2. Depo bağlantısı;
  3. Windows uzmanı;
  4. not uzmanı;
  5. gelişme düzeni.
- Gerekirse tek donanım yükseltmesi: **RAM'i 128 GB'a çıkarmak.** Böylece daha büyük açık modeller (ör. DeepSeek V4.1-Flash) kullanılabilir hıza gelir.

---

## 4. Diğer yapay zekâlara sorular
1. Bu **yönetici + uzmanlar + denetçi** mimarisi kullanıcının dört hedefi için doğru mu? Daha iyisi var mı?
2. **API kullanmadan**, RTX 4090 + 64 GB RAM'li tek bilgisayarda yöneticiyi en iyi hangi model ve yöntemle kurarsınız?
3. **«Talimat dosyası» ihtiyacını en aza indirmek** için başka hangi kanıtlanmış yöntemler var?
4. Kod yazmada (Python, C#, C++) **«verilen yöntemi kaliteli uygulama»** hedefine en hızlı ulaştıran yerel düzen nedir?
5. Bu tasarımda gözden kaçan bir şey ya da daha basit, daha güçlü bir yol görüyor musunuz?

Lütfen cevabınızı Markdown olarak, somut araç ve yöntem adlarıyla ve gerekçeleriyle verin.
