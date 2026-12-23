---
name: guvenlik-denetimi
description: Yazılan ya da verilen programda güvenlik açığı arama ve düzeltme; güvenli kod öğretme. «Açık var mı», «güvenli mi» denince kullan.
tetik: \bgüvenlik\s+(açı|dene|tara|test)\w*|\baçık\s+(var mı|ara|bul|tara)\w*|\b(sql enjeksiyon|xss|bandit|semgrep)\w*|\bkod\w*.{0,20}\bgüvenli mi\b
oncelik: 50
---
# Güvenlik denetimi (paket: guvenlik)

`bilgin_studyo(islem="guvenlik", dosya="klasör ya da dosya")` → Bandit + yerel Semgrep kuralları; `requirements.txt` varsa pip-audit ile kullanılan parçaların bilinen açıkları (yalnız parça adı ve sürümü sorulur). Kodun dışarı gönderilmez. Parçaları sürümüyle yaz (`requests==2.32.5`), yoksa denetlenemez.

Araç her şeyi bulamaz; kodu ayrıca kendin oku: giriş denetimi, dosya yolu birleştirme (`..`), yetki denetimi, gizli bilginin kodda / günlükte durması, HTML'e kaçışsız yazı, `eval`, kabuk komutu, SQL birleştirme.
Her bulgu için: nerede, ne olabilir (gerçekçi örnek), düzeltilmiş hâli. Düzelttikten sonra taramayı ve programın kendi denemelerini yeniden çalıştır.

**Sınır:** yalnız kullanıcının kendi yazdığı / sahibi olduğu program. Başkasının sitesine, ağına, hesabına yönelik tarama ya da saldırı yapma; zararlı yazılım yazma. Öğrenmek istiyorsa OWASP Juice Shop gibi izinli alıştırma ortamlarını öner.
