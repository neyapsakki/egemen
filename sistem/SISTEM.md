# Bilgin kişisel yapay zekâ sistemi — genel harita

> **22.12.2026 notu:** Bu harita Bilgin Ekip 2.0 öncesinden kalmadır. Güncel ve ayrıntılı anlatım: `kaynak/00-BURADAN-BASLA.md` ve `kaynak/02-MIMARI.md`. (Bilgin Ekip artık tek ajan + test kapısı + kademe merdiveniyle çalışır; yönetici → uzman zinciri kaldırıldı.)

Furkan Bilgin'in kişisel, ticari olmayan, açık geliştirme projesi. Herkes inceleyebilir, kendi sistemine uyarlayabilir.
Parolalar, anahtarlar ve kişisel veriler bu depoda yoktur. Hepsi kullanıcının kendi bilgisayarlarındaki gizli dosyalardadır.

## Üç katman

**1. Telefon — Egemen uygulaması (`android/`)**
- 1.0.28'den beri yerli (Kotlin) uygulama; kodu `android/egemen-ekran`. Bölümler: Notlar, Tablolar, Hatırlatmalar, Depo. 1.0.26'ya kadar PocketPal AI (MIT) üzerindeydi.
- 1.0.33: mikrofon hep ekranda (`Ayar.mikHep`, `EkranServisi.hepMi/yerBul`, `YazMikrofonu.hepAcik`): klavye inince konuşma kesilmez, klavye açılmadan yazar, yazı yeri yoksa Egemen dinler. Gündelik sözler (`soz/Gundelik`: söylenen saatler, fiilsiz hatırlatma, kaydırma, liste, notlarda sorma, haber, uzaklık; `soz/Birim`), tablodan toplam (`tablo/Topla`), hava (Open-Meteo) ve döviz (TCMB) `Bilgi`'de. Güç düğmesine basılı tutunca dinleme (`AsistanActivity`, kullanıcı seçerse). `sistem/testler/kafa`: internetsiz modellerin söz anlama ölçümü.
- 1.0.34: internetsiz söz anlama. Kurallar tanımazsa `egemen/ekran/Kafa` (110 MB int8 ONNX, `kafa-modeli` dalı, sabit commit + SHA-256) 25 niyetten birini bulur; `soz/Anla` konu/zaman/tutarı çıkarır. ≥0,70 yapar (değiştiren işte önce sorar), kararsızsa seçtirir, «soru» ise uydurmaz. Seçilen cevap öğrenilir (`soz/Secim`, yalnız telefonda). `soz/Bol` + `EkranServisi.bolYap/kuyruk`: bir solukta söylenen iki üç iş sırayla yapılır, biri anlaşılmazsa söz bölünmez. Eğitim ve ölçüm: `sistem/testler/kafa`. `Isler.ozelGun` bayramlar (Diyanet 2027; sonraki yıl elle eklenir), `SayiSoz.gundelik` dolaylı hesap, `Anla.kayitDuz` tablo tutarı hep rakam.
- 1.0.35: konuşurken düzeltme ve pürüzler (`soz/Duzelt`: «yedide, yok pardon sekizde», «sekiz gibi», «bir buçuk saat sonra», «yarın sekizde ve akşam altıda»). Kısa bilgi sorusu (`soz/Soru` + `Bilgi.soru`): yalnız Vikipedi'deki cümle, bulunamazsa söylenir. Listeye virgülsüz söylenen kalemler ayrılır, «sütü aldım» işaretler (`defter/Kalem`), «listede ne kaldı», «kamp listesi oluştur …», «son notuma ekle …». Tutarı boş masraf satırları (`tablo/Topla.eksikler/doldur`). Anlaşılmayan sözler telefonda listelenir, kullanıcı isterse paylaşır (`Kafa.anlamadi`). Ayarlar inerken yeniden çizilmez (dokunuş kaçıyordu). Gün aşırı tekrar yok: yeni tür ister, Depo da değişmeli.
- 1.0.37 (1.0.36 yayımlanmadı): tek düğme (`YazMikrofonu.tikla/dokunma`): tek basış yazar, basılı tutma asistanı açar, üç basış menü (`EkranServisi.menuAc(mik)`). Asistan kipi (`Panel.kucuk`): sürekli dinler (`tur`), sesli cevap verir, yazılar alttaki kartta kalır, ✕'e kadar kapanmaz; 2 dk ses yoksa, müzik ya da görüşme başlarsa dinlemeyi bırakır. «Hep hazır beklesin» (`isin`): modeller bellekte. Alarm (`CalServisi`, `AlarmSes`): ses bildirimin değil servisin, alarm sesi en yükseğe alınır ve geri konur, şarkı seçilir, on dakika çalar; çalan hatırlatma `uyariCiz` kartıyla her uygulamanın üstünde ✕'e kadar durur; hatırlatma iki dokunuşla sessiz olur, alarm olmaz. `soz/Uyandir`, `soz/TarihYazi` («05.01.2027 saat 14:30»), sık saatler. Rehberden: `soz/Fiyat` (açılan sayfadan fiyat okuma), `Bilgi.arastir` + ekrandan okuma, açıklamalı haber, `Uygulamada.modelSec`, `soz/Ayikla` (dağınık sözden işler), `soz/Taninan` + `Pano`, `soz/Fis` + `Masraf`, hızlı düğme `HizliSoyle`. Denemeler: `alarm_test`, `asistan_mik`, `rehber_test`. Kenar paneli (`EkranServisi.kenarCiz`, `KenarGorunum`): dışarı itilen mikrofon çizgi olur, içeri çekince panel, basılı tutup taşıyınca düğme. Deneme: `kenar_test`. Arayla tekrar: `Tekrar.arayla` («gün aşırı», «iki haftada bir», «altı ayda bir»).
- 1.0.32: konuşma arasında susunca söz dikkatli yeniden okunur (`TelefonTanima.ara`); tanınmayan soluk yazı kendiliğinden öğrenilir (`Oturum.ilkYazi`). Paylaşılan sesli mesaj telefonda yazıya dökülür (`SesliMesajActivity`, `SesDosya`, `yaz/Indir16`). Not kilidi (`defter/Kilit`, telefonun kendi kilidiyle; yalnız gösterimde gizler), haftalık yedek ve geri alma (`Yedek`), bütün notlardaki yapılacaklar tek listede, seçilen yazıdan hatırlatma (`SecHatirlatActivity`), tabloda kart görünümü.
- 1.0.31: klavye mikrofonu hâlini yalnız renkle gösterir (kırmızı dinliyor, mavi bitti), kapanınca oturum da biter; tarayıcıdaki sohbet kutularının soluk yazısı yazı sayılmaz (`KutuYazi`, kendiliğinden öğrenir). Notta boş yere dokununca imleç oraya gelir (`NotYazi.altaIn`), satır içi hesap / telefon / IBAN önerisi (`soz/SatirIci.kt`), resim olarak çıktı. Yardımcı: tabloya satır ekler (`tablo/SatirKoy.kt`), haber ve kısa bilgi getirir (`Bilgi.kt`), internet yoksa sonra bakıp nota yazar (`Kuyruk.kt`), «kardeşim» kim öğrenir. Hatırlatma, yeniden başlayan telefonda kilit açılmadan da çalar.
- 1.0.30: gönderilen mesaj kutuya geri yazılmaz (`yaz/Oturum.kt`: dinleme başlarken duran yazı da izlenir, söz yokken yazılmaz, 20 sn ses gelmezse kapanır). Uygulama içi işler `soz/Uygulamada.kt` (arama, çalma, yol tarifi, «ilk videoyu aç», ayar sayfaları, WhatsApp sohbeti). Çok notta hızlı liste ve arama; Depo'ya ulaşılamayınca 30 sn–30 dk artan aralıkla denenir.
- 1.0.29: yazı yerine dokununca önce mikrofon gelir (`ekran/Giris.kt`), aynı yere ikinci dokunuşta klavye; ayarı Ayarlar → Mikrofon. Yabancı adlar okunuşundan yazılır (`yaz/Adlar.kt`, liste `kaynak/adlar`). Word, sunum, PDF, Markdown, Excel dosyaları paylaşınca ya da açınca not / tablo olur (`ekran/Paylasim.kt`).
- Her şey telefonda durur, internetsiz çalışır; Wi-Fi varken Depo'nun `/v1` kapısından cihaz anahtarıyla eşitlenir.
- Konuşma telefonda yazıya döner. Titreşim yok.

