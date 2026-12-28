# İşlem logu — Bilgin Ekip 2.0 motor / Depo 2.0.1

**Tarih:** 21.12.2026, 14:45 – 15:27

Kopyada yapılanlarla canlıya yerleştirilenler ayrı ayrı yazılmıştır. Parola, anahtar ya da müşteri bilgisi yoktur.

## Kodlama (sandbox kopyası)

1. `kodcu.py`: Vekil'e «düşünme» ve süre ayarı eklendi. OpenCode ayarına araç sunucuları (MCP) ve dış klasör izni eklendi.
2. `bilgin_mcp.py` (yeni): Bilgin araçlarını (15 araç) OpenCode'a sunan sunucu yazıldı.
3. `motor.py` (yeni): şunlar yazıldı:
   - tek ajan;
   - zorunlu kontrol turu;
   - test kapısı (dosya, sözdizimi, doğrulama komutu, gizli test, proje testi, temiz inceleme);
   - kademe 1–5;
   - frenler;
   - kritik ikinci aday.
4. `isci.py`: `ayar "motor"` varsayılan olarak «yeni». OpenCode yoksa ya da ayar «eski» ise eski zincir kullanılır. Motor kaydı Depo'ya gönderilir.
5. `depo.py` (işçi): `bitir`'e motor kaydı eklendi.
6. `ayar.py` (işçi): `"motor": "yeni"` eklendi.
7. `sinav.py`: yeni motorla çalışacak şekilde ayarlandı.
8. `__main__.py`: `mcp-sunucu` ve `olc` komutları eklendi.
9. `olc.py` + `OLC.cmd` (yeni): tek gecelik ölçüm aracı.
10. `OKU-BENI.md`: «İşler nasıl yürür (2.0)» ve OLC açıklaması yazıldı.
11. `__init__.py`: SURUM 2.0.0.
12. Depo `ekip.py`:
    - `kritik` ve `motor` sütunları eklendi (yalnız sütun eklenir, kayıtlara dokunulmaz);
    - `is_ekle(kritik)`;
    - `bitir(motor)`.
13. Depo `web.py`: kritik ve motor alanları API'ye aktarıldı.
14. Depo `uygulama.js`:
    - «Kritik» düğmesi (gizlenebilir);
    - tür düğmeleri Kritik'i söndürmeyecek şekilde düzeltildi.
    - `uygulama.html` v=33.
15. Depo `ayar.py`: SURUM 2.0.1.

## Testler (sandbox)

1. Sahte OpenCode ve motor birim testi yazıldı. İlk koşu: 2 hata.
   - Test betiği hatası: mesaj kısaltılmıştı. Düzeltildi.
   - Gerçek hata: «Durdur» sessiz ajanda 30 sn bekliyordu. Bekçi eklendi.
   - Yeniden koşu: 30/30.
2. Gerçek OpenCode + Qwen3-1.7B, 1. koşu: model bozuk kod yazdı ve yalan söyledi; inceleme kaçırdı. Bu gerçek bir zayıflıktı.
   - Sözdizimi kontrolü eklendi.
   - İncelemeye gerçekten çalışan komutların çıktısı eklendi.
3. Birim testine «bozuk kod» senaryosu eklendi: 31/31.
4. Gerçek koşu, 2. deneme:
   - kapı yakaladı → düzeltme → kod çalıştı (5);
   - 7/7, 8 dk.
5. Depo regresyonu (SQLite + PostgreSQL), 1. koşu:
   - PostgreSQL'de `commit` hatası çıktı → kaldırıldı (iki kipte de bağlantı kendiliğinden işliyor).
   - Akış testi sahte model başlatılmadığı için düştü → betik düzeltildi.
   - Yeniden koşu: iki kipte de bütün testler hatasız, sunucu günlüğünde traceback 0.
6. Telefon ekran görüntüsü (360 px): taşma yok.
7. OLC duman testi:
   - 8 koşu yapıldı, rapor oluştu, kaldığı yerden devam çalıştı.
   - Karar metni hatası (ikisi de 0 çözünce) düzeltildi.
8. İşçi + Depo + yeni motor testi:
   - Test betiği hatası: olaylar yanlış yerde arandı. Düzeltildi.
   - Bulunan hata: «kademe 4» gereksiz yazılıyordu. Düzeltildi.
   - Sonuç: 5/5.
9. Disk %97 doluydu: kendi eski test klasörlerim (`/tmp/ikiz_cwd_*`, `/tmp/motor_*`) silindi. Sandbox'ta %74'e indi.

## Canlıya yerleştirilen (yalnız dosya koyma, kurulum yok)

1. `C:\BilginDepo\guncelleme-2.0.1.zip` (SHA-256 `3cccaec7…`).
2. `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.1.cmd`.
3. `C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.0.cmd`: «eski, 2.0.1'i çalıştırın» uyarısıyla değiştirildi (hiçbir şey kurmaz).
4. Geri okunup karşılaştırıldı: birebir aynı.

## GitHub

- `neyapsakki/egemen`, `sistem/` altı güncellendi: bilgin-ekip, depo, testler/motor, kurulum 2.0.1 ve bu iki MD.
- `[skip ci]`: telefon APK'sı yeniden derlenmez.

## Dokunulmayanlar

- Korgun veritabanı, Kasa, İşbaşı.
- Gizli dosyalar.
- Asıl bilgisayar (kurulum sizde).
