# 5 · Durum ve yapılacaklar

**Durum anı:** 23.12.2026 · akşam

---

## Şu an ne oluyor

- **Asıl'da kurulum tamam (23.12 17:47):** Bilgin Ekip 2.5.2, üretim stüdyosunun 12 alanının hepsi kurulup denendi, dokuz kabiliyet çalışıyor. 2.5.3 makrolu Excel denemesinin çökmesini giderir (K37).
- **Sunucu'da Depo 2.4.0 kuruldu (23.12 20:54):** 1.8.4'ten geçti; 5 not, 41 satır, 3 kullanıcı kendi PostgreSQL'ine birebir taşındı. 2.4.4 telefondan kurulurken durdu (23.12 23:54): kurulum denemesi yeni paket yerine kurulu eski klasöre bakıyordu; hiçbir şey değişmedi. 2.4.5'te düzeltildi; Linux'ta ve gerçek Windows'ta 2.4.0 → 2.4.5 telefondan güncelleme denendi (`testler/telefon/gercek_gecis_test.sh`, `testler/windows/gecis_dene.py`). 2.4.5 telefondaki «Güncelle» ile kurulacak: Asıl'ın disk alanı (2.4.1, K38) ve ev Wi-Fi'sindeyken bağlanan telefona dışarıda da çalışan adresin verilmesi (2.4.2), sohbetin uzun işi beklememesi (2.4.3, K39), sohbetin iş yaptırması (2.4.4, K40).
- **Egemen telefon uygulaması** 1.0.8: ekran yardımcısı (K30) ve Türkçe. https://github.com/neyapsakki/egemen/releases/tag/v1.0.8
- **Asıl, Sunucu'daki diski kullanıyor (23.12 22:55):** H: diski, sınırı 500 GB. İlk ölçüm okuma 68, yazma 52 MB/sn; beklenen 110'du, nedeni bakılacak.
- **Asıl, Depo'ya bağlandı (23.12 ~23:00).** İlk sorular 28 dakika bekledi; nedeni bulundu (K39), Ekip 2.5.4 ile giderilecek.
- **Sırada:** Asıl'a Ekip 2.5.4, Sunucu'ya Depo 2.4.4; telefona Egemen 1.0.8 kabloyla (Google Play Protect, erişilebilirlik izni olan uygulamanın tarayıcıdan kurulmasını engelliyor).

---

## Furkan Bey'in yapacakları (sırayla)

1. **Sunucu:** `EGEMEN-KUR.cmd`'ye çift tıklamak. Son kez elle; sonrakiler telefondan «Güncelle» ile.
2. **Asıl:** `EGEMEN-KUR.cmd`'ye çift tıklamak. Pencere açık kalır; stüdyo ve Vikipedi inmesi 2-4 saat sürebilir, asistan bu sırada kullanılır.
3. **Bağlama:** telefonda Depo → Asistan → ⋯ → «Asıl bilgisayarı bağla»; 8 haneli kodu `E:\BilginEkip\BAGLA.cmd`'ye girmek.
4. **Telefon:** Egemen 1.0.7'yi kurmak → Ayarlar → Ekran yardımcısı → Kur.
5. **iPhone yedeği:** Sunucu'ya kabloyla takmak → Depo → Araçlar → Telefonu yedekle. Yedek sayılmadan eski telefon silinmemeli.
6. **Ölçüm:** `ILK-GUN.cmd` ve bir gece `OLC.cmd`; raporu Claude okur.
7. **İsteğe bağlı:** Cloudflare'de EgemenAI'den kalan adresi silmek; Asıl'daki `.cloudflared` klasöründeki eski anahtarı silmek.

---

## Furkan Bey'in kararını bekleyen sorular

- Şu an bekleyen soru yok.

**22.12 03:11'de karara bağlananlar:**
- Egemen ekrana gerektiğinde kendisi bakar (K21).
- Sunucu'nun oturum düzeni: değişiklik istenmedi, olduğu gibi kalıyor.

---

## Sıradaki işler (Furkan Bey «başla» deyince)

1. **ILK-GUN raporunu okumak**, gerekirse ayarları düzeltmek.
2. **Gerçek cihazda denenmemiş olanlar:** iPhone ve Android yedeği, ekran yardımcısı Furkan Bey'in telefonunda, yerel modelle ders anlatımı ve toplantı özeti, kart bekçisi ve hızlandırıcı ölçümü Asıl'ın kartında, gerçek sıcaklık ölçeri. İlk kullanımda sonuç buraya yazılacak.
3. ~~Bilgin Ekip küçük düzeltmeleri~~ → 22.12 akşamı yapıldı: eksik ekran kartı dosyası her kurulumda tamamlanır; uzun ölçüm pencereleri tıklayınca durmaz; `.cmd` dosyaları `/sessiz` ile beklemeden kapanır.
0. **HER SOHBETTE HATIRLATILACAK — 2. ve 3. Dalga planları:** 12 iş 22.12 akşamı kodlandı (K27); kişisel üniversite ve stüdyo aynı gece eklendi (K32). Kalan: Asıl'da gerçek işlerle ölçmek (toplantı ve karşı görüşün kalitesi yerel modelle orada görülür).
0. **HER SOHBETTE HATIRLATILACAK — Mikro-Uzmanlık planı (Faz 1-2-3):** `talimatlar/5-Mikro-Uzmanlik-ve-Harness-Plani_22-12.md`; bizde olan / eksik karşılaştırması `incelemeler/MIKRO-UZMANLIK-PLANI-KARSILASTIRMA_22-12_*.md`. Furkan Bey: «bunları yaparız, unutma, unutturma.» Eksik çıkan dokuz kabiliyet 22.12'de kodlandı (`ANAYASA.md`). Kalan: Asıl'da gerçek işlerle ölçmek; plandaki hazır projelerden (Crawl4AI gibi) bizdekinden iyi olan var mı, yan yana ölçmek; planın kalan maddelerini tek tek kapatmak.
4. **Onarım flaşındaki ONAR.cmd düzeltmesi:** Disk türü tespiti WinPE'de olmayan `findstr`'a dayanıyordu.

## Ertelenenler

- Gece eğitimi (LoRA): en son faz; yapılıp yapılmayacağı belirsiz.
- Korgun Ekmek'in GitHub'a ayrı proje olarak konması: «sonra koyarız».
- Sunucu'da Asıl gibi sanal ekran: yapıldı (K17).
- EgemenAI'deki eski fikirler (deney beyni / uygulama beyni, gece sınavı, kara kutu): bu düzende henüz yok; ileride değerlendirilebilir.

---

## Korgun Ekmek (ayrı proje) — kısa durum

- Canlıda en son kurulmaya hazır paket 78.7 (21.12). Laptopta duruyor; kurulum düğmesine Furkan Bey basar.
- Ayrıntı: `08-KORGUN-EKMEK.md`.
