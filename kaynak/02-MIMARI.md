# 2 · Mimari — sistem nasıl kurulu

**Durum tarihi:** 22.12.2026 · 22:45
**Dayanak:** kodun kendisi (bu depo), `incelemeler/MEVCUT-SISTEM-TEKNIK-OZET_21-12_1825.md`, `raporlar-ve-loglar/BILGIN-EKIP-2.1-RAPOR_21-12_2055.md`, cihazlarda yapılan kontroller.

> **Önemli ayrım:** Aşağıda her parçanın yanında «canlıda» mı, yoksa «kodlandı, kurulmayı bekliyor» mu olduğu yazılıdır.

---

## Büyük resim: üç cihaz

```
 TELEFON (Android)                SUNUCU (laptop, 7/24 açık)            ASIL BİLGİSAYAR (RTX 4090)
 ─────────────────                ──────────────────────────            ──────────────────────────
 Egemen uygulaması   ── internet ─▶ Bilgin Depo (merkez)  ◀── iş çeker ──  Bilgin Ekip (işçi)
 Depo web sayfası                  · notlar, dosyalar, ses              · yerel yapay zekâ modeli
 Moonlight                         · iş kuyruğu (Asistan)               · kod yazan ajan
                                   · Egemen ekranı                      · test kapısı
                                   · bilgisayarı uyandırma ───────────▶ (Wake-on-LAN ile açılır)
```

- **Sunucu merkezdir.** Her şey Depo'da toplanır. Asıl bilgisayar kapalı olsa bile işler kaybolmaz, sırada bekler.
- **Asıl bilgisayar işçidir.** 7/24 açık değildir; iş gelince uyandırılır, işi Depo'dan kendisi çeker. Dışarıya açık kapısı yoktur.
- **Telefon kumandadır.** Konuşarak ya da yazarak iş verilir, sonuç telefona gelir.

---

## 1. Sunucu (bilgisayar adı: frkn)

**Donanım:** Windows dizüstü, NVIDIA GTX 1650 ekran kartı, 7/24 açık. 10 TB yedek disk projesi var.

