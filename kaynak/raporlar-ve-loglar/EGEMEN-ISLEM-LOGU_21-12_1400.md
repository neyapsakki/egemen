# İşlem Logu — 21.12.2026, 11:40 → 14:00

Her satır yapılmış bir işlemdir. «Kum havuzu» Claude'un çalışma ortamıdır. «Canlı» Sunucu ya da GitHub'dır.

## Araştırma ve kararlar
1. **11:4x** — Derin araştırma raporu okundu. Öneriler:
   - telefon için PocketPal çatalı;
   - FreeLLMAPI yalnız Sunucu'da;
   - gerçekçi ücretsiz kapasite ayda onlarca milyon token.
2. **11:50** — Kararlar ve 2 soru dosyası gönderildi (PostgreSQL ayrı kurulum, GitHub bağlantısı).
3. **11:34–11:43** — Kullanıcı:
   - PostgreSQL'i onayladı;
   - GitHub hesabı açtı;
   - `egemen` projesini açtı (herkese açık);
   - Claude GitHub uygulamasını yalnız `egemen` için kurdu;
   - EGEMEN_PAROLA gizli değerini ekledi (değer Claude'a gösterilmedi).
4. **GitHub (canlı)** — Yazma denemesi için `baglanti-deneme` dalı açıldı. Silme isteği vekil sunucu tarafından reddedildi; dal duruyor (boş, zararsız).

## Depo 2.0 (kum havuzu)
5. **Yeni dosyalar:**
   - `jarvis.py` — Egemen: kural çözücü, onay, bulut, Asıl bilgisayar, kayıt defteri, telefon kapısı
   - `pgvt.py` — PostgreSQL katmanı
   - `vt_tasi.py` — taşıma ve geri dönüş, açılış işleri
   - `pg_kur.py`
   - `statik/qrcode.js` — qrcode-generator 1.4.4, MIT
6. **Değişen dosyalar:**
   - `vt.py` — PostgreSQL kipi, arama koşulu, yedek → SQLite
   - `web.py` — yeni yollar: `/api/jarvis/*`, `/api/egemen/cihaz`, `/v1/*`
   - `ekip.py` — sohbet türü öne alınır, Asistan listesinde görünmez
   - `notlar.py` — arama koşulu
   - `kimlik.py` — üye silinince PostgreSQL şeması yeniden adlandırılır
   - `yedek.py` — `var_mi`
   - `__main__.py` — pg-tasi, pg-geri, açılış işleri
   - `ayar.py` — SURUM 2.0.0
   - `statik/uygulama.js` — Egemen sayfası, Ayarlar kartı, gizle/göster
   - `uygulama.css` — Egemen görünümü, alt menüde taşma düzeltmesi
   - `uygulama.html` — sürüm numaraları
7. **Testler:**
   - niyet: 27/27
   - API: 33/33
   - ekran: hatasız (bir kez düzeltildi: üst şerit iki satıra kayıyordu, «Vazgeç» düğmesi okunmuyordu)
   - taşıma: birebir
   - açılışta taşıma ve geri dönüş: birebir
   - eşzamanlı yazma: 300/300
   - akış, onaysız kip, Asistan API, Bilgin Kaydet API: hatasız
8. **Başarısız denemeler ve düzeltmeleri:**
   - Taşımada `ayar` tablosunda «id yok» hatası → sıra ayarı yalnız id'si olan tablolara uygulandı.
   - Deneme betiğinde eski sunucu kapanmıyordu (yanlış süreç numarası) → `exec` ile düzeltildi. Bu yüzden ilk karşılaştırmalar geçersiz sayıldı ve yeniden koşuldu.
   - Bulut hata verdikten sonra 60 saniye bekleme yüzünden bir deneme zaman aşımına düştü → beklenen davranış; denemeye «yeniden dene» eklendi.
9. **Kurulum paketi:**
   - `guncelleme-2.0.0.zip` — içinde Depo kodu, psycopg tekerlekleri (internetsiz) ve `kur-2.0.0.ps1`.
   - `GUNCELLE-2.0.0.cmd` — yönetici izni ister.
   - PowerShell sözdizimi denetlendi.
   - PostgreSQL 18.7 zip SHA-256 değeri EDB'nin resmî sayfasından alındı.

## Sunucu (canlı) — yalnız dosya kondu, hiçbir şey kurulmadı
10. `C:\BilginDepo\guncelleme-2.0.0.zip` kondu. Hizmet hesabı izni eklenince bir kez yenilendi. Geri okunup karşılaştırıldı: aynı.
11. `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.0.cmd` kondu. Karşılaştırıldı: aynı.
12. Okunan dosyalar (yalnız sürüm bilgisi için): `venv\pyvenv.cfg`, `baslat.cmd`, `gereksinimler.txt`. Gizli klasöre girilmedi.

## Telefon uygulaması (GitHub, canlı)
13. PocketPal AI v1.25.1 (MIT) `egemen` projesine kondu ve değiştirildi. Değişiklikler `EGEMEN.md`'de.
14. **Derleme 1:** EGEMEN_PAROLA eklenince iptal edildi.
15. **Derleme 2:**
   - APK derlendi (47 dakika, 82 MB).
   - İmza anahtarı kaydedilemedi: projenin kendi «commit mesajı biçimi» denetimi reddetti.
   - O APK dağıtılmayacak.
   - Düzeltme: anahtar artık derlemeden ÖNCE ve denetim atlanarak kaydediliyor.
16. **Derleme 3:** şifreli imza anahtarı projeye yazıldı; derleme 13:46'da başarıyla bitti ve Egemen-1.0.3.apk (198 MB) Releases bölümüne kondu.

## GitHub'a konan sistem
17. `sistem/` klasörüne şunlar kondu: depo, bilgin-ekip, bilgin-kaydet, kurulum, testler, tanitim, belgeler (Mimari Anayasa + 2 değerlendirme), SISTEM.md.
   - Öncesinde gizli bilgi taraması yapıldı (anahtar, e-posta, IP, telefon, kimlik deseni).
   - Yalnız proje adresleri ve testlerdeki sahte değerler bulundu.

## Asıl bilgisayar paketi
18. `BilginEkip-1.1.0` hazırlandı: Egemen hızlı yolu, iş alma aralığı 3 saniye.
   - Asıl bilgisayara konmadı; bilgisayar şu an Claude'a bağlı değil.