**2. Sunucu (7/24 açık dizüstü, Windows) — `sistem/depo`**
- Bilgin Depo (Python / Starlette). İçinde şunlar var:
  - notlar, dosyalar, blog, video
  - sesle not (Whisper, ekran kartında)
  - hatırlatma bildirimleri
  - Asistan (iş kuyruğu)
  - **Egemen** ekranı: konuşarak ya da yazarak asistan
- 2.0'dan itibaren veriler Depo'nun **kendi PostgreSQL 18**'inde durur (yalnız 127.0.0.1:5433).
  - Fırın programının veritabanından tamamen ayrıdır.
  - Gece yedekleri SQLite dosyası olarak 10 TB diske yazılır.
- Egemen'in beyin seçimi:
  - komutlar (hatırlat, not al, bilgisayarı uyandır) kuralla, yapay zekâsız ve hatasız yapılır;
  - genel sorular ücretsiz buluta gider (FreeLLMAPI);
  - kişisel bilgi içeren sorular yalnız Asıl bilgisayarda işlenir.
- Silen ya da değiştiren sesli komutlar iki dokunuşla onay ister.

**3. Asıl bilgisayar (RTX 4090) — `sistem/bilgin-ekip`**
- Bilgin Ekip işçisi işleri Depo'dan kendisi çeker; dışarıya açık kapı yok.
- Yerel model llama-server (Qwen 35B-A3B sınıfı).
- Zincir: yönetici → uzman → denetçi → danışman.
- Ayrıca: MCP araçları, Agent Skills, OpenCode, Telegram, sabah bülteni, hafıza.
- Egemen soruları için hızlı yol vardır: zincire girmeden tek model çağrısıyla cevap verilir.

## Klasörler

- `/` (kök) — Egemen telefon uygulaması. Neyin değiştiği `EGEMEN.md`'de, derleme `.github/workflows/egemen-apk.yml`'de.
- `sistem/depo` — Sunucu programı. Yeni dosyalar:
  - `jarvis.py` — Egemen
  - `pgvt.py` — PostgreSQL katmanı
  - `vt_tasi.py` — SQLite ↔ PostgreSQL taşıma
  - `pg_kur.py`
- `sistem/bilgin-ekip` — Asıl bilgisayar programı (`KUR.cmd` ile kurulur).
- `sistem/bilgin-kaydet` — Firefox (Android) eklentisi: sayfanın seçilen kısmını Depo'daki nota kaydeder.
- `sistem/kurulum` — Sunucu güncelleme betikleri (tek tıkla, yönetici izniyle).
- `sistem/testler` — Otomatik testler. Sahte model ve sahte bulutla çalışır; gerçek veri yoktur.
- `sistem/tanitim` — Tanıtım videolarını üreten betik.
- `sistem/belgeler` — Mimari anayasa, değerlendirmeler, kararlar.

## Katkı

Öneriler «Pull request» olarak gönderilebilir. Değişiklikler kullanıcının onayıyla birleştirilir.
