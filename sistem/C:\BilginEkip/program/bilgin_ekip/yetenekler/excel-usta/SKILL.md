---
name: excel-usta
description: Formüllü, denetlenmiş Excel tablosu, rapor, pano, hesap modeli yapma ve var olan Excel dosyasını inceleyip düzeltme. Excel dosyası istendiğinde ya da verildiğinde kullan.
tetik: \bexcel|\bxls[xm]?\b|\.xls|hesap tablosu|elektronik tablo|e-tablo|\bpivot|düşeyara|çaprazara|eğersay|etopla
oncelik: 50
yerine: xlsx
---
# Excel ustası

**Kural 0:** Bitti demeden `bilgin_denetle` (dosya yolu) çağır. LibreOffice ile her formül yeniden hesaplanır; tek hata hücresi varsa iş KALIR.

## 1. Önce dosyayı anla (dosya verildiyse)
`bilgin_dosya_oku` ile içeriği, sonra Python ile yapısını çıkar: sayfa adları, başlık satırı kaçıncı satırda, veri kaç satır, hangi hücreler formül, adlandırılmış alanlar, tablolar, gizli sayfa, birleşik hücre, makro (`python -c "from bilgin_ekip.uzman import vba; print(vba.moduller('d.xlsm'))"`).
Kaynak dosyanın ÜSTÜNE yazma; yeni adla kaydet. Sonuçta neyi değiştirdiğini hücre adresiyle söyle.
- Var olan dosyayı düzeltme: `openpyxl` (`.xlsm` ise `keep_vba=True`). openpyxl grafik, resim, koşullu biçimin bir kısmını KAYBEDER: dosyada grafik / resim varsa önce sayısını say, kaydedince yeniden say; eksildiyse yeni sayfayı ayrı dosyada ver.
- Sıfırdan yapma: `xlsxwriter` (biçim, grafik, veri doğrulama en sağlam burada). Hazır, denenmiş örnek: `scripts/ornek.py` — önce onu oku, uyarlayarak başla.

## 2. Formül kuralları (dosyanın içi İngilizcedir)
- Dosyaya İngilizce işlev adı + VİRGÜL yazılır: `=IF(B2>0,SUM(C2:C9),0)`. Türkçe Excel bunu kendisi `EĞER(…;…)` gösterir. Kullanıcıya anlatırken Türkçesini ve `;` kullan.
- Hesaplanabilen her şey FORMÜL olur. Python'da hesaplayıp sayı yazmak hatadır (veri değişince güncellenmez).
- Sabitler (KDV oranı, birim fiyat, hedef) formüle gömülmez; «Ayarlar» sayfasında adlandırılmış hücre olur: `=B2*(1+KDV)`.
- Sıfıra bölme, boş arama: `=IF(B2=0,"",A2/B2)`, `=IFERROR(INDEX(...,MATCH(...,0)),"yok")`. IFERROR'u bütün formüllere körlemesine sarma; gerçek hatayı gizler.
- Eski Excel'de de çalışsın: `INDEX/MATCH, SUMIFS, COUNTIFS, SUMPRODUCT, IFERROR`. `XLOOKUP, FILTER, SORT, UNIQUE, LET` yalnız 365 / 2021+; kullanıcı istemedikçe kullanma. Kullanacaksan `_xlfn.` öneki gerekir (xlsxwriter: `Workbook(yol, {"use_future_functions": True})`, dökülen formül için `write_dynamic_array_formula`).
- Aralığı veriden büyük tut ya da Excel Tablosu kullan (`add_table`): yeni satır eklenince toplam kendiliğinden büyür. `Tablo1[Tutar]` biçimi okunur ve sağlamdır; aynı satır dosyaya tam biçimiyle yazılır: `Tablo1[[#This Row],[Tutar]]` (`[@Tutar]` yazma; dosya bozulur).

