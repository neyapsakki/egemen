# Bilgin Ekip + Depo 1.9.0 + Bilgin Kaydet — Rapor

21.12.2026 01:20 · Hazırlayan: Claude · 5. tur (iyileştirme turları sürüyor)

---

## Kısa öz

İstediğiniz üç parçanın kodlaması bitti ve denendi:

1. **Depo 1.9.0** (Sunucu): altta yeni **Asistan** sayfası, telefondan Asıl bilgisayara iş verme, onay, uyandırma.
   Bir de Bilgin Kaydet desteği.
2. **Bilgin Ekip 1.0** (Asıl bilgisayar): kendi yapay zekânız. Yönetici + uzmanlar + denetçi + danışman.
   Tek **KUR.cmd** ile kurulur.
3. **Bilgin Kaydet 1.0** (telefondaki Firefox eklentisi): sayfanın seçtiğiniz kısmını, resimleriyle, düzenleyip notunuza kaydeder.

Canlı sisteme **hiçbir şey kurulmadı**. Kurulum düğmesine siz basacaksınız.

---

## Kurulum kararı

- Depo 1.9.0 → **Kurulabilir** · `C:\BilginDepo\GUNCELLE-1.9.0.cmd` (Sunucu'ya kondu, çift tıklayın)
- Bilgin Ekip 1.0 → **Kurulabilir** · `BilginEkip-1.0.0.zip` → içindeki **KUR.cmd** (Asıl bilgisayarda)
- Bilgin Kaydet 1.0 → **Önce imzalatılmalı** (Mozilla, bir kez) · `bilgin_kaydet-1.0.0.zip`

**Süreler:** kodlama ~45 dk · testler ~30 dk (bir kısmı kodlamayla aynı anda) · toplam ~1 sa 15 dk.

---

## 1. Depo 1.9.0 — Asistan sayfası

![Asistan](EKRAN-asistan-liste.jpg)

- Üstte **Asıl bilgisayar**: 🟢 Hazır / ⚪ Kapalı. Kapalıysa **Uyandır** düğmesi çıkar.
- Ortada kutu: «Ne yapılsın?» yazıp **Gönder**. Tür seçmezseniz yönetici kendisi seçer.
- Altta işler listesi ve durumları.

![İş ayrıntısı](EKRAN-asistan-is.jpg)

- Bir işe dokununca: adımlar (canlı akar), **onay kartı** (irsaliyedeki gibi iki dokunuş), sonuç ve **doğrulama kanıtı**.
- Zorlanırsa: **⬇ Danışma dosyasını indir** → Claude'a / Gemini'ye verin → gelen talimatı yapıştırın → **Talimatı uygula**.

![Menü](EKRAN-asistan-menu.jpg)

- ··· menüsü: Asıl bilgisayarı bağla, **Ekran kartını boşalt (oyun için)**, Modeli yeniden yükle, **Asıl bilgisayarı uyut**.
- Bu menü satırları Ayarlar → görünümden gizlenebilir.

Durum adları: Sırada · Çalışıyor · Onay gerekiyor · ✅ Doğrulandı · 💬 Cevaplandı · ⚠ Doğrulanamadı · ❓ Danışma gerekiyor · ❌ Başarısız · ✋ İptal.

**Önemli kural:** «Doğrulandı» yazması için denetçinin **kanıtı** gerekir. Kanıt yoksa Depo kendisi «Doğrulanamadı» yazar.
Yapılmayan işe «yaptım» denemez.

Üyeler (eklediğiniz kişiler) Asistan sayfasını görmez.

---

## 2. Bilgin Ekip 1.0 — Asıl bilgisayardaki yapay zekâ

**Model:** Qwen4-35B-A3B (Aralık 2026, 24 GB ekran kartı için en güçlü yerel kod modeli). Ücretsiz, sizin bilgisayarınızda.

**Ekran kartından en yüksek verim için yapılanlar:**

- Modelin 11,5 GB'lık «engram» tablosu SSD'den okunur → ekran kartında yer açılır.
- **MTP** (modelin kendi içindeki tahmin katmanı) → yazma ~1,3 kat hızlanır.
- **Uzman önbelleği** → 4090'da yazma hızı ~70'ten ~130 kelime-parçası/sn'ye çıkabilir (üreticinin ölçümü).
- **Ayar bulucu:** kurulumda birkaç ayar sırayla denenir, **sizin bilgisayarınızda en hızlı olan** seçilir.
- Model hep hazır bekler (soğuk başlatma yok). İsterseniz telefondan «ekran kartını boşalt» denir.
- Ekran kartı zaman aşımı 60 sn (uzun hesaplarda sürücü sıfırlanmaz), Defender model dosyasını taramaz.
- İşlemci: 13900K'nin 8 performans çekirdeği kullanılır; model «normalin üstü» öncelikte (oyun / masaüstü kasmasın).

**Ekip nasıl çalışır:**

1. **Yönetici** planlar (doğrulanabilir başarı ölçütleriyle).
2. **Uzman** yapar: kod / bilgisayar / belge / notlar / araştırma.
3. **Denetçi** kuşkuyla kontrol eder (dosyayı açar, testi çalıştırır).
4. **Danışman** yalnız 3 anda bakar: plan, üst üste hata, bitirmeden önce. Varsayılan **yerel ve ücretsiz**.
   «Dış model (API)» seçeneği kodda hazır ama **kapalı**; açılırsa aylık bütçe sınırı vardır.
5. Talimatla başarılan iş **beceri** olur; benzer işte kendiliğinden hatırlanır.

**Eller (araçlar):** dosya okuma / yazma / arama / taşıma, PowerShell komutu, PDF / Word / Excel okuma,
internet araması (SearXNG varsa o + DuckDuckGo + Vikipedi), sayfa okuma, **gerçek tarayıcı** (ayrı profil),
Depo notlarında arama ve nota yazma.

**Güvenlik:** silme / taşıma / kurma / kayıt defteri / «Gönder-Satın al-Giriş» → telefona onay.
«Sil» aslında `cop` klasörüne taşır. Parola kutusuna asla yazmaz. Windows klasörüne dokunamaz.

**Sınav seti:** SINAV.cmd → 8 gerçek görev (Python ×2, C#, C++, dosya düzenleme, Excel, PDF, araştırma),
sonucu **model değil Python denetler**. Aynı görevler `GOREVLER.md`'de → Claude'a da verip karşılaştırırsınız.

---

## 3. Bilgin Kaydet 1.0 — Firefox eklentisi

![Panel](EKRAN-bk-2-panel.jpg)

Sayfanın sağ altında 📝 düğmesi. Dokununca:

- **Seçili yazıyı kaydet** (yazıyı seçtiyseniz)
- **Bir kısmını seç** → paragraflara / resimlere dokunun, yeşil olur
- **Sayfanın tamamı** (menü, reklam, alt bilgi alınmaz)
- **Yalnız adresi kaydet**

![Seçim](EKRAN-bk-3-secim.jpg)

![Önizleme](EKRAN-bk-4-onizleme.jpg)

**Önizleme:** yazıların içinden istemediğiniz kelimeleri silersiniz, istemediğiniz parçayı × ile çıkarırsınız
(↶ Geri al var). **⬇ Markdown** ile dosya olarak da indirirsiniz. Sonra **Kaydet**.

![Bekleyen](EKRAN-bk-5-bekleyen.jpg)

- İnternet yoksa kayıt telefonda bekler, bağlantı gelince **kendiliğinden** gider.
- Not silinmişse kayıt kaybolmaz; ayarlardan başka nota gönderilir.
- Notta en altta «🔗 Kaynak: sayfa adı — adres · saat» satırı durur.
- Düğme bir sitede istenmezse «Düğmeyi bu sitede gizle». Firefox menüsünden yine açılır.

![Ayarlar](EKRAN-ayarlar-kaydet.jpg)

Depo → Ayarlar'da yeni kart: eklentiyi indir, bağla, imzalı dosyayı yükle.

---

## Sizin yapacaklarınız (sırayla)

**A. Sunucu'da (1 dk):**

1. `C:\BilginDepo\GUNCELLE-1.9.0.cmd` → çift tık → bir tuş.
2. Telefonda Depo'yu yenileyin; altta **Asistan** çıkar. Ayarlar → Sürüm **1.9.0**.

Geri almak gerekirse: `C:\BilginDepo\GERI-AL-1.8.4.cmd` (güncelleme oluşturur).

**B. Asıl bilgisayarda (bir kez; model indirmesi uzun):**

1. Bu sohbeti Asıl bilgisayarda açıp `BilginEkip-1.0.0.zip`'i indirin, ayıklayın.
2. **KUR.cmd** → Evet → soruları cevaplayın (ZIP içindeki `OKU-BENI.md` adım adım anlatır).
3. Kod sorunca: telefonda **Depo → Asistan → ··· → Asıl bilgisayarı bağla**.
4. BIOS'ta uzaktan açma ayarı (bir kez, OKU-BENI.md'de): «Power On By PCI-E» = Enabled.
5. Uygun bir anda bilgisayarı bir kez yeniden başlatın.

**C. Bilgin Kaydet (bir kez):**

1. Bilgisayardan **addons.mozilla.org/developers** → Mozilla hesabınızla girin (2 adımlı doğrulama sizde).
2. «Submit a New Add-on» → **«On your own»** (kendi dağıtımım) → `bilgin_kaydet-1.0.0.zip`'i yükleyin.
3. Birkaç dakika sonra imzalı `.xpi`'yi indirin.
4. Depo → Ayarlar → Bilgin Kaydet → **⬆ İmzalı .xpi yükle**.
5. Telefonda Firefox: Ayarlar → Firefox Hakkında → logoya 5 kez dokunun → geri → **«Install extension from file»**
   → Depo'dan indirdiğiniz .xpi.
6. Depo → Ayarlar → **«Bu telefondaki eklentiyi bağla»** → iki dokunuş. Bitti; ömürlük.

Sonraki sürümler Firefox'ta **kendiliğinden** güncellenir (Depo'dan).

