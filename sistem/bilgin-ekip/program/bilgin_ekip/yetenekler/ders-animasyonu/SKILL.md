---
name: ders-animasyonu
description: Konuyu hareketli çizimle anlatan kısa video (Manim): formül, denklem, grafik, geometri. Doğa, canlı, makine, ürün sahnesi için «sinematik».
tetik: \bmanim\b|\b(formül|denklem|geometri|matematik|türev|integral|üçgen|grafi[kğ]|pisagor|teorem|kesir|vektör)\w*.{0,80}\b(animasyon|hareketli|video)|\b(animasyon|hareketli|video)\w*.{0,80}\b(formül|denklem|geometri|matematik|türev|integral|üçgen|grafi[kğ]|pisagor|teorem|kesir)
oncelik: 65
---
# Ders animasyonu (Manim)

1. `sahne.py` yaz: `from manim import *`, tek `class Ders(Scene)`. Yazı için `Text("…", font="Segoe UI")` kullan; **`MathTex` / `Tex` KULLANMA** (LaTeX kurulu değil). Formülü düz yazıyla yaz: «x² + 2x».
2. Çalıştır: komutla `python -m bilgin_ekip.uzman.studyo calistir animasyon cek.py`; `cek.py` şu olsun:
```python
import subprocess, sys
r = subprocess.run([sys.executable, "-m", "manim", "render", "-qm", "--media_dir", "m", "sahne.py", "Ders"], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-2500:]); sys.exit(r.returncode)
```
3. Çıkan `m/videos/sahne/720p30/Ders.mp4` dosyasını çalışma klasörüne `ders.mp4` diye kopyala, `bilgin_video_isle(islem="bilgi")` ile süresini, iki üç yerinden `kare` alıp `bilgin_resme_bak` ile yazı taşması olup olmadığını denetle.

Bir sahnede en çok bir fikir. Her adımdan sonra `self.wait(1.5)`. Yazılar ekranın %85'inden geniş olmasın (`.scale_to_fit_width(12)`). Sayılar hesaptan gelsin («bilim-hesabi» becerisi).
