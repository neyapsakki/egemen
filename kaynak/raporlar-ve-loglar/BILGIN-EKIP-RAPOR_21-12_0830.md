# Bilgin Ekip — 8. tur raporu (araştırma sonrası: Claude/Gemini'ye sor, ücretsiz bulut, Telegram, bülten, hafıza, tanıtım)

Teslim: 21.12.2026 08:30 · Önceki rapor: BILGIN-EKIP-RAPOR_21-12_0740

## Kısa özet

İstekleriniz (07:38–08:07):
- Bilgisayar kendi işini yapsın, sizi uğraştırmasın.
- Claude'a ve Gemini'ye API'siz sorabilsin.
- Videodaki ücretsiz token sisteminden ve öteki araçlardan yararlanılsın.
- Ayarlarda tanıtım ekranı ve tanıtım videoları olsun.
- Araştırıp uygulasın, durmasın.

Yapılan 9 şey (hepsi denendi, testler hatasız):

1. **«Claude'a sor / Gemini'ye sor»** (API yok). Claude için aboneliğiniz, Gemini için Google hesabınız kullanılıyor.
   - Araştırmada önemli bir değişiklik çıktı: Gemini CLI, 18.06.2026'dan beri ücretsiz hesaplara hizmet vermiyor. Bu yüzden Gemini için
     Google'ın **Antigravity** programına geçtim.
   - Antigravity'nin kuralları bu kullanıma izin veriyor: her soru bütün bir iş olarak veriliyor, ekibin her adımına bağlanmıyor.
2. **Takılınca kendisi danışıyor.** İş doğrulanamazsa önce Gemini'ye, olmazsa Claude'a soruyor ve gelen talimatla bir kez daha deniyor.
3. **Eli kolu.** Asistan oturumunuzda çalışıyor; ekranı görüyor, program açıyor, tıklıyor, yazıyor. Önemli adımlarda telefona onay geliyor.
4. **Ücretsiz bulut havuzu (FreeLLMAPI).** Haber ve genel araştırma gibi **gizli olmayan** metin işlerini ücretsiz servislere dağıtıyor.
   - Metinde e-posta, telefon, IBAN, kimlik no, parola ya da kart no görürse o metni **buluta göndermiyor**.
   - Bulut cevap vermezse aynı işi yerel modelle yapıyor.
5. **Telegram'dan iş verme.** Botunuza yazdığınız mesaj iş oluyor, sonuç Telegram'a dönüyor.
   - Yalnız sizin bağladığınız hesap kabul ediliyor.
   - Bilgisayarda kapı açılmıyor.
6. **Sabah bülteni.** Her sabah 07:45'te AA, BBC Türkçe ve DW Türkçe okunuyor; en önemli 10 haber ve fırını ilgilendirenler özetleniyor.
7. **Hafıza.** Her işten kısa not alınıyor; yeni işte eski notlar hatırlanıyor. «… unut» derseniz siliniyor.
   - Notlar tamamen bu bilgisayarda; kimseye gönderilmiyor.
