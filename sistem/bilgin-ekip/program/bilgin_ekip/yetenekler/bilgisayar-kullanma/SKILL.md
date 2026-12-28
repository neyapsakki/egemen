---
name: bilgisayar-kullanma
description: Bu bilgisayarın masaüstünü kullanma ve durumuna bakma — site / program açma, neden yavaş, disk ve bellek, arama yapma, pencere kapatma, ekran resmi, ses, Not Defteri'ne yazma, ayar bakma. «bilgisayarımda … aç / ara / yaz / kapat» isteklerinde kullan.
tetik: ^(?!.*\b(ubuntu|debian|linux|sunucu\w*|telefon\w*)\b)(?s:.*?)\b(yavaş|kasıyor|donuyor|disk\w*|bellek|belleğ\w*|ram|işlemci\w*|yönetici|indirilenler)\b|(bilgisayar(ım|ımda|ımdan|da|dan)?|masaüstü|ekran(ım|ımda|da)?|tarayıcı(yı|dan|da)?|chrome|edge|firefox|pencere|sekme|not defteri)\b.{0,80}\b(aç|ara|yaz|gir|kapat|göster|başlat|oynat|bak)\w*|\b(youtube|haber|google)\S*.{0,40}\b(aç|gir|ara|kapat)\w*|\b(sayfa\w*|sekme\w*|pencere\w*)\b.{0,30}\bkapat\w*
oncelik: 60
---
# Bilgisayarı kullanma

**Kural: tıklamadan önce komutla yapılabiliyor mu bak.** Tıklayarak yapılan iş on kat uzun sürer ve kaçar.

| İstenen | Yap (bitti) |
|---|---|
| Site aç | `python -m bilgin_ekip.masa ac haber7.com trthaber.com` (hepsi tek komutta, her biri bir sekme) |
| YouTube'da ara | `python -m bilgin_ekip.masa ac "https://www.youtube.com/results?search_query=furkan"` |
| Google'da / haberde ara | `… ac "https://www.google.com/search?q=son+dakika"` · haber: `https://news.google.com/search?q=…&hl=tr` |
| Harita, yol | `… ac "https://www.google.com/maps/search/?api=1&query=…"` |
| Başka tarayıcı | aynı komuta `--tarayici edge` (chrome, edge, firefox) |
| Ne açık? | `python -m bilgin_ekip.masa pencereler` |
| Ekranı gör | `python -m bilgin_ekip.masa ekran ekran.jpg`, sonra gerekirse `bilgin_resme_bak` |
| Pencere kapat | `python -m bilgin_ekip.masa kapat "YouTube"` (içinde başka sekme varsa dokunmaz) |
| Ses, oynat / durdur | `python -m bilgin_ekip.masa tus ses_kis` (ses_ac, ses_kapat, oynat, sonraki, masaustu) |
| Not Defteri'ne yaz (kaydetmeden, açık kalsın) | `python -m bilgin_ekip.masa not-yaz "Yarın 40 çuval un gelecek"` (tek komut; tıklama, yazma aracı kullanma) |
| Not Defteri'nde dosya aç | `python -m bilgin_ekip.masa baslat notepad not.txt` |
| Program aç | `python -m bilgin_ekip.masa baslat excel` (yanına dosya da verilebilir; Başlat menüsündeki adı da olur, mağaza uygulamaları dahil: `baslat claude`). «zaten açıktı» derse kullanıcıya da öyle söyle, «açtım» deme. `Start-Process` ile açılan pencere iş bitince KAPANIR, kullanma |
| Komut dosyası / betik çalıştır (.cmd, .bat, .ps1, .exe) | `python -m bilgin_ekip.masa calistir "E:\klasör\dosya.cmd"` — kendi klasöründe BİR kez çalıştırır ve ekrana yazdığını verir. O çıktı kanıttır; ikinci kez çalıştırma, kopyalama |
| Yavaş mı, bellek, işlemci, ısı, disk, yönetici miyim | `python -m bilgin_ekip.masa durum` (hepsi tek seferde, 2 saniye) |
| En çok yer kaplayanlar | `python -m bilgin_ekip.masa buyuk E:\` (ya da bir klasör) |
| Klasörde ne var, kaç dosya, en büyükleri | `python -m bilgin_ekip.masa klasor indirilenler` (masaüstü, belgeler, resimler ya da bir yol) |
| Başka bilgi (IP, sürüm, dosya sayısı) | tek PowerShell komutu |

**Bilgi isteyen sorularda** cevap = komutun verdiği sayılar, düz ve kısa cümleyle: önce sorunun cevabı, sonra en çok üç ayrıntı. Aynı ölçümü ikinci kez alma, dosya yazma, tablo yapma. `llama-server`, `opencode`, `python -m bilgin_ekip` SENİN parçalarındır: «beynim 20 GB kullanıyor» diye söyle, yabancı program gibi anlatma.

**Doğrulama:** `masa ac` «✔ Açıldı, ekranda: Furkan - YouTube…» yazdıysa iş BİTMİŞTİR. Aynı siteyi yeniden açma, ayrıca ekran resmi alıp resme bakma, madde madde kanıt toplama. Açtığın yalnız istenen pencerelerdir; kullanıcı «açık kalsın» demediyse bile kapatma, istemediği hiçbir pencereye dokunma.

**Yalnız düğmeye basmak gerekiyorsa** (`masaustu_…` araçları): önce `masaustu_Snapshot`, numarayla `Click`. `Type` her zaman `loc` ya da `label` ister; yer vermeden çağırma. Adres çubuğuna yazma: adresi `masa ac` ile aç. Aynı adım iki kez olmadıysa yolu değiştir.

Yapma: şifre yazma, satın alma, bankaya girme, kullanıcının açık belgelerini kapatma. Takılınca tarayıcıyı ya da başka programı zorla kapatıp baştan başlama; tarayıcının geçmiş, çerez, oturum dosyalarına bakma (ikisi de engellidir). Olmuyorsa ekranda ne gördüğünü söyle ve bitir. Çerez penceresinde reddet / yalnız gerekli.
