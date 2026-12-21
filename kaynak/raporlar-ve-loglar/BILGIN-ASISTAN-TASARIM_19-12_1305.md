# Bilgin Asistan: internette gezerken çok modelli yardımcı

**Tasarım ve sorular** · 19.12.2026 · 13:05

**Henüz hiçbir şey kurulmadı.** Siz «başla» deyince başlarım.

---

## 1. Anladığım (13:00)

- **Notlar sizin programınıza akar:** İnternette gezerken aldığınız notlar başka bir yere değil, sizin programınıza (Depo) gider.
- **Sayfayı anlatır:** «Bu sayfada şu var, bilgileri şöyle» diye özetleyip açıklar.
- **Tek bir yapay zekâya bağlı kalmazsınız:** Aynı panelden istediğinizi çağırırsınız:
  - Gemini'nin en güçlü modeli,
  - Claude,
  - ChatGPT,
  - kendi modeliniz (Asıl bilgisayardaki).
- **Birlikte gezersiniz:** Siz gezerken soru sorarsınız, o araştırır, siz «kaydet» dersiniz.

Mesajınızda «Gemini'nin Neo'nun yüksek modeli» yazıyordu. Bunu «Gemini'nin en yüksek modeli» diye anladım. Başka bir şey kastettiyseniz düzeltin.

---

## 2. Nasıl görünecek

Tarayıcının sağında açılan bir yan panel olur. Adı örnek olarak «Bilgin Asistan».

```
┌──────────────────────────────┐
│ Bilgin Asistan               │
│ Model: [Kendi] [Claude]      │
│        [Gemini] [ChatGPT]    │
├──────────────────────────────┤
│ 📄 Bu sayfayı anlat          │
│ 📌 Kaydet (notlarıma)        │
│ 🔎 Bununla ilgili araştır    │
├──────────────────────────────┤
│ … sohbet …                   │
│                              │
│ [ yazın ya da 🎤 konuşun ]   │
└──────────────────────────────┘
```

**Kullanım:**
- **Model seçimi:** Tek dokunuşla model değişir. Aynı soruyu iki modele sorup karşılaştırabilirsiniz.
- **📄 Bu sayfayı anlat:** Açık sayfanın yazısı seçtiğiniz modele gider; özetler, önemli bilgileri çıkarır.
- **📌 Kaydet:** Sayfanın adresi, başlığı, seçtiğiniz kısım ve sizin notunuz Depo'daki «Notlar» bölümüne yazılır. İsterseniz modelin cevabı da eklenir.
- **🔎 Araştır:** Model birkaç kaynağa bakar, kaynaklarıyla cevap verir.
- **Notlarınıza soru:** «Geçen hafta kaydettiğim fırın fiyatları neydi?» diye sorabilirsiniz.

---

## 3. Arkada nasıl çalışacak

```
Tarayıcıdaki panel
      │  (yalnız sizin Sunucu'nuza bağlanır)
      ▼
Sunucu (7/24 açık) — «Asistan merkezi»
  · anahtarlar burada saklı (tarayıcıda durmaz)
  · her konuşma ve not kaydı burada
  · notlar → Depo
      │
      ├─► Kendi modeliniz (Asıl bilgisayar açıksa)
      ├─► Claude
      ├─► Gemini
      └─► ChatGPT
```

**Neden bu düzen:**
- **Her şey tek yerde:** Hangi modeli kullanırsanız kullanın, konuşmalar ve notlar sizin Sunucu'nuzda durur. Hiçbir şirkete bağlı kalmazsınız.
- **Anahtarlar güvende:** Yapay zekâ hesaplarının anahtarları Sunucu'da saklı kalır, tarayıcıya ya da telefona yazılmaz.
- **Model eklemek kolay:** Yarın yeni bir model çıkarsa listeye bir satır eklenir.

---

## 4. Bilmeniz gerekenler (dürüst)

**1. Ücret**
- Claude, Gemini ve ChatGPT'yi bir programdan çağırmak için her birinin geliştirici hesabı (API) gerekir.
- Bu hesaplar kullandıkça ödenir. Aylık abonelikten (ChatGPT Plus vb.) **ayrıdır**; abonelik bu işe geçmez.
- Kişisel kullanımda tutar genelde küçüktür. Ama bir ay sınırı koyarız; sınır dolunca durur, sürpriz fatura gelmez.
- Güncel fiyatları başlamadan önce ayrıca bakıp yazarım.

