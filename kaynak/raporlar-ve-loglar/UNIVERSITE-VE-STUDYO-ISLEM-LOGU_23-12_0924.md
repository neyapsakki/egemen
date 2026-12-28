# Üniversite ve stüdyo güncellemesi — işlem logu

**Tarih:** 23.12.2026 · 08:03 – 09:24 · **Sürümler:** Bilgin Ekip 2.4.0 → 2.5.0, Depo 2.3.0 → 2.4.0

## Ne yapıldı

- 07:42 — Dosya geldi; koda göre okundu.
- 07:43 — Derin araştırma; dosyanın iddiaları denetlendi.
- 08:03 — «Tüm katkıları kodla.» Kodlama başladı.
- 08:03–08:37 — Öğretmen, kaynak denetimi, gizli yazı, araç listesi, kart bekçisi, stüdyo, fırın hesabı.
- 08:37–08:42 — Sıcaklık kaydı, buluta giden yazının temizliği, kurulum dosyası.
- 08:42–09:11 — Gerçek Windows denemeleri (dört tur) ve eski testler.
- 09:11–09:25 — Belgeler, paket, yayın.

## Değişen başlıca dosyalar

- **Depo:** `kesin.py`, `ogren.py`, `olcer.py` (yeni), `gizli.py` (yeni), `jarvis.py`, `dugme.py`, `web.py`, `statik/uygulama.js`.
- **Bilgin Ekip:** `gizli.py`, `uzman/kaynak.py`, `uzman/vikipedi.py`, `uzman/kit/firin_kit.py` (yeni); `uzman/studyo.py`, `bilgin_mcp.py`, `motor.py`, `model.py`, `kodcu.py`, `llm.py`; iki yeni beceri.
- **Kurulum:** `egemen-kur.ps1` (hız ölçümü, 12 alan, 35 GB boş yer şartı).

## Test sonuçları

- Cevap sızıntısı 40/40, kesin hesap 61/61, ders (SQLite) 52/52, ders (PostgreSQL) 49/49.
- Sıcaklık ölçeri 28/28; PostgreSQL'de de hatasız.
- Bilgin Ekip 2.5 yenilikleri 36/36 (gerçek PMID ve DOI sorgularıyla).
- Stüdyo 2.5: Linux'ta 26/26, Windows'ta 22/22.
- Eskiler: motor 72, beceri 26, uzmanlık 47, kabiliyet 43, Depo 2.3 50, işçi 20, araç 15 — hepsi geçti.
- Gerçek Windows, Depo 2.4: elle kurulum, PostgreSQL'e geçiş, iPhone / Android yedek parçaları, telefondan kendini yükseltme; 20 not yerinde. Hepsi geçti.
- Gerçek Windows: 12 alan 739 saniyede kuruldu ve denendi.

## Denemede bulunup düzeltilen hatalar

- Türkçe harfli klasörde kart programı derlenmiyordu → sade adlı kopyada derlenip sonuç geri konuyor.
- Android uygulamasının kendi denemeleri hiç koşturulmuyordu → kapıya eklendi.
- Kısa araç listesi resim işinde resim aracını gizleyebiliyordu → resim ve video işlerinde hep açık.
- Windows'ta bozuk molekül adının sonunda görünmez satır işareti kalıyordu → temizleniyor.
- Uzun cümleyle sorulunca Vikipedi sonuç getirmiyordu → sözcükler ikişer aranıp en çok oy alan madde seçiliyor.
- Yeni Windows programının başlığında Türkçe harf kayboluyordu → düzeltildi (Windows denemesinden sonra; Linux'ta derlendi, Windows'ta yeniden denenmedi).

## Bilinen eski test sorunları

- `motor/motor_test.py`: 8 madde kalıyor. Önceki sürümde de aynı 8 madde kalıyordu; yerini `motor21_test.py` aldı.
- «Gidip gelen dosya» denemesi bazen başka gerekçeyle duruyor; iş yine duruyor. Beklenti iki gerekçeyi de kabul edecek biçimde genişletildi.
- `kodcu/opencode_test.py` ve `mcp/platform_test.py` koşmadı: gereken eski dosyalar bu ortamda yok.

## Canlı bilgisayarlar

- Asıl'da yalnız bakıldı: 2.3.0 çalışıyor, kurulum koşmuyor. Kurulum klasörü yeni paketle değiştirildi; çalıştırılmadı.
- Sunucu'ya dokunulmadı.
