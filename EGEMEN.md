# Egemen — PocketPal AI'dan farkları

Temel: a-ghorbani/pocketpal-ai, v1.25.1 (2 Aralık 2026), MIT.

| Değişiklik | Dosya |
|---|---|
| Uygulama adı «Egemen», paket kimliği `com.bilgin.egemen` (PocketPal ile yan yana kurulabilir) | android/app/build.gradle, res/values/strings.xml |
| Sürüm numarası derlemeden gelir (1.0.<derleme no>) | android/app/build.gradle |
| Yalnız arm64-v8a; llama.rn yalnız v8 / v8.2 / dotprod türleri (Dimensity 6300 için; Hexagon / i8mm yok) | android/gradle.properties, .github/workflows/egemen-apk.yml |
| Koyu tema ve Türkçe varsayılan. 22.12'ye kadar Türkçe çevirisi bağlanmamıştı, uygulama İngilizce açılıyordu; bağlandı | src/store/UIStore.ts, src/locales/index.ts |
| Egemen renkleri: kömür siyahı zemin, buz mavisi vurgu, kehribar ikinci renk | src/theme/tokens/colors.ts |
| Titreşim tamamen kapalı (izin de kaldırıldı) | index.js, AndroidManifest.xml |
| Depo QR'ı: `…/v1#anahtar=…` okununca anahtar kendiliğinden yazılır | src/components/RemoteModelSheet/RemoteModelSheet.tsx |
| Ekrandaki «PocketPal» adları «Egemen» (tr, en) | src/locales/tr.json, en.json |
| Bulut hesabı / PalsHub / Google girişi kapalı (.env derlemede boş) | .github/workflows/egemen-apk.yml |
| Ekran yardımcısı: kenar düğmesi, yazı / resimdeki yazıyı seçme, kalem, ekranı görerek cevap, telefonu kullanma (K30) | android/egemen-ekran (React Native'den bağımsız modül), src/screens/SettingsScreen/EkranYardimcisiCard.tsx, src/specs/NativeEkranYardimcisi.ts |
| Ekran yardımcısının sanal telefonda denenmesi | android/ekran-deneme, sistem/testler/telefon/sanal_telefon.py |
