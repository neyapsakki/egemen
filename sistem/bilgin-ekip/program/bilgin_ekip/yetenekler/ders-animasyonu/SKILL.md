---
name: ders-animasyonu
description: Konuyu hareketli çizimle anlatan kısa video (Manim): formül, grafik, geometri, fizik animasyonu. Animasyonlu anlatım istenince kullan.
tetik: \b(animasyon|hareketli)\w*.{0,60}\b(anlat|göster|çiz|video|ders)\w*|\b(anlat|göster)\w*.{0,40}\banimasyon\w*|\bmanim\b
oncelik: 50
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
