---
name: kendini-iyilestirme
description: Bilgin Ekip'in kendi aracını ya da becerisini iyileştirmesi: yavaş, hatalı, eksik bir parçayı atölyede düzeltip denemesiyle kurma. «Kendini iyileştir», «becerini geliştir», «bu işi neden yapamadın, öğren» denince kullan.
tetik: \b(kendini|kendi\s+(araç|beceri|program)\w*)\s+(iyileştir|geliştir|optimize|düzelt|eğit)\w*|\bbeceri\w*\s+(ekle|geliştir|iyileştir|yaz)\w*|\bbu(nu)?\s+(işi\s+)?öğren\b
oncelik: 75
---
# Kendini iyileştirme

Amaç: bir sonraki aynı iş daha hızlı ve doğru yapılsın. **Bir seferde bir şey**; küçük değişiklik, gerçek deneme.

1. **Nedeni bul.** İş kaydına bak: `isler/NO/kayit.json` (hangi araç hata verdi, hangi adım yinelendi). Tahminle değil, hatayı kendin üreterek bul.
2. **Yerini seç.**
   - Bilmediğin için uzadıysa → beceri: `yetenekler/AD/SKILL.md` (kural, kısa örnek, denenmiş komut; en çok 60 satır ekle).
   - Aracın kendisi yanlışsa → araç: `uzman/DOSYA.py`.
3. **Kopyasını al:** `python -m bilgin_ekip.iyilestir al uzman/studyo.py` → verdiği kopyayı düzelt. Çalışan programı doğrudan değiştirme.
4. **Deneme yaz** (`deneme.py`, 5-20 satır): düzelttiğin sorunu gösterir. Eski programda KALIR, yenisinde GEÇER.
   ```python
   from bilgin_ekip.uzman import studyo
   from pathlib import Path; import tempfile
   d = Path(tempfile.mkdtemp()); (d / "src").mkdir(); (d / "platformio.ini").write_text("[env:uno]\n"); (d / "src/main.cpp").write_text("")
   gor = []; studyo.py = lambda p: Path("yok"); assert "gomulu" in studyo.denetle(d / "src/main.cpp")[1]
   ```
5. **Dene ve bırak:** `python -m bilgin_ekip.iyilestir dene uzman/studyo.py deneme.py "main.cpp projesini kendisi buluyor"`. «✔» gelirse iş bitince kendiliğinden kurulur. «✘» gelirse yazan nedeni düzelt; iki kez olmadıysa vazgeç, öneri yaz.

Var olan işlev adını silme, zorunlu değişken ekleme. İş denetleyen ve güvenliği sağlayan dosyalar buradan değişmez; fikrini yaz: `python -m bilgin_ekip.iyilestir oneri "…"`.
Yaptıkların: `python -m bilgin_ekip.iyilestir liste`.

Cevapta: neyi neden değiştirdin, önce ne oluyordu, şimdi ne oluyor (sade Türkçe, 3-4 cümle).