**Üzerinde çalışanlar:**
- **Bilgin Depo** — canlı sürüm 1.8.4 (21.12'de doğrulandı).
  - Notlar, dosyalar, sesle not (Whisper ile konuşmayı yazıya çevirme), video, blog, hatırlatmalar.
  - Dışarıdan erişim Cloudflare tüneliyle.
- **Depo 2.0.2 paketi** — kodlandı, test edildi; Sunucu'ya kondu, **kurulmayı bekliyor** (`C:\BilginDepo\sunucu-denetim\GUNCELLE-2.0.2.cmd`).
  - 2.0 ile gelenler:
    - Depo kendi **ayrı PostgreSQL 18** veritabanına geçer (yalnız bilgisayarın içinden, 127.0.0.1:5433). Fırın programının veritabanından tamamen ayrıdır. Eski SQLite dosyası yedek olarak kalır.
    - **Asistan iş kuyruğu:** telefondan iş girilir, Asıl bilgisayar alır.
    - **Egemen ekranı:** konuşarak ya da yazarak asistan; cevap yazılı ve sesli.
    - **Kural tabanlı komutlar** (yapay zekâsız, hatasız): hatırlat, not al, bilgisayarı uyandır, bilgisayara iş ver.
    - **Beyin seçimi:** kişisel bilgi geçen sorular yalnız Asıl bilgisayarda; genel sorular ücretsiz buluta (FreeLLMAPI).
    - Silen / değiştiren sesli komutlar iki dokunuşla onay ister.
  - 2.0.2 ile gelenler: «kabul listesi» kartı, «Teslim» ve «Kabul» durumları, «👍 Kabul ediyorum» düğmesi (bkz. Bilgin Ekip 2.1).
- **Depo 2.3.0 paketi** — kodlandı, **kurulmayı bekliyor**. Yukarıdaki 2.0.2'nin işini de yapar. Yeni parçalar (`sistem/depo/`):
  - `telefon.py` iPhone / Android yedeği (K28) · `guncelle.py` telefondan yenileme (K29) · `ekran.py` telefonun ekran yardımcısına cevap ve adım (K30)
  - `kisi_sesi.py` konuşanı tanıma (K31) · `ogren.py` + `kesin.py` kişisel üniversite (K32)
  - `fis.py` fiş okuma · `uygulamacik.py` telefonda küçük uygulamalar · `sozler.py` söz takibi · `dugme.py` özellik düğmeleri (K27)
- **Korgun Ekmek fırın programı** — ayrı proje. Kendi PostgreSQL'i var. Egemen ona **dokunmaz**.
- **Apollo** — uzaktan ekran (Moonlight ile bağlanılır). 21.12'de Asıl'daki gibi ayarlandı: bağlanan cihazın boyunda sanal ekran açar, bağlıyken laptop ekranını kapatır.

**Sunucu'daki tek tıklık dosyalar:** `C:\BilginDepo\sunucu-denetim\` (Furkan Bey çift tıklar; her biri yanında `GERI-AL` dosyasıyla gelir).

---

## 2. Asıl bilgisayar (bilgisayar adı: frknb)

**Donanım:** Intel i9-13900K, NVIDIA RTX 4090 (24 GB), 64 GB RAM, 2 × 2 TB NVMe SSD, ASUS ROG Maximus Z790 Hero, Windows 10 Pro.

**Üzerinde çalışanlar:**
- **Apollo** — uzaktan ekran. Bağlanınca monitör kararır, sanal ekran açılır.
- **Bilgin Ekip 2.3.0** kurulu (`E:\BilginEkip`); 2.5.0 paketi hazır (K27, K32, K34). Üretim stüdyosu `E:\BilginEkip\studyo` altında, alan başına ayrı ortam.
- EgemenAI (eski deneme sistemi) 21.12'de kaldırıldı (bkz. karar kaydı K14).

### Bilgin Ekip nasıl çalışır (sade anlatım)

1. **İş alma:** Depo'ya 3 saniyede bir sorar: «Bana iş var mı?» İş varsa alır.
2. **Ajan çalışır:** Tek bir yazılım ajanı (OpenCode) işi yapar. Elinde araçlar var: dosya, komut, internet, PDF / Word / Excel, resim, ses, video, notlar.
3. **Kesin kontrol kapısı:** İş bitince ajanın «bitti» sözüne güvenilmez; program kendisi kontrol eder:
   - istenen dosyalar oluştu mu,
   - kod bozuk mu,
   - Furkan Bey'in istekte yazdığı «## Doğrulama» komutları geçiyor mu,
   - ajanın göremediği gizli testler,
   - var olan testler bozuldu mu (ajan testleri değiştirdiyse yakalanır),
   - dosya türüne göre kontroller: boş PDF, Word'de doldurulmamış yer, Excel'de hata hücresi, siyah video, sessiz ses, açılmamış kaynak, yarım bırakılmış iş, Türkçe metinde yabancı harf.
4. **Kabul listesi:** İsteğe göre «bitmiş sayılması için şunlar olmalı» listesi çıkarılır (M1…M12). Yalnız isteğin içinde gerçekten yazan maddeler kesin sayılır.
5. **Denetçi:** Kesin test yoksa bağımsız denetim yapılır: ana modelden iki ayrı örnek + **farklı aileden ek denetçi (Google Gemma 4)**. Üçü aynı fikirdeyse karar verilir, değilse «belirsiz».
6. **Geçmezse merdiven:**
   - K1: hızlı deneme
   - K2: aynı yerde en çok 3 düzeltme
   - K3: temiz sayfayla, derin düşünerek en çok 2 deneme (ne denendiğini anlatan devir notuyla)
   - K4: kritik işte ikinci bağımsız çözüm; testi geçen seçilir
   - K5: danışman — Claude / Gemini'ye Furkan Bey'in aboneliğiyle sorulur
   - En iyi sonuç her adımda saklanır; sonraki deneme bozarsa en iyisine geri dönülür.
7. **Sonuç sınıfları (telefonda görünür):**
   - **Doğrulandı:** kesin testten geçti.
   - **Teslim:** dosyalar hazır, kesin testi yok (denetçi uygun buldu).
   - **Cevap:** bilgi sorusu.
   - **Doğrulanamadı:** kanıt yok, belirsiz ya da riskli.
   - **Danışma:** yerel sistem çözemedi, dış danışma dosyası hazırlandı.

**Frenler:** aynı adım ya da aynı hata tekrarlarsa durur; iş başına süre sınırı vardır; her adımın düşünme bütçesi sınırlıdır; «Durdur» 1 saniyede işler; enerji (Wh) ölçülür.

### Modeller (seçilen; değişmez hedef)

- **Ana model:** Qwen4-35B-A3B (Unsloth, IQ4_XS, yaklaşık 32 GB). Bütün işleri bu yapar.
- **Ek denetçi:** Gemma 4 26B-A4B (yaklaşık 17 GB). İşlemcide çalışır; yalnız denetim yapar. Ana modelden farklı aile olduğu için onun hatalarını tekrarlamaz.
- **Model sunucusu:** llama.cpp, **sabit sürüm b13029** (kendiliğinden güncellenmez).
- **Qwen3.8-27B:** EgemenAI'den kaldı, `E:\Model-yedek`'te duruyor. **Bilgin Ekip bunu kullanmaz** (Furkan Bey 21.12: «hedefimizden sapmayalım»).

### Teknik ayrıntı (geliştiriciler için)

- OpenCode **1.19.3** sabit (1.19.4 ve sonrası Windows'ta araç bağlantısını bozuyor).
- Model sunucusu 127.0.0.1:8090; ek denetçi 127.0.0.1:8091 (CPU, `-ngl 0`).
- llama-server bayrakları: `-fa on --jinja -np 1 -ub 1024 -ctk f16 -ctv f16 --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU --spec-type draft-mtp --spec-draft-n-max 1 --reasoning-budget -1 --ctx-checkpoints 32 --cache-ram 8192 --metrics`, bağlam 65536.
- «Vekil» katmanı OpenCode ile model arasında durur: düşünme seviyesini her adıma göre ayarlar, bozuk araç çağrılarını onarır, hedef kilidini her isteğe ekler, iş klasörü dışındaki dosyaları değiştirmeden önce yedekler.
- Windows'ta süreç ağacı «Job Object» ile kapatılır (yarım kalan alt programlar kalmaz).
- Her mekanizma ayardan (`duzenek`) tek tek kapatılabilir.
- 2.5 (K34): `gizli.py` (görünmez yazı temizliği), `uzman/kaynak.py` (PMID / DOI kapısı), `bilgin_mcp.kisa_liste` (ilk denemede en çok 9 araç + `diger_arac`), `model.Sunucu.tasma` (kart bekçisi), `mtp-dene` (hızlandırıcı ölçümü), `uzman/vikipedi.py`, `uzman/kit/firin_kit.py`.
- Depo 2.4: `kesin.py` cevap sızıntısı ve yanılgı denetimi, `olcer.py` sıcaklık kaydı (`POST /v1/olcum`, K35).
- Ayrıntı: `incelemeler/OPUS-KODLAMA-TALIMATI-2.1_21-12_1936.md`, `raporlar-ve-loglar/BILGIN-EKIP-2.1-RAPOR_21-12_2055.md`.

---

## 3. Telefon

- **Egemen uygulaması** — telefonda 1.0.3 kurulu; ekran yardımcılı 1.0.7 yayımda (K30), GitHub «Releases»'tan indirilir.
  - Temeli PocketPal AI (açık kaynak, MIT). Adı, renkleri, Türkçesi değişti; titreşim kapalı.
  - İnternet yokken telefonun içindeki küçük modelle çalışır.
  - İnternet varken Depo'ya cihaz anahtarıyla bağlanır (QR okutarak).
  - **Planlanan (22.12 kararı):** telefonu kullanma ve ekranı görme — yazı seçip «notuma aktar», «şu uygulamada şunu yap». Uyandırma sözü («Hey Egemen») **olmayacak** (pil).
- **Depo web sayfası** — telefondan tarayıcıyla; Asistan ve Egemen ekranları.
- **Moonlight** — Sunucu'ya ve Asıl bilgisayara uzaktan ekran bağlantısı.
- **Bilgin Kaydet** — Firefox eklentisi. **İptal (K25):** işini Egemen'in ekranı görme özelliği yapacak. Kodu depoda duruyor, kurulmayacak.

---

## 4. Dış hizmetler

- **GitHub:** `neyapsakki/egemen` — bütün kod ve belgeler (sırlar hariç). Telefon uygulaması GitHub Actions ile derlenir.
- **Cloudflare:** Depo'ya dışarıdan güvenli erişim tüneli.
- **Ücretsiz bulut (FreeLLMAPI):** yalnız gizli olmayan genel sorular için.
- **Claude ve Gemini:** yalnız Furkan Bey'in aboneliğiyle, resmî komut satırı araçlarıyla (`claude -p`, Gemini CLI). İş başına ücretli API yok.

---

## 5. Kod nerede (bu depoda)

- `/` (kök) — Egemen telefon uygulaması (PocketPal AI çatalı). Değişiklikler: `EGEMEN.md`.
- `sistem/depo/` — Bilgin Depo (Sunucu programı).
- `sistem/bilgin-ekip/` — Bilgin Ekip (Asıl bilgisayar programı); kurulum `KUR.cmd`.
- `sistem/bilgin-kaydet/` — Firefox eklentisi.
- `sistem/kurulum/` — Sunucu güncelleme betikleri.
- `sistem/testler/` — otomatik testler (sahte model, sahte veriyle; gerçek müşteri verisi yok).
- `sistem/belgeler/` — eski mimari belgeleri (bu klasördeki belgeler daha günceldir).
- `kaynak/` — bu belgeler.

---

## 6. Bozulmaması gereken kurallar

- **«Bitti» kararını test verir, model vermez.**
- **Tek yazıcı ajan.** İkinci çözüm yalnız seçilir, birleştirilmez.
- **İş kaybolmaz:** Depo kuyruğu tek doğru kaynaktır; yarım iş geri alınır; gönderilemeyen sonuç diske yazılır.
- **Veri sınırları:** Korgun veritabanına, kasaya, İşbaşı'na dokunulmaz. Sırlar yerelde kalır.
- **Para:** İş başına ücretli API yok. Claude girişi başka araca verilmez.
- **Onay:** Para / satın alma her zaman sorulur; sesle silme / değiştirme iki dokunuşla onaylanır.
- **Kurulum:** Tek paket; kullanıcının ayarları korunur; kurulum düğmesine Furkan Bey basar; her sürümle geri alma dosyası gelir.
- **Arayüz:** Türkçe, titreşim yok, telefonda Esc tuşu gerektiren pencere yok.