**2. Gizlilik**
- Bulut modelini (Claude, Gemini, ChatGPT) seçtiğinizde sayfanın yazısı o şirkete gider.
- Kendi modelinizi seçtiğinizde hiçbir şey dışarı çıkmaz.
- Panelde hangi modelin seçili olduğu hep açıkça görünür.

**3. Kendi modeliniz**
- Asıl bilgisayar açıkken çalışır, kalitesi bulut modellerinden düşüktür.
- Kapalıyken panel bunu yazar ve başka model seçmenizi önerir.

**4. Telefon**
- Android'de Chrome eklenti kabul etmez. İki yol var:
  - **a)** Herhangi bir tarayıcıda **«Paylaş» → «Bilgin Asistan»**. Sayfa asistana gider; sorar, kaydeder. Chrome, Brave, Samsung, hepsinde çalışır.
  - **b)** Telefonda Firefox kullanılırsa yan panelin aynısı olur.
- iPhone'da «Paylaş» yolu sınırlıdır. Orada asistan ayrı bir sayfa olarak açılır, sayfa adresini yapıştırırsınız.

**5. Ses**
- Yazı ve düğmeler ilk sürümde sağlam olur.
- Konuşarak kullanım ikinci adımda önerilir. Önceki denemelerde Türkçe ses tanıma yavaştı; iyi çalışması için Asıl bilgisayarın ekran kartı gerekir.

---

## 5. Sorularım

Kısa yanıt yeterli, örneğin «1-C, 2-evet, …».

**1. Çoğunlukla nerede gezeceksiniz?**
- A: Bilgisayar / tablet
- B: Android telefon
- C: İkisi

**2. Hangi modeller ilk sürümde olsun?**
Kendi modeliniz, Claude, Gemini, ChatGPT — hepsi mi, yoksa bazıları mı?

**3. Bu şirketlerde geliştirici (API) hesabınız var mı?**
Yoksa açılışını adım adım anlatırım. Hesabı siz açarsınız, anahtarı ben görmem; Sunucu'daki ayar ekranına kendiniz yapıştırırsınız.

**4. Aylık harcama sınırı ne olsun?**
Örnek: 10 $ / 20 $ / 50 $. Dolunca bulut modelleri durur, kendi modeliniz çalışmaya devam eder.

**5. Notlar nerede dursun?**
- A (önerim): Depo'da «Notlar» bölümü. Telefondan da görürsünüz.
- B: Başka bir yer (yazın).

**6. Ses ilk sürümde olsun mu?**
- A (önerim): İlk sürüm yazı ve düğmelerle, ses ikinci adımda.
- B: Baştan sesli.

---

## 6. Yol planı (onaylarsanız)

1. **Ölçüm:** Sunucu'nun bellek / ekran kartı bilgisi ve güncel API fiyatları (kısa).
2. **Asistan merkezi:** Sunucu'da modeller, anahtarlar, harcama sınırı, Depo'ya notlar.
3. **Yan panel:** Bilgisayar tarayıcısına eklenti (Chrome / Brave / Edge).
4. **Telefon:** «Paylaş → Bilgin Asistan».
5. **Ses:** İkinci adım.

Süreyi sorularınızın yanıtına göre kesin yazarım. Her adım sonunda deneyip görürsünüz.

---

## Tamamlananlar

- İstek anlaşıldı, tasarım çıkarıldı.

## Açık kalanlar

- 6 soru.
- Güncel fiyatlar.
- Sunucu donanım ölçümü.

## Benden beklenen karar

- 5. bölümdeki soruları yanıtlayın, sonra «başla» deyin.

---

## 7. Ek (13:02): «Şunu kaydet, bunu kaydetme, sen de araştır, fikrini kat»

**Sorunuz:** Konuşurken «şunları kaydet», «bunu beğenmedim, kaydetme», «sen de araştır, ne diyorsun, fikrini ver» diyebilir miyim? Asistan kendi araştırmasını da notlara katar mı?

**Yanıt: evet, tasarıma eklendi.** Şöyle çalışır.

**1. Seçerek kaydetme**
- «Şunu kaydet» → yalnız o söylediğiniz ya da seçtiğiniz kısım nota gider.
- «Bunu kaydetme» / «sonuncuyu sil» → o kısım nota girmez ya da çıkarılır. Silmek iki dokunuşla onaylanır (ilk dokunuşta «Emin misiniz?»).
- Kaydetmeden önce notun son hâli panelde görünür. «✓ Kaydet» deyince yazılır.

