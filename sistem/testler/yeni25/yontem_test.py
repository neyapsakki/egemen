"""Ekip 2.5.8: öğrenilmiş yöntem işi KISALTMALI. Metinler 24.12.2026'da bilgisayardaki gerçek yöntemlerden."""
import json, os, sys, tempfile
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import basari as B, ayar
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900])
HTML = """# Tek dosya HTML sayfa kurulumu

**Ne zaman:** Bir işletme için tek dosyalık index.html yapılıp telefonda da düzgün göründüğünün doğrulanması gereken işlerde.

## Adımlar
1. <iş klasörü>\\index.html dosyasını yaz: viewport meta, başlık, bölümler, 44px dokunma hedefi.
2. bilgin_denetle ile <çıktı dosyası>nı denetle; SORUN YOK gelmeden geçme.
3. python -m http.server 8123 --directory <iş klasörü> komutunu Start-Process ile arka planda başlat, Start-Sleep 2, sonra Invoke-WebRequest ile StatusCode 200 doğrula.
4. bilgin_tarayici ile http://localhost:8123/index.html aç (file:/// değil), masaüstü ve dar genişlikte iki kez incele.
5. bilgin_resme_bak ile ekran görüntüsünü aç; taşma, bozuk tablo, okunmayan yazı olup olmadığını kontrol et.
6. Sunucuyu Get-Process python | Stop-Process -Force ile kapat, ekran görüntüsü ve geçici dosyaları sil.
7. <doğrulama betiği>.py yaz: M1 başlık, M2 tablo.

## Bu işte çalışmış komutlar
```
python dogrula.py ALL
```

## Dikkat
- Sunucu art arda aynı portta ikinci kez başlatılmaz; iş sonunda Stop-Process ile kapat, açık python süreci bırakma.
- Telefon numarası tel: bağlantısı olmalı.
"""
s = B.sadele(HTML)
d("zararlı ve uzatan adımlar çıkar, işe yarayan kalır", "Stop-Process" not in s and "http.server" not in s and "localhost" not in s and "M1" not in s and "dogrula.py" not in s and "```" not in s and s.count("\n1. ") == 1 and "2. bilgin_denetle" in s and "3. bilgin_resme_bak" in s and "tel: bağlantısı" in s, s)
d("yalnız uzatmadan ibaret yöntem kullanılmaz", B.sadele("# x\n\n## Adımlar\n1. dogrula.py yaz ve çalıştır\n2. alfabe kontrolü yap\n3. dosyayı yaz\n") == "")
def koy(ad, govde, istek):
    (ayar.BECERILER / ad).mkdir(parents=True); (ayar.BECERILER / ad / "SKILL.md").write_text("---\nname: %s\ndescription: x\n---\n\n%s" % (ad, govde), encoding="utf-8"); v = B._vt()
    v.execute("INSERT INTO beceri (ad, baslik, imza, tur, durum, olusma, son) VALUES (?, ?, ?, 'otomatik', 'aday', 1, 1)", (ad, ad, json.dumps(B.imza(istek)))); v.commit(); v.close()
koy("basari-sayfa", HTML, "işletme için index.html sayfa yap telefon saatler çeşit listesi"); x = B.bul("işletme için index.html sayfa yap telefon saatler çeşit listesi", "otomatik")
d("bilgisayardaki ESKİ yöntem de süzülerek verilir", x and "Stop-Process" not in x[1] and "aynen izle" not in B.istem_parcasi(x) and "bilgin_denetle" in x[1], x)
koy("basari-bos", "# x\n\n## Adımlar\n1. dogrula.py yaz\n2. alfabe kontrolü\n", "kaynaklı özet araştırma rapor enerji konusu"); d("işe yaramaz yöntem emekli edilir, iş onsuz sürer", B.bul("kaynaklı özet araştırma rapor enerji konusu", "otomatik") is None and not (ayar.BECERILER / "basari-bos").exists())
j = {"ad": "Sunucu kur", "ne_zaman": "tek dosyalık internet uygulaması yazılacak işlerde", "adimlar": ["server.py dosyasını standart kitaplıkla yaz", "python -m bilgin_ekip.dene sunucu server.py komutuyla dene", "taskkill /IM python.exe /F ile kapat", "her maddeyi M1 OK diye yazdır"], "komutlar": [], "dogrulama": "dogrula.py", "dikkat": []}
y = B.yaz(j, {"id": 5, "metin": "küçük internet uygulaması yaz"}, []); t = (ayar.BECERILER / y[0] / "SKILL.md").read_text(encoding="utf-8") if y else ""; d("yeni yöntem de süzülerek yazılır", y and "taskkill" not in t and "M1" not in t and "dene sunucu" in t, t)
k = {"gecti": True, "test_var": True, "gecen": 2}; ad = [{"hata": False}] * 4
d("dolambaçlı iş örnek alınmaz", B.deger_mi({"adimlar": ad, "denemeler": [1, 2]}, k) and not B.deger_mi({"adimlar": ad, "denemeler": [1, 2, 3, 4]}, k))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
