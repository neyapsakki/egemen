# Depo'da «her işe en iyi model» düzeni: fikir ve durum (20.12.2026)

Henüz hiçbir şey kurulmadı. Bu dosya fikir ve yol planı.

---

## 1. Önce sorunuzun cevabı: «İnternette gezip sayfayı nota taşıma» ne oldu?

**Tasarlandı ama yapılmadı.** Sözde kalmadı, ama kodlanmadı da.

- **19.12, 13:56'da son kararı siz verdiniz.** Ayrıntılar BILGIN-ASISTAN-TASARIM_19-12_1305.md dosyasının 16. bölümünde.
  - Adı «Bilgin Kaydet». Android'deki Firefox'a eklenti olacak.
  - Her sayfanın köşesinde küçük bir 📝 düğmesi olacak.
  - Sayfanın istediğiniz kısmını, yalnız adresini ya da tamamını seçtiğiniz nota sırayla ekleyecek.
  - «MD indir» olacak.
  - «Proje» kavramı olmayacak, her şey not olacak.
- **Sonra neden durdu?** Aynı gün Korgun işleri öne geçti (78.2 → 78.6). Her raporun «Açık kalanlar» bölümüne «Bilgin Kaydet «başla» bekliyor» diye yazdım.
- **Bilmeniz gereken tek engel:** Android'deki Firefox, eklentinin Mozilla tarafından imzalanmasını istiyor.
  - Bunun için ücretsiz bir Mozilla geliştirici hesabı gerekiyor. Hesabı siz açarsınız; ben hesap açamam.
  - Eklenti «gizli» gönderilir, mağazada kimse görmez.

---

## 2. Fikriniz doğru mu? «Her işe, o işte başarılı model»

**Evet, doğru bir fikir. Dünyada da böyle kuruluyor.** Buna «yönlendirici» (router) deniyor:
- Kod işi gelince kodda iyi model çalışır.
- PDF taramak için belge okumada iyi model çalışır.
- Ses için Whisper çalışır (zaten kullanıyorsunuz).
- Notlarda arama için küçük bir «arama modeli» çalışır.

### Ama dürüstçe 3 önemli nokta var

**a) Skill ile model aynı şey değil, ikisini birleştirmek gerekiyor.**
- Skill = **talimat**: «bu iş şöyle yapılır».
- Model = **beyin**.
- En iyi sonucu **ikisi birlikte** veriyor. Aynı modele iyi bir talimat vermek, çoğu zaman modeli değiştirmekten daha çok işe yarıyor.
- O yüzden Depo'da her iş bir **«Yetenek»** olmalı: hangi model + hangi talimat + hangi araçlar.
  - Örnek: «Kod yaz» = kod modeli + sizin kod kurallarınız + dosya okuma aracı.

**b) Ekran kartı aynı anda tek büyük model taşır.**
- Asıl bilgisayardaki RTX 4090'da 24 GB bellek var. Orta boy tek bir model sığar.
- Model değiştirmek, yeni modelin yüklenmesi için birkaç saniye ile yarım dakika arası bekletir.
- Bu yüzden düzen şöyle olur:
  - bir **genel model** hep yüklü durur;
  - **küçük uzman modeller** (arama, belge okuma) yanında durur;
  - ağır uzman ancak gerektiğinde yüklenir.

