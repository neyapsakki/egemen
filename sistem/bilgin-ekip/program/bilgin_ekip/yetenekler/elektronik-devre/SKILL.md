---
name: elektronik-devre
description: Elektronik devre tasarımı ve benzetimi: direnç, kondansatör, transistör, opamp, filtre, güç kaynağı; KiCad şema ve kart denetimi. Devre hesaplanacak ya da denenecekse kullan.
tetik: \b(devre|direnç|kondansatör|transistör|mosfet|opamp|op-amp|diyot|led\b|filtre devresi|voltaj bölücü|güç kaynağı|regülatör|pcb|kicad|spice|osiloskop|devre şeması)\w*
oncelik: 46
---
# Elektronik (bilgin_studyo · paket: elektronik)

**Değer uydurma: devreyi benzet, ölç, sonra anlat.**
```python
from elektronik_kit import benzet, yakin
r = benzet("""alçak geçiren
V1 g 0 AC 1
R1 g c 1.6k
C1 c 0 100n
.ac dec 50 10 100k
.meas ac fc WHEN vdb(c)=-3
.end
""")
print(r); assert yakin(r["fc"], 1000, 3)
```
`bilgin_studyo(islem="calistir", paket="elektronik", dosya="devre.py")`. Netlist'in ilk satırı başlıktır, son satırı `.end`. Zaman için `.tran` + `.meas tran`, çalışma noktası için `.op` + `.control … print v(x) … .endc`.

Devreyi ayrıca `devre.cir` olarak kaydet; motor onu yeniden benzetir. KiCad dosyası (.kicad_sch / .kicad_pcb) üretildiyse `islem="denetle"` ile ERC / DRC temiz olmadan «hazır» deme.
Standart değer kullan (E12: 1 · 1,2 · 1,5 · 1,8 · 2,2 · 2,7 · 3,3 · 3,9 · 4,7 · 5,6 · 6,8 · 8,2). Her parçanın gücünü hesapla (P = V·I), en az iki kat paylı seç.

**Can güvenliği:** şebeke gerilimi (220 V), lityum pil, yüksek akım varsa uyar; «220 V tarafını elektrikçi yapsın» de. Şebekeye doğrudan bağlanan devre tarifi verme.
Cevapta: malzeme listesi, ölçülen değerler, sınırlar.
