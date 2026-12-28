# 8 · Korgun Ekmek fırın programı (ayrı proje)

**Durum anı:** 22.12.2026
**Not:** Bu, Egemen'den **ayrı** bir projedir. Egemen bu programa ve veritabanına dokunmaz. Burada, yeni bir sohbette Korgun işi yapılacaksa nereden başlanacağı anlatılır.
**Gizlilik:** Bu belgede müşteri adı, kişi adı, iletişim bilgisi ve iç ağ adresi yoktur. Ayrıntılı istek kaydı (tarih tarih, müşteri örnekleriyle) yalnız Asıl bilgisayarda: `kaynak/yerel-ozel/`.

---

## Ne

Furkan Bey'in fırını (Korgun Ekmek – Unlu Mamülleri) için yazılmış satış, kasa, lojistik (dağıtım), tahsilat, irsaliye / fatura, zam ve üretim takip programı. Sahada canlı kullanılıyor. Ana hedef: «ömürlük, kendi kendini onaran, veri kaybetmeyen, sahada işi durdurmayan» bir sistem.

**Kullananlar:** Furkan Bey, aile üyeleri, çalışanlar; dışarıdan dağıtıcılar (kısıtlı şoför paneliyle). Programı kullanan herkes pratikte yöneticidir; yalnız teknik işler kısıtlıdır.

**Cihazlar:**
- **Sunucu laptop (frkn):** programın kendisi burada çalışır.
- **Kasa bilgisayarı:** Windows 7, dokunmatik, 1024×768, barkod okuyucu, 80 mm termal fiş yazıcısı. Kasayı yaşlı aile üyeleri de kullanır; rakamlar büyük olmalı.
- **Telefonlar:** 2 Android, 3 iPhone. Tarayıcıdan, ana ekrana eklenen web uygulaması olarak (mağaza uygulaması yok).
- **Mobil termal yazıcı:** HPRT HM-A300E (Bluetooth). Android'de doğrudan; iPhone'da Bluefy / PDF paylaş yoluyla.

---

## Mimari (sürüm 78.7'ye göre)

**Kaynak:** programın kendi paket tanıtımı `KORGUN-PAKET-TANITIMI-78.7` (yerel-ozel klasöründe).

```
Telefonlar ──https──► Cloudflare tüneli ──► LAPTOP
Telefonlar (dükkân Wi-Fi) ──doğrudan──► LAPTOP (yerel yol)
Kasa (Windows 7, C# programı) ──yerel ağ──► LAPTOP
LAPTOP ──https──► Logo İşbaşı (e-irsaliye / e-fatura → GİB)
LAPTOP ──dosya──► yedekler (D:\firin-yedek, Google Drive)

LAPTOP içinde:
  python -m korgun → uvicorn işçileri :5000
     ├─ güvenli adres (https)
     ├─ yerel yönetim (Yazılım AR-GE ekranı)
     ├─ PostgreSQL 16 (laptopun kendi kümesi; şema tasima/sema58.sql)
     ├─ arka plan: zamanlayıcı, sistem sınaması, yedek
     └─ telefon kabuğu /m/ (dış kütüphanesiz, tarayıcı içi kuyruk)
```

- **Program klasörü:** `C:\guncel-firin-app` (58 ve sonrası, canlı). Eski 57.14 `C:\firin-app`'te duruyor; gerekirse dönülebilir.
- **Güncelleme paketleri:** `C:\firin-app\58-golge\NN.N-GUNCELLEME_gg-aa_ssdd.zip`
- **Kasa programı:** Windows 7'de çalışan C# programı. Kaynağını laptop sunar, kasa kendisi derler. Kasa programının kendi sürüm numarası vardır (21.12'de kasa 67).
- **Koddaki ana yerler:** `korgun/__main__.py` (açılış), `korgun/web/sayfalar/` (ekranlar), `korgun/cekirdek/` (iş kuralları), `korgun/isletim/` (yedek, sürüm, kurtarma), `korgun/ebelge/` ve `isbasi_*.py` (İşbaşı), `testler/t_*.py`, `belge/` (kılavuzlar, kararlar, kara kutu).

---

## Tarihçe (kısa)

1. **Kasım başı · paket 1–40:** Flask + SQLite, tek `app.py`. Müşteriler, teslimat / iade, tahsilat, emanet (tüp depozitosu), zam, irsaliye / fatura taslakları, üretim (çuval / kazan), kasa görünümü, yedekleme.
2. **57.x:** olgunlaşma; «altın» sürümler (57.12, 57.13, 57.14) doğru cevapların kaydı olarak tutuldu.
3. **58 (15.11 geçiş):** sıfırdan yeni mimari. PostgreSQL, tablo bölümleme, JSONB, silinmez işlem defteri, kendini sınayan sistem. 57.14 ile yan yana (gölge) çalıştırıldı.
4. **60–70:** İşbaşı canlı bağlantısı, irsaliye / fatura kuralları, telefon düzeni; 70 «altın sürüm».
5. **74.x:** test ve paketleme düzeni (600 sn kuralı, yakın referans sürüm karşılaştırması).
6. **76–78:** irsaliye kilidi, şoför paneli, hızlı fatura, zam ve fiyat ekranları, Lojistik kartı yeniden düzeni, kasa ekranı (MİKTAR şeridi).
7. **78.7 (21.12):** Lojistik kartında büyük «Resmi gruba gönder» ve «Tahsilat al» düğmeleri. **Kurulmaya hazır, kurulmadı.**

