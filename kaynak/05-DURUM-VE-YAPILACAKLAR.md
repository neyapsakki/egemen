# 5 · Durum ve yapılacaklar

**Durum anı:** 22.12.2026 · 19:20

---

## Şu an ne oluyor

- **Asıl'da Bilgin Ekip 2.3.0 kurulu (22.12 14:05)**; dokuz kabiliyet orada denendi, hepsi geçti. Denetçi modeli ve fotoğraftan 3 boyut indi; resim modeli iniyor. Açık hata: Excel makro denemesi geçmedi (`Binary URP bridge disposed during call`).
- **Sunucu'da Depo 1.8.4 duruyor (son okuma 21.12).** Depo 2.2.0 için `EGEMEN-KUR.cmd` orada da çalıştırılmalı; telefondan bağlama ancak ondan sonra yapılır.

---

## Furkan Bey'in yapacakları

0. **Yeni paket:** `EGEMEN-KUR.cmd` Asıl'da (`E:\EgemenAI-kaynak\EGEMEN-KURULUM`) ve Sunucu'da çift tıklanır; yarım kalan ilk kurulumu da tamamlar. (Aşağıdaki GUNCELLE-2.0.2 artık GEREKMEZ; yeni paket onun işini de yapar.)

1. **Kurulum bitince:**
   - Telefonda Depo → Asistan → ⋯ → «Asıl bilgisayarı bağla»; çıkan 8 haneli kodu `E:\BilginEkip\BAGLA.cmd` ile bir kez girmek (sorusuz kurulumda atlandı).
   - `E:\BilginEkip\ILK-GUN.cmd` çalıştırmak; raporu Claude okur, kararı tek satırla verir.
   - Bir gece `OLC.cmd` çalıştırmak (yeni motor ile eski zinciri 8 zor görevde yarıştırır).
2. ~~Sunucu'da GUNCELLE-2.0.2.cmd~~ → 0. maddedeki yeni paket.
3. ~~Bilgin Kaydet~~ → iptal (K25); Mozilla hesabı gerekmez.
4. **Cloudflare:** EgemenAI'den kalan eski adres kaydını silmek (acele değil).
5. **İsteğe bağlı:** Asıl bilgisayardaki `.cloudflared` klasöründe EgemenAI'nin eski tünel anahtarı var; istenirse silinir.

---

## Furkan Bey'in kararını bekleyen sorular

- Şu an bekleyen soru yok.

**22.12 03:11'de karara bağlananlar:**
- Egemen ekrana gerektiğinde kendisi bakar (K21).
- Sunucu'nun oturum düzeni: değişiklik istenmedi, olduğu gibi kalıyor.

---

## Sıradaki işler (Furkan Bey «başla» deyince)

1. **ILK-GUN raporunu okumak**, gerekirse ayarları düzeltmek.
2. **Egemen'e telefonu kullanma + ekranı görme** (Android Erişilebilirlik) — ayrıntı K25. Karşılıklı konuşurken ekranı görür; ekrana bakmadan da sözle verilen işi yapar («şunu aç, şunu yaz, notuma aktar»). Uyandırma sözü yok. Riskli işler iki dokunuşla onaylı. **Telefon uygulamasında henüz kodu yok.**
3. **Bilgin Ekip küçük düzeltmeleri** (bir sonraki pakette):
   - kurulumda ekran kartı dosyalarının (cudart) her seferinde kontrolü,
   - ILK-GUN.cmd ve OLC.cmd pencerelerinde de «tıklayınca durma» kapalı olsun,
   - sorusuz kip seçeneği bütün .cmd'lerde.
0. **HER SOHBETTE HATIRLATILACAK — 2. ve 3. Dalga planları:** alınacak 12 iş ve faydaları `incelemeler/2-VE-3-DALGA-FAYDA-LISTESI_22-12_1920.md`. «başla» bekleniyor.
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
