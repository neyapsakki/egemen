---
name: kod-degistirme
description: Var olan bir projede kod düzeltme, özellik ekleme, yeniden düzenleme — başka yeri bozmadan. Kodda hata, değişiklik, ad değiştirme, taşıma işlerinde kullan.
tetik: \b(hata|bug|sorun)\w*.{0,40}\b(düzelt|gider|bul)\w*.{0,60}\.(py|js|ts|cs|html|php|go|cpp)|\b(işlev|fonksiyon|metot|sınıf|modül|kod)\w*.{0,50}\b(değiştir|düzelt|ekle|taşı|ayır|yeniden adlandır|sadeleştir|düzenle)|\b(refactor|yeniden düzenle)\w*
oncelik: 30
---
# Var olan kodu bozmadan değiştirme

1. **Harita:** `bilgin_kod_haritasi` (adsız: genel görünüm; başta zaten verildiyse atla). Değişecek işlevin / dosyanın adıyla bir daha: kim kullanıyor, hangi testler koşulmalı. `[olası]` işaretli yerleri aç, bak. Metinle çağrılan yerler için adı bir kez de düz arama ile ara.
2. **Önce sorunu göster:** hatayı yeniden üreten en küçük komut ya da test. Üretemiyorsan nedenini yaz; tahminle düzeltme.
3. **Düzelt:** `bilgin_satir_oku` → `bilgin_satir_duzenle`. Birbirine bağlı değişiklikler tek çağrıda. İmza (parametre) değişiyorsa haritadaki **bütün** çağıranları aynı işte düzelt.
4. En küçük değişiklik: istenmeyen yeniden biçimlendirme, ad değiştirme, «iyileştirme» yapma. Kod düzeni dosyanınkiyle aynı kalsın.
5. **Kanıt:** 2. adımdaki komut artık geçiyor + haritadaki testler geçiyor. Var olan testi değiştirme.

Uzun test çıktısında `bilgin_cikti_oku no=… ara="FAILED|Error"`. Aynı deneme iki kez aynı hatayı verdiyse dur, nedenini yaz, başka yol seç.