---

## Güncelleme nasıl yapılır

1. Claude **kopya** üzerinde geliştirir (canlı veriye dokunmaz).
2. Testler programın kendi aracıyla koşar (`gelistirme/hizli_dogrula.py`). Kurallar:
   - İlk derlemeden hazır pakete **600 saniye** tavan.
   - Eski işlemler müşteri bazında kuruşuna kadar korunmalı.
   - Örnek tahsilat, kasa satışı ve mobil teslimat bir kez işlenip çift kayıt olmamalı.
   - Karşılaştırma «yakın referans sürüm» ile yapılır.
3. Paket laptopa konur, geri okunup karşılaştırılır.
4. Rapor + işlem logu + paket tanıtımı + AR-GE inceleme ZIP'i verilir.
5. **Furkan Bey kurar:** telefondan **Yönetim → Sürüm güncelleme** → sürümü seç → **«Bu sürümü kur»**. Satışsız bir saatte kurulur. Program kurmadan önce kendini sınar; hata varsa kurmaz. Gerekirse eski sürüme dönülür.
6. **Sürüm numarası:** küçük güncellemede bir artar (78.6 → 78.7); büyük değişiklik yeni ana sürüm. Üç parçalı numara yok.

---

## Değişmez kurallar («6 mutlak kıstas» ve sahadan gelenler)

- Sıfır veri kaybı; sıfır veri bozulması; sıfır çifte kayıt; garantili veri tazeliği; hız, sadelik; otomatik toparlanma ve harici diskten kurtarma.
- **Kasa önceliklidir:** laptop bağlantısı kopsa da kasada satış, veresiye, tahsilat, fiş eksiksiz sürer.
- Program **irsaliye ve faturayı asla kendiliğinden kesmez**; hesaplar, kesmeyi insan yapar. GİB'e gönderme İşbaşı ekranından.
- İşbaşı okuma hakkı tasarruflu: program kendiliğinden okumaz, yalnız «Yenile»ye basınca.
- **Borç kuralı (19.12):**
  - İrsaliyeli müşteride borç, GİB'e giden irsaliyelere göredir.
  - Fatura borcu değiştirmez.
  - İrsaliyesiz müşteride borç teslimattan hesaplanır.
- Fiyat sırası: müşteriye özel fiyat → grup fiyatı → ürünün tek normal fiyatı.
- Elle verilen özel fiyatlar asla kendiliğinden silinmez. Zam geçmişi asla kaybolmaz.
- **İnternetsiz çalışma (07.12 kararı):** genel internetsiz çalışma kaldırıldı. Yalnız Lojistik'te teslimat kaydı internet gelene kadar bekler.
- Kullanıcının kaydettiği görünüm ve yazıcı ayarları yeni sürümde değişmez.
- Para simgesi ₺; resmî ve saygılı dil; müşteri adına iyelik eki getirilmez.

---

## Açık işler (21.12 itibarıyla)

- **78.7 kurulumu:** Furkan Bey'de.
- **78.5'ten açık konular:**
  - gelen faturaları İşbaşı'ndan getirme denemesi,
  - kasada tarayıcı açan öteki düğmeler (kasa hiçbir şey için tarayıcı açmasın),
  - 5 soru.
- **Mobil yazıcı:** iPhone'larda ara ara bozuk fiş sorunu; kalıcı çözüm bekleniyor.
- **Fatura sayfaları:** «Fatura kes», «Ay sonu faturalar» ve «Faturalar» tek düzende birleşsin; gerekirse sıfırdan, acelesiz, «bir kere adam akıllı». «İrsaliyeler» de aynı üç bölümlü düzende olsun.
- Ayrıntılı ve güncel istek listesi: `kaynak/yerel-ozel/HAFIZA-korgun-*.md` (yalnız Asıl'da).

---

## Korgun işine başlarken

- Önce `kaynak/yerel-ozel/` içindeki son Korgun raporunu ve hafıza notlarını oku.
- Laptopta (Sunucu) `C:\guncel-firin-app` içindeki `AGENTS.md` ve `belge/GELISTIRME-VE-PAKETLEME-KILAVUZU.md`'yi oku.
- Canlı veritabanına, kasaya, İşbaşı'na **dokunma**; yalnız kopyada çalış.
- Korgun'un kodu GitHub'a **henüz konmadı** (Furkan Bey: «sonra koyarız»).
