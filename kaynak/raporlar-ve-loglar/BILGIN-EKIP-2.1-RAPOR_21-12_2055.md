# Bilgin Ekip 2.1 + Depo 2.0.2 — Teslim raporu

**Tarih:** 21.12.2026, 20:55
**Hazırlayan:** Claude (Opus)
**Dayanak:** `OPUS-KODLAMA-TALIMATI-2.1_21-12_1936.md` (Fable'ın son talimatı)

**Kurulum kararı:**

- Depo 2.0.2: **Kurulabilir** — `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.2.cmd`
- Bilgin Ekip 2.1.0: **Kurulabilir** — `BilginEkip-2.1.0_21-12_2055.zip` (Asıl bilgisayarda KUR.cmd). Kurduktan sonra ILK-GUN.cmd çalıştırılmalı.

---

## 1. Talep

21.12.2026, 19:37 — «Ek denetçi indirilsin, Opus'a çevirdim, başla.»

Fable'ın talimatındaki her şey kodlanacaktı. Tek değişiklik: Fable ek denetçiyi 2. faza bırakmıştı, siz indirilmesini istediniz. Bu yüzden bu sürüme girdi.

---

## 2. Size faydası (kısaca)

- **«Doğrulandı» artık gerçekten doğru demek.** Bu karar yalnız programın kendi yaptığı kontrollerle verilir. Ajanın yazdığı test kanıt sayılmaz. Ajan var olan bir testi değiştirirse iş kalır ve ne değiştirdiği size gösterilir.
- **Telefonda kabul listesi.** İsteğiniz maddelere bölünür (M1, M2…). Her maddenin yanında nasıl doğrulandığı yazar. Listeyi kendiniz düzeltebilirsiniz.
- **Ek denetçi.** Google'ın Gemma 4 modeli, ana modelden ayrı bir «göz» olarak çalışır. İşlemcide çalışır, ekran kartına dokunmaz. Denetçiler anlaşamazsa iş size «bakın» diye gelir; tahminle geçirilmez.
- **Daha hızlı başlangıç.** İlk deneme hafif düşünmeyle yapılır. Zorlanırsa derin düşünmeye geçer.
- **Güvenlik payı.**
  - Sonraki bir deneme işi bozarsa iş en iyi hâline döner.
  - İş klasörü dışındaki bir dosyaya dokunulmadan önce kopyası alınır.
  - «Durdur» düğmesi ajanın açtığı her şeyi kapatır.
- **Windows'ta araçlar çalışır.** OpenCode 1.19.3'e sabitlendi. Daha yeni sürümler Windows'ta araç çağrılarını bozuyordu.

---

## 3. Yapılanlar

### Bilgin Ekip 2.1.0

**Model ve kurulum**

- llama.cpp sabit sürüme bağlandı: **b13029**. Kurulum artık «en yeni»yi çekmiyor.
- Yeni model bayrakları:
  - MTP derinliği 1 (2 iken çökme riski vardı).
  - `--cache-reuse` kaldırıldı (bu modelde işe yaramıyor).
  - Bağlam 64K, KV önbelleği f16.
  - Düşünme bütçesi istek başına verilebiliyor; geri sarma için kontrol noktaları açık.
- **Geçiş:** Eski kurulumun ayar.json'a yazdığı eski bayraklar ilk açılışta bir kez yenilenir. Ne değiştiği `gunluk\goc-2.1.txt` dosyasına yazılır. Sizin elle yaptığınız ayarlara dokunulmaz.
- Ekran kartı denetimi: Model ekran kartını kullanmıyorsa (CUDA dosyası eksikse) açılmış sayılmaz. Açık bir hata verilir.
- İkinci model komutundaki eski hata düzeltildi («-fa on» bozuluyordu).
- **Ek denetçi indirme:** KUR.cmd bunu kendisi yapar.
  - Bellek 60 GB ve üstüyse: Gemma 4 26B-A4B (15,8 GB).
  - Bellek daha azsa: Gemma 4 12B (6,9 GB).
  - İndirme SHA-256 ile doğrulanır.

**Modele giden istekler**

- Her istek tek bir yerden hazırlanır.
- Düşünme ayarı çakışmaz. llama.cpp #33743'teki HTTP 500 hatasına yol açan alan bir daha gönderilmez.
- Adıma göre düşünme seviyesi:
  - İlk deneme: hafif (low)
  - Düzeltme: derin (high)
  - Temiz sayfa: en derin (xhigh)
- Bozuk araç argümanı onarılır.
- Türkçe cevaba karışan Çince / Kiril harf yakalanır ve cevap bir kez yeniden ürettirilir.

**Motor**

- Kesin kapı önce koşar. Her şey kesin geçtiyse ayrıca kontrol turu yapılmaz.
- Kanıtı bulunamayan maddeler için hedefli tur:
  - Ajan her madde için bir doğrulama komutu verir.
  - Komutu program çalıştırır.
  - Komut dosya yazıyor ya da siliyorsa kanıt sayılmaz.
- Denetçi: ana modelin 2 temiz örneği + ek denetçi.
  - Denetçi her «uygun» kararı için çıktıdan alıntı vermek zorunda. Program bu alıntıyı dosyada arar; bulamazsa madde düşer.
  - Denetçiler anlaşamazsa madde «belirsiz» olur.
- Tür kontrolleri:
  - PDF: boş sayfa, şifre
  - Word: doldurulmamış yer tutucu
  - Excel: hata hücresi
  - Video / ses: siyah, sessiz ya da bozuk
  - Kaynak bağlantısı: o işte gerçekten açılmış mı
  - Yabancı harf ve yarım bırakılmış iş
- En iyi hâl korunur.
- Bağlam %70 dolunca motor kısa bir devir notu yazıp yeni oturum açar.
- Tıkanma bekçisi şimdilik yalnız kayıt tutar, işi kesmez.
- İş türüne göre araç alt kümesi verilir.
- Claude ve Gemini'ye sorma ajanın elinden alındı; bunu yalnız motor yapar.
- Windows'ta ajan ve açtığı her şey tek bir «iş nesnesi» içinde çalışır. «Durdur» hepsini birden kapatır.
- Her iş için ekran kartının harcadığı enerji (Wh) kaydedilir.
- Her yeni düzenek `ayar.json` → `duzenek` altından tek tek kapatılabilir.

**Ölçüm araçları**

- **ILK-GUN.cmd (yeni):** Tek pencerede 10 ölçüm yapar, tek rapor yazar. Hiçbir ayarı değiştirmez.
- **OLC.cmd:** Artık hafif ve derin düşünmeyi de karşılaştırır. İkinci model ayarlıysa onu da karşılaştırır.

### Depo 2.0.2

- İş kartında **Kabul listesi** var. Her maddenin yanında nasıl doğrulandığı yazar. «Düzelt» ile değiştirilir; kayıt iki dokunuşla yapılır.
- Yeni durumlar:
  - 📦 **Teslim · kesin testi yok**
  - 👍 **Kabul ettiniz** («Kabul ediyorum» düğmesi, iki dokunuş)
- Depo da kuralı uygular: Kanıt kesin değilse «Doğrulandı» kaydedilmez, «Teslim» olur.
- Yeni düğmelerin hepsinin gizle / göster ayarı var.
- 2.0.2, 2.0.1'deki her şeyi içerir. 2.0.1 kurulmadığı için doğrudan 2.0.2 kurulur.

---

## 4. Testler ve sonuçlar

Bütün testler bu çalışma alanında (Linux) yapıldı. Gerçek RTX 4090 ve Windows'ta ölçülecekler ILK-GUN.cmd'de toplandı.

**2.1 motor testi — 72/72 hatasız.** Kapsadıkları:

- Düşünme ayarlarının istek gövdesi, vekil, dış dosya yedeği
- Model komutu, eski ayardan geçiş
- Kademeler, frenler
- Test oyunu: ajanın kendi testi «doğrulandı» dedirtmedi; var olan testi değiştirince iş kaldı
- Dosya yazan doğrulama komutu reddedildi
- Denetçi:
  - doğru alıntı → uygun
  - uydurma alıntı → madde düştü
  - anlaşmazlık → «bakın»
  - ek denetçi 3. oy olarak katıldı
- Yabancı harf, en iyi hâl, bağlam devri
- «Durdur» alt süreci de kapattı
- PDF / Word / Excel / video / kaynak kontrolleri
- Gerçek araç sunucusu oturumunda profil filtresi

**İşçi + Depo, SQLite ve PostgreSQL kipinde — hatasız.**

- Eski akış testleri: akış, onaysız çalışma, ekip API
- 2.1 işçi testi:
  - kritik iş «bakın» sonucu verdi
  - «Kabul ediyorum» çalıştı
  - maddeleri kesin olan iş «Doğrulandı» oldu
  - belge işi «Teslim» oldu
  - liste düzeltmesi işçiye ulaştı
  - Depo kuralı uygulandı
- Sunucu günlüğünde 0 hata.

**Gerçek OpenCode 1.19.3 + gerçek küçük model (Qwen3-1.7B, işlemcide) — 9/10.**

- OpenCode 1.19.3 indirildi ve imzası doğrulandı.
- Vekil üzerinden 7 istek gitti; düşünme ayarı hatası 0.
- Küçük model bozuk kod yazdı. Program bunu yakaladı, «bitti» demedi ve işi «danışma»ya bıraktı.
- Kalan 1 madde «program 5 yazıyor» idi. Küçük model kodu düzeltemediği için geçmedi; bu modelin yetersizliği, sistem hatası değil.

**Telefon görünümü (360 px):** Taşma yok. Ekran görüntüleri ayrıca gönderildi.

**Kod denetimi (ruff):** Temiz.

---

## 5. Gerçek denemede bulunup düzeltilenler

1. **JSON kısıtı düşünen modeli boğuyordu.** Gerçek modelde denetçi «{}» döndü ve her şeyi «karşılanmadı» saydı.
   - Düzeltme: Düşünme açıkken JSON kısıtı gönderilmiyor.
   - Sonuç: Aynı soruda doğru karar ve doğru alıntı geldi.
2. **Küçük model kabul listesini bozdu.**
   - Dosya adını çevirdi (rapor.md → report.md).
   - İstemdeki örneği kopyaladı.
   - «Kontrol» diye dosyaya YAZAN bir komut verdi.
   - Düzeltme: Modelin yazdığı kontrol ancak sizin isteğinizde birebir geçen dosya adına ve yazıya dayanıyorsa «kesin» sayılır. Modelden komut kontrolü hiç alınmıyor.
   - Sonuç: Kullanıcı testi olmayan basit kod işleri artık çoğunlukla «Teslim · kesin testi yok» olarak gelir. «Doğrulandı» için sizin «## Doğrulama» komutunuz, var olan testler ya da isteğinizde yazan dosya ve yazı gerekir. Bu bilerek seçilmiş, dürüst bir davranış.
3. **Kritik işte Depo onay bekletti.** Kabul listesinde para kelimesi (KDV, TL…) geçince Depo, onaysız kip açık olsa da onay istiyor. Bu bir hata değil, Depo'nun kendi kuralı. Testte onay telefondan verilmiş gibi yapılarak geçildi.

---

## 6. Doğrulanamayanlar (yalnız gerçek bilgisayarda)

Bunların hepsi ILK-GUN.cmd raporunda çıkacak:

- Windows iş nesnesi (Durdur)
- Windows'ta OpenCode 1.19.3 + araç sunucusu (20 çağrı)
- llama.cpp b13029'un gerçek bellek ve hızı; MTP kararlılığı
- Qwen4'te Türkçe yabancı harf oranı
- Gemma 4'ün işlemcide hızı ve doğruluğu
- Enerji (Wh) ölçümü

---

## 7. Süreler

- Kodlama (tasarımdan koda + düzeltmeler): ~45 dk
- Testler: ~70 dk. Bunun 20 dakikası gerçek küçük modelle işlemcide uçtan uca test.
- Toplam: 19:37 → 20:55, **1 sa 18 dk**
- Son başarılı tur: 2.1 motor testi ~1 dk; işçi + Depo testi ~2 dk.

---

## 8. Değişen dosyalar

**Bilgin Ekip**

- `program/bilgin_ekip/`
  - Yeni: `govde.py`, `kabul.py`, `denetci.py`, `kontrol.py`, `isnesnesi.py`, `enerji.py`, `ilk_gun.py`
  - Değişen: `motor.py` (baştan), `kodcu.py`, `llm.py`, `model.py`, `ayar.py`, `bilgin_mcp.py`, `isci.py`, `depo.py`, `olc.py`, `platform_kur.py`, `__main__.py`, `__init__.py` (2.1.0)
- `program/kurulum/kur.ps1`
- `ILK-GUN.cmd` (yeni), `OLC.cmd`, `OKU-BENI.md`

**Depo**

- `ayar.py` (2.0.2), `ekip.py`, `web.py`
- `statik/uygulama.js`, `statik/uygulama.css`, `statik/uygulama.html`

**GitHub**

- `neyapsakki/egemen` → `sistem/` güncellendi, kayıt `35956c6`.
- Testler `sistem/testler/motor/` altında.

---

## 9. Sunucu'ya yerleştirilenler

Hepsi bayt bayt doğrulandı.

- `C:\BilginDepo\guncelleme-2.0.2.zip`
- `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.2.cmd`
- `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.1.cmd` — artık «eski; 2.0.2'yi çalıştırın» diyen kısa bir dosya. Var olan dosyanın üzerine yazıldı.

Canlı Depo'ya, Korgun'a ve veritabanlarına dokunulmadı.

---

## Tamamlananlar

- Fable talimatının hepsi ve ek denetçi kodlandı.
- Testler hatasız (bir madde, küçük modelin yetersizliği).
- Paketler hazır. Depo paketi Sunucu'da. GitHub güncel.

## Açık kalanlar

- 2. faz:
  - düşünceyi modele geri gönderme
  - tıkanmada gerçek kesme
  - 96–128K bağlam
  - Excel'i yeniden hesaplayarak kontrol
- Gerçek donanım ölçümleri: ILK-GUN.cmd.
- `C:\BilginDepo\guncelleme-2.0.1.zip` artık gereksiz. Silmek isterseniz siz silin.

## Benden beklenen karar

Sizin yapacaklarınız:

1. **Sunucu'da Depo'yu güncelleyin:** `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.2.cmd` dosyasına çift tıklayın.
   - 5. adımda ücretsiz bulut sorusu çıkar; E ya da H deyin.
   - 5–10 dk sürer.
2. **Asıl bilgisayarda Bilgin Ekip'i kurun:** `BilginEkip-2.1.0_21-12_2055.zip` dosyasını açın ve içindeki `KUR.cmd` dosyasına çift tıklayın.
   - Model ve ek denetçi indirmesi uzun sürer.
   - Depo bağlama kodunu telefondan alın.
3. Kurulumdan sonra **ILK-GUN.cmd** dosyasına çift tıklayın (60–90 dk). Çıkan `ILK-GUN-RAPORU_….md` dosyasını bana gönderin.
4. Bir gece **OLC.cmd** çalıştırın.
5. **Bilgin Kaydet:** Mozilla hesabı açma ve eklentiyi imzalatma hâlâ sizde bekliyor.

Sizin onayınızı bekleyen soru:

- Basit işlerin çoğu artık «Teslim · kesin testi yok» olarak gelecek. «Doğrulandı» görmek istediğiniz işlerde isteğinize ne çıkması gerektiğini (dosya adı, içinde geçecek yazı) ya da «## Doğrulama» komutu yazmanız yeterli. Bu düzen uygun mu?
