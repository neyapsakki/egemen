---
name: sunuculu-uygulama
description: Kayıtları bilgisayarda duran, birkaç kişinin aynı anda kullanabileceği internet uygulaması (Python + SQLite, tek dosya, ek paket yok): sipariş, randevu, stok, müşteri, görev listesi; sayfası ve /api adresi olan işler. Sunucu, api, kapı numarası, veritabanı geçince kullan.
tetik: \b(internet|web) (uygulama|program)\w*|\bsunuculu\b|\bsunucu (yap|yaz|program)\w*|/api/\w+|\bsqlite\b|\bveri ?taban\w*|\bkapı numara\w*|\b(server|app)\.py\b|\bhttp\.server\b|\bflask\b
oncelik: 54
---
# Sunuculu uygulama: iskeletten başla

İskelet çalışır durumda: ekle, düzelt, sil (iki dokunuş), ara, tamamlandı işareti, toplam, Excel'e aktarma (`/liste.csv`), JSON adresi, telefonda düzgün sayfa, aynı anda 50 kişi. **Sıfırdan yazma.**

1. `<beceri klasörü>/scripts/iskelet.py` dosyasını istenen adla kopyala (`copy` / `cp`).
2. Yalnız en üstteki **AYAR** bölümünü isteğe göre düzenle (`bilgin_satir_duzenle`): `BASLIK`, `YOL` (istenen /api adresi harfi harfine), `ALANLAR` (istenen alan adları harfi harfine), `DURUM`, `SIRALA`, `TOPLA`.
   Örnek — «/api/siparis, {"ad":"Ahmet","adet":5}»: `YOL = "/api/siparis"`, `ALANLAR = [("ad", "Ad", "text", True, None), ("adet", "Adet", "number", True, None)]`, `SIRALA = ""`.
3. Dene: `python -m bilgin_ekip.dene sunucu app.py "GET /" "GET /api/siparisler"` (kendisi açar, istekleri atar, kapatır). Sunucuyu `python app.py` ya da `Start-Process` ile AÇMA: komut geri dönmez. Ekleyip silmeyi de görmek için:
```python
import json, subprocess, sys, time, urllib.request as u
p = subprocess.Popen([sys.executable, "app.py", "8791"]); time.sleep(1.5)
try:
    A = "http://127.0.0.1:8791"
    r = u.Request(A + "/api/siparisler", json.dumps({"musteri": "Deneme", "adet": 5}).encode(), {"Content-Type": "application/json"})
    k = json.load(u.urlopen(r)); print(k); print(json.load(u.urlopen(A + "/api/siparisler"))); print(len(u.urlopen(A).read()))
    u.urlopen(u.Request(A + "/api/siparisler/%d" % k["id"], method="DELETE"))      # deneme kaydı kalmasın
finally:
    p.kill()
```
4. Çift tıklayınca açılsın diye yanına `AC.cmd` koy: `@echo off` / `start "" http://localhost:8080` / `python "%~dp0app.py" 8080`.

İskelette olmayan bir şey isteniyorsa (hesap, ikinci liste) çalışan parçayı bozmadan ekle. Telefondan aynı ev / dükkân ağında açılsın denirse `--ag` ile başlat ve şifresi olmadığını söyle; internete açma.
Cevap: dosyanın adı, nasıl açılacağı (AC.cmd'ye çift tıkla), kayıtların nerede durduğu.
