# Kararlarınız + 2 önemli soru

**Tarih:** 21.12.2026, 11:50

---

## A. Anladığım kararlar

1. **Gizlilik:** Kararı bana bıraktınız. Esnek olacak, sizi yavaşlatmayacak:
   - Hiçbir işte «buluta gönderilsin mi?» diye sorulmaz.
   - Yalnız şunlar yerelde kalır (sizin bilgisayarlarınızda):
     - içine notlarınızdan ya da dosyalarınızdan bir parça eklenen istekler,
     - IBAN, TC, telefon, parola ya da kart numarası geçen istekler.
   - Geri kalan her şey (genel soru, haber, araştırma, çeviri) doğrudan ücretsiz buluta gider, hızlı cevap gelir.
2. **Ağ:** Kurulu Cloudflare kalır. Tailscale yok.
3. **Onay:** Telefondan sesle verilen ve bir şeyi silen ya da değiştiren komut, yapılmadan önce çift dokunuşla onay ister. Diğer işler sormadan yapılır.
4. **Gece eğitimi:** Yapılmıyor. En son faz olarak kâğıtta kalır; ileride faydalı olur mu, siz karar verirsiniz.
   - «Ne kalsın» sorusunun cevabı şu: Yalnız bir **kayıt defteri** kuruyorum. Telefon, Sunucu ve bilgisayarda ne istendiği, ne yapıldığı, hata olup olmadığı tek yerde yazılır.
   - Bu zaten sorun çıkınca nedenini bulmak için lazım. Eğitim yapılırsa ileride o da bu kayıtları kullanır.
5. **Kurulum:** Her şey tek pakette.
6. **Doğrulanmamış modeller:** Doğrulamadan hiçbir şey kurulmuyor.

---

## B. Soru 1 — PostgreSQL (önemli; yanlış anlaşılma olabilir)

**Durum:** Depo bugün PostgreSQL kullanmıyor, SQLite kullanıyor.

- Sunucu'daki PostgreSQL, **Korgun Ekmek fırın programının canlı veritabanı**.
- Depo'yu yazarken bilerek ondan ayrı tutmuştuk, fırın programına hiç dokunulmasın diye.

**Örnek:** Depo'yu fırının PostgreSQL'ine koyarsak şunlar olabilir:
- Depo'da büyük bir not araması ya da gece yedeği fırının veritabanını yavaşlatabilir.
- Depo güncellemesi sırasında veritabanını yeniden başlatmak gerekirse kasa ve irsaliye o anda durabilir.

**Seçenekler:**

- **B1 (önerim):** Sunucu'ya Depo için **ayrı ikinci bir PostgreSQL** kurulur.
  - Kendi klasörü olur, yalnız bilgisayarın kendi içinden erişilir (dışarıya kapalı).
  - Fırın programının PostgreSQL'ine hiç dokunulmaz.
  - Bütün Depo verisi (notlar, kullanıcılar, geçmiş, asistan işleri) eksiksiz taşınır.
  - Eski SQLite dosyası silinmez, yedek olarak kalır. Sorun çıkarsa tek tıkla eskiye dönülür.
  - Süre: kodlama yaklaşık 3 saat, testler yaklaşık 1 saat.
- **B2:** Fırının PostgreSQL'i içinde Depo'ya ayrı bir veritabanı açılır.
  - Kurulumu daha kısa.
  - Ama fırın programıyla aynı servisi paylaşır, yukarıdaki risk vardır.
  - Önermiyorum.
- **A:** Depo SQLite'ta kalır, PostgreSQL'e geçilmez.

**Sorum:** B1 mi?

---

## C. Soru 2 — Telefon uygulaması (APK) için GitHub bağlantısı

Telefon uygulamasının temeli PocketPal AI olacak (açık kaynak, MIT lisanslı). Bunu «JARVIS» görünümünde derlenmiş bir APK'ya çevirmek için ücretsiz bir derleme makinesi gerekiyor: GitHub Actions.

- Benim çalıştığım ortamda Android derleme araçlarına yer yok (gereken 10 GB'tan fazla, boş yer 3 GB).
- Bunun için GitHub'ı bir kez Claude'a bağlamanız gerekiyor.

**Sizin yapacağınız (tek seferlik, yaklaşık 3 dakika):**
1. claude.ai → Ayarlar → Bağlayıcılar (Connectors) → **GitHub** → Bağla.
2. GitHub hesabınızla giriş yapın.
   - Hesabınız yoksa github.com'da ücretsiz hesap açın.

Bundan sonrası benden:
- çatallama (kopya alma),
- JARVIS görünümü,
- derleme,
- indirme bağlantısı.

**Sorum:** GitHub'ı bağlayabilir misiniz?

---

## D. Siz cevap verene kadar ne yapıyorum

Beklemiyorum. Hiçbir karara bağlı olmayan kısmı şimdi yapıyorum: **Depo içinde JARVIS ekranı.**

Telefonda bugün çalışır. Depo'yu ana ekrana eklediğinizde uygulama gibi açılır. İçinde şunlar olacak:

- **Görünüm:** Siyah-camgöbeği, resmî görünüm. Ortada sesinize tepki veren halka. Titreşim yok.
- **Konuşma:** Konuşurken söyledikleriniz ekranda canlı yazıya döner.
  - Bunun için Depo'daki mevcut ses tanıma (Whisper, Sunucu'nun ekran kartında) kullanılır.
- **Yazarak kullanım:** Yazarak da soru sorulabilir.
- **Cevap:** Hem yazılı gelir hem Türkçe sesle okunur.
- **Beyin:** Sistem soruya göre kendisi seçer, ekranda bir rozet hangisinin cevap verdiğini gösterir:
  - genel sorular → ücretsiz bulut (hızlı),
  - kişisel ve ağır işler → Asıl bilgisayar.
- **Eylemler:**
  - «Yarın 7'de hatırlat» → Depo hatırlatması + telefona bildirim
  - «Not al …» → Depo notu
  - «Bilgisayarı uyandır» → Asıl bilgisayar açılır
  - Silme ve değiştirme komutları çift dokunuşla onay ister.

**Tahmini süre:** kodlama yaklaşık 2,5 saat, testler yaklaşık 40 dakika.

Telefon APK'sı (internetsiz çalışan küçük model) GitHub bağlanınca bunun üzerine eklenir.

---

## Tamamlananlar

- Derin araştırma bitti ve okundu.
- Kararlarınız işlendi.

## Açık kalanlar

- JARVIS ekranı (başladım).
- PostgreSQL taşıması (Soru 1'i bekliyor).
- Telefon APK'sı (Soru 2'yi bekliyor).
- **Bilgin Kaydet:** Mozilla hesabı ve imzalama sizi bekliyor. Unutmayın.

## Benden beklenen karar

- **Soru 1:** B1 mi?
- **Soru 2:** GitHub bağlanabilir mi?
