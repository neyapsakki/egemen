# 6 · Çalışma kuralları — Furkan Bey'le nasıl çalışılır

Bu kurallar Furkan Bey'in sohbetlerde açıkça söyledikleridir. Yeni bir yapay zekâ ya da mühendis işe başlamadan önce okumalıdır.

---

## Anayasa

- `ANAYASA.md`'deki dokuz kabiliyet hiçbir sürümde çıkarılmaz ya da gevşetilmez. Değiştirme yetkisi yalnız Furkan Bey'dedir.
- Bilgin Ekip'te değişiklik yapan, teslimden önce `python -m bilgin_ekip anayasa` ile dokuzunu denemelidir.

## İletişim

- **Her zaman Türkçe.** İngilizce cevabı anlamıyor.
- **Kısa, öz, sade.** Önce ne işe yarayacağını ve ona faydasını söyle; program / araç adı yığma.
- «Abi» deme; hitapsız, saygılı üslup.
- Kod bilgisi yok: kurulum ve komut işlerinde **her adımı ayrıntılı** anlat (nereye tıklanacak, ne yazılacak, ekranda ne görünecek, ne kadar beklenecek).
- **Soruları Markdown (.md) dosyası olarak** ver, seçenek kutusuyla değil.
- Söylenen her önemli şey ayrıca .md dosyası olarak da verilsin (yazılım ekibine ve başka yapay zekâlara veriyor).
- .md dosyaları **telefondan okunacak**: sağa kayan geniş tablo yok, aşağı kaydırarak okunur.
- Dosya adlarına **teslim saati** konur (ör. `RAPOR_21-12_2055.md`).

## İşe başlama

- **«Başla» demeden hiçbir işe başlanmaz.** Önce birlikte düşünülür: ne olacak, var olan düzenle çakışır mı.
- Kritik değişikliklerde (fiyat, hesap, kasa, eşitleme) önce **örnekle** anlat. Furkan Bey yanlış söylemiş olabileceğini, dikkatli teyit gerektiğini belirtti.
- Yalnız açıkça onaylanan kapsamda ilerle. Başka yapay zekâların önerilerinden hangisinin uygulanacağını Furkan Bey ayrıca söyler.
- **Varsayımla iş yapma.** Verileri kendin doğrula; gerekirse bilgisayardan ekran görüntüsü al (izni var).
- Bir özellikte bariz eksik varsa (ekleme varsa kaldırma düğmesi gibi), sormadan tamamla.

## Teslim

- Her teslimde **iki .md dosyası**:
  1. **Rapor:** önceki sohbeti okumayan biri anlayabilmeli. İçinde: talep, ne yapıldı, ortam / sürüm, değişen dosyalar, testler ve somut sonuçları, başarısız denemeler, doğrulanamayanlar. Kopyada yapılanla canlıya uygulanan ayrı yazılır. Sonunda **«Tamamlananlar», «Açık kalanlar», «Benden beklenen karar».**
  2. **İşlem logu:** yapılan her işlem tek tek, tarafsız.
- **Kurulum kararı tek satır:** «Kurulabilir + paket adı» ya da «Kurma + somut neden».
- **Kurulum düğmesine Furkan Bey basar.**
- **Süreler:** başta tahmini kodlama ve test süresi; sonda gerçek kodlama, test ve toplam süre.
- **Tek paket:** istenen her şey tek sürümde; ayrı ayrı sürüm yok.
- **Kullanıcı ayarları korunur:** görünüm, düğme yerleri ve adlar yeni sürümde aynen kalır; yalnız istenen değişir.

## Test

- Hatasız geçmiş testler yeniden koşturulmaz.
- Testler mümkünse kodlamadan sonra yarım saatte (en çok ~1 saat) bitsin. Veriler yerinde ve program sağlıklıysa doğrudan teslim; abartma.
- Test süresi için onay isteme; süreyi yalnız bilgi olarak yaz.
- Ağır yük testleri (50 eşzamanlı kullanıcı vb.) küçük güncellemede değil, haftalık tam turda.

## Bilgisayar işleri

- Sunucu'da Furkan Bey'in çift tıklayacağı dosyalar: `C:\BilginDepo\sunucu-denetim\`.
- Çok sayıda ayrı .cmd verme; **hepsi tek .cmd'de**, ayar sayfalarına sokmadan. Her değişiklikle birlikte bir `GERI-AL` dosyası verilir.
- Sunucu'yu telefondan kullanıyor: **Esc gibi tuş gerektiren pencere yok.**
- Kurulumlar mümkünse **sorusuz** olsun; takip etmek ve Enter'a basmak istemiyor.
- Programlarını kapatma. Ekranı görerek yönlendirirken iş bitene kadar çıkma.
- Bir kez adam akıllı kurulsun, ömürlük kalsın; sık bakım isteyen çözüm istemiyor.
- Kendisi bilgisayar başında olmayabilir; sürekli «Allow»a basmak zorunda kalmamalı.

## Tasarım

- Resmî, ciddi, düzenli görünüm («mühim işler yapıyoruz»); çocuksu değil.
- Sade, liste şeklinde; yazılımdan anlamayan çalışanlar da kendi başına kullanabilmeli.
- Yazı ve rakamlar ekrandan taşmasın (9999'a kadar); ekranda gereksiz yazı, şerit, geri sayım yok.
- Düğmelerin mümkün olduğunca gizle / göster ayarı olsun.
- Önemli düğmelerde **iki dokunuşla onay** (ilk dokunuş «Emin misiniz?», ikinci dokunuş kabul).
- **Titreşim yok.**

## Güvenlik ve gizlilik (değişmez)

- Parola, anahtar, jeton, IBAN, TC, kart numarası, müşteri bilgisi: sohbete, rapora, GitHub'a **asla** girmez.
- Furkan Bey'in yazdığı API anahtarlarını yapay zekâ görmez; kendisi yapıştırır.
- Canlı Korgun veritabanına, kasaya ve İşbaşı'na dokunulmaz; yalnız kopyada çalışılır.
- Furkan Bey'in Windows parolası ve Apollo parolası yalnız onun tarafından yazılır.
- İş başına ücretli API yok. Claude girişi başka araca verilmez; yalnız resmî `claude -p`.
- claude.ai ya da gemini.google.com'u tarayıcıyla otomatikleştirmek yok. Birden çok ücretsiz hesabı sırayla kullanmak yok.
- YouTube / telifli içerik indirme, korsan IPTV, yetişkin içerik yok.

## Modeller ve iş bölümü

- **Fable:** değerlendirir ve önerir. Kullanım hakkı az; Fable'dayken tutumlu çalışılır.
- **Opus:** kodu yazar ve uygular.
- Kodlamaya geçilirken «Opus'a geçin» diye haber verilir.

## Sürekli hatırlatma

- **Bilgin Kaydet** (Firefox eklentisi) işi her sohbette Furkan Bey'e hatırlatılır. 22.12'de iptal edilip edilmeyeceği sorusu açık (bkz. `05-DURUM-VE-YAPILACAKLAR.md`).
- Hatırlatmalarda yalnız Furkan Bey'in yapması gerekenler hatırlatılır.
