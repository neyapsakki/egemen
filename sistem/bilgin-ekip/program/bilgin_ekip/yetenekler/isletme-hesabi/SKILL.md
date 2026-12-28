---
name: isletme-hesabi
description: Küçük işletme hesaplarının doğru kuralları — kasa sayımı, gün sonu, stok ve un takibi, veresiye, fire, KDV, kâr, zam, vardiya. Bu konularda program, Excel, sayfa ya da hesap istenince kullan.
tetik: \b(kasa(da|dan|yı|ya|nın|m|mız|sı|lar\w*)?|gün sonu|veresiye\w*|cari(ler\w*)?|stok\w*|depo sayım\w*|un (takip|takib|stok|kaldı)\w*|çuval\w*|fire(yi|si|ler\w*|m)?|bayat\w*|kdv\w*|kâr\w*|kar (oran|marj)\w*|zam(mı|m|lar\w*)?|iskonto\w*|vardiya\w*|tahsilat\w*|ciro\w*|gelir gider|masraf\w*)\b
oncelik: 46
ek: evet
---
# İşletme hesabı: sık yapılan mantık hataları

Program doğru çalışıp YANLIŞ hesap yapabilir. Aşağıdakiler işletmede yerleşik anlamdır; kullanıcı başka türlü söylemediyse bunları uygula. Seçtiğin kuralı son sözde bir cümleyle söyle («kartı çekmecedeki paraya katmadım»).

| Konu | Doğrusu | Hata |
|---|---|---|
| **Kasa sayımı** | Çekmecede olması gereken = sabahki para + NAKİT satış + nakit tahsilat − nakit gider − kasadan alınan. Fark = sayılan − olması gereken | Kart / havaleyi çekmeceye eklemek. Kart ayrı satırdır; POS gün sonu ile karşılaştırılır |
| Günlük satış | nakit + kart + veresiye | Tahsil edilen eski borcu satış saymak |
| **Stok, un** | Kalan = önceki kalan + gelen − kullanılan (satırdan satıra devreder); başlangıç miktarı ayrı girilir | Her satırda yalnız gelen − kullanılan |
| Sipariş zamanı | Kalan ≤ günlük kullanım × teslim günü + emniyet payı olunca uyar | Un bitince uyarmak |
| **Veresiye** | Borç = önceki borç + alışveriş − ödeme; kişi başına, tarihli hareket listesi | Ödeyince alışveriş kaydını silmek |
| Fire / bayat | Satılan = üretilen − bayat − kalan; fire oranı = bayat ÷ üretilen | Oranı satılana bölmek |
| KDV | Dâhil fiyattan matrah = fiyat ÷ (1 + oran); KDV = fiyat − matrah | Dâhil fiyatı oranla çarpmak. Oranı uydurma: ayar hücresi / kutusu yap, sor |
| Kâr | Kâr oranı satışa, kâr ekleme maliyete göredir; hangisi olduğunu yaz | İkisini karıştırmak |
| Zam | (yeni − eski) ÷ eski | 10→12 için %16,7 demek (doğrusu %20) |
| Ortalama | Kapalı günler ve bayram ayrı; kaç günün ortalaması olduğu yazılır | Boş günü sıfır saymak |
| Vardiya | Bitiş < başlangıç ise ertesi gün (+24 saat); mola düşülür | 22:00–06:00 için eksi saat |
| İş günü | Fırın gece çalışır: tarih seçilebilsin, varsayılan bugün | Gece 02:00 kaydını sorgusuz yeni güne yazmak |

**Para** kuruş olarak tamsayı tutulur; `1.250,50`, `1250,5`, `1250.50` hepsi okunur. **Boş kutu** sıfır mı, girilmedi mi ayır: girilmemiş sayımda «fark» gösterme. Aynı güne ikinci kayıt sorulmadan ezilmez.

**Denemeye mutlaka koy:** elle hesapladığın bir gün. Kasa için: sabah 1.000, nakit 12.500, kart 8.000, gider 1.250, sayılan 12.250 → fark 0. Un için: başlangıç 10, 1. hafta +50 −20, 2. hafta +0 −15 → 40, 25.
