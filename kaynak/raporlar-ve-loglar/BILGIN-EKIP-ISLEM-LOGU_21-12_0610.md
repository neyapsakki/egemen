# Bilgin Ekip — işlem logu (6. tur)

21.12.2026, yaklaşık 04:50–06:10 (Türkiye saati). Bütün işler kopya ortamda (sandbox) yapıldı. Canlıya bir tek şey yazıldı: Sunucu'daki kurulmamış güncelleme paketinin yenisi (madde 30). Hiçbir şey kurulmadı.

## Kopya ortamda yapılanlar

1. Video testi için ayarlar değiştirildi: her seferde 1 kare, kareler 384 px. Test yeniden başlatıldı.
2. `beceri.py` yeniden yazıldı. Yeni haliyle:
   - SKILL.md okuyucu
   - beceri kataloğu
   - beceri açma (`beceri_ac`)
   - öğrenilen becerileri saklama
   - eski tek dosyalık beceriler de okunmaya devam ediyor
3. `ajan.py` değişti:
   - Katalog istemi ve «beceri_ac» aracı eklendi.
   - «/beceri-adı» ile telefondan beceri seçilebiliyor.
   - Bağlam sıkıştırılırken açık beceri silinmiyor.
4. Yeni dosya `pazar.py`: kurma, kaldırma, güncelleme, denetleme, tarama kuralları ve kilit dosyası.
5. `__main__.py`'ye iki komut eklendi: «beceri» (liste / kur / guncelle / kaldir / denetle / anthropic) ve «platform-hazirla».
6. Beceri testi yazıldı. İlk çalıştırmada 26/26 geçti.
7. `mcp` paketi (1.30) kopya ortama kuruldu.
8. Yeni dosya `mcp_kopru.py` yazıldı.
   - İlk denemede iki hata çıktı. Birincisi bir bağlam hatasıydı (anyio «cancel scope»). İkincisi bir ad çakışmasıydı: araç parametresi «b», bizim parametreyle çakışıyordu.
   - Yapı değiştirildi: her sunucu kendi görevinde, kuyrukla çalışıyor.
   - Sonuç: 15/15, art arda 3 kez.
9. Gerçek git ve web getir sunucuları ayrı bir ortama kuruldu. Bunlar SDK 2.4 kullanıyor, bizim istemci 1.30; birlikte uyumlu çalıştılar. Sonuç: 5/5.
10. «Onay gerekir» listesi genişletildi: add, checkout, reset, merge ve benzerleri eklendi. Bir yanlış eşleşme çıktı («address» sözcüğü «add» gibi sayılıyordu); düzeltildi.
11. OpenCode 1.19.6 incelendi. Komut seçenekleri ve ortam değişkenleri dosyanın kendisinden okundu.
12. Yeni dosya `kodcu.py` yazıldı ve «kod_ajani» aracı eklendi. Kod uzmanına yalnız OpenCode kuruluysa veriliyor.
13. Video testi bellek yetmediği için düştü (OOM). Ölçüm: model sunucusu 4 GB, ses tanıma 2,3 GB; sandbox'ın sınırı 8 GB.
14. Sahne bulmanın 0 sonuç vermesinin nedeni bulundu: ffmpeg'in «scene» ölçüsü renkli düz slaytlar arasındaki değişimi 0,27 eşiğinin altında görüyordu.
    - Sahne bulma yeniden yazıldı: küçük kareler karşılaştırılıyor.
    - Sonuç: [5,5 sn, 10,5 sn]; ayrı denemede renkli test videosunda [3,0, 6,0].
15. Döküm önbelleği eklendi (`dokum_al`): aynı dosya yeniden dinlenmiyor.
16. Video testi yeniden çalıştırıldı ve geçti. Ama görüntü notlarına sesten bilgi karışmıştı.
    - Düzeltme: kareler artık konuşma verilmeden inceleniyor.
    - Uzun kayıtlar için parça parça özet eklendi. 2 saatlik sahte kayıtla denendi: HATASIZ.
17. anthropics/skills deposu okundu (commit c82f95bc…, 04.12.2026). Seçilen 8 becerinin hepsi Apache-2.0.
    - Taramada «mcp-builder» için 4 bulgu çıktı. İnceledim: hepsi yanlış alarm (`self.env` satırı).
    - Kural düzeltildi. Sonra 8 becerinin hiçbirinde bulgu çıkmadı.
18. Yeni dosya `platform_kur.py` yazıldı. Testte:
    - OpenCode npm'den gerçekten indirildi, SHA-512 tuttu, `--version` çalıştı.
    - git ve web getir gerçekten PyPI'den kuruldu.
    - Kullanıcının kapattığı bir ayar kapalı kaldı.
    - Sonuç: 14/14.
