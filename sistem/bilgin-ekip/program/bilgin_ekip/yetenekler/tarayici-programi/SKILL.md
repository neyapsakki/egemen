---
name: tarayici-programi
description: Tarayıcıda çalışan tek dosyalık program (HTML): kayıt tutma, hesaplama, takip, araç, oyun, pano; telefonda da açılır, internetsiz çalışır, Excel alıp verir.
tetik: \bhtml\b|tarayıcı(da|dan)? .{0,40}(program|uygulama|araç|oyun|çalış)|tek dosya.{0,20}(program|uygulama)|web (sayfası|uygulaması|programı)|internet sitesi yap|telefon(da|dan).{0,40}(program|uygulama)
oncelik: 40
---
# Tarayıcı programı

**Çıktı: tek bir `.html` dosyası.** Çift tıklayınca açılır; kurulum, internet, sunucu istemez. Kitaplığı internetten çağırma (`<script src="https://…">` yok); gerekiyorsa içine göm.

## 1. Başla
`scripts/iskelet.html` denenmiş iskelettir (kayıt ekle / iki dokunuşla sil / toplam / Excel'den al / Excel'e ver / kendi denemesi). Onu oku, işe uyarla:
`python <beceri klasörü>/scripts/birlestir.py program.html cikti.html` Excel okuyup yazan küçük kitaplığı (`xlsx-mini.js`) içine gömer.
Sıra: veri alanları → **saf hesap işlevleri** (ekrana dokunmaz) → kayıt → ekran → kendi denemesi.

**Küçük başla (en sık zaman kaybı):** ilk yazdığın sürüm en çok 150–200 satır olsun ve isteğin yalnız çekirdeğini yapsın; hemen denetle ve dene, çalışınca ekle. 600 satırı bir kerede yazıp sonra hata aramak on kat uzun sürüyor.
- Veriyi en düz biçimde tut (düz sözlük / dizi). İç içe ağaç, sınıf, katman kurma.
- Hata olunca dosyayı baştan sona yeniden OKUMA: hatanın adını ya da işlevini `bilgin_satir_oku` / arama ile bul, yalnız o 20 satırı oku ve düzelt. Üç düzeltmede olmadıysa o işlevi silip daha sade yaz.
- Kendi denemen gerçek sayfayla AYNI başlangıcı ve aynı işlevleri kullansın; yalnız verinin yeri ayrı olsun.

## 2. Kurallar
- **Para kuruş (tam sayı) tutulur**, gösterirken bölünür. `0.1+0.2` hatası olmaz. Türkçe giriş (`1.250,50`) iskeletteki `sayi()` ile okunur.
- **Kayıt IndexedDB'de.** Her değişiklik anında yazılır, «kaydet» unutulmaz. Kayıt şeması değişirse `indexedDB.open(ad, 2)` + `onupgradeneeded`te TAŞI, silme.
- **Yedek:** veri tutan her programda «Excel'e ver» ya da «Yedek al / Yedekten dön» bulunur. Kullanıcıya bir cümle: tarayıcı verisi silinirse kayıtlar gider, arada yedek alın.
- Kullanıcıdan gelen metin `textContent` ile basılır, `innerHTML` ile ASLA.
- Tarih yerel saatle: `toISOString()` gün kaydırır; iskeletteki `gun()`ü kullan.
- 500'den çok satır varsa hepsini çizme: ara / süz + parça parça göster.

## 3. Ekran (bu kullanıcının istediği)
Sade, liste düzeni, resmî görünüm; oyuncak gibi renk / simge yığını yok. Yazılar tam Türkçe ve yalın. 390 px telefonda yana TAŞMAZ; düğme en az 44 px; yazı 16 px (iPhone yakınlaştırmasın). Titreşim (`navigator.vibrate`) yok. Silme / önemli işte **iki dokunuşla onay** (`ikiDokunus`). Ekleme varsa düzeltme ve silme de vardır. Boş ekranda ne yapılacağını söyle. `alert / confirm / prompt` yerine sayfa içi bilgi satırı.

## 4. Kendi denemesi (zorunlu)
`window.BILGIN_TEST = async () => [{ad, ok}, …]`: hesaplar (olağan + uç örnek), yaz-oku-sil, Excel gidiş dönüş, isteğin kabul örnekleri. Kullanıcının verisine dokunmaz (ayrı veritabanı adı). `{ok:true}` diye sabit yazmak yasak; her madde gerçekten çalıştırır.

## 5. Denetle
`bilgin_denetle cikti.html` sayfayı telefon + bilgisayar boyunda, internet kapalı açar; hata, taşma, boş sayfa arar, bütün düğmelere basar, `BILGIN_TEST`i çalıştırır. Sonra `python -m bilgin_ekip.uzman.html resim cikti.html` ve PNG'lere `bilgin_resme_bak` ile bak.

**Sonra kullanıcı gibi dene (zorunlu, betik yazma):** isteğin her cümlesini bir adıma çevir, ilk açılıştaki BOŞ hâlden başla, sonunda `yenile` ile kaydın durduğuna bak:
`python -m bilgin_ekip.uzman.html dene cikti.html "yaz=mkdir firin" "tus=Enter" "yaz=ls" "tus=Enter" "gor=firin" "yenile" "gor=firin"` · form: `"kutu=Ad|Ahmet" "tikla=Ekle" "gor=Ahmet"`.
`BILGIN_TEST` geçip bu kalıyorsa program ÇALIŞMIYORDUR: deneme ayrı veritabanı / hazır başlangıç kullanıyor, gerçek sayfa boş başlıyor demektir (24.12.2026: dosya düzeninin kökü yalnız denemede kuruluyordu, sayfada `ls` bile çalışmıyordu).

## 6. Birden çok kişi AYNI veriyi kullanacaksa
Tek dosya yetmez (her cihaz kendi verisini tutar). Bunu söyle ve küçük sunucu yap: Python `http.server` / Starlette + SQLite (WAL), değişikliklerde sürüm numarası (eski sürümün üstüne yazma → 409), `baslat.cmd`.

Oyun / çizim: `<canvas>` + `requestAnimationFrame`, hız geçen süreyle çarpılır, dokunmatik + klavye. 3 boyut: `uc-boyut`. Tarayıcıda Linux / işletim sistemi: `tarayicida-isletim-sistemi`.