---

## Testler ve somut sonuçlar

Hepsi sandbox'ta, kurgusal verilerle (gerçek müşteri / not yok).

- Depo Asistan API: **44 / 44** (3. turda) (eşleştirme, tek kullanımlık kod, 5 yanlış denemede kodun iptali, işçi yalıtımı, onay, iptal,
  danışma → talimat → yeniden, kanıtsız «bitti» reddi, nota yazma onayı, üye erişemez, eklenti güncelleme dosyası)
- Bilgin Kaydet sunucu: **26 / 26** (anahtar yalnız 3 yolda geçer, sınırlar, yarım kayıt yok,
  10 eşzamanlı kayıt karışmadı, xpi yükleme)
- Bilgin Kaydet eklenti uçtan uca (gerçek tarayıcıda): **45 / 45** (seçim, önizleme, kelime silme, × ve geri al,
  Markdown, tembel ve blob resimler, internet yokken bekletme, silinmiş not, düğme gizleme, masaüstü sitede düğme boyu)
- Ekip akışı (Depo + işçi, senaryolu model): **32 / 32** (5. turda) (onay reddi, iptal, danışma dosyası, talimat → beceri,
  telefondan komut, internet kopunca sonucun diske yazılıp sonra gitmesi, gizli bilgi temizliği)
