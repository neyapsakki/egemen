# 3 · Karar kaydı — neyi, neden, neye dayanarak yaptık

**Son güncelleme:** 22.12.2026 · 03:20

## Bu belge nasıl okunmalı

- Her kararda şunlar yazılı:
  - **Kim karar verdi:** Furkan Bey mi, yoksa Claude mu önerdi ve Furkan Bey onayladı mı.
  - **Dayanak:** hangi kaynak, araştırma ya da ölçüm.
  - **Gerekçe:** neden bu yol seçildi.
  - **Seçenekler:** başka ne düşünüldü.
  - **Tartışmaya açık yanı:** belirsiz kalanlar, farklı düşünülebilecek noktalar.
  - **Sonuç / durum.**
- Buradaki gerekçeler **kesin doğru değildir.** O günkü bilgiye, araştırmalara ve Furkan Bey'in tercihlerine dayanır. Daha iyi bir yol bilen varsa kaynak gösterip önerebilir.
- «Claude» yazan yerlerde: **Fable** = değerlendirme ve inceleme yapan model; **Opus** = kodu yazan model. Furkan Bey'in çalışma düzeni: «Fable değerlendirir, Opus kodlar.»
- Kaynak dosyaların hepsi bu klasörde: `talimatlar/`, `arastirmalar/`, `incelemeler/`, `raporlar-ve-loglar/`.
- **Sınır:** Bu sohbet Kasım 2026 başından 22 Aralık 2026'ya kadar çok uzun sürdü (8.000'den fazla mesaj). Eski kısımlar sistem tarafından özetlendi. Bu kayıt; özetlerden, o dönemde yazılmış rapor ve loglardan ve Claude'un hafıza notlarından derlendi. Kelimesi kelimesine döküm değildir.

---

## Genel akış (şema)

```
EgemenAI (08–14.12, Asıl'da tek başına sistem)
   │  «kara kutu verim vermedi», «Asıl 7/24 açık kalmasın»
   ▼
Depo merkez + Asıl işçi fikri (14.12)  ──► 10 TB disk Sunucu'ya (13.12)
   │
   ▼
Hedefler yazıldı, Gemini araştırması (20.12)
   │
   ├─► yönetici + uzmanlar düzeni (20.12, sonra bırakıldı)
   ├─► API yok, danışma döngüsü (20.12)
   ▼
Kararlar: esnek gizlilik, Cloudflare, ayrı PostgreSQL, Egemen telefon (21.12 sabah)
   │
   ▼
Depo 2.0 + Egemen APK 1.0.3 (21.12 öğle)
   │  Gemini «atik» talimatı, «güvenliği boşver»
   ▼
Bilgin Ekip 2.0: tek ajan + test kapısı + merdiven (21.12 15:27)
   │  ChatGPT + Gemini derin araştırmaları
   ▼
Fable değerlendirmesi → Opus talimatı (21.12 19:13–19:36)
   │
   ▼
Bilgin Ekip 2.1 + Depo 2.0.2 (21.12 20:55)
   │
   ▼
Asıl açılış onarımı → EgemenAI kaldırıldı → Bilgin Ekip kuruluyor (21–22.12)
   │
   ▼
Egemen'e «telefonu kullanma + ekranı görme» kararı (22.12)
```

---

## K01 · Dört ana hedef
- **Tarih:** 20.12.2026 · **Kim:** Furkan Bey
- **Karar:** Düşünme ortağı, bağımsızlık, bilgisayara iş yaptırmak, kendi gelişen sistemi. Dördü eşit önemde.
- **Dayanak:** Furkan Bey'in sözleri. `raporlar-ve-loglar/HEDEFLER-VE-AMACLAR_20-12_2255.md`
- **Sonuç:** Bütün sonraki kararlar bu dört hedefe göre tartıldı.

## K02 · EgemenAI'nin yerine Depo merkezli düzen
- **Tarih:** 13–14.12.2026 · **Kim:** Furkan Bey
- **Karar:**
  - Asıl bilgisayar 7/24 açık kalmayacak, yalnız ağır işte çalışacak.
  - Yönetim ve direktifler 7/24 açık Sunucu'dan (Depo) gelecek.
