---
name: oyun-yapma
description: 2 ya da 3 boyutlu oyun yapma (Godot 4): platform, bulmaca, yarış, eğitim oyunu. Oyun istenince kullan; tek sayfalık basit oyun için tarayici-programi daha uygundur.
tetik: \boyun\w*.{0,30}\b(yap|geliştir|kodla|tasarla|oluştur|yaz)\w*|\bgodot\b
oncelik: 48
---
# Oyun (paket: oyun · Godot 4.7)

Basit, tek ekranlık oyunu tarayıcı programı olarak yap (telefonda hemen açılır). Sahne, fizik, 3 boyut ya da çok bölüm varsa Godot.

En küçük proje: `project.godot` (config_version=5, `run/main_scene="res://ana.tscn"`, `config/features=PackedStringArray("4.7")`, `renderer/rendering_method="gl_compatibility"`), `ana.tscn`, `*.gd`.
- GDScript 4 yaz: `@export`, `@onready`, `func _physics_process(delta: float) -> void`, sinyal `dugme.pressed.connect(_basildi)`. Girinti SEKME.
- Türleri yaz (`var can: int = 3`); hata erken çıkar. Resim yoksa `Polygon2D`, `ColorRect`, `draw_*` ile çiz; olmayan dosyaya başvurma.
- Klavye ve dokunma birlikte çalışsın. Türkçe yazı, puan, yeniden başlat, bitiş ekranı olsun.

Her değişiklikten sonra `bilgin_studyo(islem="denetle", dosya="project.godot")`: projeyi açar, 180 kare çalıştırır, betik hatasını yakalar. Kuralları sınayan betikleri `testler/` klasörüne koy; aynı denetim onları da koşar, biri kalırsa oyun geçmez:
```gdscript
extends SceneTree
func _init() -> void:
	var hata := 0
	if load("res://kurallar.gd").puan_ekle(2, 3) != 5: hata += 1
	quit(hata)
```
Kuralı (puan, can, çarpışma sonucu) ekrandan ayrı, `static func` olarak yaz ki sınanabilsin.
Cevapta: nasıl oynanır, neler sınandı, nasıl açılır.
