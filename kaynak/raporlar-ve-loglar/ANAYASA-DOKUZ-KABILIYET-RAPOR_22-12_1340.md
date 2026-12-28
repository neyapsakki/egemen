# Anayasa — dokuz kabiliyet · açıklamalı rapor

**Teslim:** 22.12.2026 13:40
**Paket:** `EGEMEN-KURULUM_22-12_1340.zip`
**Sürümler:** Bilgin Ekip 2.3.0 (Asıl bilgisayar) + Depo 2.2.0 (Sunucu)

> Bu paket 12:30 paketinin (2.2.2) yerine geçer. Onu ayrıca kurmaya gerek yok.

**Canlıda:** Hiçbir şey değiştirilmedi. Asıl'da hâlâ 2.2.1 çalışıyor ve denetçi modeli iniyor (13:34'te 7,8 / 15,8 GB). Paket yalnız kurulum klasörüne kondu.

---

## 1. Ne istendi?

22.12 12:53'te Furkan Bey: Mikro-Uzmanlık planında eksik çıkan dokuz kabiliyetin hepsi kodlansın, sistemde kemikleşsin ve anayasa maddesi olsun.

Yazılı hâli: `kaynak/ANAYASA.md`

---

## 2. Ne yapıldı?

1. **Dosyayı şaşırmadan düzeltme:** Satır o arada değiştiyse yazmıyor. Ya hepsi ya hiçbiri.
2. **Uzun çıktıyı dosyaya yazma:** Tamamı saklanıyor, hata satırları öne çıkarılıyor.
3. **Kendini tekrar edince durma:** İçerikten anlıyor, kesip başka yoldan sürdürüyor.
4. **Çelişen notları yakalama:** Telefonda Araçlar → Çelişen notlar. Yeni çelişkide tek bildirim.
5. **Kod haritası:** «Bunu değiştirirsem ne bozulur?» sorusunu cevaplıyor.
6. **Büyük tabloda kesin hesap:** Tahmin yok, gerçekten hesaplıyor.
7. **Başarılı işten beceri çıkarma:** Kontrolden geçen işin yöntemini yazıyor. İkinci işte de tutarsa kalıcı oluyor.
8. **Video kesme:** Kes, birleştir, dikey yap, ses, yazı, küçült.
9. **Bilgisayarda resim üretme:** Kendi ekran kartında, Türkçe yazıyla.

**Bekçi:** Dokuzu da kurulumdan önce, kurulumdan sonra ve her açılışta gerçekten çalıştırılıyor. Biri kalırsa yeni sürüm kurulmuyor.

---

## 3. Denemeler (hepsi deneme ortamında)

- **Dokuz kabiliyetin derin testi:** 43 denetim, hatasız
  - 400 rastgele dosya düzeltmesinin hepsi doğru
  - 300 bin satırlık tablo 1,1 saniyede, kuruşu kuruşuna
  - 1.200 dosyalık programın haritası 1,4 saniyede
- **Çalışma motoru içinde:** 8 denetim, hatasız
  - İş geçti → beceri doğdu → ikinci işte kullanıldı → kalıcı oldu
- **Gerçek kodlama programıyla (OpenCode, taklit model):** 11 denetim, hatasız
- **Çelişen notlar:** 15 + 5 denetim, iki veritabanında da hatasız
  - 12 kişi aynı anda yazarken veri kaybı yok
  - Üyelerin notları birbirine karışmıyor
  - 18 bin satır 1,3 saniyede tarandı
- **Resim:** Gerçek modelle iki resim üretildi. «SICAK EKMEK» ve «TAZE SİMİT» yazıları doğru çıktı
- **Video:** 19 durumun hepsi beklendiği gibi
- **Kurulum benzetimi:**
  - Bozuk paket → hiçbir şey değişmedi
  - Kurulduktan sonra bozulursa → eski sürüm döndü
  - Öteki pencere indirirken → ona dokunulmadı
  - İnternet kesilirse → kaldığı yerden sürdü
  - Depo güncellemesinde 300 notun hepsi aynen kaldı
- **Eski testler:** değişen parçalara dokunanlar yeniden koştu, hatasız

---

## 4. Denemede bulunup düzeltilenler

- Aynı araya düşen iki ekleme ters sırada yazılıyordu.
- Çalışmamış bir komut beceriye girebiliyordu.
- «M8 cıvata» ile «M10 cıvata», «Raf 3» ile «Raf 4» çelişki sanılıyordu.
- Telefonda «Çelişen notlar» başlığı kısalıyordu.
- Uzun indirmede altıncı kopmada yarım dosya siliniyordu.

---

## 5. Henüz doğrulanamayanlar

- **Gerçek ekran kartında resim:** Buradaki deneme işlemcide yapıldı. Kurulum, model inince kartta kendisi bir resim üretip süresini yazar.
- **Asıl modelin bu araçları ne kadar iyi kullandığı:** Araçlar doğru çalışıyor; modelin yerinde kullanması ancak gerçek işlerle ölçülür.
- **Windows'un kendisi:** Betik gerçek Windows'ta değil, benzetimde denendi.
- 50 kişilik yük testi bu turda koşulmadı (haftalık tur kuralı).

---

## 6. Değişen yerler

- **Asıl, yeni:** `anayasa, satir, cikti, tekrar, celiski, basari`; `uzman\harita, tablo, video, resim`; beş yeni beceri
- **Asıl, değişen:** `motor, kodcu, araclar, bilgin_mcp, hafiza, isci, ayar, depo`
- **Sunucu, yeni:** `celiski, celiskiler`; Araçlar sayfasında bir satır
- Görünüm ayarları, düğme yerleri ve adları olduğu gibi kalır.

---

## 7. Süre

- Kodlama: yaklaşık 23 dakika
- Denemeler ve düzeltmeler: yaklaşık 18 dakika
- Paket ve belgeler: yaklaşık 6 dakika
- **Toplam: yaklaşık 47 dakika**

---

## Tamamlananlar
- Dokuz kabiliyet kodlandı, denendi, tek pakete kondu.
- Anayasa yazıldı; karar kaydına K24 olarak girdi.

## Açık kalanlar
- Asıl'a ve Sunucu'ya kurulum
- Telefonu bağlama (`BAGLA.cmd`, bir kez)
- Resim modelinin inmesi (8,5 GB)
- ILK-GUN raporu ve gerçek işlerle ölçüm
- Mikro-Uzmanlık planındaki hazır projeleri bizdekilerle yan yana ölçmek

## Benden beklenen karar

**Yapılacak**
1. Asıl bilgisayarda `E:\EgemenAI-kaynak\EGEMEN-KURULUM\EGEMEN-KUR.cmd`'ye çift tıklamak. Açık olan indirme penceresi kapatılmasın.
2. Kurulumdan sonra telefonda Depo → Asistan → ⋯ → «Asıl bilgisayarı bağla»; çıkan 8 haneli kodu `E:\BilginEkip\BAGLA.cmd`'ye yazmak.
3. Sunucu'da ZIP'i açıp aynı `EGEMEN-KUR.cmd`'ye çift tıklamak.

**Sorular**
1. GitHub'dan kaldırılan güvenlik bilgileri eski sürüm geçmişinde duruyor. Geçmişten de silinsin mi? (Geri alınamaz.)
2. Bilgin Kaydet (Firefox eklentisi) sürsün mü, iptal mi?