**2. Asistanın araştırması ve fikri**
- «Sen de araştır, ne diyorsun?» dersiniz. Asistan araştırır ve fikrini yazar.
- Notta üç bölüm ayrı durur, hangi bilginin kimden geldiği karışmaz:
  - **Sizin notunuz:** Sizin söyledikleriniz / beğendikleriniz.
  - **Asistanın araştırması:** Bulduğu bilgiler ve **kaynak adresleri**.
  - **Asistanın görüşü:** Hangi modelin yazdığı ve hangi tarihte yazdığı belirtilir.
- Asistanın araştırmasını da «bunu ekleme» diyerek dışarıda bırakabilirsiniz.

**3. Örnek not**
```
📌 Kurabiye makinesi fiyatları — 19.12.2026
Sizin notunuz:
 · X marka beğendim, Y markayı beğenmedim
Asistanın araştırması (kaynaklarıyla):
 · … (adres 1), … (adres 2)
Asistanın görüşü (Claude, 19.12.2026):
 · …
```

**4. Sonradan**
- «Kurabiye makinesi notlarımda ne vardı?» dediğinizde asistan bu notu bulur.
- Sizin görüşünüzü ve kendi araştırmasını ayrı ayrı anlatır.

---

## 8. Ek (13:04): Kendi modelim en güçlü modeller kadar iyi olur mu?

Soru: kendi modelim Claude (Opus / Fable), ChatGPT ve Gemini'nin en güçlü modelleri kadar iyi olur mu? Akıl hocalığında işe yarar mı, yaptıklarımız boşa mı gider?

**Kısa ve dürüst yanıt:** Hayır, aynı seviyede olmaz. Ama boşa da gitmez.

**Neden aynı olmaz?**
- Asıl bilgisayardaki RTX 4090'a sığan modeller (yaklaşık 30 milyar parametre sınıfı), büyük şirketlerin en güçlü modellerinden belirgin biçimde zayıftır. O modeller çok daha büyüktür ve dev sunucularda çalışır.
- **Fark en çok şuralarda görülür:**
  - derin araştırma,
  - çok adımlı düşünme,
  - ince Türkçe anlatım,
  - uzun belgeleri birlikte değerlendirme,
  - «akıl hocalığı» gibi tartıp öneri veren işler.
- **Uydurma riski:** Yerel model emin olmadığı yerde uydurmaya daha yatkındır. Bu yüzden asistan cevaplarında kaynak gösterir ve hangi modelin yazdığını belirtir.

**Kendi modeliniz nerede yeterli olur?**
- Sayfayı özetleme, notu düzenleme, «şunu kaydet / bunu kaydetme».
- Notlarınızda arama, basit sorular.
- Özel bilgiler: hiçbir şey dışarı çıkmaz, ücreti yoktur.

**Neden boşa gitmez?**
- **Düzen sizin:** Panel, notlarınız ve konuşmalarınız sizin Sunucu'nuzda durur. Hangi modeli kullanırsanız kullanın bu değişmez.
- **Model değişir, düzen kalır:** Yerel modeller her yıl belirgin biçimde iyileşiyor. Daha iyisi çıkınca yalnız beyin değişir; notlarınız ve alışkanlıklarınız yerinde kalır.
- **Veri birikir:** Kendi modelinizi geliştirmek istediğinizde (EgemenAI hedefiniz) en değerli malzeme bu biriken notlar ve konuşmalar olur.

**Önerim: karma kullanım**
- **Günlük, basit ve özel işler** → kendi modeliniz. Ücretsiz, gizli.
- **Önemli karar, derin araştırma, akıl danışma** → panelden tek dokunuşla Claude / ChatGPT / Gemini.
- **Önemli konularda** iki modele birden sorup karşılaştırırsınız; panel bunu yan yana gösterir.

Böylece hem bağımsız kalırsınız hem de gerektiğinde en iyi kaliteyi alırsınız.

---

## 9. Ek (13:12): Asıl amaç — her şeyi unutmayan «Proje Merkezi»

