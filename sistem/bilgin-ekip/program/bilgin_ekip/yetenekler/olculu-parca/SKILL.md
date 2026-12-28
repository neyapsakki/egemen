---
name: olculu-parca
description: 3 boyutlu yazıcı için ÖLÇÜLÜ parça tasarlama: kutu, kapak, tutucu, aparat, dişli, flanş, vida delikli plaka, etiket; milimetrik ve birbirine geçen parçalar.
tetik: \d+ ?(mm|cm|milim|santim).{0,120}(parça|kutu|kapak|delik|tut(ucu|acak)|aparat|plaka|yuva|braket|stl|bas)|(parça|aparat|tutucu|braket|flanş|kutu|kapak).{0,60}\d+ ?(mm|cm|x)|3d yazıcı|üç boyutlu yazıcı|3 boyutlu yazıcı|\bvida deli
oncelik: 60
yerine: uc-boyut
---
# Ölçülü parça

## 1. Ölçüyü kesinleştir
Kodlamadan önce ölçü tablosu yaz: dış ölçü, et kalınlığı, delik (çap, yer, vida), geçme payı. Verilmeyeni **makul değerle sen seç ve «varsaydım» diye işaretle**. cm verildiyse mm'ye çevir. Hiç ölçü yoksa ve parça bir şeye takılacaksa hangi ölçülerin gerektiğini sonuçta sor; yine de tahminle bir ilk parça ver.

## 2. Kodla (değişkenler üstte; ölçü değişince parça kendiliğinden değişsin)
```python
from bilgin_ekip.uzman.parca import *
EN, BOY, KALIN, KOSE = 80, 50, 5, 6
VIDA, KENAR = "M4", 8
noktalar = [(sx*(EN/2-KENAR), sy*(BOY/2-KENAR)) for sx in (-1,1) for sy in (-1,1)]
p = kutu(EN, BOY, KALIN, r=KOSE) - dizi(delik(VIDA, KALIN), noktalar)
p.yaz("plaka.stl", "plaka.glb")
```
Hazır şekiller: `kutu kap kapak silindir boru kure altigen cek cevir yazi` · çıkarılacaklar: `delik("M4",h) delik(6.2,h) havsa("M3",h) somun_yuvasi("M4")` · `dizi(şekil, noktalar)`, `daire(çap, adet)` · `.tasi .dondur .olcekle .ayna`. Kaynak: `uzman/parca.py`.
Kutu + kapak: `kap(70,45,30,et=2,r=5)` ve `kapak(70,45,et=2,r=5,bosluk="normal")` birbirine geçer (sınandı).

## 3. Basılabilirlik (FDM, 0,4 mm uç)
| Konu | Kural |
|---|---|
| Et kalınlığı | en az 1,2; yük taşıyan 2,4+ (0,4'ün katı) |
| Geçme payı (yüzey başına) | sıkı 0,1 · normal 0,2 · rahat 0,4 |
| Yatay basılan delik | 0,1–0,2 mm dar çıkar; hassassa +0,2 ekle |
| Çıkıntı | 45°'den yatıksa destek ister; pah / kemerle çöz |
| Köprü | desteksiz ≤ 10 mm rahat |
| Vida dişi | M6 altına diş çizme: `delik(..., tur="dis")` ile vidayı kendi açtır ya da somun yuvası |
| Kabartma yazı | harf ≥ 5 mm, kalınlık ≥ 0,8 |
| Yük yönü | katmanlar yük yönüne DİK olmasın; baskı yönünü yaz |
İlk katman tabana oturmalı (parça z=0'da). Tabla 256 mm'yi aşarsa böl + pim deliği.
Malzeme: PLA (genel, 55 °C'de yumuşar), PETG (sıcak / nem), TPU (esnek). Gıdaya değen, çocuk ağzına giren, insan taşıyan, basınçlı ya da şebeke gerilimli parçada riski açıkça söyle.

## 4. Denetle (hepsi)
1. `python -m bilgin_ekip.uzman.ucboyut denetle plaka.stl --olcu 80x50x5`
2. `python -m bilgin_ekip.uzman.ucboyut kesit plaka.stl 2.5` → delik çapı ve merkezleri tabloyla aynı mı
3. «ayrı gövde» uyarısı: havada kalan parça var demektir, düzelt
4. Birbirine geçen parçalar: takılı konumda kesişim hacmi 0 mı → `(a & b.tasi(...)).hacim`
5. `… ucboyut resim plaka.stl` → `bilgin_resme_bak`

Teslim: `.stl` (yazıcı), `.glb` (telefonda bakmak), `.py` (ölçü değiştirmek için), ölçü tablosu, baskı yönü + doluluk (genelde %20, yük varsa %40) + destek gerekir mi.
Pah / radyus (dikey olmayan kenar), STEP dosyası istenirse: `pip install build123d` (~250 MB) ile yap, kullanıcıya kurulduğunu söyle.
