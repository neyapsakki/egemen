---
name: buyuk-tablo
description: CSV / Excel / JSON verisinde kesin hesap — toplam, ortalama, grup, karşılaştırma, eşleştirme, eksik ve yinelenen bulma. Satış, gider, stok, cari, banka dökümü gibi tablolardan sayı çıkarılacak her işte kullan.
tetik: \.csv\b|\.tsv\b|\.parquet\b|\b(tablo|liste|döküm|ekstre|kayıt)\w*.{0,60}\b(topla|toplam|ortalama|kaç|en çok|en az|grupla|karşılaştır|eşleştir|yinelenen|mükerrer|eksik|hesapla)|\b(topla|ortala|hesapla|karşılaştır|eşleştir)\w*.{0,60}\.(xlsx?|csv)
oncelik: 40
---
# Büyük tabloda kesin hesap

**Kural: sayıyı kafadan toplama, örnek satırlara bakıp tahmin etme.** Her sayı `bilgin_tablo_hesapla` sorgusundan çıkar.

1. Önce sorgusuz çağır: `dosyalar: [...]`. Tablo adları, sütun türleri, örnek satır ve **uyarılar** gelir. Uyarıyı okumadan sorguya geçme.
2. Uyarı varsa sonucu etkileyip etkilemediğini sorguyla ölç: sayıya dönmeyen hücreler (`WHERE TRY_CAST(replace(x, ',', '.') AS DECIMAL(18,2)) IS NULL`), birebir yinelenen satır, belirsiz bin / ondalık ayırıcı.
3. DuckDB SQL yaz. İşe yarayanlar: `GROUP BY ALL`, `date_trunc('month', tarih)`, `sum(x) FILTER (WHERE …)`, `QUALIFY row_number() OVER (…) = 1`, `a LEFT JOIN b … WHERE b.x IS NULL` (eksik bulma), `ROLLUP` (ara toplam).
4. **Sağlama yap:** grup toplamlarının toplamı = genel toplam; birleştirmeden önce ve sonra satır sayısı (JOIN çoğaltmış olabilir). Tutmuyorsa sonucu verme.
5. Sonuç 200 satırı aşıyorsa `kaydet: sonuc.xlsx`. Biçimli rapor istenirse `excel-usta`.

Cevapta: sonuç, kaç satırdan hesaplandığı, dışarıda bırakılan satırlar ve nedeni. Para iki ondalık, bin ayırıcı nokta (12.345,67 TL).
