---
name: not-celiski
description: Kullanıcının notlarında birbirini tutmayan bilgiyi bulma ve birleştirme — farklı fiyat, tarih, saat, telefon, açık / kapalı bilgisi. «Notlarımda çelişki var mı», «hangisi doğru», «notlarımı toparla» işlerinde kullan.
tetik: \bnot\w*.{0,40}\b(çeliş|tutmuyor|tutarsız|uyuşmu|farklı yaz|toparla|birleştir|karşılaştır)|\b(çelişki|çelişen|tutarsız)\w*.{0,40}\bnot
oncelik: 45
---
# Çelişen notlar

1. `bilgin_celiski_bul` (konu boşsa bütün notlar). Kural kesindir; sayı, tarih, saat, telefon, var / yok, açık / kapalı çelişkisini bulur.
2. Anlam çelişkisini (sayısız: «Ahmet teslimatı yapacak» / «teslimatı Mehmet üstlendi») araç görmez: `bilgin_notlarda_ara` ile konunun notlarını aç, kendin karşılaştır ve «benim yorumum» diye ayır.
3. Her çelişki için: iki cümle birebir, hangi not, hangi tarih. Yenisi genelde geçerlidir ama **karar kullanıcının**; notu kendin değiştirme.
4. Yeni not yazmadan önce `metin` ile denetle: eskisiyle çelişiyorsa önce söyle.

Cevap: kısa liste, en önemlisi (para, tarih, borç) üstte. Çelişki yoksa kaç nota bakıldığını yaz.
