# Tarayıcıda kendi yapay zekânız: plan ve sorular

19.12.2026 · 12:15

**Henüz hiçbir şey kurulmadı.** Siz «başla» deyince başlarım.

## 1. Ne istediğinizi böyle anladım (11:53 – 11:58)

- İnternette gezerken kendi yapay zekânız yanınızda olsun.
- **«Bunu kaydet», «notlarıma al»** deyince sayfa ya da seçtiğiniz kısım notlarınıza gitsin.
- **«Bu nasıl?», «şunu araştır»** deyince size doğrudan cevap versin.
- Hem yazarak hem konuşarak kullanın; siz gezerken birlikte ilerleyin.
- Örnek aldığınız şey Opera Neon gibi «yapay zekâlı tarayıcı» düzeni. (Mesajınızda «Neon Yüksek» yazıyordu; Opera Neon'u kastettiğinizi düşündüm. Yanlışsa düzeltin.)
- Sorunuz: şu anki Sunucu bu iş için yeterli mi?

## 2. Kısa cevap

Evet, mümkün. İş iki parçadır:

**1) Panel, notlar, arama — hafif iş**
- Tarayıcının yanında açılan bir yan panel olur.
- Bir «Kaydet» düğmesi ve sesli komut olur.
- Notlarınız saklanır; internet araması SearXNG ile yapılır (zaten kurmuştuk).
- **Bunun için Sunucu yeter.** Sunucu 7/24 açık olduğu için en doğru yer de orası.

**2) Beyin (yapay zekâ modeli) — ağır iş**
- Sayfayı okuyup yorumlayan, araştırıp özetleyen model güçlü ekran kartı ister.
- **Sunucu laptop bunun için yetmez.** Laptopta ancak küçük bir model çalışır; o da yavaş ve zayıf cevap verir.
- Uygun makine Asıl bilgisayar (RTX 4090).

Sunucu'nun bellek ve ekran kartı bilgisini «başla» deyince ilk iş olarak ölçeceğim ve kesin rakamla yazacağım.

## 3. Önerdiğim düzen

```
Tarayıcı (telefon / tablet / bilgisayar)
   └─ yan panel: konuş · yaz · «Kaydet» · «Araştır»
            │
            ▼
Sunucu (7/24 açık)
   · notlarınız (Depo'nun içinde, kendi klasörünüz)
   · arama (SearXNG, bağımsız)
   · yönetici: soruyu beyne iletir
            │
            ▼
Beyin
   · Asıl bilgisayar açıksa → oradaki büyük model (EgemenAI)
   · kapalıysa → sizin seçtiğiniz yedek (aşağıda 2. soru)
```

**Gezerken şöyle olur:**
1. Bir sayfadasınız. Paneldeki **«📌 Kaydet»**e dokunursunuz ya da «bunu kaydet» dersiniz. Sayfanın adresi, başlığı, seçtiğiniz yazı ve sizin notunuz kaydedilir.
2. **«Bu sayfa ne anlatıyor?»** dersiniz. Beyin sayfayı okur, özetler.
3. **«Bununla ilgili araştır»** dersiniz. Birkaç kaynağa bakar, kaynaklarıyla cevap verir.
4. **«Notlarımda … neydi?»** dersiniz. Notlarınızdan bulur.

## 4. Dürüst uyarılar

- **Cevap kalitesi beyne bağlıdır.** Yerel model bugün Claude ya da Opera Neon'un kullandığı büyük modeller kadar iyi değildir. İyi olur, ama «aynısı» olmaz. Bunu baştan söylüyorum ki hayal kırıklığı olmasın.
- **Asıl bilgisayar 7/24 açık değil.** Kapalıyken büyük model yoktur. Bu yüzden yedek seçim gerekir (2. soru).
- **Sesli konuşma:** Önceki denemelerde Türkçe ses tanıma yavaştı ve yanlış tanıyordu. Bu iş için ses tanıma ekran kartında çalışırsa iyi olur. Sunucu'da yavaş olur.
- **Telefonda tarayıcı eklentisi:** Android'de Chrome eklenti kabul etmez. Telefonda ya Firefox kullanılır ya da panel ayrı bir sayfa (Depo'nun içinde) olur. Bilgisayarda Chrome / Brave / Edge'e eklenti olarak kurulur.

## 5. Sorularım

Kısa yanıt yeterli, örneğin «1-A, 2-B, …».

**1. Nerede kullanacaksınız?**
- **A:** Çoğunlukla telefonda (Android).
- **B:** Çoğunlukla bilgisayar / tablette.
- **C:** İkisinde de.

**2. Asıl bilgisayar kapalıyken beyin ne olsun?**
- **A:** Sunucu'daki küçük model. Ücretsiz ve tamamen sizin; ama yavaş ve zayıf.
- **B:** Ücretli bulut yapay zekâsı (ör. Claude), yalnız o sırada. Kaliteli; ama sorular dışarı gider ve ücretlidir.
- **C:** Hiçbiri. Asıl bilgisayar kapalıyken yalnız «Kaydet» ve arama çalışsın, soruları sonra cevaplasın.

**3. Notlarınız nerede dursun?**
- **A (önerim):** Depo'nun içinde, «Notlar» bölümü. Telefondan da görürsünüz.
- **B:** Asıl bilgisayardaki EgemenAI'nin içinde.

**4. Hangi tarayıcıyı kullanıyorsunuz?**
Chrome, Brave, Firefox, Opera ya da başka. Telefonda ve bilgisayarda ayrı ayrı yazın.

**5. Sesli konuşma ilk sürümde olsun mu?**
- **A:** İlk sürümde yalnız yazı ve düğmeler; ses ikinci adımda.
- **B:** Ses baştan olsun.

## 6. Tahmini süre

- **Ölçüm:** Sunucu'nun bellek ve ekran kartı bilgisi — 10 dk.
- **Kodlama ve testler:** Sorulara göre değişir. Yanıtlardan sonra kesin süreyi yazarım.

---

## Tamamlananlar

- İstek anlaşıldı, düzen önerildi.

## Açık kalanlar

- 5 soru.
- Sunucu'nun donanım ölçümü.

## Benden beklenen karar

- 5. bölümdeki soruları yanıtlayın, sonra «başla» deyin.