- **Gerçek model** (llama.cpp + küçük Qwen3-1.7B, işlemciyle): araç çağırma biçimi doğru; bir denemede iş
  **doğrulandı**, ötekinde küçük model beceremedi ve sistem dürüstçe **«danışma»** dedi («yaptım» demedi).
- **Ayar bulucu** gerçek llama.cpp ile: 3 ayar denendi, ölçüldü, kaydedildi.
- KUR.ps1: PowerShell sözdizimi temiz; Windows PowerShell 5.1 uyumluluk denetimi temiz (1 bayrak düzeltildi).
- Eski Depo testleri (1.1–1.6): sonuçlar 1.8.4 temeliyle **birebir aynı** (yeni bozulma yok; eskiyen birkaç test
  zaten 1.8.4'te de geçmiyordu).
- Paket Sunucu'ya kondu ve geri okunarak **birebir aynı** olduğu doğrulandı.

---

## Testlerde bulunup düzeltilenler

- Eklenti anahtarı Depo'ya eklenti dosyası yükleyebiliyordu → anahtar artık yalnız 3 yolda geçer.
- Yanlış eşleştirme kodları, aynı ev internetinden girişinizi de kilitleyebilirdi → artık yalnız o kod iptal olur
  (5 yanlışta), girişinize dokunulmaz.
- Talimatla gelen işte denetçi talimatın «Doğrulama» bölümünü görmüyordu → eklendi.
- Küçük model uydurma yol yazdı (`/workdir/...`) → telefona boşuna onay gitmesin diye reddedilip doğrusu söylenir.
- Model aynı adımı tekrar tekrar deniyordu → 3. tekrarda uyarılır, 5.'de döngü kesilir.
- Hız ölçümü uzun belgeyi iki kez okuyordu → yarıya indi; %3'ten küçük fark «gürültü» sayılıp sade ayar seçilir.
- Açılış görevi parolasız çalıştığı için Windows'un kullanıcı şifrelemesi (DPAPI) açılamazdı → bilgisayar kapsamı +
  klasör izni kısıtlaması.

---

## Dürüstçe: doğrulanamayanlar

- **Windows'a özgü kısımlar** (KUR.ps1'in kendisi, zamanlanmış görev, uyandırma, ekran kartı) burada çalıştırılamadı;
  Asıl bilgisayar bağlantımda değil. Sözdizimi ve uyumluluk denetlendi. Bir adım takılırsa KUR durur, nedenini
  `E:\BilginEkip\kurulum-raporu.md`'ye yazar; yeniden çalıştırınca kaldığı yerden sürer.
