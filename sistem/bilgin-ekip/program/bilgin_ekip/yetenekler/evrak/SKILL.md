---
name: evrak
description: Word, PDF, PowerPoint sunumu, dilekçe, rapor, duvara fiyat listesi, etiket sayfası, işaret çizelgesi, sütun grafiği resmi ve karekod — hepsi hazır tek çağrı. Basılacak ya da gönderilecek bir belge istenince kullan.
tetik: \b(word|docx|pdf|powerpoint|pptx|sunum|slayt|dilekçe|tutanak|karekod|qr|kare kod)\w*|\b(rapor|belge|yazı)\w*.{0,30}\b(hazırla|yaz|yap|çıkar)\w*|\b(fiyat|ürün) (liste|etiket)\w*|\betiket\w*.{0,30}\b(yap|bas|sayfa)\w*|\bçizelge\w*|\b(çubuk|sütun|çizgi) grafi\w*|\bgrafi\w*.{0,30}\b(resim|resmi|png|çiz|yap)\w*
oncelik: 47
ek: evet
---
# Evrak: tek betik, tek çalıştırma

`python-docx`, `reportlab`, `python-pptx` ile sıfırdan yazma; Türkçe harf, taşma ve görünüm burada çözülü. `yap.py` yaz, bir kez çalıştır:
```python
from bilgin_ekip.uzman import evrak
print(evrak.belge("rapor.docx", "Üç aylık satış raporu", [          # .pdf yazarsan PDF olur
    "Giriş cümlesi, **kalın** yazılabilir.",
    "# Aylık satış",
    {"tablo": [["Ay", "Ekmek", "Artış"], ["Ekim", 12400, ""], ["Kasım", 13100, "%5,6"]], "toplam": False},
    {"grafik": {"etiket": ["Ekim", "Kasım"], "deger": [12400, 13100], "baslik": "Satış"}},
    "- madde bir\n- madde iki"], alt="Ekim – Kasım", tek_sayfa=False))
```
| İstek | Çağrı |
|---|---|
| Dilekçe | `belge("dilekce.docx", "", [{"orta": "**… BELEDİYE BAŞKANLIĞINA**"}, {"bosluk": 1}, "metin", "Gereğini arz ederim.", {"sag": "tarih"}, {"imza": "Ad Soyad\nİmza"}, "Adres: …"])` |
| Sunum | `sunum("s.pptx", "Başlık", [{"baslik": "…", "madde": ["…"], "grafik": {…}}, {"baslik": "…", "tablo": [[…]]}, {"baslik": "…", "madde": ["…"], "buyuk": "%12", "not": "konuşma notu"}], alt="…")` — kapak da bir sayfadır: 5 sayfa istenirse listede 4 olur |
| Duvara fiyat listesi | `fiyat_listesi("f.pdf", "Fiyat Listesi", {"Ekmek": 15, "Simit": 20})` |
| Etiket sayfası | `etiket("e.pdf", {"Ekmek": 15, "Simit": 20}, sutun=3, sira=8)` (kesme çizgili, sırayla tekrar eder) |
| İşaret çizelgesi | `cizelge("c.pdf", "Temizlik çizelgesi", ["Tezgâh silindi", …], gunler=31, imza=("Yapan", "Denetleyen"))` |
| Grafik resmi | `grafik("g.png", ["Pzt", …], [420, …], "Haftalık satış")` (en yüksek kendiliğinden renkli; `tur="cizgi"`) |
| Karekod | `karekod("karekod.png", "https://…", "Altındaki yazı")` (yazar, okuyup denetler) |
| Göz atma | `bak("f.pdf")` sayfayı PNG yapar; bir kez `bilgin_resme_bak` ile bak |

- Bilmediğin adı, sayıyı, tarihi uydurma: boş bırak (`....`) ve cevapta söyle.
- Yüzde artış: (yeni − eski) ÷ eski. Betikte hesapla, yazıya hesaplanan sayıyı koy.
- Çağrı dosyayı kendisi açıp denetler; ayrıca denetim betiği yazma. Cevap: dosya adı + içindeki asıl sonuç, iki üç cümle.