- **Gerekçe (Furkan Bey'in sözleri):**
  - «Kara kutu verim vermedi.» Başka bir yapay zekâ, EgemenAI'nin Markdown dosyalarından güncelleme yöntemini anlayamadı.
  - Depo'yu beğeniyor; her şeyi telefondan tek yerden yönetmek istiyor.
- **Tartışmaya açık yanı:** EgemenAI'deki bazı fikirler (gece sınavı, deney beyni / uygulama beyni) bu düzende henüz yok. İleride geri alınabilir.

## K03 · Yerel model: Qwen4-35B-A3B tek RTX 4090'a sığar
- **Tarih:** 20.12.2026 · **Kim:** Claude önerdi, Furkan Bey kabul etti
- **Dayanak:**
  - Gemini'nin «Yerel Süper-Asistan» planı ve derin araştırması: `arastirmalar/Gemini-1-…`, `arastirmalar/Gemini-2-…html`
  - Claude'un incelemesi: `incelemeler/SUPER-ASISTAN-RAPORU-INCELEME_20-12_2125.md`
- **Gerekçe:**
  - Model tamamen ekran kartına sığıyor ve hızlı.
  - Topluluk ölçümlerine göre «yöntemi uygula» türü işlerde iyi.
- **Seçenekler:**
  - **Colibri (videodaki yöntem):** dev modeli SSD'den çalıştırmak. Ölçümlere göre saniyede yaklaşık 1 kelime; ajan işi için çok yavaş. Yan deney olabilir.
  - **Qwen3.8-Flash-Next 125B:** ekran kartı + RAM. Daha güçlü ama daha yavaş.
  - **DeepSeek V4.1-Flash:** 128 GB RAM gerektiriyor.
- **Tartışmaya açık yanı:** Hız ve başarı rakamları topluluk ölçümleri. RTX 4090 + Windows'ta henüz ölçülmedi; ilk gerçek ölçümü ILK-GUN.cmd ve OLC.cmd yapacak.

## K04 · Önce yapay zekâsız Windows yolları
- **Tarih:** 20.12.2026 · **Kim:** Claude önerdi (Furkan Bey'in «binbir Windows yöntemi» ilkesine dayanarak)
- **Karar:** Betikler, Görev Zamanlayıcı, resmî API'ler önce. Ekrana bakıp tıklayan yapay zekâ son çare.
- **Dayanak:** 20.12 araştırması: ekrana tıklayan ajanlar işlerin yaklaşık yarısında başarısız oluyor.
- **Tartışmaya açık yanı:** Bu oran hızla değişiyor. 22.12'de Furkan Bey telefonda «ekranı görme ve kullanma» özelliği istedi (K22); bu karar telefon için yumuşadı.

## K05 · İş başına ücretli API yok; danışma döngüsü
- **Tarih:** 20.12.2026 · **Kim:** Furkan Bey
- **Karar:**
  - Varsayılan tamamen yerel.
  - Zorlanınca sistem bir danışma dosyası hazırlar; Furkan Bey bunu Claude / Gemini'ye kendi aboneliğiyle sorar.
- **Furkan Bey'in sözü:** «API ile iş yaparsak ben bittim.»
- **Dayanak:** `raporlar-ve-loglar/DIS-MODEL-MALIYET_20-12_2250.md`, `DANISMA-DONGUSU_20-12_2255.md`
- **Sonraki değişiklik:** Bilgin Ekip 2.0'da danışma, abonelikle çalışan resmî komut satırı aracıyla (`claude -p`, Gemini CLI) otomatikleştirildi. Ücretsiz bulut havuzu (FreeLLMAPI) yalnız gizli olmayan işler için eklendi.

## K06 · Yönetici + uzmanlar düzeni (sonra bırakıldı)
- **Tarih:** 20.12.2026 · **Kim:** Claude önerdi, Furkan Bey kabul etti
- **Karar:** Yönetici işi böler, uzmanlar (kod, Windows, belge, araştırma…) yapar, denetçi test eder.
- **Dayanak:** `raporlar-ve-loglar/YONETICI-VE-UZMANLAR-DUZENI_20-12_2245.md`
- **Sonuç:** 21.12'de tek ajan düzenine geçildi (K11).

## K07 · Esnek gizlilik, Cloudflare, onay kuralları, gece eğitimi en sona
- **Tarih:** 21.12.2026 11:50 · **Kim:** Furkan Bey (gizlilik kararını Claude'a bıraktı)
- **Karar:**
  - Kişisel veri içeren istekler (notlardan parça, IBAN, TC, telefon, parola, kart) yalnız yerelde. Geri kalanı ücretsiz buluta.
  - Cloudflare kalır, Tailscale yok.
  - Sesle verilen silme / değiştirme komutu iki dokunuşla onay ister.
  - Gece eğitimi (LoRA) en son faz; yapılıp yapılmayacağı belirsiz.
  - Her şey tek pakette.
- **Dayanak:** `raporlar-ve-loglar/KARARLAR-ve-2-SORU_21-12_1150.md`
- **Tartışmaya açık yanı:** «Kişisel mi?» ayrımı kurallarla yapılıyor (sözcük ve desenlerle). Gözden kaçan durum olabilir.

## K08 · Depo için ayrı PostgreSQL
- **Tarih:** 21.12.2026 · **Kim:** Claude önerdi (B1), Furkan Bey kabul etti
- **Karar:** Sunucu'ya Depo için ikinci, ayrı bir PostgreSQL. Korgun'un veritabanına dokunulmaz.
- **Gerekçe:** Aynı veritabanını paylaşırsa Depo'nun ağır aramaları ya da yeniden başlatmaları kasayı ve irsaliyeyi etkileyebilirdi.
- **Seçenekler:** B2 (Korgun'un PostgreSQL'i içinde ayrı veritabanı) ve A (SQLite'ta kalmak) reddedildi.
- **Sonuç:** Depo 2.0: PostgreSQL 18.7, port 5433, yalnız bilgisayarın içinden erişilir.

## K09 · Telefon uygulaması: PocketPal AI çatalı «Egemen», herkese açık GitHub
- **Tarih:** 21.12.2026 · **Kim:** Claude önerdi, Furkan Bey kabul etti; ad ve açıklık Furkan Bey'in kararı
- **Karar:**
  - Temel PocketPal AI (MIT lisanslı, açık kaynak).
  - GitHub Actions ile derleme.
  - Bütün sistem `github.com/neyapsakki/egemen` altında herkese açık.
- **Furkan Bey'in sözü:** «Kimseden gizlim saklım yok, herkes görsün ve geliştirsin.»
- **Sonuç:** Egemen APK 1.0.3 yayımlandı.

## K10 · Güvenlik sıkılaştırması bırakıldı, sır kuralları kaldı
- **Tarih:** 21.12.2026 14:45 · **Kim:** Furkan Bey
- **Furkan Bey'in sözü:** «Güvenliği boşver… etkili, sağlıklı, faydalı olsun.»
- **Karar:** Ajanı ayrı kum havuzunda çalıştırma, klasör izinlerini daraltma gibi adımlar yapılmadı. Parola, anahtar ve müşteri verisi kuralları aynen sürüyor.
- **Tartışmaya açık yanı:** Ajan, Asıl bilgisayarda geniş yetkiyle çalışır. Kötü niyetli bir web sayfası ajanı yanıltırsa zarar verebilir. Para, silme ve gönderme işlerindeki onay bunu kısmen dengeler.

## K11 · Tek yazıcı ajan + test kapısı + kademe merdiveni (Bilgin Ekip 2.0)
- **Tarih:** 21.12.2026 · **Kim:** Claude tasarladı, Furkan Bey «başla» dedi
- **Karar:** Dört rollü zincir yerine tek ajan (OpenCode). «Bitti» kararını model değil test verir. Geçmezse merdiven: düzelt → temiz sayfa → ikinci aday → danışman.
- **Dayanak:**
  - Furkan Bey'in Gemini'den getirdiği talimatlar: `talimatlar/1-…Mimari-Anayasa…`, `2-…Atik-ve-Sonuc-Odakli…`, `3-…Coklu-Ajan-ve-Yarismaci…`
  - Claude'un değerlendirmesi: `incelemeler/ANAYASA-DEGERLENDIRME_21-12_1140.md`
  - 20.12 araştırması: aynı model, yalnız araç düzeni ve test değişince çok daha iyi sonuç verebiliyor.
- **Gerekçe:** Rollerin birbirine iş devretmesi kayıplara ve tutarsızlığa yol açıyordu. Hazır ve bakımı başkalarınca yapılan bir ajan daha sağlam.
- **Tartışmaya açık yanı:**
  - Gemini'nin «çoklu ajan ve yarışmacı yöntem» talimatı, birden çok ajanın aynı işi yarışarak yapmasını öneriyordu. Bunun yalnız kritik işte «ikinci aday» olarak alınması bilinçli bir sadeleştirmedir.
  - Çok dosyalı büyük işlerde çoklu ajanın daha iyi olabileceğini söyleyen kaynaklar da var.
  - Karar OLC.cmd'nin gerçek donanımdaki ölçümüyle yeniden tartılmalı.
- **Sonuç:** `raporlar-ve-loglar/MOTOR-2.0-RAPOR_21-12_1527.md`

## K12 · İki derin araştırma ve ChatGPT incelemesinden alınanlar
- **Tarih:** 21.12.2026 18:13–19:05 · **Kim:** Furkan Bey araştırmaları yaptırdı, Claude (Opus) değerlendirdi
- **Dayanak:**
  - Araştırma komutları: `arastirmalar/Arastirma-Komutu-1-…`, `Arastirma-Komutu-2-…`
  - ChatGPT derin araştırması: `arastirmalar/ChatGPT-Derin-Teknik-Arastirma-…md`
  - Gemini derin araştırması: `arastirmalar/Gemini-3-Yerel-Ajan-Sistem-Optimizasyonu-…html`
  - Gemini'nin iki raporu birleştiren talimatı: `talimatlar/4-Gemini-Sentez-…`
  - Değerlendirme: `incelemeler/CHATGPT-INCELEMESI-DEGERLENDIRME_21-12_1905.md`
- **Alınanlar (kaynağı açılıp doğrulananlar):**
  - Hızlandırma (MTP) derinliği 2 ile Windows'ta çökme kaydı var → derinlik 1.
  - Doğru model dosyası IQ4_XS.
  - `-ot per_layer_token_embd=CPU` bu modelde gerekli.
  - «En iyi hâli dondur»: aşırı düşünme sonrası iyi sonucu bozmasın diye en iyi sonuç saklanır.
  - Dış danışman ajanın kendi araç menüsünden çıkarıldı; yalnız program çağırır.
  - Windows'ta süreç ağacının toptan kapatılması (Job Object).
  - Tıkanma bekçisi önce yalnız kayıt tutan «gölge» kipte.
  - Enerji ölçümü (Wh).
- **Alınmayanlar:** Bürokrasi doğuracak, haftalarca ölçüm isteyen öneriler.
- **Çelişen noktalarda verilen karar:** başlangıç bağlamı, güç limiti, model boşta boşaltma gibi konular ölçüme bırakıldı (bkz. değerlendirme belgesi §4).
- **Tartışmaya açık yanı:** Bazı öneriler (KV önbellek biçimi, bellek yükleme kipi) gerçek ölçümle değişebilir.

## K13 · Fable değerlendirmesi: «kesin kontrol önce», üç sonuç sınıfı, farklı aileden denetçi
- **Tarih:** 21.12.2026 19:13 · **Kim:** Claude (Fable) inceledi, Furkan Bey kararları onayladı
- **Dayanak:** `incelemeler/FABLE-DEGERLENDIRME-2.1_21-12_1913.md`
- **Kodda bulunan sorunlar (S1–S7), örnekler:**
  - Ajan kendi yazdığı testle kendini doğrulayabiliyordu.
  - Düşünmesiz çağrılar Qwen4'te hiç çalışmayabilirdi.
  - Süre sınırları düşünmesiz çalışmaya göre ayarlıydı.
  - İş klasörü dışındaki değişiklikler kontrole görünmüyordu.
- **Değiştirilen kararlar (D1–D8), örnekler:**
  - Önce kesin kontrol, sonra kontrol turu.
  - «Kanıt yok» sonucu telefonu boğmasın; üç sınıf: bilgi işi, dosya işi, kritik iş.
  - Denetçi gerçekten bağımsız olsun: farklı aileden ek model.
  - Türkçe metinde yabancı harf sızıntısını önleme.
- **Furkan Bey'in kararı:** 19:37'de «Ek denetçi indirilsin, Opus'a çevirdim, başla.»
- **Tartışmaya açık yanı:** Farklı aileden denetçinin aynı modelin kendi denetiminden gerçekten iyi olup olmadığı tartışmalı. Fable bunu araştırmaya bırakmıştı. Ölçümle doğrulanmalı.

## K14 · Bilgin Ekip 2.1 ve Depo 2.0.2
- **Tarih:** 21.12.2026 20:55 · **Kim:** Claude (Opus) kodladı
- **Dayanak:** `incelemeler/OPUS-KODLAMA-TALIMATI-2.1_21-12_1936.md`, `incelemeler/BILGIN-EKIP-2.1-TASARIM_21-12_1930.md`
- **Ne yapıldı:** Ayrıntı `02-MIMARI.md` ve `raporlar-ve-loglar/BILGIN-EKIP-2.1-RAPOR_21-12_2055.md`.
- **Test sonuçları:**
  - motor testleri 72/72.
  - Gerçek OpenCode + küçük modelle 9/10. Kaçan tek iş küçük modelin bozuk kodu; kapı yakaladı.
- **Bilinçli yan etki:** Kullanıcı testi olmayan basit işler artık «Doğrulandı» değil «Teslim · kesin testi yok» olarak bitiyor. Furkan Bey'e soruldu, cevap bekliyor.
- **Doğrulanmamış:** Windows ve RTX 4090 üzerinde hiçbir şey koşmadı. Bunu ILK-GUN.cmd yapacak.

## K15 · Asıl bilgisayarın açılış onarımı
- **Tarih:** 21.12.2026 21:47–22:12 · **Kim:** Claude yönlendirdi, Furkan Bey uyguladı
- **Sorun:** 10 TB disk çıkarılınca Asıl açılmıyordu; Windows'un açılış dosyaları o diskteydi.
- **Yapılan:**
  1. Onarım flaşıyla açıldı.
  2. BIOS'ta Intel RST (VMD) kapatıldı; onarım ortamı NVMe diskleri görmüyordu.
  3. Hazır onarım betiği diski yanlışlıkla MBR sandı. Furkan Bey «EVET» yazmadan durduruldu; diskler GPT idi.
  4. Elle: C:'den 300 MB küçültüldü, EFI bölümü açıldı (FAT32), `bcdboot c:\windows /s s: /f uefi`.
  5. RST yeniden açıldı; Windows açıldı.
- **Ders:** Onarım betiğinin disk türü tespiti WinPE'de çalışmayan bir araca (`findstr`) dayanıyordu. Betik düzeltilmeli.
- **Not:** 10 TB disk yeniden takılırsa BIOS'ta ilk açılış diski «Windows Boot Manager (Samsung SSD 980 PRO)» olmalı.

## K16 · EgemenAI kaldırıldı, Apollo kaldı
- **Tarih:** 21.12.2026 22:17–22:53 · **Kim:** Furkan Bey («silelim gitsin, Apollo kalsın»)
- **Kalan / silinen (Furkan Bey'in seçimleri):**
  - Qwen3.8-27B modeli **kalsın**: `E:\Model-yedek`'e taşındı.
  - Yüklenen dosyalar **silinsin**; yalnız video `Belgeler\EgemenAI-dosyalarim`'e taşındı.
  - PostgreSQL 18 programı **kalsın**: durduruldu, kendiliğinden açılmıyor.
- **Yapılan:**
  - Görevler, programlar, klasörler ve 443 güvenlik duvarı kuralı silindi.
  - Apollo kuralları korundu.
  - E:'de 964 GB boş yer açıldı.
- **Dayanak:** `raporlar-ve-loglar/EGEMENAI-KALDIRMA-SORULAR_21-12_2250.md`, sonuç dosyası Asıl'da `E:\BilginEkip\egemenai-sil-sonuc.txt`.
- **Furkan Bey'in ek kararı:** «Bilgin Ekip onu kullanmasın; biz onu mu seçmiştik? Hedeflerimizden sapmayalım.» Bilgin Ekip Qwen3.8-27B'yi kullanmaz.

## K17 · Sunucu Apollo'su Asıl'daki gibi
- **Tarih:** 21.12.2026 22:31 · **Kim:** Furkan Bey istedi, Claude uyguladı
- **Karar:** Bağlanınca laptop ekranı kapanır, cihazın boyunda sanal ekran açılır, bağlantı kesilince ekran geri gelir.
- **Ayarlar:** `headless_mode = enabled`, `dd_configuration_option = ensure_only_display`, `dd_config_revert_on_disconnect = enabled`.
- **Dayanak:** Apollo'nun kendi ayar listesi (Apollo 0.4.6 web arayüzü dosyaları).
- **Sonuç:** Sonuç dosyasında üç ayar «TAMAM». Geri almak için `APOLLO-ASIL-GIBI-GERI-AL.cmd`.
- **Oturum düzeni:** değiştirilmedi, olduğu gibi kalıyor. Ayrıntı yalnız Asıl bilgisayarda: `kaynak/yerel-ozel/guvenlik-ayrintilari/`.

## K18 · Bilgin Ekip kurulumu sorusuz ve dokununca durmayan hâle getirildi
- **Tarih:** 21.12.2026 23:30 · **Kim:** Furkan Bey («Enter'a basmadan ayarlasan… takip etmek istemiyorum»)
- **Karar:**
  - KUR.cmd artık `-Sessiz` kipte; her soruda varsayılanı seçer.
  - Depo bağlantı kodu ve Windows parolası sorulmaz, atlanır.
  - Windows'un «Hızlı Düzenleme» özelliği kapatıldı; pencereye tıklanınca kurulum durmaz.
- **Ek düzeltme:** İlk denemede yarım kalan ekran kartı dosyaları (cudart) Claude tarafından indirildi. SHA-256 GitHub'daki değerle aynı çıktı.
- **Ders:** Kurulum betiği, `llama-server.exe` varsa ekran kartı dosyalarını kontrol etmeden geçiyordu. Bir sonraki pakette düzeltilecek.

## K19 · Egemen'e «telefonu kullanma» ve «ekranı görme»; uyandırma sözü yok
- **Tarih:** 22.12.2026 00:43–01:01 · **Kim:** Furkan Bey
- **Karar:**
  - Telefonun öteki uygulamalarını kullanma (Android Erişilebilirlik izniyle) eklenecek.
  - Ekrandaki yazıyı seçip «bunu notuma aktar» denebilecek.
  - «Hey Egemen» uyandırma sözü **yok**; pil harcar.
- **Dayanak:** Furkan Bey'in gönderdiği tanıtım videosu (telefonu sesle yöneten bir uygulama). Karşılaştırma: `raporlar-ve-loglar/EGEMEN-VIDEO-KARSILASTIRMA_22-12_0040.md`, `EGEMEN-EKRANI-GORME_22-12_0105.md`.
- **Claude'un önerisi (karar bekliyor):** Egemen ekranı sürekli izlemesin, yalnız komut gelince baksın; ekrandan alınan bilgi buluta gitmesin.
- **Açık karar:** Bilgin Kaydet (Firefox eklentisi) iptal edilsin mi?
- **Başlama zamanı:** Bilgin Ekip kurulumu bitince, Furkan Bey «başla» deyince.

## K20 · Bu kaynak klasörü ve GitHub eşitlemesi
- **Tarih:** 22.12.2026 02:44–02:52 · **Kim:** Furkan Bey
- **Karar:**
  - `E:\EgemenAI-kaynak` ile GitHub birlikte güncellenecek.
  - GitHub 500–700 MB'ı geçmeyecek.
  - Her karar dayanağıyla yazılacak; kesin dil değil, kaynak gösteren dil.
- **Gizlilik:** Müşteri bilgisi, kişisel iletişim bilgisi ve iç ağ adresleri içeren dosyalar **yalnız** `E:\EgemenAI-kaynak\kaynak\yerel-ozel\` klasöründe durur; GitHub'a gitmez (bkz. `00-BURADAN-BASLA.md`).

## K21 · Egemen ekrana gerektiğinde kendisi bakar; güvenlik ayrıntıları GitHub'da durmaz
- **Tarih:** 22.12.2026 03:11 · **Kim:** Furkan Bey
- **Karar:**
  - Egemen telefon ekranına işin gerektirdiği her an kendiliğinden bakabilir. «Ekrana bak» denmesi gerekmez. (K19'daki «yalnız komut gelince baksın» önerisinin yerine.)
  - Bilgisayarların oturum, kilit, güncelleme ve ağ adresi ayrıntıları GitHub'dan kaldırıldı; yalnız Asıl bilgisayarda durur.
  - Yarım bırakılmış ya da işe yaramaz sonuç kabul edilmez. «Teslim» hiçbir zaman «yarım iş» anlamına gelmez.

## K22 · Uzmanlık paketi: Bilgin Ekip 2.2 + Depo 2.1
- **Tarih:** 22.12.2026 08:07 («başla») · **Kim:** Furkan Bey
- **Karar:** Yedi iş (fiyat takibi, yazarak 3 boyut, ölçülü parça, fotoğraftan 3 boyut, anlamıyla arama, derin araştırma, ders defteri) ile Excel, tarayıcı programı, tarayıcıda Linux, Linux ve sanal bilgisayar uzmanlıkları **tek pakette** verilecek.
- **Dayanak:** `raporlar-ve-loglar/EGEMEN-KURULUM-RAPOR_22-12_0949.md` raporu; iki araştırma (22.12). Ölçüm: elle yazılmış, işe göre seçilen 2–3 kısa beceri başarıyı artırıyor; modelin kendi yazdığı denetimsiz talimat düşürüyor.
- **Uygulama kararları (Claude):**
  - Beceri seçimi modele bırakılmadı; her becerinin kendi sözcük kalıbıyla kesin seçilir, en çok 2 beceri verilir.
  - Uzmanlık metni komut satırıyla değil sistem mesajıyla gider (Windows'un 32 bin harf sınırı; bağlam dolunca kaybolmaması için).
  - Her uzmanlığın kesin denetçisi vardır: Excel yeniden hesaplanır ve makrosu çalıştırılır, sayfa tarayıcıda açılır, parça su geçirmezlikten geçer, betik sözdizimine bakılır, araştırmada alıntı kaynağında aranır.
  - Tarayıcıdaki Linux: Alpine + v86; internet kapalı, yalnız kullanıcının cihazında çalışır.
  - Fotoğraftan 3 boyut: TripoSR (MIT), işlemcide. TRELLIS.2 daha iyi ama 24 GB ekran belleği ana modelle paylaşılamaz; ertelendi.
  - Fiyat takibi izin vermeyen siteyi dolanmaz.

## K23 · Kendi kendine durmadan gelişen döngü kurulmadı
- **Tarih:** 22.12.2026 07:44 · **Kim:** Claude önerdi, Furkan Bey 07:49'da «sen araştır, kendin kodla» yolunu seçti
- **Karar:** Onaysız ve yönetici yetkili sonsuz döngü başlatılmadı. Yerine ders defteri: ders yalnız kesin kontrol sonucundan doğar, işe yaramazsa emekli olur.

## K24 · Anayasa: dokuz temel kabiliyet
- **Tarih:** 22.12.2026 12:53 · **Kim:** Furkan Bey
- **Karar:** Mikro-Uzmanlık planı karşılaştırmasında eksik çıkan dokuz kabiliyetin hepsi kodlanacak ve anayasal madde olacak: `ANAYASA.md`.
- **Uygulama kararları (Claude):**
  - Hepsi kendi kodumuz ya da serbest lisanslı küçük parça; ağır çerçeve, Docker ve ücretli hizmet yok (planın kuralı).
  - Resim için ComfyUI yerine stable-diffusion.cpp + Z-Image-Turbo seçildi: tek program, ticari kullanım serbest, ana modelle kartı sırayla kullanabiliyor.
  - Çelişki yakalama modelsiz, kesin kuralla çalışır; notlar dışarı çıkmaz.
  - Beceri yalnız kesin kontrolden geçmiş işten doğar; K23'teki sonsuz döngü kararı değişmedi.
  - Kurulum, dokuz kabiliyet denemesinden geçmeyen sürümü yerine koymaz.

## K25 · Firefox eklentisi iptal; Egemen ekranı görüp telefonu yönetecek
- **Tarih:** 22.12.2026 13:42 · **Kim:** Furkan Bey
- **Karar:**
  - Bilgin Kaydet (Firefox eklentisi) gerekmiyor. Yazıyı ve resmi nota aktarma işini Egemen yapacak.
  - Egemen karşılıklı konuşurken ekranda ne olduğunu görecek (Claude ve Gemini'nin ekran görme özelliği gibi).
  - Ekrana bakmadan da sözle verilen işi yapacak: «şunu yap, bunu yap» denince telefonu yönetecek.
- **Durum:** 22.12 akşamı kodlandı → K30.

## K26 · Güvenlik bilgisi GitHub geçmişinden de silindi
- **Tarih:** 22.12.2026 13:42 · **Kim:** Furkan Bey
- **Karar:** Oturum, kilit ve ağ ayrıntıları yalnız güncel sürümden değil, eski sürüm geçmişinden de kaldırıldı. Asılları yalnız Asıl bilgisayarda durur.

## K27 · 2. ve 3. Dalga'dan alınan 12 iş kodlandı: Bilgin Ekip 2.4 + Depo 2.3
- **Tarih:** 22.12.2026 19:23 («başla») · **Kim:** Furkan Bey
- **Karar:** Önce üç uzun tanıtım videosu, sonra 12 işin hepsi ve Excel makro düzeltmesi tek pakette. Boşta uyku 30 dakika. Asıl bilgisayarın elektriği iş yeri aboneliği.
- **Uygulama kararları (Claude):**
  - **Planlayıcı:** model formül yazmaz, yalnız hazır kalıbı doldurur; çözücü kurulu SciPy'nin içindekidir. Çıkan plan, çözücüden ayrı yazılmış kurallarla sınanır; biri tutmazsa verilmez.
  - **Uygulamalarım:** kilitli kutuda açılır (aynı köken izni yok, ağ yok). Kayıtları Depo'da durur, notlara erişemez. Bu arada eski bir açık da kapatıldı: Dosyalar'daki .html artık Depo'nun oturumuyla değil, kilitli açılır.
  - **Fişler:** Sunucu'da, işlemcide okunur. Rakam yalnız fotoğraftan gelir; kalemler toplamı tutmazsa «bakın» denir.
  - **Söz takibi:** yalnız ileri tarihli ve gelecek zamanlı cümle. Kullanıcı onaylamadan hatırlatma kurulmaz. Eski notlar taranmaz.
  - **Toplantı ve karşı görüş:** model araçsız, dar kalıpta cevap verir; her maddeyi Python kaynağında arar, bulamadığını atar. Konuşan sesinden ayırt edilmez.
  - **Boşta uyku:** Windows'un kendi uyku süresi kullanılır; program yalnız iş, indirme ve Moonlight sırasında uykuyu tutar.
  - **Düğmeler:** Anayasa'nın dokuz kabiliyeti listede yoktur; kapatılamaz.
  - **Excel makro hatası:** LibreOffice makro sırasında kendiliğinden kapanıyordu. Temiz bir Windows'ta aynı belirti bir kez yakalandı. Deneme artık ekran kartını kullanmadan açılır, kapanırsa başka biçimle yeniden dener. Asıl'daki kesin neden, orada çalışınca belli olacak.

## K28 · iPhone ve Android'in tam yedeği Sunucu'ya, kabloyla
- **Tarih:** 22.12.2026 20:36 · **Kim:** Furkan Bey
- **Karar:** Telefon Sunucu'ya kabloyla takılır, telefondan (Depo) «Yedekle» denir; yedek 10 TB diske iner.
- **Uygulama kararları (Claude):** iPhone için pymobiledevice3 (kendi ayrı ortamında), Android için adb. Yedek bitince yeniden açılıp sayılır; sayılmadan «tamam» denmez. Apple sürücüsü kurulumda iner.
- **Denenmeyen:** gerçek iPhone ve gerçek Android. Taklit telefonla ve gerçek Windows'ta denendi.

## K29 · Depo kendini telefondan yeniler
- **Tarih:** 22.12.2026 20:37 · **Kim:** Furkan Bey («Sunucu'ya ayar çek, uzaktan olsun»)
- **Karar:** Ayarlar'da «Güncelle» düğmesi. Kaynak yalnız bu GitHub deposudur; her dosyanın özeti `sistem/surum.json` ile karşılaştırılır, tutmazsa kurulmaz. Önce yedek alınır, açılmazsa eskisine dönülür.
- **Her yayında:** sürüm numarası büyütülür, `python sistem/kurulum/surum_yap.py "yenilikler"` aynı kayıtta gönderilir.

## K30 · Egemen telefonda ekranı görür ve kullanır
- **Tarih:** 22.12.2026 20:54–20:59 · **Kim:** Furkan Bey
- **Karar:** Hep duran kenar düğmesi; her uygulamada yazı ve resim içindeki yazıyı seçip nota gönderme; ekranın üstüne yazma ve çizme, çizerken kaydırabilme; ekranı görerek öneri; sözle verilen işi yapma; cevap sesli ya da yazılı.
- **Uygulama kararları (Claude):**
  - Android'in Erişilebilirlik izniyle çalışır. Ekrana yalnız çağrılınca bakar; sürekli kayıt yoktur.
  - Resimdeki yazı telefonda, internetsiz okunur.
  - Parola kutuları okunmaz. Banka uygulamalarında çalışmaz.
  - Gönder, sil, öde, ara (telefon) gibi düğmelerden önce sorar. Bu kilit hem telefonda hem Depo'dadır.
- **Denenmeyen:** Furkan Bey'in kendi telefonu. Sanal Android 14 telefonda denendi.

## K31 · Konuşanı sesinden tanır
- **Tarih:** 22.12.2026 20:59 · **Kim:** Furkan Bey
- **Karar:** Aile sesleri adla tanıtılır; Egemen kimin konuştuğunu bilir. Tanıma Sunucu'da yapılır, ses dışarı gitmez.
- **Sınır:** Parola yerine geçmez. Kısa ve gürültülü seste «bilmiyorum» der. Yanlış kişi demektense susması seçildi.

## K32 · Kişisel üniversite ve üretim stüdyosu
- **Tarih:** 22.12.2026 21:03–21:24 · **Kim:** Furkan Bey («faydalı bulduklarını kodla»)
- **Karar:** Öğretmen Egemen, öğrenci Furkan Bey. Stüdyo on alanda gerçekten üretir. Araştırma: `arastirmalar/Kisisel-Universite-ve-Studyo-Ozet_22-12.md`.
- **Uygulama kararları (Claude):**
  - Hesabı model değil matematik programı (SymPy) yapar ve denetler. Bozuk soru öğrenciye gösterilmez. Notu da program verir.
  - Tekrar zamanlaması FSRS ile. Hoca cevabı vermez, ipucuyla götürür.
  - Stüdyodaki her alan ayrı klasörde, ayrı ortamda; biri bozulursa ötekiler çalışır. Her alanın deneyicisi, işi «bitti» demeden çalıştırır.
  - Alan başına ayrı model kurulmaz: tek model, alan başına ayrı araç ve ayrı kapı. Kartta iki model aynı anda durmuyor; ayrı uzman modelin daha iyi olduğuna dair kanıt bulunamadı.

## K33 · İlke: biz yapay zekâ değil, ekosistem kuruyoruz
- **Tarih:** 22.12.2026 21:03 · **Kim:** Furkan Bey
- **Söz:** «Biz yapay zekâ kurmuyoruz, ekosistem kuruyoruz. Öğretmen o olacak, öğrenci de benim.»
- **Anlamı:** Model değişebilir; kalıcı olan notlar, beceriler, araçlar, kapılar ve dersler. Yeni iş tasarlanırken önce buna bakılır.

## K34 · Plan 7'nin faydalı bulunan her maddesi kodlandı: Bilgin Ekip 2.5 + Depo 2.4
- **Tarih:** 23.12.2026 07:42–08:03 · **Kim:** Furkan Bey («faydalı olabilecek tüm çıktıları al ve yap», «tüm katkıları kodla»)
- **Kaynak:** `talimatlar/7-…`, araştırma özeti `arastirmalar/Plan-7-Arastirma-Ozeti_23-12.md`.
- **Uygulama kararları (Claude):**
  - **Hoca:** cevabı kaçırıp kaçırmadığına model değil program bakar (sayı, formül, şık, yazıyla sayı). Kaçırırsa bir kez yeniden yazdırılır, yine kaçırırsa hazır ipucu verilir. Çözümü gördüğünüz soru 20 saat sonra yeniden ölçü sayılır.
  - **Kaynak kapısı:** yazıdaki her PMID ve DOI resmî kayıttan sorulur. Olmayan, başka makaleye ait ya da geri çekilmiş kaynak işi geri çevirir. İnternet yoksa «denetlenemedi» denir, «geçti» denmez.
  - **Gizli yazı:** sayfaya saklanmış görünmez talimat hem yerel modele hem buluta gitmeden silinir.
  - **Kısa araç listesi:** ilk denemede en çok 9 araç; ötekiler `diger_arac` kapısından. Anayasa'nın dokuz kabiliyetinin araçları kendi alanında hep açıktır.
  - **Kart bekçisi:** hız ölçülenin %30'unun altına iner ve model karttan taşmışsa model tazelenir; ikinci kez olursa okuma penceresi küçültülür. Yalnız yavaşlık yetmez.
  - **Stüdyo:** iki yeni alan (Windows programı, internetsiz Türkçe Vikipedi). Oyunun ve Android uygulamasının kendi birim denemeleri de kapıya girdi. Makine parçasında üç ayrı ağla dayanım; keskin köşe yanılgısı ayrılır.
  - **Fırın:** reçete, maliyet, su sıcaklığı ve kontrol grafiği hazır hesapla yapılır; model rakam uydurmaz.

## K35 · Sıcaklık kaydı Depo'da, kapalı gelir
- **Tarih:** 23.12.2026 · **Kim:** Claude (K34 kapsamında, Furkan Bey'e bildirildi)
- **Karar:** Küçük bir ölçer (ESP32 + DS18B20) dakikada bir değer yollar. Sınır iki ölçüm üst üste aşılınca ya da ölçer 30 dakika susunca haber gelir. Kayıt 400 gün durur.
- **Güvenlik:** Ölçerin anahtarı yalnız kendi değerini yazar, hiçbir şey okuyamaz.
- **Neden kapalı:** Ek parça ister; siz açana kadar ekranda yer kaplamaz.

## K36 · Şimdilik alınmayanlar
- **İhtiyaç doğunca:** Renode, Router Mode, ikinci model, FreeCAD, CalculiX, Blender, chrome-devtools-mcp, dbhub, Flutter.
- **Alınmayacak:** Lean + Mathlib + Goedel-Prover, MedGemma, BioMCP, radare2, Ghidra, atopile, Opengrep, Nuclei, Windows Sandbox. Neden: ya var olanın aynısı, ya kartta yer istiyor, ya da genç ve bakımı belirsiz.

## K37 · Makrolu Excel denemesi LibreOffice'in kendi hatasına takılıyordu: Bilgin Ekip 2.5.3
- **Tarih:** 23.12.2026 · **Kim:** Furkan Bey («Excel'i çöz»)
- **Belirti:** Asıl'da deneme bazen geçiyor, bazen «LibreOffice kendiliğinden kapandı» diyordu (22.12'de iki, 23.12'de bir kez).
- **Ölçülen sebep:** LibreOffice 26.8.3, dosya görünür açılırken formül çubuğunun hazır olmayan yazı motoruna yazıp çöküyor (0xC0000005, `ScEditEngineDefaulter::SetTextCurrentDefaults` → `EditEngine::SetUpdateLayout`). Zamanlamaya bağlı; ekran kartıyla ilgisi yok. 22.12'de yazılan «ekran kartı» açıklaması yanlıştı.
- **Çözüm:** Dosya önce gizli açılıyor, yükleme bitince gösteriliyor. Asıl'da eski yol 12 denemenin 12'sinde çöktü, yeni yol 24'te 24 geçti; ürünün kendi denemesi 10'da 10, tek açılışta.

## K38 · Asıl, Sunucu'daki 10 TB diski kullanır; yer ayrılmaz, sınırı Depo'dan verilir (Depo 2.4.1)
- **Tarih:** 23.12.2026 · **Kim:** Furkan Bey («Var olan diski kullansın… dolunca benden istesin… kullanıcılara verdiğim ayar gibi»)
- **Karar:** Oyun ve program alanı doldukça büyüyen tek bir disk dosyasıdır; baştan yer kaplamaz. Başlangıç sınırı 500 GB. %90 dolunca (ya da 20 GB kalınca) Depo telefona sorar; onaylanınca Asıl 5 dakika içinde uygular, açık program kapanmaz.
- **Yeri:** Depo → Ayarlar → Kullanıcılar → «Asıl bilgisayar» → Düzenle.
- **Neden ağ klasörü değil:** birçok oyun ve kurulum programı ağ klasörünü kabul etmiyor; bu yolla Asıl onu gerçek disk olarak görüyor.
- **Bedeli:** bu alanın içindeki dosyalar Depo'da tek tek görünmez; yalnız doluluk ve sınır görünür.
- **Sunucu'daki öteki dosyalar:** Asıl'dan her açılışta şifre sorar; yedekler yalnız okunur.

## K39 · Sohbet uzun işi beklemez; model çökünce kendisi toparlar (Ekip 2.5.4, Depo 2.4.3)
- **Tarih:** 23.12.2026 23:24 · **Kim:** Claude (Furkan Bey: «bu kadar fazla düşünmesi normal mi?»)
- **Bulgu (Asıl'daki günlük):** 23:00'te ilk bağlantıda, 07:45'e kurulu sabah bülteni açıldı; iki sohbet sorusu onun arkasında 28 dakika bekledi. O iş sürerken model üç kez «CUDA illegal memory access» ile kapandı ve her seferinde 6-8 dakika sonra açıldı. Sıra boşalınca sorular 0,7 ve 0,5 saniyede cevaplandı.
- **Neden:** llama.cpp'nin «flash attention» yolu bu modelde uzun metin okurken ekran kartını düşürüyor (llama.cpp #33871, #33673; çözüm yayımlanmamış). Kapalıyken çökme bildirilmemiş.
- **Karar:**
  - Sohbet ayrı kolda; başka iş sürerken de cevaplanır. Ekran resmi olan soru ana kolda kalır (modeli değiştirir).
  - Model kapanırsa 2 saniyede fark edilir, yeniden açılır; o sıradaki istek düşürülmez.
  - İlk açılışta «güvenli ayar» denenerek bulunur: flash attention kapalı, karta sığan en geniş okuma penceresi. Sığmazsa eski ayar kalır.
  - «Durdur» 4 saniyede bir sorulur; model susarken de işler.
  - Zamanlanmış iş, saatinden 3 saatten çok geçtiyse o gün atlanır.
- **Denenmeyen:** güvenli ayar gerçek ekran kartında; hangi pencerenin sığacağı Asıl'da belli olacak.

## K40 · Egemen sohbeti iş de yaptırır (Depo 2.4.4)
- **Tarih:** 23.12.2026 23:38 · **Kim:** Furkan Bey («sanırım çok büyük bir şey eksik»)
- **Bulgu:** Sohbet yalnız konuşuyordu; internette arama ve dosya hazırlama Asistan'da, telefonu kullanma uygulamadaydı. Model elindeki imkânları bilmediği için «yapamam» diyordu.
- **Karar:**
  - Bir şey yaptırmak ya da güncel bilgi istendiğinde sohbet, işi Asıl'daki ekibe verir; sonuç aynı mesaja yazılır.
  - Model işareti koymayı unutup «yapamam» derse, istenen şey yine iş olarak açılır.
  - «YouTube'da / Google'da / haritada … ara» yapay zekâsız, anında; dokununca telefonda açılır.
  - Ekrandaki yazıyla çalışan yol iş açtıramaz (ekrandaki yabancı bir yazı Asıl'a iş verdiremesin).
- **Denenmeyen:** gerçek modelin işareti ne kadar doğru koyduğu; Asıl'da görülecek.
- **Telefon uygulaması 1.0.8:** «Bu telefonu bağla» sohbeti de bağlar. Tarayıcıdan kurulumu Google Play Protect engelliyor (erişilebilirlik izni); kablo ile kurulur: `sistem/kurulum/EGEMEN-TELEFONA-KUR.cmd`.

## K41 · Telefonda ilk gerçek kullanımın düzeltmeleri (24.12.2026 gecesi · Ekip 2.5.5, Depo 2.4.6, Egemen 1.0.9)

Furkan Bey'in ilk gece denemesinde çıkanlar ve kararlar:

- **İki iş 10'ar dakika dondu.** Windows'ta standart girişi okuyan iş parçacığı beklerken yüklenen OCR kitaplığı takılıyordu; ardından «resme bak» gözü olmayan modele gidiyordu. Araç sunucusu artık kendi özel kanalını kullanır, resim gerekince ana süreçten gören modeli ister, aracın süresi sınırlıdır.
- **«Yapamam» cevapları.** Kalıba uyan söz hemen yapılır; uymayanı beyin iş sayar (`[[YAP]]` telefonda, `[[BILGISAYAR]]` bilgisayarda). Yapılan iş HER ZAMAN kullanıcının kendi sözüdür; ekrandaki yazı iş açtıramaz.
- **Beyin nerede olduğunu bilir:** Asıl bilgisayar açıkken uyandırma göndermez, kendi düğmelerini tanır, kullanıcının gördüğünü ona anlatmaz.
- **Hız:** işçi yeni soruyu açık istekle anında alır; telefon adımlar arasında körlemesine beklemez; YouTube / Google / harita araması bilgisayara sorulmadan açılır. Telefonun içindeki küçük modele geçilmedi: bekleme modelden değil aradaki boşluklardandı (ölçüm: 14 sn'nin ~2 sn'si düşünme).
- Düzeltme turlarından sonra sonuç kullanıcıya sade yazılır; denetçiye yazılan metin kayıtta kalır.
- Asıl'da sınırsız komut kapısı KURULMAZ; uzun denemeler işlerin ekibe verilmesiyle yapılır.
