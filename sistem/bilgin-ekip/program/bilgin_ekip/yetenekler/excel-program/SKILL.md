---
name: excel-program
description: Excel dosyasından ya da Excel içinde çalışan PROGRAM yapma — düğmeli, formlu, makrolu (VBA) çalışma kitabı; «şu Excel üzerinden şu programı yap», «Excel'de düğmeye basınca…» istekleri.
tetik: (excel|xls[xm]?|tablo).{0,60}(program|uygulama|makro|düğme|buton|otomatik|form(u|lu)?\b|yazılım)|(program|uygulama|makro|yazılım).{0,60}(excel|\.xls)|\bvba\b|\bmakro
oncelik: 60
yerine: xlsx
---
# Excel'den program

## 1. Doğru yolu seç (tek cümleyle gerekçesini de yaz)
| İstek | Yol |
|---|---|
| Excel'in içinde kalsın, düğme olsun, tek bilgisayar | **.xlsm (VBA)** → bu beceri |
| Telefonda da açılsın / Excel bilmeyen kullansın / çok kayıt | **Tarayıcı programı**, verisini Excel'den alıp Excel'e veren → `bilgin_beceri_ac` ad=`tarayici-programi` |
| Yalnız hesap, düğme yok | Formüllü .xlsx → `excel-usta` |
| Yüzlerce dosyayı birleştir, her gün kendiliğinden | Python betiği + çift tıklanan `.cmd` |
Kullanıcı söylemediyse seç ve söyle. «Program» deyip telefon / çalışanlar geçiyorsa tarayıcı programı daha uygundur.

## 2. Önce Excel'i çöz
`bilgin_dosya_oku` + Python: her sayfanın görevi (veri mi, liste mi, rapor mu), sütunlar ve türleri, formüllerin yaptığı iş (= programın kuralları), elle yapılan tekrar işler, hatalı / eksik kayıtlar. Bunları `cozumleme.md`ye yaz: **veri alanları, kurallar (formülden çıkanlar), ekranlar / düğmeler, kabul örnekleri (girdi → beklenen sonuç, dosyadaki GERÇEK satırlardan en az 3)**. Program bu örnekleri aynen tutturmalı.

## 3. Makrolu dosya yapma (Microsoft Excel gerekmez)
1. Çalışma kitabını `xlsxwriter` / `openpyxl` ile `.xlsx` yap (sayfalar, tablo, formül, biçim).
2. Her modülü `kodlar/Ad.bas` olarak yaz (UTF-8; modül adı yalnız İngilizce harf / rakam). Sayfa olay kodu `kodlar/SayfaAdı.sayfa`, kitap olayı `kodlar/ThisWorkbook.cls`.
3. `python -m bilgin_ekip.uzman.excel makro-ekle taban.xlsx kodlar cikti.xlsm`
4. Düğme: xlsxwriter'da `ws.insert_button("F2", {"macro": "KayitEkle", "caption": "Kaydet", "width": 120, "height": 34})`. Düğmeli dosyayı makro-ekle'ye TABAN olarak verirken `wb.add_vba_project` GEREKMEZ.
Tam, denenmiş örnek: `scripts/ornek_program.py` (veri girişi + kaydet + rapor + yedek). Önce onu oku.

## 4. VBA kuralları
- Her modülün ilk satırı `Option Explicit`; her değişken `Dim`. Satır numarası `Long` (Integer 32.767'de taşar), para `Currency`.
- `Select / Activate / ActiveCell` kullanma: `ThisWorkbook.Worksheets("Kayıt").Cells(s, 1).Value = …`
- Son satır: `s = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row + 1`. Çok veri: diziye al (`v = ws.Range(...).Value`), işle, tek seferde yaz.
- Kaydetmeden önce denetle: boş alan, sayı değil, tarih değil, aynı kayıt var mı. Hata varsa hiçbir şey yazma, alanı söyle.
- Silme ve toplu değiştirmede `MsgBox(..., vbYesNo + vbQuestion)` onayı; silineni «Silinen» sayfasına taşı.
- Uzun işte `Application.ScreenUpdating = False`, `EnableEvents = False`; HATA olsa da geri açılsın (`On Error GoTo temizle`).
- Formül yazarken `.Formula = "=SUM(A1:A9)"` (İngilizce, virgül). `.FormulaLocal` bilgisayara göre değişir, kullanma.
- MsgBox yalnız düğmeye bağlı `Sub`da olur; hesap yapan yordamlar ayrı `Function`dır (denenebilsin).
- **Zorunlu:** bir modülde `Public Function SelfTest() As Boolean`. Kabul örneklerini çalıştırır, deneme satırını geri siler, hepsi doğruysa True. MsgBox / InputBox İÇERMEZ. Denetçi bunu çalıştırır; False ya da hata → iş KALIR.
- Desteklenmeyen: UserForm (form penceresi) bu yolla üretilemez. Yerine «Giriş» sayfası: etiket + sarı giriş hücreleri + seçim listesi + düğmeler. Kullanıcıya daha da kolaydır.

## 5. Denetle
`bilgin_denetle cikti.xlsm` → formüller + makro sözdizimi + SelfTest. Sonra `… excel makro cikti.xlsm Modul.SelfTest` ve `… excel resim`. Deneme LibreOffice ile yapılır; Excel'e özgü olup burada denenemeyen bir komut kullandıysan (ör. `Outlook`, `ADODB`, PivotCache) bunu AÇIKÇA yaz.

## 6. Teslimde kullanıcıya yaz (sade)
Windows, internetten gelen makrolu dosyayı kilitler: dosyaya sağ tık → Özellikler → altta **Engellemeyi kaldır** kutusu → Tamam. Açınca sarı şeritte **İçeriği etkinleştir**. Sonra hangi düğme ne yapar (en çok 5 satır).
