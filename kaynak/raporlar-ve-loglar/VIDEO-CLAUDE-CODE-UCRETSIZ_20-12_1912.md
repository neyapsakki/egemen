# «Claude Code'u ücretsiz kullan» videosu: inceleme (20.12.2026)

Videonun 2 dk 23 sn'sinin tamamını izledim: sesi yazıya döktüm ve ekrandaki kareleri tek tek inceledim. Video TikTok'tan, @alikaptan hesabından.

![Videodan kareler 1](VIDEO-kareler-1_20-12_1912.jpg)
![Videodan kareler 2](VIDEO-kareler-2_20-12_1912.jpg)

## Videoda anlatılan
- Claude Code'un normalde aylık 20 dolar olduğu, ama GitHub'daki açık kaynaklı bir «yönlendirici» ile ücretsiz kullanılabileceği.
- Bu araç Claude Code'a «Claude ile konuşuyorum» sandırıyor. Arka planda ise başka bir yapay zekâ çalışıyor: DeepSeek, Kimi, GLM.
- Ücretsiz anahtar NVIDIA ya da OpenRouter'dan alınıyor.
- Güçlü bir bilgisayar varsa Ollama ile model internetsiz, bilgisayarın içinde de çalışabiliyor.
- Ekrandaki komut «ccr code». Bu, «Claude Code Router» adlı aracın komutu.

## İşin aslı
1. **«Claude Code ücretsiz» sözü yanıltıcı.**
   - Ücretsiz olan yalnız Claude Code'un görünüşü, yani terminal ekranı.
   - İşi yapan beyin artık Claude değil; DeepSeek, Kimi ya da GLM gibi başka bir model.
   - Yani «Claude'u bedava kullanmak» değil, «Claude'un kabuğuyla başka bir yapay zekâ kullanmak».
2. **«%80–90 performans» bir tahmin.**
   - Videonun kendi ekranında küçük harfle «Seslendirmedeki tahmin. Modele ve göreve göre değişir» yazıyor.
   - Ücretsiz modeller özellikle uzun ve çok adımlı işlerde (test koşmak, dosya düzenlemek, kendini düzeltmek) belirgin şekilde zayıf kalabiliyor.
3. **Rakamlar tutarsız.**
   - Seste «72 binin üzerinde yıldız» deniyor, ekranda «9.233+» yazıyor.
4. **«Ücretsiz» de sınırlı.**
   - Videonun ekranında «uygun modellerde ve kota dahilinde» yazıyor.
   - Ücretsiz kotalar dolunca ya bekliyorsunuz ya da para yüklüyorsunuz.
5. **Kurulum sizin için uygun değil.**
   - Terminal, npm komutları ve anahtar ayarı gerekiyor. Her güncellemede bozulabiliyor.
   - Bunlar Claude'un resmî aracı değil, topluluk projesi. Anthropic desteklemiyor.

## Sizin için en önemli nokta: veri güvenliği
- Bu yolla kodunuz ve içindeki veriler (Korgun'un müşteri adları, VKN'ler, borçlar gibi) üçüncü bir şirketin sunucusuna gidiyor: DeepSeek, OpenRouter, NVIDIA.
- Ücretsiz hizmetlerin bir kısmı gönderilen veriyi kendi modelini eğitmek için kullanabiliyor.
- Araya bir de tanımadığınız bir yönlendirici programı giriyor.
- Korgun gibi müşteri verisi olan bir programda bu **riskli**.

## Ollama (bilgisayarın içinde çalışan model) kısmı
- Bu kısım mantıklı, çünkü veri dışarı çıkmıyor.
- Zaten sizin EgemenAI projeniz aynı fikir: Asıl bilgisayarda kendi yapay zekânız.
- Ama ev bilgisayarında çalışan modeller, Korgun gibi büyük bir programı test edip güvenle güncelleyecek seviyede değil.

## Sonuç
- **Korgun ve Depo için: kullanmayın.** Benim şu an yaptıklarım bu araçla olmaz: laptopa bağlanmak, testler, raporlar, hafıza, sizin kurallarınız.
- Sunucu'ya (laptop) hiç kurmayın. Korgun orada çalışıyor.
- Merak ederseniz yalnız Asıl bilgisayarda, gizli verisi olmayan basit denemeler için denenebilir. Gerek yok.
- Para tasarrufu istiyorsanız daha güvenli yol: küçük işleri Opus / Sonnet gibi modellerde, büyük işleri Fable'da yapmak.

---

## Tamamlananlar
- Video baştan sona incelendi (ses ve görüntü), iddialar kontrol edildi.

## Açık kalanlar
- Depo görünümünün güzelleştirilmesi: örnek ekranları hazırlıyorum (sıradaki iş).

## Benden beklenen karar
- Yok. Bu araç için bir şey kurmanıza gerek yok.
