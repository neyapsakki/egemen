# Fable değerlendirmesi: Bilgin Ekip 2.1 tasarımı

**Hazırlayan:** Claude (Fable) · 21.12.2026

**Durum:** Kod yazılmadı. Bu dosya ara teslimdir; 8 soru şu an araştırmada. Sonuç gelince tek bir «Opus için kodlama talimatı» yazacağım ve «Opus'a geçin» diyeceğim.

---

## 1. Kısa hüküm

- Opus'un üç cevabı doğru yönde. Ana fikirlerin hepsini onaylıyorum (§3).
- Kodu satır satır okuyunca **tasarımın görmediği 7 gerçek sorun** buldum (§4). İkisi düzeltilmezse 2.1'in temel vaadi («bitti denen iş gerçekten doğru») yine tutmazdı.
- Tasarımda **8 kararı değiştiriyorum** (§5), **5 yeri sadeleştiriyorum** (§6).
- Kalan belirsizlikler tahminle değil kanıtla kapansın diye 8 soruyu araştırmaya verdim (§8).

## 2. Neye baktım

- **GitHub:** `neyapsakki/egemen`, son kayıt `f13eacd`. Buradaki kodla 6 ana dosyayı bayt bayt karşılaştırdım: aynı.
- **Okuduğum kod:** `motor.py` (tamamı), `kodcu.py` (vekil ve OpenCode ayarı), `llm.py`, `model.py`, `bilgin_mcp.py`, `dis_akil.py`, `isci.py`, `ayar.py`, `platform_kur.py`.
- **Opus'un cevapları:** ChatGPT değerlendirmesi (19:05), doğrulama araştırması, 2.1 tasarımı (19:30).
- **Sınır:** Asıl bilgisayarda hiçbir şey çalıştırılmadı. Aşağıdaki «HTTP 500 riski» gibi maddeler kod + kaynak okumasına dayanır; kesin sonucu ilk gün testi verir.

---

## 3. Opus'un cevaplarının değerlendirmesi

