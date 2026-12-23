# Plan 7 araştırması — özet

**Tarih:** 23.12.2026 · **Hazırlayan:** Claude (derin araştırma). Furkan Bey'in «Kişisel Üniversite ve Mühendislik Stüdyosu» dosyası (`talimatlar/7-…`) madde madde denetlendi. Tam rapor sohbette durur.

## Doğru çıkanlar

- **Hoca cevabı kaçırır, istem tek başına yetmez.** Khan Academy'nin ölçümü: önce öğrenci denesin, sonra açıklama gelsin (arXiv 2608.11259). Korumasız modellerde sızıntı yaklaşık %74 (arXiv 2604.18660).
- **Araç listesi kısa olmalı.** Yaklaşık yedi araçtan sonra seçim bozuluyor (arXiv 2605.24660).
- **Karttan taşma sessizdir.** Windows programı kapatmaz, modeli yavaşlatır.
- **Görünmez «Tag» harfleriyle saklanan talimat** gerçek bir saldırıdır.

## Eskimiş ya da yanlış çıkanlar

- «Yalnız 12 saat aralıklı tekrar sayılsın»: FSRS'nin yeni sürümü aynı gün tekrarını kendisi hesaba katıyor. Değişiklik gerekmedi.
- «Semgrep Windows'ta çalışmaz»: artık çalışıyor; gerçek Windows'ta denendi. Opengrep gereksiz.
- «128K bağlam taşıyor»: bizde 65.536 kullanılıyor; Asıl'da 1,3 GB boşluk ölçüldü, saniyede 190.
- «Ekip hiç koşmadı»: 22.12'den beri Asıl'da çalışıyor.
- «5,13 turda sızıyor»: kaynağında bulunamadı.

## Beş soruya cevap

1. **Mevcut kodla uyum:** Profil haritası, vekilde örnekleme ayarı ve kapı listesi zaten vardı. Eksik olan, araç listesinin işe göre kısalmasıydı; eklendi. Yeni klasör düzeni açılmadı.
2. **llama-swap ↔ Router Mode:** İkisi de şimdi gereksiz, çünkü tek model var. İkinci model gelirse önce Router Mode; llama-server'ın kendi parçası, ayrı program istemez.
3. **Komut satırı ↔ üçüncü parti MCP:** Genç MCP depolarının hiçbiri kurulmadı. KiCad, ngspice, Godot, Gradle, .NET, PlatformIO doğrudan çağrılıyor.
4. **Öncelik:** Önce öğretmen (cevap kaçırmama) ve kaynak denetimi; ikisi de yeni model istemeden kaliteyi artırıyor.
5. **Küçük başlangıç:** Öyle yapıldı: çekirdekte kısa liste, gizli yazı temizliği ve kart bekçisi; gerisi ayrı ayrı kurulan paketler.
