# İşlem logu — Bilgin Ekip / Depo 1.9.0 / Bilgin Kaydet

20.12.2026 23:38 «başla» → 21.12.2026 01:20. Sıralı, tarafsız kayıt.

## Ortam

- Çalışma: Claude'un bulut sandbox'ı (Linux, 2 çekirdek, ekran kartı yok)
- Sunucu (frkn): bağlı (dosya köprüsü). Asıl bilgisayar (frknb): **bağlı değil**
- Canlı Depo sürümü: 1.8.4 (dosya boyları ve tarihleri temel kopyayla birebir; 00:50'de yeniden bakıldı)
- Canlıya kurulum: **yok**. Sunucu'ya yalnız paket dosyası kondu.

## Kopyada yapılanlar (sandbox)

1. Depo 1.9.0 kodu: `ekip.py` (yeni), `eklenti.py` (yeni), `web.py`, `notlar.py`, `aktar.py`, `ayar.py` (sürüm 1.9.0),
   `statik/uygulama.js`, `uygulama.css`, `uygulama.html` (css v22, js v27), `giris.html`. `kimlik.py` sonunda temel ile aynı.
2. Bilgin Kaydet 1.0: `manifest.json`, `arka.js`, `icerik.js`, `bagla.js`, `secenekler.html/js`, 3 simge. web-ext lint:
   0 hata (6 uyarı: innerHTML; içerik kaçışlı).
3. Bilgin Ekip 1.0: `ayar, guvenlik, depo, llm, model, araclar, tarayici, istemler, beceri, danisma, danisman, ajan, isci,
   sinav, __main__`; `kurulum/kur.ps1` (ASCII, CRLF), `calis.cmd`, KUR / BAGLA / AYAR-BUL / SINAV / DURUM / KALDIR.cmd, OKU-BENI.md.
4. Araştırma: Qwen4-35B-A3B Unsloth dosya adları ve boyları Hugging Face'ten okundu (UD-IQ4_XS: 20,5 + 11,5 GB);
   llama.cpp bayrakları (`--load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU`, `--spec-type draft-mtp`,
   `--moe-cache-mib`, `--fit`) üretici sayfasından alındı.
5. Test araçları kuruldu (yalnız sandbox): Playwright Firefox / Chromium, llama.cpp (kaynaktan, CPU), Qwen3-1.7B (1,1 GB),
   .NET 9/10 + PowerShell 7.5.4 + PSScriptAnalyzer, web-ext 8, cairocffi, vermin.

## Testler (sırayla)

- Asistan API → 1 hata (cevaplanmış onay sessizce geçiyordu) → düzeltildi → 36/36
- Asistan ekranı (telefon boyu 400 px) → yatay taşma yok; «işi aldı» olayı iki kez yazılıyordu → düzeltildi
- Eklenti uçtan uca → 2 test kendi hatası düzeltildi → 45/45
- Eklenti sunucu → 26/26; xpi yükleme eklenince «anahtar yükleme yapamaz» **başarısız** → anahtar yolları daraltıldı → geçti
- Ekip akışı (sahte model) → talimatlı işte 3 hata (denetçi talimatı görmüyordu) → düzeltildi → 27/27
- Gerçek model 1. deneme: düşünme «yüksek» + tek çekirdek çok yavaştı → durduruldu; düşünme düzeyi ayarlanabilir yapıldı
- Gerçek model 2. deneme: uydurma `/workdir` yolu + denetçi aynı komutu tekrar tekrar → yol denetimi ve tekrar sınırı eklendi
- Gerçek model 3. deneme: **doğrulandı** (3 dk 05 sn, 8 çağrı)
- Ayar bulucu 1. deneme: uzun ölçüm iki kez yapılıyordu → durduruldu, düzeltildi; 2. deneme: 3 ayar ölçüldü, kaydedildi
- Gerçek model 4. deneme (son kod): küçük model beceremedi → **danışma** (yanlış «yaptım» yok)
- KUR.ps1: sözdizimi temiz; PS 5.1 uyumluluk: `Set-ItemProperty -Type` → `New-ItemProperty -PropertyType` yapıldı
- Eski Depo testleri (t_11…t_16_geri) 1.9.0 ve 1.8.4 temelinde: aynı sonuçlar (eski / sürüme bağlı testler)
- Son tur: eşleştirme kilidi düzeltmesinden sonra Asistan API 37/37, eklenti sunucu 26/26, ekip akışı 27/27 (aynı sunucuda arka arkaya)

## Sunucu'ya yazılanlar (canlıya kurulum değil)

- `C:\BilginDepo\guncelleme-1.9.0.zip` — SHA-256 `9083286582b46db310d4763cc67130ef12e67943215f10db2894392830214937`
- `C:\BilginDepo\GUNCELLE-1.9.0.cmd`
- İkisi de geri okunup birebir karşılaştırıldı: **aynı**.

## Teslim dosyaları

- `BilginEkip-1.0.0.zip` — SHA-256 `99ebd72735d6164e1c31d62b2d2153c61df78fb233871374d049d22cfab3436c`
- `bilgin_kaydet-1.0.0.zip` (imzasız; Mozilla'ya yüklemek için) — SHA-256 `c70137bc39fddf422ffa125ed3f66499b1d55653db5707820c98fd796d6c25ff`

## 2. tur (00:55 → 01:00)

- KUR.ps1: yönlendirilen program çıktıları için güvenli `Calistir` işlevi (PS 5.1 'Stop' tuzağı), sürüm yazısında
  taşan `Substring` düzeltildi, disk yeri denetimi, Depo eski sürümse uyarı; sözdizimi yeniden temiz.
- Depo: Asistan kutusuna 🎤 (yeni `sesleMetin`), ses soketi `?komut=1&iyilestir=1` (kaydetmez, iyileştirir).
  Denetim: mikrofon düğmesi görünüyor, pencere açılıyor, sandbox'ta ses modeli olmadığından Depo'nun kendi
  hata mesajı geldi, sayfa hatası yok.
- Ekip: model sunucusu çökünce kendini yeniden başlatma; gerçek llama.cpp ile denendi (5,6 sn).
- Testler yeniden: Asistan API 37/37, ekip akışı 27/27.
- `C:\BilginDepo\guncelleme-1.9.0.zip` yenilendi: SHA-256 `3fe1334908dc1ac1a80c7c30e8d59ca4bd1153c748fa760cd0208c46ec3a8f54`,
  geri okundu, aynı. (Önceki satırdaki SHA artık geçersiz.)
- `BilginEkip-1.0.0.zip` yenilendi: SHA-256 `f31357c4f1e5006837478df8ebc578a67def42ed1db03fe3b358b1bc52904fa2`.

## 3. tur (01:00 → 01:05)

- Depo: `ekip.py` iş dosyaları (`.sistem\ekip\<iş no>\`, ad arındırma, 15 MB / 60 MB / 30 dosya sınırı),
  uçlar `POST /api/ekip/isci/is/{no}/dosya` (yalnız işin sahibi işçi) ve `GET /api/ekip/is/{no}/dosya/{ad}` (yalnız yönetici);
  iş sayfasında dosya listesi; Asistan durum satırında model durumu ve çalışan iş.
- Ekip: iş sonunda yazılan / değiştirilen dosyalar ve ekran görüntüleri Depo'ya gönderilir (aynı adda sonuncusu).
- İlk denemede 3 test başarısız: sebep testin kendisi (kuyrukta bekleyen başka iş); test düzeltildi → 44/44.
- `C:\BilginDepo\guncelleme-1.9.0.zip` yenilendi: SHA-256 `f25358710b41a69a3da9bfc1aefe80d0d8ce1bc63621197db40f98c59fe1e1f6`, geri okundu, aynı.
- `BilginEkip-1.0.0.zip` yenilendi: SHA-256 `a48d44e6e98d60032733f3413c4091a7a375c4d5b35db3fcf21ddde30dde46cb`.

## 4. tur (01:05 → 01:10)

- Yerel deneme sayfasıyla `tarayici` aracı (Playwright Chromium): 10/10.
- Araçlar (dosya, komut, PDF / Word / Excel, web_oku) ve sınavın 7 puanlayıcısı doğru / yanlış örnek çözümlerle: 27/27
  (C# denemesi sandbox'a kurulan .NET 10 ile).
- Kod değişmedi; paketler aynı.

## Ara soru (01:02)

- Kullanıcının gönderdiği video (Gemini MCP + Playwright MCP) incelendi; cevap `VIDEO-GOZ-SES-EL_21-12_0110.md`.
  Yeni özellik için «başla» bekleniyor; bu konuda kod yazılmadı.

## 5. tur (01:16 → 01:20; kendime kurduğum hatırlatmayla)

- Web araştırması: llama.cpp'de Qwen araç çağrılarının düşünce bölümüne düşmesi ve XML araç biçiminin çözülememesi bilinen sorunlar.
- `llm.py`: XML biçimli ve düşünceye düşen araç çağrılarını okuma (yalnız tam sayı / doğru-yanlış çevrilir, yazılar korunur).
- Sahte modele 2 senaryo + bağlam sıkıştırma birim denemesi eklendi → ekip akışı 32/32.
- `BilginEkip-1.0.0.zip` yenilendi: SHA-256 `81dbc28817a1fe33aaadb08d94b11378b3edc94c061e8ccb47eeea553ecad8b8`. Depo paketi değişmedi.

## Dokunulmayanlar

Korgun veritabanı / Kasa / İşbaşı, canlı Depo verisi, gizli dosyalar, EgemenAI klasörleri, Apollo, Keenetic.
Hiçbir parola / anahtar / müşteri bilgisi okunmadı ya da yazılmadı.

## Hatırlatma kuruldu

- Kullanım hakkı biterse devam için kendime 5 saatlik hatırlatma (21.12 04:56).
