# Danışma döngüsü: API yok, Markdown ile akıl danışma (20.12.2026)

## Evet, doğru. Düzen şöyle:
1. Yerel sistem bir işte **takılır**: test geçmez ya da nasıl yapılacağını bilemez.
2. Size bir **«Danışma dosyası»** (.md) hazırlar ve telefona bildirim gelir: «Zorlandım, danışmam lazım. [Dosyayı indir]»
3. Siz dosyayı **bana, Gemini'ye ya da başka bir yapay zekâya** verirsiniz.
4. O yapay zekâ size bir **«Talimat dosyası»** (.md) verir.
5. Talimat dosyasını Depo'ya yüklersiniz. Yerel sistem uygular, test eder ve sonucu bildirir.

- **API parası: sıfır.** Hepsi zaten kullandığınız sohbetlerin içinde.
- **Markdown doğru seçim:** her yapay zekâ en iyi bunu anlar. Dosyanın içine gereken kod parçaları da konur.

## «Danışma dosyası» neleri içerir? (yerel sistem kendisi yazar)
- **İstenen iş:** sizin cümlenizle.
- **Yapılanlar:** hangi yollar denendi.
- **Takıldığı yer:** hata mesajı ve test çıktısı.
- **İlgili kod parçaları:** yalnız gereken kısım, bütün program değil.
- **Ortam:** hangi program, hangi sürüm.
- **Soru:** «Bunu nasıl yapmalıyım?»
- **Cevap kalıbı:** dış yapay zekâdan cevabı hangi düzende istediği yazılır. Böylece gelen talimat hep aynı biçimde olur ve yerel sistem kolay uygular.
- **Gizlilik:** Parolalar, anahtarlar ve kişisel bilgiler dosyaya **otomatik olarak girmez.**

## «Talimat dosyası» düzeni (dış yapay zekâ bu kalıpla cevap verir)
- **Yöntem:** kısa açıklama.
- **Adımlar:** 1, 2, 3…
- **Değişecek dosyalar ve kodlar.**
- **Kontrol:** işin doğru olduğu nasıl anlaşılır, hangi test geçmeli.

## Ek fayda: sistem kendini geliştirir
- Her başarılı talimat yerel sistemin **beceri dosyalarına** kaydedilir.
- Benzer bir iş tekrar gelince artık danışmadan kendisi yapar.
- Zamanla danışma ihtiyacı azalır. Hedef 4 («kendi gelişen sistemim») bununla da ilerler.
