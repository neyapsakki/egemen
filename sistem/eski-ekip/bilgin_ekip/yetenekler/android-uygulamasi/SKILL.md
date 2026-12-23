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
3. `bilgin_studyo(islem="denetle", dosya="uygulama/settings.gradle")` → derler. Hata çıkarsa düzelt, yeniden derle.
4. APK'yı (`app/build/outputs/apk/debug/*.apk`) çalışma klasörüne Türkçe harfsiz adla kopyala.

Yazılar taşmasın (`setSingleLine` + `ellipsize` ya da kaydırma), döndürünce veri kaybolmasın (`onSaveInstanceState` ya da SharedPreferences), titreşim kullanma. Hesap yapan kısmı `Hesap.kt`'ye koy, kurallarını `app/src/test/…/HesapTest.kt`'de dene (JUnit 4, dosya adı `…Test.kt`): denetim bunları koşar, biri kalırsa iş «bitti» olmaz.
Cevapta: ne yapar, APK adı, kurulum («bilinmeyen kaynaklara izin»), sanal ya da gerçek telefonda DENENMEDİĞİ.