**ChatGPT incelemesinin değerlendirmesi: iyi.**
- Kaynakları açıp doğruladı: çökme kaydı (#33673) ve doğru model dosyası (IQ4_XS). Bu iki bulgu gerçek ve önemli.
- Kendi kodumuzda bulduğu 4 açık doğru.
- Bir tespiti yanlıştı («Windows'ta cmd ile başlıyor»); sonraki cevapta kendisi düzeltti.

**Gemini talimatının tartılması: iyi.**
- Gemini'nin doğrulanamayan sayılarını ayıkladı, hiçbir kararı onlara dayandırmadı.
- Gemini'nin geçersiz ayarını («none») yakaladı.
- Düşünme bütçesini yükseltmesi ve ucuz kontrolleri öne alması kalite hedefine uygun.

**2.1 tasarımı: 6 ilkesi doğru, uygulaması eksik.**
- İlkeler sağlam: kabul listesi, «doğrulandı yalnız kesin kontrolden», bütçeli düşünme, en iyi hâli koruma, sabit kural bloğu, önce ölçüm.
- Eksik yan: tasarım, araştırma raporlarına bakılarak yazılmış; mevcut kodun bazı davranışlarıyla çarpışıyor (§4).

---

## 4. Kodda bulduğum, tasarımın görmediği sorunlar

Önem sırasıyla.

**S1. Ajan kendi yazdığı testle kendini doğrulayabiliyor.**
- Yer: `motor._proje_testi`. İş klasöründe `test_*.py` varsa pytest koşuyor ve geçerse iş «doğrulandı» oluyor.
- Sorun: testi ajan o işte kendisi yazmış olabilir. Kolay bir test yazıp geçirmesi yeter. Bu, «model kendi işini onaylamasın» kuralının arka kapısı.
- Düzeltme:
  - Kesin kanıt yalnız şunlardır: iş başlamadan önce var olan testler, kullanıcının verdiği doğrulama komutları, gizli testler.
  - Ajanın yazdığı test yardımcı kanıttır; tek başına «doğrulandı» vermez.
  - İş başında mevcut testlerin özeti alınır. Ajan bunlardan birini siler, değiştirir ya da atlatırsa iş kalır.

**S2. Modelin düşüncesi kodda bilerek siliniyor; tasarım ise «geri gönder» diyor.**
- Yer: `Vekil.duzelt`. Bugün sabahki bir hata (HTTP 500) yüzünden, önceki turların düşünce metni modele geri gönderilmeden siliniyor.
- Sorun: doğrulama raporuna göre düşünce geri gitmezse model turların %62–74'ünde düşünmeden cevap veriyor. Tasarımın «kalite için kritik» dediği şey bugünkü kodda kapalı.
- Düzeltme: silme hemen kaldırılamaz; aynı hata geri gelebilir. Doğru mesaj biçimi araştırmada (soru 1). İlk gün testinde gerçek modelle denenecek; hata çıkarsa eski davranışa kendiliğinden dönecek.

**S3. Düşünmesiz çağrılar Qwen4'te hiç çalışmayabilir.**
- Yer: `llm.py` ve `Vekil`. Düşünme kapalıyken `reasoning_effort: "off"` gönderiliyor.
- Sorun: doğrulama raporuna göre bu, Qwen4'te sunucu hatası (HTTP 500) verebiliyor. Etkilenen yollar: sohbet, denetçi, başlık.
- Düzeltme: düşünme kapatılırken bu alan hiç gönderilmez; yalnız `enable_thinking: false`. Kesin kural araştırmada (soru 2).

**S4. İkinci model başlatılamıyor.**
- Yer: `model.komut`. İkinci model için bayraklar süzülürken `-fa on` içindeki «on» da siliniyor; komut bozuk kalıyor.
- Sorun: tasarımın «yedek / Türkçe metin modeli 27B» planı bu hatayla çalışmaz.
- Düzeltme: süzme yerine her modelin kendi bayrak listesi olur.

**S5. Süre sınırları düşünmesiz çalışmaya göre ayarlı.**
- Yer: `motor.FREN`. Ajan turu 900 sn, iş 40 dk.
- Sorun: tasarım her adımda düşünmeyi açıyor ama süreleri değiştirmiyor. Zor işler yarıda kesilir, sonra pahalı kademelere çıkar: hem yavaş hem kalitesiz.
- Düzeltme: süre ilerlemeye bağlanır. Taban süre aynı kalır; yeni dosya, yeni geçen test gibi ilerleme oldukça uzar; iş tavanı ölçümle belirlenir. Tur başına düşünme süresi verisi araştırmada (soru 6).

**S6. İş klasörü dışındaki işler kontrole görünmüyor.**
- Yer: `motor._anlik` / `_degisenler`. Yalnız işin kendi klasörüne bakıyor.
- Sorun: «İndirilenler'deki dosyaları düzenle» gibi işlerde asıl değişiklik dışarıda. Kapı «dosya değişmedi» görüyor. «En iyi hâle geri dön» de dışarıda çalışmaz.
- Düzeltme:
  - Motor, ajanın dokunduğu dış yolları olay akışından toplar ve kapıya verir.
  - Dış klasörde otomatik geri dönüş yapılmaz; yapılan her değişiklik sonuç raporuna yazılır.
  - Silme ve üzerine yazma öncesi küçük dosyaların kopyası iş klasörüne alınır.

**S7. Resim desteği ayarı hızlandırmayla çakışıyor.**
- Yer: `model.komut`. Ayarda `mmproj` varsa ana modele ekleniyor.
- Sorun: hızlandırma (MTP) açıkken bu, görsel içeren her istekte sunucuyu düşürüyor (#30307).
- Düzeltme: MTP açıkken ana modele `mmproj` eklenmez; resim işleri ayrı yoldan gider.

**Küçük düzeltme:** Tasarım «OpenCode'a gerçek bağlam sınırı verilmeli» diyor. Bu zaten kodda var (`kodcu.yapilandirma`); yalnız ayardaki sayı değişecek.

---

## 5. Tasarımda değiştirdiğim kararlar

**D1. Sıra değişsin: önce kesin kontrol, sonra (gerekirse) kontrol turu.**
- Bugün: ajan → her işte kontrol turu → kapı.
- Öneri: ajan → kesin kapı.
  - Hepsi geçtiyse iş biter; kontrol turu koşmaz.
  - Kalan varsa hata listesi doğrudan düzeltmeye gider.
  - Yalnız kanıtı olmayan maddeler için kontrol turu koşar.
- Kazanç: en sık durumda bir tam ajan turu kısalır. Kontrol turu hedefli olur.

**D2. «Kanıtı yok» sonucu telefonu boğmasın: üç sınıf.**
- **Bilgi işleri** (soru, özet, not, araştırma): doğrudan teslim. Üstünde «kesin testi yok» rozeti. Onay sorusu yok.
- **Dosya üreten işler:** teslim + «denetçi uygun buldu, kesin testi yok» rozeti. Onay sorusu yok.
- **Kritik ya da geri alınamaz işler** (silme, taşıma, gönderme, para): onay sorulur.
- «Doğrulandı» sözü yalnız kesin kanıta kalır. Bugünkü «her şeyde onay istemesin» kararınızla uyumlu.

**D3. Bağlam ve bellek kararı ölçüme bırakılsın.**
- Hesap: 64K + f16 yaklaşık 1,25 GiB, 128K + q8 yaklaşık 1,33 GiB tutuyor. Yani tasarımın «güvenli» dediği 64K + f16, sığmadığı söylenen 128K ile neredeyse aynı belleği kullanıyor.
- Tek ölçüm (128K + q8, 23,1 GiB) başka bir kartta ve Linux'ta yapılmış. Windows'ta pay olup olmadığı bilinmiyor.
- Öneri: ilk gün basamakları 32K f16 → 64K q8 → 64K f16 → 96K q8. Tepe bellek 22,5 GiB'in altında kalan en büyük basamak seçilir. q8 ile f16'nın kalite farkı ölçüm aracında aynı görevlerle karşılaştırılır.

**D4. «İkinci aday başka modelle» şimdi yapılmasın.**
- Model değiştirmek dakikalar sürer; iş ortasında belleği boşaltıp yüklemek gerekir.
- Öneri: ikinci aday aynı modelle, farklı yaklaşımla üretilsin (bugünkü gibi). Çapraz model, ölçüm sonuçlarından sonra değerlendirilsin.

**D5. Düşünme seviyesi ölçümle kesinleşsin.**
- Kademe 1'de «high» kararına katılıyorum; model kartı da bunu söylüyor.
- Ama kanıt ince: tek kaynak, 60 görevde 55'e 53.
- Öneri: ölçüm aracına bir kol eklenir: Kademe 1 «low» ile «high». Ölçü: geçen iş başına süre. Kalite eşitse hızlı olan kalır.

**D6. Kabul listesi tek hata noktası olmasın.**
- Listeyi model çıkarıyor; madde kaçırırsa bütün zincir eksik listeye göre «tamam» der.
- Öneri:
  - Liste iş kartında görünür; isterseniz düzeltirsiniz. İş bunun için beklemez.
  - Kritik işte başlamadan önce tek dokunuşla liste onayı.
  - Denetçi her zaman asıl isteğin birebir metnine de bakar; listede olmayan eksikleri de yazar.

**D7. Denetçi gerçekten bağımsız olabilir mi?**
- Aynı modelin temiz bağlamla denetlemesi yanlılığı tam gidermiyor.
- Fikir: yalnız denetim için, farklı aileden küçük bir model işlemcide çalışsın. 64 GB bellek buna yeter; ekran kartına dokunmaz.
- Kanıtı araştırmada (soru 5). Olumlu çıkarsa 2.1'e, belirsizse 2. faza.

**D8. Türkçede yabancı harf: yakalamak yetmez, önlemek gerek.**
- Tasarımdaki kapı yalnız yakalıyor; her yakalamada cevap yeniden üretiliyor.
- Öneri: üretim sırasında yabancı alfabe harfleri yasaklansın. Uygulanabilirliği araştırmada (soru 4). Kapı yine güvenlik ağı olarak kalır.

---

## 6. Sadeleştirmeler

- **Tıkanma bekçisi:** ilk hafta 4 sinyal yerine 2 (salınım, hata azalmıyor). Ham olaylar zaten kayıtta; diğer sinyaller sonradan aynı kayıttan hesaplanır.
- **Sıkıştırma anında ek hatırlatma:** çıksın. Sabit kural bloğu ve Kademe 3'ün temiz oturumu yeterli.
- **Enerji ölçümünün yedek yöntemi:** çıksın. Sayaç okunamazsa «ölçülemedi» yazılır.
- **İlk gün testleri:** tek dosya (`ILK-GUN.cmd`), tek rapor. Çift tıklarsınız; raporu ben okur, kararı tek satırla veririm.
- **Aç / kapa:** her yeni mekanizma ayardan tek tek kapatılabilir. Biri sorun çıkarırsa paket geri alınmadan o kapatılır.

---

## 7. Uygulama sırası (tek paket, içeride 3 dilim)

Paket tek kalır. İçeride sıra şöyle olur; her dilim kendi testleriyle biter.

**Dilim A: doğruluk çekirdeği**
- S1 (ajanın kendi testi), S3, S4, S7.
- Başarı kuralı, kabul listesi, D1 sırası, D2 sınıfları, en iyi hâli koruma.
- Claude / Gemini'ye sorma araçlarının ajandan çıkması.

**Dilim B: motor ve vekil**
- Yeni motor bayrakları; örnekleme ve düşünme bütçesi; sabit kural bloğu.
- S2 (düşüncenin geri gönderimi), S5 (süreler).
- «Durdur»un bütün süreçleri kapatması; Türkçe karakter güvenliği.

**Dilim C: profiller, kapılar, ölçüm**
- Görev profilleri ve araç alt kümeleri; kod dışı ucuz kontroller; S6 (dış klasörler).
- Enerji kaydı; üç modelli ölçüm aracı; `ILK-GUN.cmd`.

---

## 8. Araştırmaya verdiğim 8 soru

1. Modelin düşüncesinin geri gönderimi: OpenCode ve model sunucusunda doğru biçim, bilinen hata, bağlamı ne kadar doldurduğu.
2. Qwen4'te düşünmeyi kapatmanın hatasız yolu; hangi alan birleşimleri sunucu hatası veriyor.
3. Windows için en kararlı OpenCode sürümü (bugünkü 1.19.6 mı, yenisi mi); araç sunucusu ve sıkıştırma hatalarının durumu.
4. Türkçede yabancı harf sızıntısını üretim sırasında önlemenin denenmiş yolları.
5. Farklı aileden küçük bir denetçi modelin, aynı modelin kendi denetiminden gerçekten iyi olup olmadığı.
6. Qwen4'ün ajan işlerinde düşünme seviyeleri: başarı, süre, tur başına düşünme uzunluğu.
7. Çökme kaydının (#33673) güncel durumu; Windows'ta gerçek bellek ölçümleri.
8. Ajanın kolay test yazıp kendini geçirmesine karşı kullanılan sade kurallar; kod dışı işlerde kabul listesi çıkarmanın kanıtlı yöntemleri.

---

## Tamamlananlar

- GitHub'daki gerçek kodun incelenmesi.
- Opus'un üç cevabının değerlendirilmesi.
- 7 kod sorunu, 8 karar değişikliği, 5 sadeleştirme.

## Açık kalanlar

- 8 sorunun araştırma sonucu.
- Sonuca göre «Opus için kodlama talimatı» (tek dosya).
- Kodlama (Opus ile).

## Benden beklenen karar

1. **D2:** «Kanıtı yok» işlerde üç sınıf uygun mu? (Bilgi ve dosya işleri rozetle doğrudan teslim; yalnız kritik / geri alınamaz işte onay.)
2. **D7:** Araştırma olumlu çıkarsa, yalnız denetim için birkaç GB'lık ikinci küçük bir modelin Asıl bilgisayara indirilmesine razı mısınız?

Yanıt vermezseniz ikisini de «evet» sayıp talimatı öyle yazarım; kodlamadan önce yine göreceksiniz.