**c) Yerel modeller hâlâ büyük bulut modellerinin gerisinde.**
- Günlük işlerde (soru, özet, notlarda arama, PDF'ten bilgi bulma) yerel model yeter. Üstelik bu işlerde verileriniz evden çıkmaz.
- Büyük kod işleri ya da proje kararları gibi ağır işlerde, istediğiniz anda tek dokunuşla Claude / Gemini / ChatGPT çağrılabilmeli. Bunu 19.12'de siz de istemiştiniz.
- Bulut modelleri kullandıkça ücretli. Anahtarlarını Sunucu ayarlarına siz yapıştırırsınız; ben görmem.

---

## 3. Nasıl kurulur? (Depo merkezde)

```
Telefon (Depo)
  Not yazarken «Sor» paneli · Bilgin Kaydet
        │
        ▼
Sunucu (laptop, 7/24) — santral
  Depo, notlar, dosyalar
  Yönlendirici: «bu iş hangi yeteneğe gider?»
  Notlarda arama dizini
        │
        ├──► Asıl bilgisayar (RTX 4090)
        │    ağır işte uyanır (Wake-on-LAN),
        │    iş bitince boşta kalır
        │    genel model + uzman modeller
        │
        └──► Bulut (isteğe bağlı)
             Claude / Gemini / ChatGPT
```

- **Sunucu** yalnız yönetir. Ekran kartı zayıf (GTX 1060); büyük modeller orada çalışmaz.
- **Asıl bilgisayar** ağır işi yapar. 7/24 açık kalmasını istemiyorsunuz, o yüzden iş gelince uyandırılır.
- **Asıl bilgisayar kapalıysa ya da açılmıyorsa** iki seçenek var: bulut modeli ya da «Asıl bilgisayar uyanıyor, 1 dk» uyarısı.
- EgemenAI için Asıl bilgisayarda kurulan model sunucusu bu düzenin **motoru** olur. Ayrı bir kokpit yerine **yüz Depo olur**. Böylece emek boşa gitmez.

### Depo'da nasıl görünür?
- **Not yazarken soru:** Not ekranında «✦ Sor» düğmesi olur. Örnekler:
  - «Bu notu özetle.»
  - «Geçen hafta un fiyatları için ne yazmıştım?» Model notlarınızda arar, cevapla birlikte hangi nottan bulduğunu da gösterir.
- **Yaptırma:** «Bu PDF'teki toplamları nota yaz», «Yarın 9'da bana hatırlat», «Şu notları birleştir».
  - Nota yazma, silme ve taşıma gibi **her değişiklik iki dokunuşla onaylanır**; irsaliyedeki «emin misiniz?» düzeni.
  - Model yapmadığı işe «yaptım» diyemez: her işten sonra sonuç kontrol edilip gösterilir.
- **Proje yönetimi:** Projeniz bir not. Model o notu okuyup şunları çıkarır: «yapılacaklar», «kararlar», «açık sorular». «Notu MD indir» ile istediğiniz yapay zekâya verirsiniz.
- **Model seçimi:** Varsayılan «Otomatik». İsterseniz elle seçersiniz: Kendi / Claude / Gemini / ChatGPT.

### Örnek yetenekler (ilk liste)
1. **Sor / Özetle:** genel model + notlarda arama.
2. **PDF'te bul:** belge okuma (taranmış PDF'ler dahil) + genel model.
3. **Kod yaz:** kodda güçlü yerel model; ağır işte Claude.
4. **Araştır:** internette arama (EgemenAI için planlanan SearXNG) + genel model.
5. **Sesle not:** Whisper (zaten var).
6. **Çevir / düzelt:** genel model.

Model adları çok hızlı değişiyor. Başlarken o günün en iyi seçeneklerine bakıp listeyi size sunarım. Asıl bilgisayarda yalnız gerçekten kullanılanlar iner, gereksiz indirme olmaz.

### Hangi modelin hangi işte iyi olduğunu nasıl bileceğiz?
- İnternetteki sıralamalar genel fikir verir. Ama sizin işinize uygunluğu **sizin örneklerinizle** ölçülmeli.
- Örnek: 20 gerçek soru ve 10 gerçek PDF'ten küçük bir sınav. Her modelin karnesi çıkar ve yönlendirici ona göre seçer.
- Bu, EgemenAI'deki «deney beyni» fikrinin sade ve uygulanabilir hâli.

---

## 4. Önerdiğim sıra (her biri ayrı «başla» ile)
1. **Depo görünümü:** az önceki örnek ekranlar.
2. **Bilgin Kaydet:** sayfadan nota aktarma (Firefox / Android).
3. **«Sor» paneli:** notlarda arama + tek genel model + bulut seçeneği.
4. **Yetenekler:** PDF'te bul, Kod yaz, Araştır.
5. **Yaptırma:** araçlar, iki dokunuşla onay.
6. **Otomatik yönlendirme + karne.**

1 ve 2 Asıl bilgisayara bağlı değil, hemen yapılabilir. 3 ve sonrası için Asıl bilgisayarın çalışır olması gerekiyor.

---

## Sorularım
1. **Asıl bilgisayar (frknb) şu an açılıyor mu?** 14.12'de 10 TB disk sökülünce Windows açılmıyordu ve flaş bellekle onarım bekliyordu. Model işleri buna bağlı.
2. **Bulut modelleri** (Claude / Gemini / ChatGPT) Depo'ya bağlansın mı? Kullandıkça ücretli. Yoksa yalnız kendi modeliniz mi olsun?
3. **Sıra** yukarıdaki gibi mi olsun? Yoksa önce Bilgin Kaydet mi?
4. **Mozilla hesabı:** Bilgin Kaydet için ücretsiz Mozilla geliştirici hesabını açmaya razı mısınız? Adımları resimli anlatırım.

---

## Tamamlananlar
- Bilgin Kaydet'in durumu kontrol edildi: tasarımı 19.12'de bitti, kodlanmadı.
- «Her işe en iyi model» fikri için mimari ve yol planı hazırlandı.

## Açık kalanlar
- Bilgin Kaydet, Depo görünümü, Sor paneli: hepsi «başla» bekliyor.
- Asıl bilgisayarın açılış durumu bilinmiyor.

## Benden beklenen karar
- Yukarıdaki 4 sorunun cevabı.
- Hangi adım için «başla».