8. **Güncel kod belgeleri (Context7)** ve **sistem önerici** (Anthropic'in resmî becerisi; projeyi tarayıp öneri veriyor, hiçbir dosyayı değiştirmiyor).
9. **Ayarlar → «Asistan: neler yapabilir?»**
   - 22 yetenek listeleniyor; her birinin yanında «hazır / kapalı» yazıyor.
   - Örnek cümleler var; «Asistana yaz» düğmesi örneği iş kutusuna koyuyor.
   - **7 Türkçe sesli tanıtım videosu** var (her biri 30–45 sn).
   - Asistan sayfasında da «Neler yapabilir?» bağlantısı var.
   - Telegram'dan ya da zamanlanmış görevle gelen işler listede «Telegram'dan / zamanlanmış» diye görünüyor.

**Kurulum kararı:**
- Kurulabilir: Sunucu'da `GUNCELLE-1.9.0.cmd`. Paket yenisiyle değiştirildi ve geri okunup karşılaştırıldı: **AYNI**.
- Asıl bilgisayarda `BilginEkip-1.0.0_21-12_0830.zip` → `KUR.cmd`.

## Neyi bilerek YAPMADIM (araştırmaya göre)

- **claude.ai / gemini.google.com sayfalarını programla kullanmak:** Anthropic koşulları bunu yasaklıyor, hesabınız kapatılabilir.
- **Claude oturum anahtarını başka programa vermek:** koşullara aykırı.
- **Aynı serviste birden çok ücretsiz hesap açıp döndürmek:** hesap kapatma riski var. Her servise **tek** hesabınızın anahtarı girilir.
- **OpenClaw kurmak:**
  - Ciddi güvenlik açıkları çıktı (tek tıkla uzaktan ele geçirme; beceri pazarında yüzlerce zararlı beceri).
  - Onun yerine iyi fikirlerini (Telegram, zamanlanmış görev, hafıza) kendi sisteminize güvenli hâliyle ekledim.
- **claude-mem kurmak:**
  - Varsayılan olarak Claude kotanızı harcıyor ve kullanım verisi gönderiyor.
  - Aynı fikri tamamen yerel bir hafızayla yaptım.
- **Strix (güvenlik saldırı testi):** Docker + WSL2 istiyor, bakımı ağır, yerel modelle zayıf çalışıyor. Sonraya bıraktım.

## Testler (somut)

- Claude / Gemini (sahte programlarla, gerçek hesaba bağlanmadan): **21/21**.
  - Denenenler: soru dosyayla / girdiyle gidiyor; parola ve IBAN gitmiyor; üretilen dosyalar geri geliyor; günlük sınır çalışıyor; haftalık kota dolunca açık hata veriyor.
  - Takılınca danışıp talimatla doğruluyor; talimatla da olmazsa bir kez danışıp danışma dosyası hazırlıyor.
- Ücretsiz bulut: **8/8**.
  - Genel metin buluta gidiyor (anahtarla).
  - e-posta, IBAN, kimlik no, telefon ve parola içeren metinler buluta **gitmiyor**.
  - Bulut hata verince yerel model yapıyor; bulut kapalıyken hiç istek gitmiyor.
- Hafıza: **9/9**. Parola ve süre satırı not edilmiyor; unutma onaylı; yeni işte eski not hatırlanıyor.
- Telegram ve zamanlanmış görev (gerçek Depo, sahte Telegram): **17/17**.
  - Yabancıya cevap yok; yanlış kod reddediliyor; kod bir kez geçerli; sonuç dönüyor.
  - Bülten saatinde bir kez açılıyor; saatte en çok 30 iş açılabiliyor.
- Context7: gerçek program kuruldu ve açıldı (2 araç); kurulum, sizin ayarınızı korudu.
- Sistem önerici becerisi: lisans (Apache-2.0) ve güvenlik taramasından geçti; 9 beceri kilitli.
- Masaüstü onayı: «hepsi» ve «kademeli» seçenekleri denendi.
- Tanıtım ekranı (telefon boyu, gerçek Depo): **HATASIZ**.
  - 22 satır doğru durumlarla geliyor; sayfa taşmıyor; video oynuyor; «Asistana yaz» örneği iş kutusuna koyuyor.
  - Videoların sesi yazıya çevrilerek denetlendi.
- Önceki testler (bu turda değişen dosyalar yüzünden yeniden): akış 32/32, Depo ekip API, eklenti API, MCP 15/15, beceri 26/26: **HATASIZ**.

## Düzeltilen sorunlar

- Bilgisayar sesi «Claude» kelimesini «Cilavd» diye okuyordu. Anlatımda «Klod», «Cemini» yazdım.
- Uzun sorular Windows komut uzunluğu sınırına takılabiliyordu. Artık Claude'a girdi olarak, Gemini'ye dosya olarak gidiyor.
- Anthropic becerisinin lisansı üst klasördeydi ve bulunamıyordu. Artık üst klasörlere de bakılıyor.
- Güvenlik taraması, «.env dosyalarını koru» diyen bir belgeyi yanlışlıkla şüpheli sayıyordu. Belgelerde artık yalnız okuma / gönderme ile birlikte arıyor.
- Tanıtım listesi ilk denemede «Hata» veriyordu (sayfa cevabında «ok» alanı yoktu). Eklendi.

## Süreler

- Kodlama: ~2 sa 10 dk
- Testler: ~40 dk
- Toplam: ~2 sa 50 dk (07:53–08:30 ve öncesi)

---

## Tamamlananlar

- Claude / Gemini (Antigravity) danışmanları ve kendiliğinden danışma
- Eli kolu: masaüstü aracı
- Ücretsiz bulut havuzu ve gizlilik süzgeci
- Telegram, sabah bülteni, yerel hafıza
- Context7 ve sistem önerici
- Tanıtım ekranı ve 7 video
- KUR'a yeni adımlar ve sorular; yeni düğmeler: CLAUDE-GEMINI-BAGLA, BULUT-AC, TELEGRAM-AC
- Depo paketi Sunucu'da (kurulmadı)

## Açık kalanlar

- Hafızayı Depo'dan görme / silme ekranı. Şimdilik «… unut» ile siliniyor.
- Ayda bir kendiliğinden «sistemimi tara» görevi. Şimdilik elle «/claude-automation-recommender» yazarak çalışıyor.
- Strix (güvenlik testi), derin araştırma programı (Local Deep Research), resim üretme: sonraya.
- Asıl bilgisayarda gerçek deneme: KUR'dan sonra.

## Benden beklenen karar

1. **Depo 1.9.0:** Sunucu'da `C:\BilginDepo\GUNCELLE-1.9.0.cmd`'ye çift tıklayın.
2. **Asıl bilgisayar:** `KUR.cmd`. Yeni sorulara önerilerim:
   - «belge araçları» → **E**
   - Oturum soruları: yalnız Asıl bilgisayarda yazılı
   - «FreeLLMAPI kurulsun» → **E**
3. KUR'dan sonra, bir kez:
   - **CLAUDE-GEMINI-BAGLA.cmd**
   - **BULUT-AC.cmd**: önce FreeLLMAPI panelinde kendi servis anahtarlarınızı girin.
   - İsterseniz **TELEGRAM-AC.cmd**.
4. **Masaüstü onayı:** her adımda mı, yoksa «kademeli» mi (bakmak, kaydırmak, tıklamak serbest; yazmak, program açmak onaylı)? Önerim: ilk hafta **her adımda**, sonra kademeli.
5. **Sabah bülteni** 07:45'te açık geliyor. Saat ya da haber kaynakları değişsin mi?
6. **Hatırlatma — Bilgin Kaydet:** Firefox eklentisini Mozilla hesabınızla imzalatmak (bir kez, ~10 dk).

## Kaynaklar (araştırma raporundan)

- Claude aboneliğiyle `claude -p`: https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- Antigravity SSS (agy -p izni): https://antigravity.google/docs/faq.md
- Antigravity CLI kılavuzu: https://everpod.ai/guides/antigravity-cli
- FreeLLMAPI (winget): https://winstall.app/apps/TashfeenAhmed.FreeLLMAPI
- Context7: https://octomind.run/blog/context7-mcp
- Claude Automation Recommender: https://skills.browseract.com/skills/anthropics-claude-plugins-official-claude-automation-recommender
- claude-mem: https://github.com/thedotmack/claude-mem
- Strix: https://github.com/usestrix/strix
- OpenClaw güvenlik: https://blog.cyberdesserts.com/openclaw-malicious-skills-security/
