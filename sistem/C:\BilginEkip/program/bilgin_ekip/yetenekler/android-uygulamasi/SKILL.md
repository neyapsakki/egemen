---
name: android-uygulamasi
description: Telefona kurulan gerçek Android uygulaması (APK, Kotlin). «APK», «Android uygulaması», «telefona kurulsun» denince kullan; yalnız ekranda açılacak küçük program için telefon-uygulamasi becerisi yeter.
tetik: \bapk\b|\bandroid\s+(uygulama|program)\w*|\bkotlin\b|\btelefona\s+kurul\w*
oncelik: 52
---
# Android uygulaması (paket: android)

Önce düşün: bildirim, arka plan, kamera, sensör gerekmiyorsa «telefon-uygulamasi» (HTML) daha kolay ve hemen açılır.

1. `bilgin_studyo(islem="android_iskelet", dosya="uygulama", ek=["Uygulama Adı"])` → derlenen boş proje.
2. `MainActivity.kt` ve gerekiyorsa yeni Kotlin dosyalarını yaz. Ekranı kodla kur (LinearLayout, ScrollView…); ek kütüphane ekleme, gerekirse sürümünü sabitle. En az Android 8, hedef 36. Yalnız gereken izinleri iste, neden istediğini yaz.
3. `bilgin_studyo(islem="denetle", dosya="uygulama/settings.gradle")` → derler, birim denemelerini koşar ve uygulamayı SANAL ORTAMDA AÇAR: açık, koyu ve yan görünümün resmini `uygulama/ekran/` klasörüne koyar, alanlar boşken ve doluyken her düğmeye basar. «kapanıyor», «altında kalıyor», «sığmıyor» diye yazdığını düzelt, yeniden denetle. Sonra `ekran/acilis.png` ve `ekran/kullanim.png` resimlerine bak (`bilgin_resme_bak`): çirkin, boş ya da anlaşılmaz görünüyorsa düzelt.
4. APK'yı (`app/build/outputs/apk/debug/*.apk`) çalışma klasörüne Türkçe harfsiz adla kopyala.

Yazılar taşmasın (`setSingleLine` + `ellipsize` ya da kaydırma), döndürünce veri kaybolmasın (`onSaveInstanceState` ya da SharedPreferences), boş alanda düğmeye basınca kapanmasın (`toIntOrNull()`), iskeletteki `Tema` ve `setOnApplyWindowInsetsListener` kalsın (yoksa Android 15'te yazı saatin altında kalır), titreşim kullanma. Hesap yapan kısmı `Hesap.kt`'ye koy, kurallarını `app/src/test/…/HesapTest.kt`'de dene (JUnit 4, dosya adı `…Test.kt`): denetim bunları koşar, biri kalırsa iş «bitti» olmaz.
Cevapta: ne yapar, APK adı, kurulum («bilinmeyen kaynaklara izin»), denetim «sanal ortamda açıldı» yazdıysa öyle söyle; GERÇEK telefonda denenmediğini de yaz.

KURULMAYAN İZİNLER (25.12, «Egemen Yaz» telefona yüklenmedi): dışarıdan indirilen bir APK erişilebilirlik servisi (BIND_ACCESSIBILITY_SERVICE), bildirim okuma (BIND_NOTIFICATION_LISTENER_SERVICE) ya da SMS okuma (READ_SMS, RECEIVE_SMS) isterse Play Protect kurulumu engeller. Bunları KULLANMA; başka yol seç: yazı yazdırma → kendi klavyesi (InputMethodService), ekranı görme → MediaProjection, içerik alma → «Paylaş» (ACTION_SEND). Kullanıcıya Play Protect'i kapat deme. Yeni sürümde versionCode'u artır; paket adını ve imzayı değiştirme.
