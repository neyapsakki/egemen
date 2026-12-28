# İşlem logu — Anayasa, dokuz kabiliyet (22.12.2026, 12:53–13:40)

Saatler yaklaşıktır. Deneme ortamı: Claude'un Linux çalışma alanı.

## Hazırlık ve kodlama
- **12:46** Plan dosyası alındı, kaydedildi, bizdeki kodla karşılaştırıldı. Dokuz eksik çıktı.
- **12:53** «Başla» verildi. Bilgisayardaki indirmeye dokunulmadı.
- Dokuz kabiliyet yazıldı. Resim için stable-diffusion.cpp ve Z-Image-Turbo seçildi.
- Gerçek modelle ilk resim (384×384, işlemcide 147 sn): «SICAK EKMEK» doğru çıktı.
- OpenCode ile 11 denetim: geçti.

## Denemeler
- **Derin test, 1. koşu:** hata verdi. Bir gerçek hata (aynı araya düşen eklemelerin sırası), dört test yazım hatası.
- **2. koşu:** 41 geçti, 2 kaldı. İkisi de gerçek hata: çalışmamış komut beceriye giriyordu; iş geçmişindeki kalıp sözler çelişki aramayı bozuyordu. Düzeltildi.
- **3. koşu:** 43 / 43.
- Eski testler: motor 72, beceri 26, uzman 47, OpenCode 6, bağlantı 15 denetim; hatasız. İşçi testleri ilk denemede deneme sunucusu açık olmadığı için başlamadı; açılınca hatasız.
- `platform_test.py` çalıştırılamadı: gereken örnek dosya deneme ortamında yok. Bu turda onun baktığı kod değişmedi.
- **Çelişen notlar, 1. koşu:** 3 kaldı. İkisi test hatası; biri gerçek: kodlu ürün adları birbirine karışıyordu. Kural düzeltildi, örnekler çoğaltıldı.
- Ekran görüntüsünde başlığın kısaldığı görüldü; düzeltildi.
- **2. koşu:** SQLite ve PostgreSQL'de 15 / 15.
- Üye ayrımı ve kendiliğinden tarama: iki veritabanında 5 / 5. İlk denemede testteki adres yanlıştı.
- `resim yap` komutu gerçek modelle: «TAZE SİMİT» doğru çıktı.
- Depo işçi bağlantı testi iki veritabanında hatasız. İlk denemede klasör yanlış verilmişti.
- Egemen bağlantı testi (`jarvis/api_test.py`): ilk denemelerde klasör ve veritabanı ayarı yanlış verilmişti; doğru ayarla iki veritabanında 33 / 33.
- Tanıtım sayfası ekran testi: sayfa, video ve taslak doğru; tek uyarı, testin eski satır sayısını beklemesiydi (yeni özellikler eklendi).
- Çelişki kuralı değişince derin testte 1 beklenti eskidi («tl» → «TL»); test düzeltildi, 43 / 43.

## Kurulum
- Kurulum dosyasına eklendi: önce / sonra dokuz kabiliyet denetimi, resim modeli adımı, gerçek kartta deneme resmi, internet kesilirse bekleme.
- Asıl benzetimi: 5 durum, hepsi beklendiği gibi.
- Sunucu benzetimi: 300 not aynen kaldı; bozuk sürümde eskisi döndü. Anlam modeli bu ortamda inmedi (karşı site «çok istek» dedi); program onsuz da çalıştı.

## Paket
- **13:34** İlk paketleme hatalıydı: kopyalama aracı olmadığı için içinde eski dosyalar kaldı. Teslim edilmeden fark edildi, silindi.
- Paket yeniden hazırlandı; içindeki her dosya kaynakla karşılaştırıldı, paketin içinden dokuz kabiliyet denendi: 9 / 9.
- Belgeler: `ANAYASA.md`, K24, durum ve kurallar güncellendi.

## Canlıya uygulanan
- Yok. Asıl'da yalnız kurulum klasörü ve kaynak klasörü güncellendi. Kurulum düğmesine Furkan Bey basar.
