---
name: telefon-uygulamasi
description: Telefonda açılan küçük uygulama — hesap makinesi, sayaç, liste, kontrol listesi, kayıt formu. Tek HTML dosyası; Depo'da «Uygulamalarım»a eklenir, girilen bilgiler Depo'da saklanır.
tetik: \b(küçük|telefon\w*|cep\w*)\b.{0,30}\b(uygulama|program|araç)\w*|^(?!.*\b(windows|masaüstü|pencereli|android|apk|c#|\.net|exe)\b)(?s:.*?)\b(uygulama\w*\s+(yap|hazırla|istiyorum|oluştur|lazım)\w*|telefon\w*(dan|da)\s+(kullan|aç)\w*)|\bhesap(layan|layıcı| makinesi)\w*|\b(takip|kontrol|kayıt)\s+(listesi|formu|programı|uygulaması)\w*.{0,20}\byap
oncelik: 45
---
# Telefon uygulaması (tek .html dosyası)

Çıktı: çalışma klasöründe TEK `.html` (biçim ve betik içinde). Kullanıcı iş sayfasında «Uygulama olarak ekle» der, telefonda dokununca açılır.

**Kapalı kutuda çalışır:** internet yok, dış dosya / CDN / yazı tipi yok, notlara erişemez, `alert/confirm/prompt` kullanma (sayfa içi mesaj göster).

**Kayıt:** `localStorage` kullan; Depo bunu kendisi saklar ve başka telefonda da aynısı görünür. Okuma `try/catch` içinde, bozuk ya da boş kayda dayanıklı olsun. Fotoğraf / büyük dosya saklama (toplam sınır 2 MB).

**Ekran:** 360-430 px genişlik; `<meta name="viewport" content="width=device-width,initial-scale=1">`; dokunma yeri en az 44 px; giriş yazısı en az 16 px; yatay kayma yok; açık ve koyu görünüm (`prefers-color-scheme`). `<title>` kısa ve Türkçe (uygulamanın adı olur).

**Doğruluk:** sayı girişlerinde `inputmode="decimal"`, virgül ve nokta ikisi de kabul; boş, sıfır, eksi ve çok büyük değerde NaN / Infinity göstermesin; para `Intl.NumberFormat('tr-TR')`. Silme iki dokunuşla. Tarih ekranda Türkçe okunur: `new Intl.DateTimeFormat('tr-TR',{day:'numeric',month:'long',weekday:'long'})` → «24 Aralık Perşembe» («2026-12-24» yalnız kayıtta kalır).

Bitmeden `bilgin_denetle` ile BİR KEZ tarayıcıda dene (o düğmelere basar, kaydı yeniden açar); ayrıca sunucu kurup elle gezinme, dosya yolu `bilgin_tarayici` ile doğrudan açılır (`uygulama.html`); hesap varsa bilinen bir örnekle sonucu karşılaştır.
