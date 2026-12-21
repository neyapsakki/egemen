# EgemenAI kaldırma · Asıl bilgisayar

21.12.2026 · 22:50

Asıl bilgisayardaki EgemenAI klasörlerine yalnız okuyarak baktım. Hiçbir şey silinmedi, kapatılmadı. `gizli` klasörü açılmadı.

---

## EgemenAI'nin kurdukları

**Arka planda çalışanlar**
- Zamanlanmış görevler: EgemenAI_Servis, EgemenAI_Guncelleyici, EgemenAI_Yedek, EgemenAI_Masaustu, EgemenAI_E0_Kapat
- Bunların açtığı programlar: EgemenAI paneli, yapay zekâ sunucusu, SearXNG arama, Cloudflare tüneli
- PostgreSQL 18 hizmeti. Verisi `E:\EgemenAI_Veri\pgdata`. Yalnız EgemenAI kullanıyor.

**Klasörler**
- `E:\EgemenAI` · 2,6 GB · program
- `E:\EgemenAI_Models` · 21 GB · Qwen3.8-27B modeli (17 GB) ve ses modelleri
- `E:\EgemenAI_Veri` · 350 MB · veritabanı, kayıtlar, sizin dosyalarınız
- `E:\EgemenAI_Araclar` · 22 MB
- `D:\EgemenAI_Cold` · arşiv (varsa)

**Güvenlik duvarı**
- «EgemenAI_EvAgi_443» kuralı silinecek.
- «EgemenAI_Apollo» kuralları **kalacak**. Silinirse Apollo'ya bağlanamazsınız.

**Dokunulmayacaklar**
- Apollo ve ayarları
- Python, Windows ayarları, öteki programlarınız

---

## Sizin cevabınızı bekleyen 3 soru

**1. Qwen3.8-27B modeli (17 GB)**
- A) Bilgin Ekip klasörüne taşınsın. İleride ikinci model olarak kullanılabilir, yeniden indirmek gerekmez.
- B) Silinsin, 17 GB yer açılsın.
- Önerim: **A**. Lazım olmazsa sonra silinir.

**2. EgemenAI'ye yüklediğiniz dosyalar**
- 9 ekran resmi, 1 video, 43 ses kaydı (toplam ~70 MB)
- A) `Belgeler\EgemenAI-dosyalarim` klasörüne taşınsın.
- B) Silinsin.
- Önerim: **A**.

**3. PostgreSQL 18 programı**
- A) Kaldırılsın (yalnız EgemenAI kullanıyordu).
- B) Kalsın, yalnız durdurulsun.
- Önerim: **A**.
- Sunucu'daki Depo'nun veritabanı ayrı. Ona dokunulmaz.

---

## Sonra ne olacak

1. Cevaplarınıza göre tek bir **SIL.cmd** hazırlayacağım.
2. Silmeden önce listeyi ekranda gösterecek. Siz **SIL** yazarsanız silecek.
3. Bittiğinde Bilgin Ekip'in **KUR.cmd**'sini, sonra **ILK-GUN.cmd**'yi çalıştıracaksınız.

**Sizin ayrıca yapacağınız (acele değil):**
- Cloudflare panelinden eski EgemenAI kaydını silmek.
- Kullanıcı klasörünüzdeki `.cloudflared` klasöründe tünel anahtarı var. Ben açmadım. İsterseniz silersiniz.

---

## Benden beklenen karar

Üç sorunun cevabı. Örnek: «1A 2A 3A».