**Anladığım:** Bir proje üzerinde etraflıca düşünmek istiyorsunuz. O projenin bütün notları, sayfaları ve konuşmaları tek yerde kalsın. Başka yapay zekâlar bir gün sonra önceki konuşmayı unutuyor, bazen «sayfanın tamamına ulaşamıyorum» diyor. Sizin düzeninizde hiçbir şey kaybolmasın, her şeye ulaşılsın. Bütün projeleriniz aynı yerde olsun.

**Görüşüm:** Bu çok doğru bir hedef. En mantıklı düzen şu:

**1. Hafıza modelde değil, sizin Proje Merkezinizde olur**
- Sunucu'da projeler olur. Her projenin içinde:
  - notlarınız,
  - kaydettiğiniz sayfaların **tam metni** (yalnız adres değil; sayfa sonra değişse ya da silinse de sizde kalır),
  - dosyalar,
  - bütün konuşmalar,
  - alınan kararlar,
  - kendiliğinden güncellenen bir **«proje özeti»**.
- Hiçbir şey silinmez; siz silmedikçe yıllarca durur.

**2. Hangi modeli çağırırsanız çağırın, projeyi «hatırlar»**
- Soru sorduğunuzda program önce o projenin içinde arar, ilgili notları ve sayfaları bulur.
- Sonra bunları sorunuzla birlikte seçtiğiniz modele verir: kendi modeliniz, Claude, Gemini ya da ChatGPT.
- Böylece en güçlü modelin kalitesini de, sizin kalıcı hafızanızı da birlikte alırsınız. Model unutsa bile proje unutmaz.

**3. Bilmeniz gereken sınır**
- Her model bir seferde belli miktarda yazı okuyabilir. Proje çok büyüyünce program her seferinde hepsini değil, **soruyla ilgili kısımları** ve proje özetini verir.
- Bu yöntem doğru çalışır. Ama «bütün projeyi baştan sona aynı anda düşün» gibi isteklerde özetler üzerinden gider.

**4. Bağımsızlık**
- Projeleriniz hiçbir şirketin hesabında değil, sizin Sunucu'nuzda durur. İstediğiniz an Markdown olarak indirip başka bir yapay zekâya ya da mühendise verebilirsiniz.

**Sonuç:** Asıl değerli olan Proje Merkezi'dir. Model değiştirilebilir bir parçadır. Bu yüzden önce Proje Merkezi + tarayıcı paneli + «Kaydet» kurulmalı. Model bağlantıları (kendi modeliniz ve bulut modelleri) bunun üstüne takılır.

**Ek soru 7: İlk projeleriniz ne olsun?**
Örnek: «Kurabiye makinesi», «Güneş sistemi», «EgemenAI». Birkaç ad yazarsanız Proje Merkezi bunlarla hazır gelir.

---

## 10. Ek (13:23): Bütün projeyi tek Markdown dosyası olarak versek, model hepsini okur mu?

**Kısa yanıt:** Dosya modelin sınırına sığıyorsa hepsini okur. Sığmıyorsa okuyamaz. Sınır her modelde vardır.

**1. Her modelin bir okuma sınırı var**
- Bir model bir seferde belli miktarda yazı okuyabilir.
- Büyük bulut modellerinde bu sınır geniştir (kalın birkaç kitap düzeyinde; bazılarında daha da fazla).
- Asıl bilgisayardaki kendi modelinizde sınır çok daha dardır (birkaç uzun belge düzeyinde). Ekran kartının belleği buna izin vermez.
- Kesin rakamlar modelden modele değişir. Başlarken güncel değerleri bakıp yazarım.

**2. Sınırı aşarsa ne olur?**
- Model ya dosyayı hiç kabul etmez ya da bir kısmını okuyup gerisini atlar.
- Bazı uygulamalar dosyanın tamamını değil, yalnız soruyla ilgili parçalarını arayıp okur. Bu, «sayfanın tamamına ulaşamıyorum» dediğiniz durumdur.

**3. Sığsa bile iki gerçek sorun var**
- **Dikkat:** Çok uzun yazıda model başı ve sonu iyi okur, ortadaki ayrıntıları kaçırabilir.
- **Ücret ve hız:** Bulut modellerinde okunan her kelime ücretlidir. Her soruda bütün projeyi göndermek hem pahalı hem yavaştır.

