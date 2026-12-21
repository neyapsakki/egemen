# Bilgin Ekip — Asıl bilgisayar

Telefondaki **Depo → Asistan** sayfasına yazdığınız işi bu bilgisayar yapar: program yazar ve dener, dosyaları düzenler,
belgeleri okur, internette araştırır, notlarınıza yazar. Sonucu **kanıtıyla** telefona gönderir.

Model bu bilgisayarda çalışır (RTX 4090). İnternetteki ücretli bir hizmete bağlı **değildir**; soru başına para ödenmez.

---

## Kurulum (bir kez)

1. Bu ZIP'i açın (sağ tık → Tümünü ayıkla). Nereye açtığınız fark etmez.
2. Açılan klasörde **KUR.cmd**'ye çift tıklayın.
3. Windows «Bu uygulamanın değişiklik yapmasına izin verilsin mi?» diye sorar → **Evet**.
4. Kurulum 3 şey sorar:
   - «Model şimdi indirilsin mi?» → **E** (yaklaşık 32 GB; internet hızına göre 15 dk – 2 saat. Bu sırada başından kalkabilirsiniz.)
   - «İkinci görüş modeli…» → **H** yeterli (isteğe bağlı, 17 GB).
   - Depo kodu: telefonda **Depo → Asistan → sağ üstteki ··· → «Asıl bilgisayarı bağla»**. Çıkan 8 haneli kodu yazın.
   - «Word / Excel / PowerPoint / PDF becerileri için belge araçları kurulsun mu?» → **E** (LibreOffice, Pandoc, Node.js; ~1 GB)
   - «Model ayarları denenip en hızlısı seçilsin mi?» → **E** (10–25 dk; bu bilgisayara en hızlı ayar ölçülerek seçilir.)
   - «Asistan OTURUMDA çalışsın mı (ekranı görsün, programları kullansın)?» → **E**
   - «Bilgisayar açılınca kendiliğinden oturum açılsın mı?» → **E**, sonra Windows parolanızı **siz** yazarsınız (ekranda görünmez,
     Windows'un şifreli kasasına gider; düz yazı olarak hiçbir yere yazılmaz).
5. Sonunda yeşil «KURULUM BİTTİ» yazar. Telefonda Asistan sayfasında **🟢 Hazır** görünür.
6. Uygun bir anda bilgisayarı **bir kez yeniden başlatın** (ekran kartı ayarı için).

Kurulum yarıda kalırsa KUR.cmd'yi yeniden çalıştırın; biten adımları atlar, indirmeye kaldığı yerden devam eder.
Her şey `E:\BilginEkip\kurulum-raporu.md` dosyasına yazılır.

---

## BIOS'ta tek ayar (uzaktan açma için, bir kez)

Telefondan **«Uyandır»** ile bilgisayarı açabilmek için:

1. Bilgisayarı açarken **Del** tuşuna basın (ASUS BIOS).
2. **F7** ile «Advanced Mode»a geçin.
3. **Advanced → APM Configuration**:
   - **Power On By PCI-E** → **Enabled**
   - **ErP Ready** → **Disabled**
4. **F10** → Kaydet ve çık.

İşlemci (i9-13900K) için ayrıca öneri: ASUS'un güncel BIOS'unu kurun (Intel'in 13./14. nesil işlemcilerdeki
yıpranma sorununa karşı «0x12B» ve sonrası mikro kodu içerir). Bu, işlemcinin ömrü için önemlidir.

---

## Ne kuruldu, nereye

- `E:\BilginEkip\` — her şey burada (Windows sıfırlansa da kaybolmaz)
- `program\` ekip, `venv\` Python, `llama\` model sunucusu, `modeller\` model, `tarayici\` ekibin kendi tarayıcısı
- `isler\` her işin klasörü ve tam kaydı · `beceriler\` öğrenilen talimatlar · `cop\` ekibin «sildiği» dosyalar (geri alınabilir)
- Zamanlanmış görev **Bilgin\BilginEkip**: bilgisayar açılınca (oturum açmasanız da) 30 sn sonra başlar. Parola istemez.

Model sunucusu yalnız bu bilgisayarın içinden erişilebilir (127.0.0.1:8090); ağa açık kapı yoktur.
Bilgisayar Depo'ya kendisi bağlanır (Sunucu'ya doğru), dışarıdan bu bilgisayara bağlanılmaz.

---

## Güvenlik

- Silme, taşıma, program kurma, kayıt defteri, ağ ayarı, «Gönder / Satın al / Giriş» düğmeleri → telefona **onay** gelir
  (ilk dokunuş «emin misiniz?», ikinci dokunuş onay).
- «Sil» gerçekte silmez; dosyayı `E:\BilginEkip\cop\` klasörüne taşır.
- Windows klasörüne ve ekibin kendi gizli dosyalarına dokunamaz. Parola kutusuna asla yazmaz.
- Onaysız yazabildiği yerler: Masaüstü, Belgeler, İndirilenler ve işin kendi klasörü (`ayar.json`'dan değiştirilebilir).

---

## Düğmeler (bu klasörde)

- **KUR.cmd** — kurulum / güncelleme (yeniden çalıştırılabilir)
- **BAGLA.cmd** — Depo bağlantısı koptuysa yeniden bağla
- **AYAR-BUL.cmd** — en hızlı ayarı yeniden ölç (sürücü / llama.cpp güncellemesinden sonra)
- **SINAV.cmd** — 8 gerçek görevle başarıyı ölç; rapor `sinav\` klasörüne. Aynı görevler `GOREVLER.md`'de: Claude'a da verip karşılaştırın.
- **OLC.cmd** — (2.0) tek gecelik ölçüm: YENİ motor ile ESKİ zinciri 8 zor görevde 3'er kez yarıştırır, gizli testle puanlar.
  Rapor `olcum\` klasörüne; sonunda tek satır karar yazar («hangisi kullanılsın»). Claude / Gemini kotası harcanmaz.
- **DURUM.cmd** — model, ekran kartı, bağlantı durumu
- **KALDIR.cmd** — açılış görevini kaldırır (dosyalar silinmez)
- **GEMINI-AC.cmd** — YouTube özeti için Google Gemini anahtarını girer (isteğe bağlı, ücretsiz kota; boş bırakılırsa kapanır)
- **CLAUDE-GEMINI-BAGLA.cmd** — Claude aboneliğiniz ve Google hesabınızla **bir kez** giriş (tarayıcı açılır, «izin ver» dersiniz).
  Gemini için Google'ın **Antigravity** programı kullanılır (Gemini CLI 18.06.2026'dan beri ücretsiz hesaplara hizmet vermiyor).
- **BULUT-AC.cmd** — ücretsiz bulut havuzunu (FreeLLMAPI) bağlar. Önce FreeLLMAPI panelinde (http://127.0.0.1:3001) kendi sağlayıcı
  anahtarlarınızı girin (Groq, Cerebras, OpenRouter, Google AI Studio…; her birinde **tek** hesabınız), sonra panelin birleşik anahtarını yapıştırın.
- **TELEGRAM-AC.cmd** — Telegram'dan iş verme: @BotFather'da kendinize bot açın, jetonu yapıştırın, botunuza «/bagla kod» yazın.
  Bundan sonra işe «Claude'a sor» / «Gemini'ye sor» yazabilirsiniz. API yok.
- **BECERILER.cmd** — kurulu becerileri ve hazır araçları listeler, değişmiş / bozulmuş beceri var mı denetler

Telefondan da yapılabilenler (Depo → Asistan → ···): **Uyandır**, **Asıl bilgisayarı uyut**, **Ekran kartını boşalt (oyun için)**,
**Modeli yeniden yükle**.

---

## İşler nasıl yürür (2.0 — yeni motor)

Araştırma (21.12.2026) şunu gösterdi: sıralı işlerde «yönetici → uzman → denetçi» zinciri sonucu kötüleştiriyor; tek ve iyi
bir ajan + sert test daha iyi. Ajanların «bitti» deyip yanıldığı işler çok; o yüzden «bitti» sözüne değil teste güvenilir.

1. **Tek ajan** (hazır ve bakımı yapılan OpenCode) işi yapar; dosya / komut / internet / notlar / PDF-Word-Excel-resim-video
   araçlarının hepsi elinde.
2. «Bitti» deyince **zorunlu kontrol turu**: isteğin her maddesini araçla kanıtlar, eksiği düzeltir.
3. **Test kapısı** (ajan bunu göremez): istenen dosyalar var mı, kod / JSON bozuk mu, talimattaki «## Doğrulama» komutları,
   projedeki testler. Test yoksa **temiz bağlamlı inceleme**: yalnız istek + üretilen dosyalar + gerçekten çalışan komutların
   çıktısı (ajanın sözleri değil).
4. Geçmezse kademe kademe: aynı oturumda en çok 3 **düzeltme** → **derin düşünme** kipi, temiz sayfa, en çok 2 deneme →
   **Kritik** işaretli ve testi olan işte **bağımsız ikinci çözüm**, testi geçen / en çok geçen / en küçük değişiklik seçilir →
   son çare **Claude / Gemini'ye danışma** (aboneliğiniz, günlük sınırlı) → olmazsa danışma dosyası.
5. **Frenler**: aynı adım 4 kez ya da aynı hata 3 kez tekrarlanırsa o deneme durur; iş başına süre sınırı (normal 40 dk,
   kritik 70 dk); model sunucusu düşerse bir kez yeniden başlatılır (bu «başarısız» sayılmaz). «Durdur» 1 saniyede işler.
6. Her işin sonunda kısa satır: süre · kademe · kaç deneme · test sonucu. Ayrıntı iş klasöründeki `kayit.json`'da.

Eski zincire dönmek (yalnız karşılaştırma için): `ayar.json` → `"motor": "eski"`. OpenCode kurulu değilse eski zincir kendiliğinden çalışır.

---

## Göz, kulak, ses

- **Resim**: Asistan sayfasında 📎 ile resim ekleyin → ekip resmi görür (yazıyı okur, ne olduğunu anlatır).
- **Video / ses**: 📎 ile video ekleyin → konuşmayı yazıya çevirir (zaman damgalı), sahne / slayt değişimlerini bulup karelere bakar,
  ekrandaki yazıları okur; sonra **özet**, **döküm** ve **görüntü notları** dosyalarını telefona yollar. Uzun videolar parça parça özetlenir
  (hiçbir bölüm atlanmaz). Aynı videoya ikinci soru sorulunca yeniden dinlemez (önceki döküm kullanılır).
- **Seslendirme**: «şu metni seslendir» → Türkçe .mp3.
- **YouTube**: bağlantıyı yazın → Google Gemini izler (indirme yok). Önce **GEMINI-AC.cmd** ile anahtar girilmeli; girilmezse kapalıdır.

---

## Beceriler ve hazır araçlar

- **Beceri** = bir işin «nasıl yapılır» talimatı (açık standart: her biri bir klasör, içinde `SKILL.md`). Ekip işe uyan beceriyi
  kendisi açar. Kurulu gelenler (Anthropic, Apache-2.0 lisanslı, sabit sürüm): **Word (docx), PDF, PowerPoint (pptx), Excel (xlsx)**,
  beceri üretici, MCP üretici, web uygulaması testi, ön yüz tasarımı. Telefondan `/xlsx …` diye yazarsanız o beceri baştan açılır.
- Başarıyla biten talimatlı işler de beceri olarak saklanır (`beceriler\ogrenilen-…`).
- Yeni beceri: `program` klasöründe `..\venv\Scripts\python -m bilgin_ekip beceri kur github:sahip/depo/klasör` — kurmadan önce
  lisans ve güvenlik taraması gösterilir; güvenilmeyen kaynak için **KABUL** yazmanız gerekir. Her becerinin kaynağı, sürümü ve dosya
  özetleri `beceriler\beceriler.lock`'ta durur; sonradan değişen dosya BECERILER.cmd'de görünür.
- **Hazır araçlar (MCP)**: **git** (kod uzmanı; kayıt / dal değişikliği telefondan onaylı) ve **web getir** (araştırma) açık gelir.
  **Windows masaüstü** (program aç, tıkla, yaz) kurulur ama **kapalıdır**: ekip oturum açılmadan çalıştığı için masaüstünü göremez;
  ayrıca Python 3.14 ister. Açmak için `ayar.json` → `mcp.sunucular.masaustu.etkin: true`.
- **Kod ajanı (OpenCode)**: kod uzmanı büyük kodlama işlerini ona verir; aynı yerel modeli kullanır, yalnız işin klasöründe çalışır,
  tehlikeli komutlar (biçimlendirme, kayıt defteri, kapatma, toplu silme…) ona kesin yasaktır. Sonucu kod uzmanı ve denetçi test eder.
  Kapatmak için `ayar.json` → `"kod": {"kip": "kapali"}`.

---

## Claude'a ve Gemini'ye sorma (API yok)

- İşe **«Claude'a sor»** ya da **«Gemini'ye sor»** yazın. Asistan soruyu ve gereken dosyaların kopyasını verir, cevabı ve ürettiği dosyaları alır,
  işe kendisi devam eder.
- Ekip takılırsa (denetçi doğrulayamazsa) önce **Gemini'ye**, olmazsa **Claude'a** kendisi danışır, gelen talimatla bir kez daha dener.
- Claude, aboneliğinizin hakkından düşer; Gemini (Antigravity), Google'ın haftalık ücretsiz kotasıdır. Günlük sınır: Claude 10, Gemini 40
  (`ayar.json` → `dis_akil.gunluk_sinir`). Kapatmak: `"dis_akil": {"etkin": false}`.
- Parola, IBAN, anahtar gibi bilgiler gönderilmeden çıkarılır. Dış akıl komut çalıştıramaz; yalnız kendi geçici klasörüne yazabilir.
- claude.ai / gemini.google.com sayfaları **programla kullanılmaz** (iki şirketin kurallarına aykırı, hesabınız kapatılabilir).

## Eli kolu: ekranı görür, programları kullanır

- KUR'da «OTURUMDA çalışsın» derseniz asistan sizin oturumunuzda, görünmez pencerede çalışır; masaüstü aracı açılır.
- Program açma, tıklama, yazma gibi her adımda telefona **iki dokunuşlu onay** gelir. Ekranı okumak onay istemez.
- Ekran kilitliyken masaüstünü kullanamaz (dosya, komut, tarayıcı işleri sürer).

## Telefonda tanıtım

Depo → **Ayarlar → «Asistan: neler yapabilir?» → Tanıtımı aç**: bütün yetenekler, bu bilgisayarda hazır olup olmadıkları, örnek cümleler
(«Asistana yaz» ile iş kutusuna gelir) ve 6 kısa tanıtım videosu.

## Ücretsiz bulut, Telegram, sabah bülteni, hafıza

- **Ücretsiz bulut havuzu**: yalnız «şu metni özetle / çevir / maddele» gibi tek adımlık, **gizli olmayan** işler. Metinde e-posta, telefon,
  IBAN, kimlik no, parola, kart no görülürse o metin buluta gitmez, bu bilgisayarda işlenir. Ücretsiz servislerde gönderilen metin
  servis tarafından okunabilir; bu yüzden dosyalarınız ve ekran işleri hep yerel modelde kalır. Bulut cevap vermezse iş yerel modelle sürer.
- **Telegram**: mesaj → iş; sonuç Telegram'a döner. Bilgisayarda kapı açılmaz. Onaylar Depo'dan. Dosya / ses Telegram'dan alınmaz.
  Not: mesajlar ve sonuç özetleri Telegram sunucularından geçer; gizli işleri Depo'dan verin.
- **Sabah bülteni**: her sabah 07:45 (AA, BBC Türkçe, DW Türkçe). Kapatmak / saat değiştirmek: `ayar.json` → `zamanli`.
- **Hafıza**: her işten kısa not (`hafiza.db`, yalnız bu bilgisayarda). «… unut» derseniz siler (onay ister).
- **Güncel kod belgeleri (Context7)**: kod uzmanı kütüphane belgelerinin güncelini okur. İsteğe bağlı ücretsiz anahtar yoksa da çalışır (az kota).
- **Masaüstü onayı**: varsayılan her adımda onay. Daha az uğraşmak isterseniz `mcp.sunucular.masaustu.onay: "kademeli"` — bakmak, kaydırmak,
  tıklamak serbest; yazmak, program açmak, komut, dosya, pano → onay.