| İş | Formül |
|---|---|
| Aya göre toplam | `=SUMIFS(Tutar,Tarih,">="&A2,Tarih,"<"&EDATE(A2,1))` |
| İki ölçütle arama | `=INDEX(F:F,MATCH(1,INDEX((A:A=x)*(B:B=y),0),0))` (aralığı daralt) |
| Benzersiz sayısı | `=SUMPRODUCT((A2:A99<>"")/COUNTIF(A2:A99,A2:A99&""))` |
| Yürüyen bakiye | `=SUM(C$2:C2)-SUM(D$2:D2)` (aşağı kopyalanır) |
| Stok / kasa takibi (haftalar, günler alt alta) | ilk satır `=Baslangic+B4-C4`, sonrakiler `=D4+B5-C5` |
| Vade geçti mi | `=AND(D2<TODAY(),E2="")` |

**Stok, un, kasa, borç gibi takiplerde «kalan» bir sonraki satıra DEVREDER.** Her satırda yalnız `gelen - kullanılan` yazmak yanlıştır (geçen haftadan kalan kaybolur). Üstte sarı bir «Başlangıç» hücresi (adı `Baslangic`) olsun; henüz doldurulmamış satırda kalan boş görünsün: `=IF(AND(B5="",C5=""),"",…)` — o zaman devir için bir önceki satır yerine toplamı kullan: `=IF(AND(B5="",C5=""),"",Baslangic+SUM(B$4:B5)-SUM(C$4:C5))`. Formülde kalan sütununun KENDİSİNİ toplama (`SUM(E$4:E5)` üçüncü satırdan sonra yanlış çıkar); ilk satır dahil bütün satırlarda aynı formül olsun. `denetle` yedi satır doldurup bunu dener.

## 3. Görünüm
Sayfa sırası: Pano / Özet → Veri → Ayarlar. Başlık satırı dondurulur (`freeze_panes`), süzgeç açık. Tarih `dd.mm.yyyy`, para `#,##0.00 "₺"`, yüzde `0.0%`; tarih ve sayı METİN olarak yazılmaz. Sütun genişliği içeriğe göre (`#####` görünmesin). Girilecek hücreler açık sarı, formüller normal. Seçim listesi: `data_validation` list. Yazdırma: `fit_to_pages(1,0)`, `repeat_rows(0)`, A4.
Renk az: bir ana renk + gri. Birleştirilmiş hücre veri alanında kullanılmaz (süzgeç ve sıralama bozulur).

## 4. Doğru mu? (hepsi yapılır)
1. `python -m bilgin_ekip.uzman.excel denetle cikti.xlsx`
2. EN AZ İKİ girdi takımıyla davranış: `python -m bilgin_ekip.uzman.excel dene cikti.xlsx "Veri!C2=250" --bekle "Özet!B3=1250"` (beklenen sayıyı elle / Python'la AYRICA hesapla; biri olağan, biri uç: boş, sıfır, çok büyük).
3. `python -m bilgin_ekip.uzman.excel resim cikti.xlsx` → çıkan PNG'ye `bilgin_resme_bak` ile bak: taşan sütun, kesik başlık, boş grafik var mı.
4. Kaynak veri varsa satır sayısı ve genel toplam kaynakla AYNI mı.

Bu dört adım yeter; HER BİRİ BİR KEZ. Kendi denetim betiğini (`dogrula.py`) yazma: o betikteki yanlış, doğru dosyayı bozuk gösterir ve vakit yer. Birden çok girdi ayrı ayrı yazılır: `dene cikti.xlsx "Un!B4=50" "Un!C4=20" --bekle "Un!D4=30"`; sonuç boş çıkarsa satır kaymıştır, çıktı formülün hangi satırda olduğunu söyler.
Deneme kopyası (`test.xlsx`) bırakma; klasörde yalnız teslim edilecek dosya ve onu yapan betik kalsın.

Buton, form, «şuna basınca şunu yapsın» isteniyorsa → `excel-program` becerisi.
