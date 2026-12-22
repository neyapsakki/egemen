# 5 · Durum ve yapılacaklar

**Durum anı:** 22.12.2026 · 13:40

---

## Şu an ne oluyor

- **Asıl'da Bilgin Ekip 2.2.1 kurulu (22.12 11:49), ana model RTX 4090'da çalışıyor: 190 yazma / 9.278 okuma (parça/sn)**; denetçi modeli iniyor. 2.3.0 paketi kurulmayı bekliyor. Sonra BAGLA.cmd.
- **Hazır, kurulmayı bekliyor (22.12 13:40):** Bilgin Ekip 2.3.0 (Anayasa'nın dokuz kabiliyeti) + Depo 2.2.0 (çelişen notlar), tek paket; 2.2.2'nin yerine geçer (`sistem/kurulum/EGEMEN-KUR.cmd`). Aynı dosya iki bilgisayarda da çalışır.

---

## Furkan Bey'in yapacakları

0. **Yeni paket:** `EGEMEN-KUR.cmd` Asıl'da (`E:\EgemenAI-kaynak\EGEMEN-KURULUM`) ve Sunucu'da çift tıklanır; yarım kalan ilk kurulumu da tamamlar. (Aşağıdaki GUNCELLE-2.0.2 artık GEREKMEZ; yeni paket onun işini de yapar.)

1. **Kurulum bitince:**
   - Telefonda Depo → Asistan → ⋯ → «Asıl bilgisayarı bağla»; çıkan 8 haneli kodu `E:\BilginEkip\BAGLA.cmd` ile bir kez girmek (sorusuz kurulumda atlandı).
   - `E:\BilginEkip\ILK-GUN.cmd` çalıştırmak; raporu Claude okur, kararı tek satırla verir.
   - Bir gece `OLC.cmd` çalıştırmak (yeni motor ile eski zinciri 8 zor görevde yarıştırır).
2. ~~Sunucu'da GUNCELLE-2.0.2.cmd~~ → 0. maddedeki yeni paket.
3. **Bilgin Kaydet:** Mozilla hesabı açma ve eklentiyi imzalatma, ya da iptal kararı (aşağıda).
4. **Cloudflare:** EgemenAI'den kalan eski adres kaydını silmek (acele değil).
5. **İsteğe bağlı:** Asıl bilgisayardaki `.cloudflared` klasöründe EgemenAI'nin eski tünel anahtarı var; istenirse silinir.

---

## Furkan Bey'in kararını bekleyen sorular

1. **Bilgin Kaydet iptal mi?** Egemen ekranı görebilir olunca Firefox eklentisine gerek kalmayabilir. İptal olursa Mozilla işi de kalkar.
**22.12 03:11'de karara bağlananlar:**
- Egemen ekrana gerektiğinde kendisi bakar (K21).
- Sunucu'nun oturum düzeni: değişiklik istenmedi, olduğu gibi kalıyor.

---

## Sıradaki işler (Furkan Bey «başla» deyince)

1. **ILK-GUN raporunu okumak**, gerekirse ayarları düzeltmek.
2. **Egemen'e telefonu kullanma + ekranı görme** (Android Erişilebilirlik): yazı seç → «notuma aktar», «şu uygulamada şunu yap». Uyandırma sözü yok. Riskli işler iki dokunuşla onaylı.
3. **Bilgin Ekip küçük düzeltmeleri** (bir sonraki pakette):
   - kurulumda ekran kartı dosyalarının (cudart) her seferinde kontrolü,
   - ILK-GUN.cmd ve OLC.cmd pencerelerinde de «tıklayınca durma» kapalı olsun,
   - sorusuz kip seçeneği bütün .cmd'lerde.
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
