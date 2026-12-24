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

**Şema çizmek (tek çağrı, elle .kicad_sch YAZMA, kütüphane arama, skidl kurma):**
```python
from elektronik_kit import sema, led_direnci
h = led_direnci(5, led_v=2.0, ma=15)      # {'ohm': 220, 'ma': 13.6, 'watt': 0.04}
print(h, sema("devre.kicad_sch",
  {"BT1": ("PIL", "5 V"), "SW1": ("DUGME", "Düğme"), "R1": ("R", "%g" % h["ohm"]), "D1": ("LED", "Kırmızı")},
  {"+5V": "BT1.+ SW1.1", "N1": "SW1.2 R1.1", "N2": "R1.2 D1.A", "GND": "D1.K BT1.-"}, "Düğmeli LED"))
```
Türler: `R C CP L D LED PIL DUGME ANAHTAR LAMBA MOTOR NPN NMOS KUTU`. Uçlar: iki uçluda 1/2 · CP, PIL, MOTOR'da +/- · D, LED'de A/K · NPN B/C/E · NMOS G/D/S · KUTU (tümleşik, modül) `("KUTU", "NE555", ["GND", "TRIG", …uç sırasıyla])`. Şemayı yazar, KiCad'de açıp bağlantıları ve kuralları denetler, yanına `.svg` resmini koyar; hata varsa nedenini söyler. Cevapta resmi de ver.

Devreyi ayrıca `devre.cir` olarak kaydet; motor onu yeniden benzetir. KiCad dosyası (.kicad_sch / .kicad_pcb) üretildiyse `islem="denetle"` ile ERC / DRC temiz olmadan «hazır» deme.
Standart değer kullan (E12: 1 · 1,2 · 1,5 · 1,8 · 2,2 · 2,7 · 3,3 · 3,9 · 4,7 · 5,6 · 6,8 · 8,2). Her parçanın gücünü hesapla (P = V·I), en az iki kat paylı seç.

**Can güvenliği:** şebeke gerilimi (220 V), lityum pil, yüksek akım varsa uyar; «220 V tarafını elektrikçi yapsın» de. Şebekeye doğrudan bağlanan devre tarifi verme.
Cevapta: malzeme listesi, ölçülen değerler, sınırlar.