**4. Önerdiğim düzen: üç seçenek, ekranda tek dokunuş**
- **Olağan (önerim):** Proje özeti + soruyla ilgili notlar gönderilir. Hızlı, ucuz ve çoğu soruda yeterli.
- **«📦 Projenin tamamını gönder»:** Proje seçili modelin sınırına sığıyorsa her şey gönderilir. Panel önce boyutu ve yaklaşık ücreti gösterir, iki dokunuşla onaylarsınız. Sığmıyorsa açıkça yazar: «Bu proje Claude'a sığar, kendi modelinize sığmaz».
- **«⬇ Proje paketini indir»:** Projenin tamamı tek Markdown dosyası olarak iner. İstediğiniz yapay zekâya ya da mühendise elle verebilirsiniz.

Böylece küçük projelerde model her şeyi okur; büyük projelerde de ne gönderildiği ve neyin okunmadığı hep açıkça görünür.

---

## 11. Ek (13:25): Chrome'daki Gemini'yi mi kullansam?

**Chrome'daki Gemini'nin yapabildikleri (Google'ın kendi duyurularından):**
- Gemini 3 tabanlı; yan panelde hep açık kalıyor.
- Açık sekmelerdeki içeriği özetliyor ve karşılaştırıyor.
- Önceki konuşmaları hatırlıyor.
- Gemini Live ile sesli konuşuluyor.
- Gmail, Takvim gibi Google uygulamalarına bağlanıyor.
- «Otomatik gezinme» ile bazı işleri sizin yerinize yapıyor.

**Sizin hedefinize göre artısı ve eksisi**
- **Artı:** Hazır, güçlü, bugün kullanılabilir. Sesli konuşma da iyi.
- **Eksi 1:** Notlarınız ve hafızası Google hesabında durur, sizin Sunucu'nuzda değil. İstediğiniz an tamamını alıp başka yere taşımak zordur.
- **Eksi 2:** Yalnız Gemini'dir. Aynı panelden Claude'u, ChatGPT'yi ya da kendi modelinizi çağıramazsınız.
- **Eksi 3:** Okuduğu her sayfa Google'a gider.

**Önerim: ikisini birlikte kullanın, birbirini tamamlar**
- **Şimdiden:** Chrome'daki Gemini'yi hemen kullanmaya başlayın. Hiçbir şey kurmaya gerek yok.
- **Bizim kuracağımız ilk adım küçülür:** Proje Merkezi + Chrome'a küçük bir **«📌 Projeye kaydet»** düğmesi.
  - Gemini'nin cevabını, sayfayı ya da kendi notunuzu tek dokunuşla Sunucu'daki projenize kaydeder.
  - Böylece Gemini'yi kullanırken bile kalıcı hafıza sizde kalır.
- **Sonraki adım (isterseniz):** Çok modelli kendi panelimiz (Claude / ChatGPT / kendi modeliniz). Gemini'nin yetmediği yerde devreye girer.

Bu yol hem daha hızlı sonuç verir hem de Gemini'ye bağımlı kalmazsınız.

---

## 12. Ek (13:29): Somut olarak neye başlanacak, size ne faydası olacak?

**«Başla» derseniz yapacağım iş (1. adım): Proje Merkezi + «📌 Projeye kaydet» düğmesi**

**Elinize geçecekler**
1. **Depo'da yeni «📁 Projeler» sayfası (telefondan ve bilgisayardan)**
   - Proje açarsınız, ör. «Kurabiye makinesi».
   - İçinde notlar, kaydettiğiniz sayfaların tam metni, dosyalar ve resimler olur.
   - En üstte proje arama kutusu bulunur.
2. **Chrome'a (bilgisayar / tablet) «📌 Projeye kaydet» düğmesi**
   - Hangi sayfadaysanız tek dokunuş: proje seçilir → sayfa adresi, başlığı, tam metni ve seçtiğiniz kısım projeye gider.
   - Altına kendi notunuzu yazarsınız.
   - Chrome'daki Gemini'nin cevabını kopyalayıp aynı düğmeyle projeye kaydedersiniz.
3. **Telefonda «Paylaş → Bilgin Depo»**
   - Herhangi bir tarayıcıda «Paylaş»a basınca sayfa projenize gider.
4. **«⬇ Projeyi indir»**
   - Projenin tamamı tek Markdown dosyası olarak iner. Gemini'ye, Claude'a, ChatGPT'ye ya da mühendise verirsiniz; hepsi aynı bilgiyle başlar.
5. **Silme ve düzeltme**
   - Notu düzenle / sil (iki dokunuşla onay).
   - Sildiğiniz not 30 gün «Çöp kutusu»nda kalır, geri alınabilir.

**Size faydası**
- Bir projeyle ilgili her şey tek yerde durur, kaybolmaz, unutulmaz.
- Sayfa sonradan silinse bile metni sizde kalır.
- Hangi yapay zekâyı kullanırsanız kullanın, projenizi tek dosyayla ona «hatırlatırsınız».
- Hiçbir şirkete bağlı kalmazsınız; her şey Sunucu'nuzda durur.

**Bu adımda OLMAYACAKLAR (sonraki adımlar)**
- Yapay zekânın paneldeki notlarınızı kendisinin okuyup cevap vermesi.
- Claude / ChatGPT / kendi modelinizin panelden çağrılması.
- Sesli komut.

**Süre**
- Kodlama ~3 saat, test ~40 dk.
- Depo güncellemesi ve Chrome düğmesi olarak teslim edilir. Kurulum adımlarını tek tek yazarım.

---

## 13. Ek (13:42): Hazır eklenti — sayfada seçtiğim yerleri resimleriyle indirmek

**Soru:** Sayfada seçtiğim bölümleri resimleriyle birlikte birkaç dokunuşla indirmek istiyorum. Hazır bir eklenti varsa bana yeter.

**Yanıt: var, hazır ve ücretsiz.** Chrome için üç seçenek:

**1. MarkDownload – Markdown Web Clipper (önerim: hemen kullanmak için)**
- Ücretsiz, açık kaynak; çok kullanılıyor.
- Sayfanın tamamını ya da yalnız seçtiğiniz yazıyı Markdown dosyası olarak indirir.
- Ayarlardan «resimleri de indir» açılınca resimler dosyanın yanına iner.
- Sağ tıkla seçili kısmı, resmi ya da bağlantıyı ayrıca indirebilirsiniz.
- Not: Son güncellemesi biraz eski (2024); her sitede kusursuz çalışmayabilir.

**2. Html2Markdown Saver**
- Sayfada bir bölüme tıklarsınız; o bölüm Markdown olarak, resimleri de dosya olarak iner.
- «Seçtiğim yerleri resmiyle indir» isteğinize en doğrudan uyan araç. Ama daha az bilinen bir eklenti.

**3. Obsidian Web Clipper (uzun vadede düzenli arşiv için)**
- Obsidian'ın resmî ve ücretsiz eklentisi.
- Sayfada yazıları, resimleri ve bölümleri işaretleyip seçersiniz; bilgisayardaki not klasörünüze (Obsidian) kaydeder.
- Obsidian programının kurulu olması gerekir.
- Resimler şimdilik internetteki adresleriyle bağlanır, dosya olarak inmez.

**Önerim**
- **Bugün:** MarkDownload'ı kurup deneyin. İndirdiğiniz .md dosyaları istediğiniz klasörde durur; istediğiniz yapay zekâya verirsiniz.
- **Daha sonra (isterseniz):** Proje Merkezi kurulunca bu dosyaları proje proje toplarız.
- **Güvenlik:** Eklentiler sayfaları okuma izni ister. Yalnız tanınmış eklentileri kurun; listede adı geçenler bunlardır.

---

## 14. Ek (13:46): Telefonda, Firefox tabanlı «kendi tarayıcımız»

**Anladığım:**
- Bu işi telefonda (Android) yapacaksınız, bilgisayarda değil.
- Firefox'u seviyorsunuz; altyapı Firefox ya da Chrome olabilir.
- Google'da arayıp gezeceksiniz; sınıra takılmadan.
- Sayfada istediğiniz yerleri (resimleriyle) seçecek, notlarınıza aktaracaksınız. Yapay zekâ gerekmeden.
- İsterseniz Markdown dosyası olarak indirip istediğiniz yapay zekâya göndereceksiniz.
- Bunu Depo'nun bir parçası gibi kullanmak istiyorsunuz.

**Görüşüm: sıfırdan tarayıcı yazmak yerine Firefox'un üstüne kendi eklentimizi yapalım.**

**Neden sıfırdan tarayıcı değil?**
- Tarayıcı, güvenlik açıkları yüzünden sürekli güncellenmesi gereken çok büyük bir programdır.
- Kendi yazdığımız bir tarayıcı birkaç ay içinde güvensiz kalır.
- Firefox bunu sizin yerinize her hafta yapar.

**Firefox ne sağlar?**
- Android'deki Firefox eklenti kabul eder; Chrome etmez.
- Sayfaları Firefox açar ve güvenliğini Firefox sağlar. Biz yalnız «seç, kaydet, indir» kısmını ekleriz.
- Sonuç sizin için «kendi tarayıcınız» gibi çalışır: altında Firefox, üstünde sizin düğmeleriniz.

### 0. adım — bugün, bir şey yapmadan deneyebilirsiniz
- Telefonda Firefox → menü → Eklentiler → **MarkDownload** kurun.
- Sayfada yazıyı seçip eklentiye dokunun; .md dosyası iner.
- Kusuru: telefonda seçim zahmetli; resimler ve proje düzeni zayıf.

### 1. adım — kendi eklentimiz: «Bilgin Kaydet» (Firefox / Android)

**Kullanım:**
1. Firefox'ta istediğiniz sayfadasınız (Google'dan aradınız, girdiniz).
2. Menüden **«✂ Seç»**. Sayfadaki paragraflar ve resimler kutu kutu belirginleşir.
3. İstediğiniz kutulara dokunursunuz (yeşil olur); yanlışsa tekrar dokunup çıkarırsınız.
4. Alttan açılan şeritte:
   - **«📁 Projeye kaydet»:** Proje seçilir, isterseniz not yazarsınız. Seçtikleriniz resimleriyle Depo'daki projenize gider.
   - **«⬇ MD indir»:** Seçtikleriniz telefona .md dosyası olarak iner (resimler dosyanın içine gömülü ya da yanında).
   - **«📄 Sayfanın tamamı»:** Tek dokunuşla bütün sayfa.
