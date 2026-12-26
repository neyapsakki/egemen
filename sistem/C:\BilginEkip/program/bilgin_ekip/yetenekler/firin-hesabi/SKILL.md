---
name: firin-hesabi
description: Fırın hesapları: reçete ölçekleme (fırıncı yüzdesi), malzeme ve ekmek maliyeti, hamur suyu sıcaklığı, maya çevirme, somun ağırlığı ve fire için kontrol grafiği. Reçete, hamur, un, maliyet, gramaj, fire sorularında kullan.
tetik: \b(reçete|hamur|gramaj|fırıncı\s+yüzdesi|hidrasyon|maya\w*|fire\w*)\b.{0,60}\b(hesap|kaç|ne kadar|ölçek|çıkar|maliyet|kontrol|sıcaklı)\w*|\b(ekmek|somun|pide|simit|poğaça)\w*.{0,40}\b(maliyet|reçete|gramaj|fire)\w*
oncelik: 52
---
# Fırın hesabı

Sayıyı kafadan hesaplama. `hesap.py` yaz, `bilgin_studyo(islem="calistir", paket="bilim", dosya="hesap.py")` ile koştur:
```python
from firin_kit import *
R = {"un": 50000, "su": 31000, "tuz": 900, "maya": 1000}          # gram
print(denetle(R))                                                  # oranlar olağan mı
o = olcekle(R, adet=1200, parca_gram=250, fire_yuzde=2, pisme_kaybi_yuzde=12); print(o)
print(maliyet(o["malzeme_g"], {"un": 18.5, "su": .03, "tuz": 6, "maya": 85}, 1200, ek=1500))
```
- `parca_gram` SATIŞ ağırlığıdır; pişme kaybı hamura eklenir. Pişme kaybını kullanıcı vermediyse sor ya da «%12 varsaydım» diye yaz.
- Birden çok un: anahtarlar `un_beyaz`, `un_tam` gibi «un» ile başlar.
- Fiyatları **uydurma**: kullanıcıdan, notlarından (`bilgin_notlarda_ara`) ya da fişlerden al; hangi günün fiyatı olduğunu yaz.
- `su_sicakligi(hamur_c, un_c, ortam_c)`, `maya_cevir(gram, "yas", "instant")`.
- Ağırlık / fire takibi: `kontrol_grafigi(olcumler, hedef=250, tolerans=9)`. `disarida` = o gün bir şey olmuş; `kayma` = yavaş yavaş kayıyor (ayar, un değişikliği). Az ölçümle (8'den az) yorum yapma.
- `denetle` sorun söylerse ölçeklemeden önce kullanıcıya söyle (sıfır fazla yazılmış olabilir).

Korgun Ekmek programına, Kasa'ya, İşbaşı'na dokunma; yalnız hesap yap. Cevapta kısa bir liste: malzeme (kg), hamur parçası (g), toplam, ekmek başına maliyet, varsayımlar.
