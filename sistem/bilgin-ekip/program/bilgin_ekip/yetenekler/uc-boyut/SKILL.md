---
name: uc-boyut
description: Yazıyla ya da fotoğraftan 3 boyutlu model yapma (GLB / STL): nesne, süs, maket, sahne, 3 boyutlu gösterim; telefonda döndürerek bakma.
tetik: 3 ?boyut|üç boyut|\b3d\b|\bstl\b|\bglb\b|fotoğraf(tan|ı).{0,30}(model|3)|heykel|maket|\bobj dosya
oncelik: 40
---
# 3 boyut

Yolu seç:
| İstek | Yol |
|---|---|
| Ölçü var (mm, vida, geçme, kutu, aparat) | `bilgin_beceri_ac` ad=`olculu-parca` |
| Fotoğraf verildi, «bunu 3 boyutlu yap» | A |
| Yazıyla nesne / sahne (masa, ev, robot, logo) | B |
| Ekranda dönen sunum, etkileşimli sahne | C |

## A. Fotoğraftan
`python -m bilgin_ekip.uzman.foto3b yap foto.jpg --baski 80` → `.glb` (renkli, telefonda bakmak için) + `.stl` (en uzun kenar 80 mm). İşlemcide ~1 dk, ekran kartına dokunmaz. Kurulu değilse çıkan iletiyi kullanıcıya aynen söyle.
İyi sonuç: tek nesne, düz arka plan, bütünü görünür, yandan hafif yukarıdan, gölgesiz. Fotoğrafın görünmeyen arkası TAHMİNDİR; bunu söyle. İnsan yüzü, ince tel, cam, yazılı yüzey kötü çıkar. Uyarı (`·`) satırlarını ilet. Sonra `… ucboyut resim` + `bilgin_resme_bak` ile fotoğrafa benziyor mu bak; benzemiyorsa dürüstçe yaz, «başarılı» deme.

## B. Yazıyla (Python)
`from bilgin_ekip.uzman.parca import *` — kutu, silindir, kure, boru, cek (2B çizgiyi yükselt), cevir (döndürerek: vazo, kadeh), yazi, + birleştir, - çıkar. Nesneyi parçalara böl, her parçanın yerini ve boyunu önce liste olarak yaz (gerçek ölçülerle), sonra kodla. Renkli sahne:
```python
import trimesh, numpy as np
from bilgin_ekip.uzman.parca import *
s = trimesh.Scene()
def koy(p, renk, metal=0.0, puruz=0.7):
    t = p.trimesh(); t.unmerge_vertices()
    t.apply_transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])); t.apply_scale(0.001)      # mm, Z yukarı → glTF
    t.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=renk, metallicFactor=metal, roughnessFactor=puruz))
    s.add_geometry(t)
koy(kutu(1200, 600, 30, r=20).tasi(z=720), [150, 105, 60, 255])
for x, y in ((-550,-250),(550,-250),(-550,250),(550,250)): koy(silindir(45, 720).tasi(x, y), [40, 40, 45, 255], 0.9, 0.4)
s.export("masa.glb")
```
Yazıcıda basılacaksa AYRICA tek gövde `.stl` ver: `(a + b + c).yaz("ad.stl")`.

## C. Sunum
GLB'yi Bilgin Depo kendisi döndürerek gösterir (dosyaya dokunmak yeter); ayrı sayfa çoğu zaman gerekmez. Sayfa istenirse `tarayici-programi` kuralları + three.js'i İÇİNE göm (`npm pack three` → `three.module.min.js`), ışık: gökyüzü + tek yön ışığı + yumuşak gölge, tek parmak döndür, iki parmak yakınlaştır.

## Denetle
`bilgin_denetle ad.stl` (su geçirmezlik, ölçü) ve `ad.glb`; `python -m bilgin_ekip.uzman.ucboyut resim ad.stl` → dört yönden görüntüye `bilgin_resme_bak` ile bak: isteneni andırıyor mu, havada duran / içe girmiş parça var mı.
