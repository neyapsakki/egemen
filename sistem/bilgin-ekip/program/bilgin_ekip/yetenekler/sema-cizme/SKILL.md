---
name: sema-cizme
description: Akış şeması, iş sırası, örgüt şeması, bağlantı / kablo şeması çizer (SVG + PNG). «Şema çiz», «akış olarak göster», «adımları çiz» denince kullan.
tetik: \bşema\w*|\bakış\s*(şema|diyagram)\w*|\bdiyagram\w*|\borganizasyon şema\w*|\b(adım|süreç|iş akış)\w*.{0,30}\bçiz\w*|\bflowchart\b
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