19. Kopya ortamın diski doldu (452 MB kalmıştı). Yalnız kendi geçici dosyalarım silindi. Bu sırada, kendi eski deneme klasörlerimden birini yanlışlıkla sildim; o anda çalışan test etkilenmedi.
20. `kur.ps1`'e iki ek yapıldı: 6c adımı (platform) ve belge araçları sorusu. Dosya ASCII + CRLF; söz dizimi denetimi temiz.
21. `araclar.py` değişti:
    - Komutlar artık asistanın kendi Python'unu, LibreOffice'i ve Node paketlerini buluyor.
22. Gereksinimler listesine şunlar eklendi: mcp, defusedxml, pdfplumber, reportlab, python-pptx, lxml, rapidocr, onnxruntime, pypdfium2.
23. İstemler değişti:
    - Kod uzmanına kod ajanını kullanma kuralı eklendi.
    - Belge uzmanına «belge dosyası üretmeden önce beceriyi aç» kuralı eklendi.
24. OKU-BENI.md güncellendi, BECERILER.cmd eklendi, DURUM çıktısı genişletildi.
25. Akış testi 32/32. Depo ekip API ve eklenti API: HATASIZ.
    - Araç sınavında «web_oku» bir kez düştü. Nedeni: deneme sayfa sunucusu kapalıydı (sandbox yeniden başlamıştı). Sunucu açıldı, yeniden denendi: HATASIZ. Tarayıcı testi: HATASIZ.
26. OCR (RapidOCR 3.10) eklendi: resme_bak, video kareleri, dosya_oku (resim) ve taranmış PDF. Türkçe deneme yapıldı. OCR testi 4/4.
27. Gerçek OpenCode + Qwen3-1.7B, 1. deneme:
    - Dosya yazıldı.
    - İkinci istekte model sunucusu 500 verdi. Neden: Qwen şablonu boş içeriğe «lstrip» yapmaya çalışıyordu.
28. Aktarıcı (`Vekil`) eklendi. Aktarıcı testi 5/5.
    - 2. deneme yine 500 verdi. Neden: geri yollanan düşünce (reasoning_content) yüzünden llama.cpp içeriği boş yapıyordu.
    - Asistan mesajlarındaki eski düşünceler atıldı.
29. 3. deneme başarılı:
    - İki istek de 200 döndü, ajan çıkış kodu 0, süre 310 sn.
    - Değişen dosya raporlandı.
    - Projeye konan kötü niyetli ayar dosyası okunmadı.
    - Yalnız küçük model `print(topla(2, 3)` yazıp parantezi kapatmadı. Bu modelin kalitesiyle ilgili; platform hatası değil.

## Canlıya uygulanan (Sunucu)

30. `C:\BilginDepo\guncelleme-1.9.0.zip` değiştirildi.
    - Yazmadan önce dosyanın değişmediği denetlendi (eski mtime 1797803900475).
    - Yeni dosya 328.087 bayt. Geri okunup karşılaştırıldı: AYNI.
    - **Kurulmadı.**
31. Son paketleme: Depo zip'i yeniden üretildi; içeriği Sunucu'daki ile birebir aynı (yalnız zip içindeki tarih bilgisi farklı). Sunucu'ya yeniden yazılmadı.

## Video testi (son çalıştırma)

32. Video testi önce yine bellek yüzünden düştü (OOM): ses tanıma ile OCR aynı süreçteydi. Testte ses tanıma ayrı bir sürece alındı (asıl bilgisayarda bu gerekmez). Yeniden çalıştırıldı:
    - Döküm 6 parça. Önbellek ikinci kez anında çalıştı.
    - 2 slayt değişimi bulundu.
    - OCR üç slaydı da harfi harfine okudu: «FLOUR 50 BAGS», «OVEN AT 6 AM», «SALES UP 20%».
    - Önceki denemede görülen uydurma «mutfak / pide» notu bu kez çıkmadı.
    - Özet dosyası yazıldı.
    - Sonuç: HATASIZ (10/10, 294 sn, işlemcide 3 milyarlık modelle).
33. Asıl bilgisayar paketi yeniden üretildi: `BilginEkip-1.0.0_21-12_0610.zip`.

## Süreler
- Kodlama: yaklaşık 50 dk
- Testler: yaklaşık 35 dk (çoğu küçük modellerin işlemcide çalışmasını beklemek)
- Toplam: yaklaşık 80 dk (04:50–06:10)
- Son başarılı tur: video testi 294 sn, OpenCode testi 310 sn
