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
Türler: `R C CP L D LED ZENER PIL DUGME ANAHTAR LAMBA MOTOR ZIL SIGORTA KLEMENS NTC LDR NPN PNP NMOS POT ROLE KUTU`. Uçlar: iki uçluda 1/2 · CP, PIL, MOTOR, ZIL'de +/- · D, LED, ZENER'de A/K · NPN, PNP B/C/E · NMOS G/D/S · POT 1/W/2 · ROLE A1/A2 (bobin) COM/NO/NC (kontak) · KUTU (tümleşik, modül) `("KUTU", "NE555", ["GND", "TRIG", …uç sırasıyla])`. Şemayı yazar, KiCad'de açıp bağlantıları ve kuralları denetler, yanına `.svg` resmini koyar; hata varsa nedenini söyler. Cevapta resmi de ver.

**Baskı devre kartı (PCB): aynı sözlüklerle tek çağrı.** Yerleşimi ve yolları kendisi çizer, KiCad'in kural denetiminden geçirir, üretim dosyasını (gerber .zip) ve resmi verir; elle `.kicad_pcb` YAZMA:
```python
from kart_kit import kart
print(kart("kart.kicad_pcb", parcalar, baglar, boy=(40, 30), kalin={"GND": 0.8}))      # boy verilmezse sığan en küçük kart; köşelerde 3,2 mm vida deliği
```

**Örnek: eşiği ayarlı röle (sıcaklık, ışık, su seviyesi hep aynı kalıp).** Ölçen bölücü (R1 + NTC1) ile ayar potansiyometresini LM393 karşılaştırır; çıkış transistörle röleyi çeker. Elle uğraşma, buradan uyarla:
```python
from elektronik_kit import benzet, sema
from kart_kit import kart
from math import exp
ntc = lambda t: 10e3 * exp(3950 * (1 / (t + 273.15) - 1 / 298.15))
for t in (25, 30, 35, 40):      # ölçülen gerilim: ısındıkça düşer
    r = benzet("bolucu\nV1 a 0 12\nR1 a b 10k\nR2 b 0 %g\n.op\n.control\nrun\nprint v(b)\n.endc\n.end\n" % ntc(t)); print(t, r)
P = {"J1": ("PIL", "12 V"), "F1": ("SIGORTA", "1 A"), "R1": ("R", "10k"), "NTC1": ("NTC", "10k"), "RV1": ("POT", "10k"), "U1": ("KUTU", "LM393", ["1OUT", "1IN-", "1IN+", "GND", "2IN+", "2IN-", "2OUT", "VCC"]),
     "R2": ("R", "10k"), "R3": ("R", "1M"), "R4": ("R", "4k7"), "Q1": ("NPN", "BC547"), "D1": ("D", "1N4007"), "K1": ("ROLE", "12 V"), "C2": ("C", "100n"), "R5": ("R", "1k"), "D2": ("LED", "Çalışıyor"), "J2": ("KLEMENS", "Yük")}
B = {"GIRIS": "J1.+ F1.1", "+12V": "F1.2 R1.1 RV1.1 U1.VCC R2.1 C2.1 K1.A1 D1.K R5.1", "GND": "J1.- NTC1.2 RV1.2 U1.GND Q1.E C2.2 U1.2IN+ U1.2IN-", "OLCUM": "R1.2 NTC1.1 U1.1IN-", "ESIK": "RV1.W U1.1IN+ R3.1",
     "CIKIS": "U1.1OUT R2.2 R3.2 R4.1", "TABAN": "R4.2 Q1.B", "BOBIN": "Q1.C K1.A2 D1.A D2.K", "ISIK": "R5.2 D2.A", "COM": "K1.COM J2.1", "NO": "K1.NO J2.2"}
print(sema("devre.kicad_sch", P, B, "Eşikli röle")); print(kart("kart.kicad_pcb", P, B, kalin={"COM": 1.5, "NO": 1.5}))
```
Yön: OLCUM, 1IN- ucunda → ısınınca röle ÇEKER (soğutma, alarm). Soğuyunca çeksin istenirse (mayalama ısıtıcısı) R1 ile NTC1'in yerini değiştir. D1: röle bırakınca bobinin ters gerilimi transistörü yakmasın. R3: eşikte titremesin (histerezis).

Devreyi ayrıca `devre.cir` olarak kaydet; motor onu yeniden benzetir. KiCad dosyası (.kicad_sch / .kicad_pcb) üretildiyse `islem="denetle"` ile ERC / DRC temiz olmadan «hazır» deme.
Netlist'te satırın İLK HARFİ türdür: R C L V I D Q M X; karşılaştırıcı için `B1 cikis 0 V=v(a)>v(b) ? 12 : 0`. Parça adını buna uydur (röle bobini `RL1`, LM393 `B1`); açıklamayı ayrı satıra `*` ile yaz.
Hazır hesaplar (`from elektronik_kit import …`): `led_direnci(5, 2.0, 15)` · `zaman555(30)` → 30 saniyelik 555 devresinin direnci ve kondansatörü · `regulator_isi(24, 5, 1)` → doğrusal regülatör kaç vat ısınır, soğutucu ister mi (birkaç vatı geçiyorsa anahtarlamalı modül öner).
Standart değer kullan (E12: 1 · 1,2 · 1,5 · 1,8 · 2,2 · 2,7 · 3,3 · 3,9 · 4,7 · 5,6 · 6,8 · 8,2). Her parçanın gücünü hesapla (P = V·I), en az iki kat paylı seç.

**Can güvenliği:** şebeke gerilimi (220 V), lityum pil, yüksek akım varsa uyar; «220 V tarafını elektrikçi yapsın» de. Şebekeye doğrudan bağlanan devre tarifi verme.
Röle, transistör ve modüllerde bacak düzeni markaya göre değişir: «kartı bastırmadan önce parçanın bilgi sayfasıyla karşılaştırın» yaz.
**Ustaya anlatır gibi bitir** (3-6 sade cümle): devre ne işe yarar, hangi parça ne yapar, hangisi olmazsa ne bozulur, nereden ayarlanır.
Cevapta: malzeme listesi, ölçülen değerler, sınırlar.