5. Silme ve vazgeçme iki dokunuşla onaylanır.

**Depo tarafı:**
- Depo'da **«📁 Projeler»** sayfası olur.
- Projeler, içindeki notlar, resimler ve sayfa metinleri burada görünür. Telefondan ve bilgisayardan girilir.
- **«⬇ Projeyi indir (MD)»:** Bütün proje tek dosya olarak iner, istediğiniz yapay zekâya gönderirsiniz.
- Depo'dan tek dokunuşla Firefox'u açan «🌐 Tarayıcı» kısayolu da olur.

**Bilmeniz gereken:**
- Kendi eklentimizi telefondaki Firefox'a kurmak için Mozilla'nın imzası gerekir. Eklentiyi Mozilla'ya «gizli (herkese açık değil)» olarak gönderip imzalatırım. Sonra tek dosyayla kurarsınız. Mağazada herkese görünmez.
- Bazı sitelerde (girişli sayfalar, özel uygulama gibi sayfalar) seçim kutuları kusurlu olabilir. O zaman «📄 Sayfanın tamamı» kullanılır.
- Yapay zekâ bu adımda yok; isterseniz sonra eklenir.

**Süre (tahmin):**
- Kodlama ~3–4 saat, test ~45 dk.
- Mozilla imzası ayrıca (genelde kısa sürer; gecikirse söylerim).

