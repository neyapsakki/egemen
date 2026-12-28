---
name: resim-uretme
description: Bu bilgisayarda yazıdan resim üretme — afiş, tabela, ürün görseli, kapak, illüstrasyon, arka plan, simge, çocuk kitabı resmi. «Resmini çiz / üret / yap» istenen işlerde kullan.
tetik: \b(resim|resmi|resmini|görsel|görseli|afiş|poster|illüstrasyon|çizim|logo|kapak resmi|duvar kağıdı|arka plan)\w*.{0,50}\b(üret|çiz|yap|oluştur|hazırla|tasarla)|\b(çiz|resmet)\w*\b.{0,30}\b(bana|bir)|\b(üret|çiz|hazırla)\w*.{0,30}\b(resim|görsel|afiş|poster|illüstrasyon)
oncelik: 40
---
# Resim üretme

Araç: `bilgin_resim_uret`. İstemi **İngilizce ve ayrıntılı** yaz (40–90 sözcük); kullanıcının Türkçe isteğini sen çevir.

**İstem kalıbı:** ne (konu, eylem) + nerede (ortam) + ışık / saat + bakış açısı ve mercek + tarz / malzeme + renkler + kompozisyon («centered, empty space at the top for text»).
- Fotoğraf: `photorealistic, 50mm lens, soft morning light, shallow depth of field`. Çizim: `flat vector illustration, clean shapes, limited palette`.
- Yazı: harfi harfine tek tırnakta, kısa (en çok 4–5 sözcük): `a wooden sign that reads 'SICAK EKMEK'`. Uzun yazı, fiyat listesi, telefon numarası resme yazdırılmaz; boş alan bıraktır, yazıyı sonra Pillow ile Türkçe yazı tipiyle ekle (`ImageFont.truetype("arialbd.ttf", …)`) — yanlış harf çıkmaz.
- Olumsuz söz işe yaramaz («no people» yerine «empty street»).

**Boyut:** afiş `dikey` ya da `a4`, kapak `yatay`, sosyal medya `kare` / `hikaye`.

**Akış:** 1 resim üret → aç, bak (`bilgin_resme_bak`; kapalıysa ölçü ve yazıyı kullanıcıya sor) → yanlışsa istemi düzelt, aynı `tohum` ile yinele. En çok 3 tur; sonra en iyisini ver ve eksiğini söyle.

**Yapma:** çıplaklık, cinsellik, çocukların uygunsuz görüntüsü, gerçek bir kişinin sahte fotoğrafı, tanınmış marka logosu ya da çizgi film karakterinin kopyası (özgün karakter öner).

Kurulu değilse araç söyler; başka yol uydurma.
