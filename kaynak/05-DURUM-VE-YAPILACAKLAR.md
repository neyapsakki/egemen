# 5 · Durum ve yapılacaklar

**Durum anı:** 23.12.2026 · sabah

---

## Şu an ne oluyor

- **Yeni paket hazır: Bilgin Ekip 2.5.2 + Depo 2.4.0** (K27–K35). Asıl'a 2.5.0 23.12 10:53'te kuruldu; 2.5.2 elektronik ve C/C++ alanlarının Asıl'da kurulamamasını düzeltir. `sistem/asil/KENDILIGINDEN-CALISMASIN.cmd` oyun programlarını kendiliğinden açılmaktan alıkoyar (geri alması yanında). Önceki 2.4.0 / 2.3.0 paketi hiç kurulmadı; bu onun yerine geçer ve hepsini içerir. Henüz kurulmadı. Asıl'da `E:\EgemenAI-kaynak\EGEMEN-KURULUM`; aynısı sohbette ZIP olarak.
- **Egemen telefon uygulaması** 1.0.7: ekran yardımcısı (K30) ve Türkçe. https://github.com/neyapsakki/egemen/releases/tag/v1.0.7
- **Asıl'da Bilgin Ekip 2.3.0 kurulu.** Depo'ya henüz bağlı değil.
- **Sunucu'da Depo 1.8.4 duruyor (son okuma 21.12).** Bağlama, yeni paket orada kurulunca yapılır.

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
