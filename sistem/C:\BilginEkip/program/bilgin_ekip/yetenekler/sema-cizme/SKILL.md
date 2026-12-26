---
name: sema-cizme
description: Akış şeması, iş sırası, örgüt şeması ve etiketli makine / alet / organ çizimi (kesit, «içinde ne var, nasıl çalışır») çizer (SVG + PNG). «Şema çiz», «akış olarak göster», «adımları çiz» denince kullan.
tetik: \bşema\w*|\bakış\s*(şema|diyagram)\w*|\bdiyagram\w*|\borganizasyon şema\w*|\b(adım|süreç|iş akış)\w*.{0,30}\bçiz\w*|\bflowchart\b|\b(nasıl çalış|içinde ne|iç yapı|kesit|parçalar)\w*.{0,60}\b(çiz|göster|resm|resim)\w*|\betiketli\b.{0,40}\b(çiz|resim|resm)\w*
oncelik: 45
---
# Şema çizme (bilgin_sema_ciz)

Kutu ve ok listesini ver; yerleşimi araç yapar ve denetler (yazı taşması, üst üste binme, kutudan geçen ok). SVG'yi elle yazma.

- Kutu adı en çok 4-5 kelime; ayrıntı `not` alanına (ör. «18 dakika»).
- tur: `basla`, `is`, `karar` (sorulu kutu), `bitir`, `uyari`, `depo`. Karardan çıkan oklara yazı koy («evet», «hayır»).
- 25 kutudan fazlaysa ikiye böl. Uzun zincir: `yon: asagi` (telefonda okunur). Az basamaklı geniş yapı: `saga`.
- Yalnız kullanıcının anlattığı adımlar; bilmediğin adımı uydurma, eksik görünüyorsa cevapta sor.

```json
{"baslik": "Ekmek üretimi", "yon": "asagi",
 "kutular": [{"id": "a", "ad": "Un kabul", "tur": "basla"}, {"id": "b", "ad": "Hamur kabardı mı?", "tur": "karar"}, {"id": "c", "ad": "Pişirme", "not": "230 °C, 25 dk"}],
 "oklar": [["a", "b"], ["b", "c", "evet"]]}
```
Araç «HATA» derse söylediğini düzeltip yeniden çağır. Cevapta PNG dosyasının adını yaz.

## Makine, alet, organ çizimi («nasıl çalışır, içinde ne var»)
Matplotlib ya da elle SVG ile çizme; parçalar havada kalıyor, oklar yazıların üstünden geçiyor. `cizim_kit` etiketleri iki yana dizer, boşta duran parçayı bulur:
```python
import sys; sys.path.insert(0, r"E:\BilginEkip\program\bilgin_ekip\uzman\kit")
from cizim_kit import Cizim
c = Cizim("Spiral hamur yoğurma makinesi", 900, 760, "Motor kayışla spirali çevirir, tekne de yavaşça döner")
c.kutu("taban", 70, 690, 770, 46, renk="koyu"); c.kutu("govde", 90, 110, 190, 584, renk="beyaz", kose=16); c.kutu("kafa", 90, 60, 610, 130, renk="beyaz", kose=26)      # arkadaki önce çizilir
c.boru("kayis", [(185, 125), (590, 125)], 34, renk="siyah", keskin=True); c.daire("kkasnak", 185, 125, 26, delik=7); c.daire("bkasnak", 590, 125, 48, delik=9)
c.kutu("motor", 120, 150, 130, 170, renk="mavi", kose=12); c.kutu("mil", 577, 170, 26, 150)
c.cokgen("tekne", [(360, 400), (820, 400), (770, 650), (410, 650)]); c.yol("hamur", [(385, 470), (480, 440), (590, 462), (700, 438), (795, 470), (765, 640), (590, 652), (415, 640)], renk="hamur")
c.boru("spiral", [(590, 310), (650, 370), (530, 430), (650, 490), (530, 550), (600, 620)], 22); c.kutu("tmotor", 540, 650, 100, 44, renk="mavi")
c.ok((660, 260), (520, 262), "spiral döner", bukum=46)
for e in (("motor", "Ana motor", "spirali çevirir"), ("kayis", "Kayış", "motorun hızını spirale taşır", (380, 125)), ("bkasnak", "Büyük kasnak", "devri düşürür, gücü artırır"), ("spiral", "Spiral kanca", "hamuru çekip katlar"), ("hamur", "Hamur"), ("tekne", "Tekne"), ("tmotor", "Tekne motoru")): c.etiket(*e)
print(c.kaydet("sema.svg"))      # {"sorun": []} olmalı; sorun varsa yazanı düzelt
```
1. Önce kuvvetin / akışın zincirini yaz: motor → kasnak → kayış → mil → iş yapan uç. **Her parça bir öncekine DEĞSİN**; değmeyen parça «sorun» olarak döner.
2. Gerçek oran ve yer: ne nerede durur, hangisi büyük. Bilmediğin iç parçayı uydurma, «kabaca» de.
3. 5-9 etiket; her biri iki üç kelime + en çok bir satır açıklama. Hareketi `ok` ile göster.
4. Çıkan .png'ye `bilgin_resme_bak` ile bak: «Bu makine ne, parçalar birbirine bağlı mı, yazı çizginin altında kalıyor mu?»
Renkler: `celik koyu beyaz hamur kirmizi mavi yesil sari turuncu siyah su ahsap`. Hareketli istenirse «sinematik» (`motor` sahnesi).
