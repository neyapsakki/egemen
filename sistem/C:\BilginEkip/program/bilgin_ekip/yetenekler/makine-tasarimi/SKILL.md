---
name: makine-tasarimi
description: Ölçülü makine ve otomotiv parçası tasarımı (STEP / STL + teknik resim): dişli, mil, rulman, kasnak, piston, biyel, krank, fren diski, delikli plaka, braket, dişli kutusu, gövde; dayanım ve sehim hesabı, çakışma denetimi. CNC / üretim için parça istenince kullan.
tetik: \b(piston|biyel|krank|kasnak|rulman|segman|fren\s+disk|redüktör|şanzıman|elektrik\s+motor|motor\s+(parça|tasarım|hesab)|otomotiv|araba\s+parça|dişli)\w*|\b(step|stp)\b.{0,20}\b(dosya|parça)?|\b(braket|flanş|mil\b|yatak|dişli|kaplin|konsol|şasi|cnc|torna|freze)\w*|\b(dayanım|mukavemet|sehim|gerilme|kiriş)\w*|\bmakine\s+parça\w*|\bteknik\s+(çizim|resim)\w*
oncelik: 46
---
# Makine tasarımı (bilgin_studyo · paket: mekanik)

**Önce hazır parçaya bak (`makine_kit`); sıfırdan çizme, ölçüsünü ver:**
```python
from makine_kit import *            # build123d katısı döner; üstüne delik aç, yuvarla, birleştir
from mekanik_kit import kaydet, kontrol, cakisma, dayanim
k, b, a = disli_cifti(15, 45, m=2, kalin=10, delik=(8, 20)); print("miller arası", a)      # 60 mm; çakışmadıkları denenir
for p, ad in ((k, "disli_kucuk"), (b, "disli_buyuk")):
    print(kontrol(p)); kaydet(p, ad); teknik_resim(p, ad + ".svg", "Dişli")                # .step .stl + ölçülü teknik resim
print(disli_hesap(15, 45, 2, 10, devir=1500, kw=.75))
```
**Mile takılan parçada mil deliğini unutma** (dişli, kasnak, kaplin): istekte yoksa makul çap koy (`delik=`), cevapta hangi çapı koyduğunu ve nasıl değişeceğini söyle.

| İş | Çağrı |
|---|---|
| Dişli | `disli(z, m, kalin, delik, gobek=0, kama=0, bosalt=None)` · `disli_cifti(z1, z2, m, kalin, delik=(d1, d2))` · `disli_hesap(z1, z2, m, kalin, devir, kw)` |
| Mil, yatak | `mil([(çap, boy), …], kama=(kademe, en, derinlik, boy))` · `mil_capi(tork_Nm, egilme_Nm)` · `rulman("6204")` · `rulman_omru("6204", yuk_N, devir)` |
| Aktarma | `kasnak(cap, kanal, delik, profil="A")` · `kaplin(cap, boy, d1, d2)` · `kayis(motor_devir, mil_devir, motor_kasnak, eksen, guc_kw)` → büyük kasnak, kayış boyu |
| Motor | `piston(cap, boy, pim, segman=((1.5, 3.2), (1.5, 3.2), (3, 3.2)))` · `biyel(merkez, kucuk, buyuk, kalin)` · `biyel_hesap(merkez, kalin, govde_en, kuvvet_N)` · `krank(strok, ana, kol)` · `motor_olcu(cap, strok, silindir)` |
| Fren | `fren_diski(dis, kalin, gobek, bijon, daire)` |
| Hesap | `elektrik_motoru(volt, watt, devir, verim, reduktor)` · `civata(8, 8.8)` · `arac_hizi(devir, vites, diferansiyel, lastik_cevresi_m)` · `kutle(p, ALUMINYUM)` |
| Resim | `teknik_resim(p, "ad.svg", "Ad", "malzeme")` → önden, üstten, yandan, eğik + ölçüler; her parçada ver |

Hazırı olmayan parça: aşağıdaki gibi kendin çiz.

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
**Ustaya anlatır gibi bitir** (3-6 sade cümle): parça ne işe yarar, neresi neden öyle (ör. «segman yuvası: yanma gazı kaçmasın», «fren diskinin arası boş: hava geçip soğutsun», «dişlide 45/15: üç kat yavaş, üç kat güçlü»), hangi malzeme ve neden, nerede bozulur.
Cevapta: ölçüler, hacim / kütle, sınananlar, dosyalar, varsayılan malzeme.