**Ek (13:46):** «Bazen yalnız adresi (URL) kaydederim. Amacım projeme parça parça bilgi biriktirmek; araştırmayı kendim yapacağım.»
- Şeride bir düğme daha eklenir: **«🔗 Yalnız adresi kaydet»**. Sayfanın adresi, başlığı ve tarihi projeye girer; isterseniz altına bir satır not yazarsınız.
- Projede her kayıt türüyle görünür: 🔗 adres · ✂ seçilen kısım · 📄 tam sayfa · 📝 kendi notunuz.
- Hepsi «⬇ Projeyi indir (MD)» dosyasına girer.

---

## 15. Ek (13:47): Esnek ve faydalı olsun diye önerilerim

Siz «yalnız söylediklerime göre değil, faydalı olacak şekilde sen de düşün» dediniz. İşe yarayacağını düşündüğüm eklemeler aşağıda. Her biri ayrı ayrı açılıp kapatılabilir (gizle / göster). İstemediklerinizi söyleyin, çıkarırım.

1. **📥 Gelen kutusu:** Acelen varsa proje seçmeden «Kaydet». Kayıt gelen kutusuna düşer; sonra tek dokunuşla projeye taşırsınız. Gezerken akış bozulmaz.
2. **🏷 Etiket ve ⭐ önemli işareti:** «fiyat», «tedarikçi», «teknik» gibi etiketler. Projede «yalnız ⭐ olanlar» ya da «yalnız fiyat» diye süzersiniz.
3. **🗄 Sayfa kopyası:** Kaydettiğiniz sayfanın o anki metni (ve isterseniz ekran görüntüsü) saklanır. Sayfa sonra değişse ya da silinse de elinizde kalır.
4. **⚠ Tekrar uyarısı:** Aynı adresi o projeye daha önce kaydettiyseniz «bu sayfa zaten kayıtlı (12.12)» der; çift kayıt olmaz.
5. **🎤 Sesli not:** Kaydın altına konuşarak kısa not. Depo'daki sesle not düzeni kullanılır.
6. **📚 Otomatik kaynakça:** Projedeki bütün adresler başlık ve tarihleriyle tek listede toplanır, MD dosyasının sonuna eklenir.
7. **🤖 Yapay zekâya hazır dosya:** «⬇ Projeyi indir» dosyasının başına proje adı, amacınız ve sizin sorularınız için boş bir bölüm konur. Gemini'ye / Claude'a verdiğinizde ne istediğinizi baştan anlar.
8. **📶 İnternetsiz kayıt:** İnternet yokken kaydettikleriniz telefonda bekler, bağlantı gelince Depo'ya gider; hiçbiri kaybolmaz.