- **Qwen4'ün sizin 4090'daki gerçek hızı** ölçülmedi (burada ekran kartı yok). Ayar bulucu kurulumda ölçecek.
- Firefox Android'de eklentinin **gerçek telefonda** denenmesi sizin kurulumunuzla olacak.
- «En az senin kadar kaliteli»: yerel model bugün Claude düzeyinde değil. Sınav seti farkı **ölçmek** için kondu.

---

---

## 2. turda eklenenler (00:55 → 01:00)

- **Asistan'a sesle iş verme:** kutunun yanında 🎤. Söylersiniz, yazıya döner; Sunucu'nun büyük modeli
  sonra yazıyı düzeltir. Ses kaydı saklanmaz. (Depo'nun notlardaki ses tanıması kullanılır.)
- **Model çökerse kendini toparlar:** iş sırasında model sunucusu kapanırsa ekip onu yeniden başlatıp devam eder
  (gerçek llama.cpp ile denendi: öldürüldü → 5,6 sn'de toparlandı, cevap verdi).
- **KUR.cmd sağlamlaştırıldı:** Windows PowerShell 5.1'in bilinen bir tuzağı (hata yazan programlar kurulumu
  durdurabiliyordu) giderildi; model indirmeden önce disk yeri denetlenir; Depo henüz 1.9.0 değilse açık uyarı verir.
- Depo 1.9.0 paketi Sunucu'da güncellendi ve geri okunup birebir aynı olduğu doğrulandı.

## 3. turda eklenenler

- **Ekibin ürettiği dosyalar telefona gelir:** iş bitince yazdığı programlar, belgeler ve ekran görüntüleri
  Depo'daki işin altında listelenir; dokununca telefona iner (her biri en çok 15 MB). Kullanıcının öteki
  dosyaları gönderilmez; yalnız ekibin o işte yazdıkları.
- **Model durumu Asistan'da görünür:** «🟢 Hazır · iş #12 yapılıyor» ya da sorun varsa
  «⏳ Açık · model: hata: …» (ör. model henüz inmemiş). Uzun yazı ekrandan taşmaz.

![Model durumu](EKRAN-asistan-model-durumu.jpg)

Test: Asistan API **44 / 44** (dosya adı yol oyunu, boş dosya, 15 MB sınırı, girişsiz indirme reddi eklendi),
ekip akışı **29 / 29** (üretilen dosyanın Depo'ya gelmesi ve indirilmesi eklendi).

## 4. tur: ek denetimler (kod değişmedi)

- **Tarayıcı eli** gerçek tarayıcıda: **10 / 10** — sayfa açma, kutuya yazma, düğmeye basma, sayfa geçişi, ekran görüntüsü;
  parola kutusuna yazmadı; «Gönder» telefondan onay istedi, reddedilince basmadı.
- **Dosya / komut / belge araçları ve sınav puanlayıcıları:** **27 / 27** — doğru çözümleri (Python, Türkçe İ/ı, fatura,
  klasörleme, Excel, PDF, C++, C#) geçiriyor, yanlışları (ör. Türkçe «I→ı»yı bilmeyen kod) bırakıyor. Yani sınav puanı güvenilir.

## 5. tur: modelle konuşmanın sağlamlaştırılması

Qwen modelleri ve llama.cpp ile ilgili bilinen sorunlar araştırıldı. İkisine karşı önlem alındı:

- Bazı llama.cpp sürümlerinde modelin «şu aracı kullan» isteği düşünce bölümüne düşüyor ve kayboluyor.
  Ekip artık orada da arıyor.
- Qwen'in yeni araç biçimi (`<function=…><parameter=…>`) sunucu çözemezse yazıya düşüyor. Ekip artık bunu da okuyor
  (dosya içerikleri bozulmadan).
- Uzun işlerde bağlamın dolması sınandı: eski büyük çıktılar kısalıyor, son 8 adım olduğu gibi kalıyor.

Test: ekip akışı **32 / 32** (bu üç durum eklendi). Depo değişmedi; yalnız `BilginEkip-1.0.0.zip` yenilendi.

## Tamamlananlar

- Depo 1.9.0: Asistan sayfası, işçi uçları, uyandırma, telefondan komut, Bilgin Kaydet sunucu tarafı, xpi yükleme / güncelleme
- Bilgin Ekip 1.0: ekip, araçlar, tarayıcı, danışman (4 kip), danışma dosyası, beceriler, sınav seti, ayar bulucu, KUR.cmd
- Bilgin Kaydet 1.0: düğme, not seçimi, seçim modu, önizleme / düzenleme, Markdown, çevrimdışı kuyruk, ayarlar sayfası

## Açık kalanlar

- Ses / video işleri ekipte yok (2. sürüme bırakıldı)
- Depo görünüm yenilemesi: 6 sorunuz cevap bekliyor (`DEPO-GORUNUM-ONERI_20-12_1932.md`)
- Korgun 78.6 kurulumu ve 78.5 raporundaki 5 soru (önceden)

## Benden beklenen karar

1. Depo 1.9.0'ı kuralım mı? (GUNCELLE-1.9.0.cmd)
2. Asıl bilgisayara KUR.cmd ne zaman? (model indirmesi uzun; başında olmanız gereken süre ~5 dk)
3. Asıl bilgisayar boşta kalınca kendiliğinden uyusun mu? (Şimdilik sizin Windows ayarınıza dokunulmadı.)
4. Onaysız yazılabilen klasörler: Masaüstü, Belgeler, İndirilenler yeterli mi?

Ben bu arada iyileştirme turlarına devam ediyorum; «dur» diyene kadar.
