---
name: uretim-tahmini
description: Fırında yarın kaç ekmek / simit / poğaça pişirileceği, bayat ve iade azaltma, unun kaç gün yeteceği, ne zaman un siparişi verileceği. Satış kayıtlarından hesap ve geriye dönük sınama.
tetik: \b(yarın|bugün|hafta\w*|cuma|cumartesi|pazar\w*|bayram|ramazan)\w*\b.{0,60}\b(kaç|ne kadar)\b.{0,30}\b(ekmek|simit|poğaça|pişir|üret)\w*|\b(üretim|satış)\s+(tahmin|öner|plan)\w*|\b(bayat|iade|fire)\w*.{0,40}\b(azalt|tahmin|önle)\w*|\bun(un|u|umuz)?\b.{0,40}\b(kaç gün|ne zaman bit|sipariş)\w*
oncelik: 58
---
# Üretim tahmini

Hesap hazır ve denenmiş; kafadan sayma, kendi formülünü yazma:
```python
from firin_kit import *
S = satis_oku("satis.csv")                 # tarih;urun;satilan[;kalan] — tarih 24.12.2026 ya da 2026-12-24
print(tahmin(S, "ekmek", "2026-12-25"))    # aynı haftanın günlerinin ağırlıklı ortalaması + yedek
print(geriye_sina(S, "ekmek"))             # son 14 günde bu yöntem mi, «dünkü kadar» mı daha az şaşmış
print(un_yeter(eldeki_cuval=60, gunluk=8, gelme_gunu=3))
```
`bilgin_studyo(islem="calistir", paket="bilim", dosya="tahmin.py")` ile koştur.

- **Önce sına, sonra öner.** `geriye_sina` «dünkü kadar» yöntemini geçemiyorsa bunu açıkça söyle; öneriyi kesinmiş gibi verme.
- 4 haftadan az kayıt varsa: «sayı güvenilir değil, önce her gün satılan ve kalan ekmeği yazalım» de ve küçük bir kayıt sayfası öner.
- Tükenen gün: `kalan` 0 ise gerçek istek satıştan fazlaydı; `tahmin` bunu hesaba katar. `kalan` hiç yazılmamışsa söyle.
- Bayram, Ramazan, okul tatili, yağış kendiliğinden bilinmez. Kullanıcıya bir cümleyle hatırlat, uydurma katsayı koyma; isterse `carpan=1.2` ver.
- Cevap: «Yarın 447 ekmek pişirin (ortalama 425 + 22 yedek).» + varsa bir uyarı. Uzun açıklama yok.

Korgun Ekmek programına, Kasa'ya, İşbaşı'na dokunma; satış dosyasını kullanıcı verir.
