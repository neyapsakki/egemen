---
name: planlama
description: Kesin en iyi plan — vardiya çizelgesi, dağıtım sırası (en kısa yol, araçlara bölme), eldeki malzemeyle en kazançlı üretim miktarı, gün gün sipariş / stok. Kurallı bir plan istenen her işte kullan.
tetik: \bvardiya\w*|\bnöbet\w*|\b(dağıtım|sevkiyat|durak|rota|güzergâh|güzergah)\w*.{0,60}\b(sıra|plan|kısa|yol|araç)|\b(hangi|en kısa|en iyi)\s+(sıra|yol|rota)\w*|\bne kadar\b.{0,40}\b(üret|yap|sipariş)\w*|\b(üretim|sipariş|stok)\s+plan\w*|\bçizelge\w*
oncelik: 45
---
# Kesin plan (bilgin_plan_yap)

**Kural: planı elle kurma, çıkan planı değiştirme.** Araç en iyisini bulur, kuralları tek tek sınar. «ÇÖZÜM YOK» derse uydurma: aracın söylediği sıkışan kuralı kullanıcıya yaz.

Kullanıcının söylemediği bir kuralı ekleme. Eksik ama gerekli bilgi varsa (kaç kişi gerek, kazanç kaç lira) makul bir değer seç ve son cevapta «şunu varsaydım» diye yaz. Bilgi bir tablodaysa önce `bilgin_tablo_hesapla` ile oku.

## Kalıplar (veri)

**vardiya**
```json
{"kisiler": ["Ali", "Ayşe", "Hasan"], "vardiyalar": ["Sabah", "Akşam"],
 "ihtiyac": {"Sabah": 2, "Akşam": 1, "Pazar": {"Sabah": 1, "Akşam": 1}},
 "izin": [["Ali", "Salı"], ["Ayşe", "Cuma", "Akşam"]], "istemez": [["Hasan", "Pazar"]],
 "en_cok_gun": 5, "ust_uste_en_cok": 6, "ertesi_gun_yasak": [["Akşam", "Sabah"]]}
```
izin kesindir, istemez elden geldiğince. gunler verilmezse Pazartesi–Pazar.

**dagitim** — her durağa `yer`: [x, y]; enlem / boylamsa `"konum": "harita"`. Yol süreleri biliniyorsa `sureler` çizelgesi (ilk satır başlangıç) çok daha doğrudur.
```json
{"baslangic_ad": "Fırın", "baslangic": [40.77, 30.40], "konum": "harita",
 "duraklar": [{"ad": "Okul", "yer": [40.78, 30.41], "yuk": 44}], "arac_sayisi": 2, "kapasite": 400}
```
Adres verilip konum verilmediyse koordinat UYDURMA; kullanıcıdan konum ya da süre iste.

**uretim** — kar: adet başına kazanç; gider: adet başına harcanan.
```json
{"urunler": [{"ad": "Ekmek", "kar": 3, "en_az": 800, "en_cok": 2500, "gider": {"un kg": 0.2, "fırın dk": 0.12}}], "kaynaklar": {"un kg": 500, "fırın dk": 360}}
```

**siparis** — ihtiyac gün gün.
```json
{"ihtiyac": [8, 8, 9], "stok": 30, "en_az_stok": 8, "depo_siniri": 90, "kat": 10, "gelis_gunu": 2, "siparis_masrafi": 300, "fiyat": 850}
```

Kullanıcı saklayacaksa `kaydet: "plan.xlsx"`. Cevapta: çizelge, toplam, sınanan kurallar, varsayımlar, «uzaklıklar kuş uçuşu» gibi notlar.
