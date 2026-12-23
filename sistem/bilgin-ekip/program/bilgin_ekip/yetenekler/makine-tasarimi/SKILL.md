---
name: makine-tasarimi
description: Ölçülü makine parçası tasarımı (STEP / STL): delikli plaka, braket, dişli kutusu, gövde; dayanım ve sehim hesabı, çakışma denetimi. CNC / üretim için parça istenince kullan.
tetik: \b(step|stp)\b.{0,20}\b(dosya|parça)?|\b(braket|flanş|mil\b|yatak|dişli|kaplin|konsol|şasi|cnc|torna|freze)\w*|\b(dayanım|mukavemet|sehim|gerilme|kiriş)\w*|\bmakine\s+parça\w*|\bteknik\s+(çizim|resim)\w*
oncelik: 46
---
# Makine tasarımı (bilgin_studyo · paket: mekanik)

Parçayı `build123d` ile kodla yaz (mm), sonra ölçüp kaydet:
```python
from build123d import *
from mekanik_kit import kontrol, cakisma, kaydet, kiris
p = Box(60, 40, 10) - [Pos(x, 0, 0) * Cylinder(4, 10) for x in (-20, 20)]
p = fillet(p.edges().filter_by(Axis.Z), 3)
k = kontrol(p, kutu=(60, 40, 10)); print(k); assert k["gecti"], k["sorun"]
kaydet(p, "plaka")      # plaka.step + plaka.stl
```
`bilgin_studyo(islem="calistir", paket="mekanik", dosya="parca.py")` → sonra `islem="denetle", dosya="plaka.step"`.

- İstenen her ölçüyü `kontrol` ya da ayrı `assert` ile sına. İki parça birlikte çalışacaksa `cakisma(a, b)` 0 olmalı.
- Kenar kuvvetli ankastre kiriş: `kiris(L, b, h, E, F)` hem sonlu elemanla hem kitap formülüyle hesaplar; %5 içinde değilse geçmez. E: çelik 210000, alüminyum 70000, PLA 2500 (MPa).
- Başka her şekil için `dayanim(p, sabit="-x", yuk="+x", kuvvet=(0, 0, -500), akma=235)` (`from mekanik_kit import dayanim`): bir ucundan tutulur, öteki ucuna kuvvet (N) dağıtılır, üç ayrı incelikte çözülür. `durum` «oturdu» değilse sonuç KULLANILMAZ:
  - «tekillik»: keskin iç köşe var; oradaki en büyük gerilme gerçek değildir. Köşeye `fillet` ver, yeniden hesapla.
  - «ag_yetersiz»: `kademe=(4000, 12000, 36000)` ile yeniden dene.
  `guvenlik` 1,5'in altındaysa parça zayıftır; kalınlaştır. `uyari` varsa cevaba yaz.

**Can güvenliği:** kaldırma, basınçlı kap, araç, insan taşıyan parça için «üretmeden önce makine mühendisi onaylamalı» uyarısını mutlaka yaz.
Cevapta: ölçüler, hacim / kütle, sınananlar, dosyalar, varsayılan malzeme.