Önerim: ilk sürümde 1, 3, 4, 6, 7 ve 8 olsun. 2 (etiket) ve 5 (ses) ikinci adımda gelsin.

---

## 16. Ek (13:56): Son karar — «Notlarıma kaydet» (proje yok)

**Sizin kararınız:**
- «Proje» kaldırıldı. Her şey **not** olarak geçer.
- Sayfanın yalnız istediğiniz kısmını alabilmelisiniz.
- Hangi nota kaydedeceğinizi seçersiniz; notun adı ekranda görünür.
- Bir not seçince sonraki kayıtlar hep aynı nota, sırayla gider. Değiştirene kadar hep o not.
- İsterseniz MD olarak indirirsiniz.
- Firefox eklentisi olarak yapılacak, Android'de çalışacak.

**Telefonda nasıl görünecek:**
- Firefox'ta her sayfanın köşesinde küçük bir **📝** düğmesi olur (gizlenebilir).
- 📝'ye dokununca alttan sade bir şerit açılır:
  - Üstte: **«Not: Güneş sistemi ✎»** — kaydın gideceği not. ✎ ile başka not seçilir ya da yeni not açılır.
  - **«✂ Bir kısmını seç»:** Paragraflar ve resimler kutu kutu belirir. İstediklerinize dokunursunuz (yeşil olur), sonra «Nota kaydet». Ayrıca parmakla yazıyı seçip 📝'ye dokunmak da olur.
  - **«🔗 Yalnız adresi kaydet»**
  - **«📄 Sayfanın tamamını kaydet»**
  - **«⬇ MD indir»:** Seçtiğiniz kısım ya da notun tamamı telefona dosya olarak iner.
- Her kayıttan sonra kısa bir «✓ Güneş sistemi notuna eklendi» yazısı çıkar.

**Notun içi (Depo'da «📝 Notlarım»):**
- Kayıtlar eklendiği sırayla, numaralı olarak alt alta durur. Her kaydın altında tarih, saat ve sayfanın adresi yazar.
- Kaydın altına kendi yorumunuzu yazabilirsiniz.
- Bir kaydı silme ve yerini değiştirme iki dokunuşla onaylanır.
- **«⬇ Notu MD indir»:** Not tek dosya olarak iner. Yapay zekâya bunu gönderirsiniz.

**Firefox'u ana ekrana ekleme — evet, olur:**
- Firefox zaten telefonda bir uygulama olarak ana ekranda durur.
- Depo'daki «Notlarım» sayfasını da Firefox'ta açıp menü (⋮) → **«Ana ekrana ekle»** ile ayrı bir simge yapabilirsiniz.
- Böylece ana ekranda iki simge olur: 🦊 Firefox (gezmek için) ve 📝 Notlarım (okumak, düzenlemek için).

**Teknik not:**
- Android'deki Firefox, sayfaya basılı tutunca çıkan menüye eklenti düğmesi koymaya izin vermiyor. Bu yüzden kayıt düğmesi sayfanın köşesindeki 📝 olacak.

**Durum:** Başlanmadı. Önce sizin aktaracağınız Korgun Ekmek konularını dinleyeceğim.
