# Asistanın «eli kolu»: bilgisayarı kendi kullanması — öneri ve sorular

21.12.2026 07:45 · Bu bir öneri. «Başla» demeden hiçbir şeyi değiştirmeyeceğim.

## Ne istediniz (benim anladığım)

- Telefondan bir iş yazacaksınız; Asıl bilgisayar o işi baştan sona **kendisi** yapacak. Size «şuraya tıkla, buna evet yaz, konsola şunu yaz»
  dedirtmeyecek.
- Gerekince kendisi Claude'a ya da Gemini'ye soracak. Sizin açık oturumunuzu kullanacak, sayfayı açacak, dosyayı yükleyecek,
  cevabı alıp işe devam edecek.
- **API olmayacak** (soru başına para yok).
- OpenClaw ya da Hermes Agent gibi olacak, ama gerçekten işe yararsa.

## Şu an elinde olan

- Komut çalıştırma, dosya okuma / yazma / taşıma, Word / Excel / PDF.
- Kendi tarayıcısı: siteye girer, okur, tıklar, form doldurur.
- Git ve web sayfası getirme araçları.
- Video / resim / ses inceleme.
- Telefondan iş verme ve onay (Depo → Asistan): bu zaten «mesajla komut» kanalı.

**Eksik olan:** Masaüstünü görüp program kullanma kapalı. Nedeni: asistan, oturum açılmadan arka planda çalışıyor; o hâlde ekranı göremez.

## Önerim: 3 parça

### 1. Ekranı görsün, programları kullansın
- Asistan ekranı görebilecek biçimde çalışacak (oturum düzeni: yalnız Asıl bilgisayarda yazılı).
- Masaüstü aracı açılacak: program açar, tıklar, yazar, ekranı okur.
- Önemli düğmelerde (sil, gönder, satın al, kur) telefona **iki dokunuşlu onay** gelmeye devam edecek. Parola kutusuna asla yazmayacak.

### 2. Claude'a ve Gemini'ye API'siz sorsun — iki yol var

**Yol A (önerim): resmî komut satırı programları, sizin hesabınızla**
- **Claude Code**: Claude aboneliğinizle bir kez giriş yaparsınız, API anahtarı gerekmez. Asistan bir şey takıldığında ona dosyayı verir, sorar,
  cevabı alır. Kullanım, aboneliğinizin hakkından düşer.
- **Gemini CLI**: Google hesabınızla bir kez giriş yaparsınız. Ücretsiz kotası var.
- Neden bu yol:
  - Sağlam çalışır.
  - Sayfa tasarımı değişince bozulmaz.
  - Hesabınız riske girmez.

**Yol B: web sayfasını tarayıcıyla kullanmak (claude.ai, gemini.google.com)**
- Teknik olarak yapılabilir. Ama Anthropic ve Google kurallarında **sitelerin otomatik programla kullanılması yasak**. Hesabınız
  kapatılabilir.
- Ayrıca sayfa her değiştiğinde bozulur ve sizi yine uğraştırır.
- **Önermiyorum.**

### 3. Sizi uğraştırmasın
- Bir şey takılınca önce kendisi dener. Sonra Claude Code'a / Gemini'ye danışır. En sonda size **tek, kısa bir soru** sorar (telefona).
- «Şuraya tıkla» gibi adımları size değil, kendine yaptırır. Sizden yalnız şunları ister:
  - parola girmek
  - ilk girişte hesap doğrulaması
  - geri dönüşü olmayan bir şeye «evet» demek

## Sizin bir kez yapacaklarınız (ömürlük)

1. KUR.cmd'yi çalıştırmak (zaten bekliyor).
2. Claude Code'a ve Gemini CLI'ye bir kez giriş yapmak. Kurulum açar; siz yalnız hesabınızla «izin ver» dersiniz.
3. Oturum düzeni (yalnız Asıl bilgisayarda yazılı).

---

## Sorularım

1. **Hangi bilgisayar?** Asıl bilgisayar (frknb, RTX 4090) mı? Önerim: Asıl bilgisayar. Sunucu dükkânın işleriyle meşgul.
2. **Yol A'yı onaylıyor musunuz?** (Claude Code + Gemini CLI, sizin hesabınızla, API yok.)
3. Oturum düzeni (yalnız Asıl bilgisayarda yazılı).
4. **Tarayıcı:** Asistanın kendi ayrı tarayıcısı olsun, siz istediğiniz sitelere bir kez giriş yapın. Sizin normal Chrome'unuza dokunmasın. Bu uygun mu? (Önerim: evet.)
5. **Onay:** Telefona onay yalnız riskli işlerde mi gelsin? Riskli işler: silme, gönderme, satın alma, program kurma, ayar değiştirme. Yoksa her adımda mı?
6. **Mesaj kanalı:** Depo → Asistan yeterli mi, yoksa Telegram / WhatsApp'tan da yazabilmek ister misiniz? (Önerim: şimdilik Depo yeterli.)
7. **Claude'a ne kadar sorsun?** Aboneliğinizin hakkı sınırlı. Önerim: yalnız takıldığında, günde en çok 10 soru (ayardan değişir).

## Hatırlatma

- **Bilgin Kaydet** (Firefox eklentisi): Mozilla'da imzalatma sizi bekliyor (bir kez, ~10 dk).
