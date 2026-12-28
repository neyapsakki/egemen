# Araştırma raporuna düzeltme: bu iş kişisel, ticari değil (20.12.2026 · 21:10)

## Hata nerede oldu?
- Haklısınız. Hata benim. Araştırmaya verdiğim komutta sizi «fırın sahibi» olarak tanıttım ve fırın için kullanım örnekleri istedim.
- Bu yüzden rapor her aracı «ticari kullanım» gözüyle değerlendirdi. Bazılarını «ticari yasak» diye eledi; fırın faturası, üretim planı, dağıtım rotası gibi fikirler önerdi.
- Oysa bu iş **kişisel Depo'nuz ve Asıl bilgisayarınız için, tamamen hobi.** Fırınla ve ticaretle ilgisi yok.

## Kişisel kullanımda serbest kalanlar (rapor bunları yanlışlıkla eledi)
- **Remotion** (kodla video): Kişilere ücretsiz. Kullanılabilir.
- **XTTS-v2** (ses klonlayarak seslendirme): Lisansı yalnız ticari kullanımı yasaklıyor; kişisel kullanım serbest. Türkçe biliyor. VoxCPM2'nin yanında **ikinci güçlü Türkçe seslendirme adayı** oldu.
- **F5-TTS** ve **OmniVoice**: Kişisel kullanım serbest. Ama F5-TTS'nin resmî modelleri Türkçe bilmiyor; bu engel lisansla ilgili değil, gerçek bir engel. Topluluğun Türkçe sürümleri var mı, kurulumdan önce bakılır.
- **Trendyol-TTS** (VoxCPM2'nin Türkçe ayarlı sürümü): Lisans karışıklığı yalnız ticari kullanım için önemliydi. **Kişisel kullanımda denenebilir.**
- **Marker** (PDF'ten yazıya): Lisans endişesi ticari kullanım içindi; kişisel kullanımda sorun yok.
- **Screenpipe** (ekran hafızası): Ücretli lisans ticari kullanım için. Kişisel kullanımda ücretsiz olup olmadığını kurulumdan önce kontrol ederim.
  - Lisanstan bağımsız gerçek sorunu: ayda yaklaşık 30 GB kayıt. Ama bu sizin kendi bilgisayarınız ve kendi diskiniz; isterseniz denenebilir.

## Fırına göre yazılmış, sizin için geçersiz olan fikirler (çıkardım)
- Tedarikçi faturası çıkarma
- Üretim planı / talep tahmini
- Dağıtım rotası optimizasyonu
- «Fırının 3'ten fazla çalışanı var» hesabı
- «Buluta fırının mali verisi gitmesin» kuralı. Kişisel notlarınız için de aynı mantık geçerli; ama bunu siz belirlersiniz.

## Kişisel kullanıma göre düzeltilmiş fikir listesi
1. **Bilgisayar bekçisi:** Asıl bilgisayarı ve Sunucu'yu izler; disk sağlığı, doluluk, internet ve sıcaklık. Telefona bildirim gönderir.
2. **Depo notlarında akıllı Türkçe arama:** Notlarınıza soru sorarsınız, cevap hangi nottan geldiğiyle birlikte gelir. Bilgin Kaydet ile kaydettiğiniz sayfalar da buraya girer.
3. **Sesle komut:** Depo'daki dikteye «bilgisayarı aç», «şunu araştır» gibi sabit komutlar. Her komut onay ister.
4. **Kişisel medya stüdyosu:**
   - videolarınıza Türkçe altyazı,
   - metni sese çevirme (VoxCPM2 / XTTS-v2 / Trendyol-TTS),
   - ComfyUI ile görsel ve kısa video,
   - Remotion ya da FFmpeg ile kodla video.
5. **Kendi projeleriniz için kod yardımcısı:** OpenCode + yerel model. Testle doğrulama yapılır, «bitti» dedirtmeden önce test çalışır.
6. **Belge / PDF okuma:** Kendi belgelerinizi Markdown'a çevirip Depo'ya koymak. Docling ya da Marker.

## Değişmeyenler (ticaretle ilgisi yok, aynen geçerli)
- **Asıl cevap:** Tek RTX 4090 üzerinde tamamen yerel sistem bugün **uzun, çok adımlı yazılım işlerinde Claude kalitesine ulaşmıyor.**
  - Küçük işlerde **kısmen** ulaşıyor.
  - Ses→yazı, seslendirme, belge okuma, gizlilik ve sınırsız kullanımda **eşit ya da daha iyi.**
- **Mimari:**
  - Depo'ya «İş kuyruğu» eklenir; telefondan «Bilgisayarı uyandır» denir.
  - Görev türü düğmeyle seçilir: Kod / Belge / Ses / Seslendirme / Görsel.
  - «Bitti» kararını modelin sözü değil, test verir.
  - Riskli işler iki dokunuşla onaylanır.
- **Faz 0:** Asıl bilgisayarın açılış (boot) sorunu çözülmeden ve Wake-on-LAN ayarlanmadan model işlerine geçilemez.

## Sorularım
1. Bu düzeltilmiş listede sizin için öncelik hangisi?
2. Asıl bilgisayar şu an açılıyor mu? Faz 0 buna bağlı.
3. Yazılım işlerinde Claude'u kullanmaya devam edip, ses, belge ve not arama gibi işleri yerelde yapmak size uygun mu? Yoksa her şey yerel mi olsun?

## Açık kalanlar
- **Bilgin Kaydet** (Firefox eklentisi) yapılacaklar listesinde bekliyor; «başla» deyince başlıyorum.
