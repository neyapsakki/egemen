# Yabancı ad listesi

Telefondaki mikrofonun yabancı adları okunuşundan tanıması için iki dosya buradan üretilir:
`egemen-adlar.txt` (ad ve okunuşları) ve `egemen-sozluk.bin` (Türkçe sözcük süzgeci).

- `adlar.txt`: her satırda ad, dikey çizgi, virgülle ayrılmış okunuşlar. Yeni ad buraya eklenir.
- `adkur.py`: Türkçe sözle çakışan okunuşları ayıklar, cümle listesinde kaç yerin değiştiğini yazar.
- `paket.py`: uygulamaya giden dosyaları yazar.

Kaynaklar: Türkçe sözcük sıklıkları `wordfreq` (Robyn Speer, CC BY-SA 4.0), Türkçe kökler Zemberek NLP (Apache 2.0),
deneme cümleleri Universal Dependencies Türkçe ağaçları (depoya konmadı).
