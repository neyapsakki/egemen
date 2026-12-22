# Kişisel üniversite ve üretim stüdyosu — araştırma özeti

**Tarih:** 22.12.2026 · **Hazırlayan:** Claude (derin araştırma). Tam rapor sohbette durur; burada yalnız karar için gerekenler var.

## Ana sonuç

En güçlü ek, yeni bir model değil; **işi çalıştırıp «geçti / geçmedi» diyen kapılar**. Tek model + alan başına araç + alan başına kapı.

## Alınanlar ve nerede oldukları

| Alan | Araç (sabitlenen sürüm) | Kapı |
|---|---|---|
| Matematik, ders | SymPy 1.14.0, FSRS 6.3.4 | cevap yeniden hesaplanır |
| Bilim | RDKit 2026.9.3, Biopython 1.89, SciPy, Pint | molekül / dizi / birim gerçekten çözülür |
| Ders animasyonu | Manim 0.22.1 | video dosyası oluşur |
| Robotik | MuJoCo 4.2.0 | benzetim koşar |
| Makine | build123d 0.15.0, gmsh 4.15.2, scikit-fem 12.0.2 | katı geçerli mi, sehim formülle karşılaştırılır |
| Elektronik | ngspice 47, SKiDL, KiCad 10 | devre koşar, KiCad 0 = temiz / 5 = hata |
| Gömülü | PlatformIO 6.2.0 | derlenir |
| Oyun | Godot 4.7.2 | başsız açılır, hata satırı aranır |
| Android | Android SDK 36, Gradle | APK derlenir |
| C / C++ | w64devkit | derlenir, çalışır |
| Güvenlik | Semgrep, Bandit | bulgu varsa kalır |

## Alınmayanlar ve nedeni

| Ne | Neden |
|---|---|
| Alan başına ayrı «uzman model» | 24 GB'lık kartta değiştirme süresi; daha iyi olduğuna kanıt yok |
| llama-swap | Tek model kullanıldığı için gereksiz |
| Lean (ispat) | Windows kurulumu doğrulanamadı, kütüphanesi saatlerce derleniyor |
| Renode (donanımsız gömülü deneme) | Deneme komutu doğrulanamadı; derleme kapısı şimdilik yetiyor |
| Wokwi | Bulut hesabı istiyor |
| Kolibri / Kiwix ders kütüphaneleri | 66–168 GB; önce kendi derslerin işe yaradığı görülecek |
| Ghidra | Kendi yazdığımız programlar için gerekmiyor |
| PyBullet, PySpice, atopile | Bakımsız ya da web hizmetine dönmüş |
| iPhone uygulaması | Mac olmadan derlenemez |
| Docker, ROS2, LangGraph, CrewAI | Yasak listesinde; ağır |

## Dikkat

- Ders kaynaklarının çoğu (MIT OCW, TÜBA) ticari olmayan kullanım içindir; kişisel öğrenmeye uygundur.
- Tıp konularında yalnız eğitim ve kaynak gösterme; teşhis ve doz yok.
- Windows 10'un güvenlik desteği 14.10.2025'te bitti; ek program (ESU) olmadan güncelleme gelmez. Asıl bilgisayar için ayrıca konuşulmalı.

## Başlıca kaynaklar

- KiCad komut satırı: https://docs.kicad.org/9.0/en/cli/cli.html
- Manim: https://pypi.org/project/manim/ · RDKit: https://pypi.org/project/rdkit/ · SciPy: https://pypi.org/project/scipy/
- PlatformIO: https://docs.platformio.org/en/latest/core/history.html · ngspice: https://ngspice.sourceforge.io/news.html
- Semgrep (Windows): https://semgrep.dev/resources/whats-new/ · gmsh: https://gmsh.info/
- Yerel kod modelleri: https://hearthscale.com/blog/local-llm-for-coding
