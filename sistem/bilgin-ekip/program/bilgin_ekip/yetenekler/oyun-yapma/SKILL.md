---
name: oyun-yapma
description: Oyun yapma: telefonda ve bilgisayarda açılan tek sayfalık oyun (OYUN iskeleti) ya da Godot 4 ile Windows / Android oyunu. Oyun istenince kullan.
tetik: \boyun\w*.{0,30}\b(yap|geliştir|kodla|tasarla|oluştur|yaz)\w*|\bgodot\b
oncelik: 48
---
# Oyun

**Hangisi?** Tek ekranlık, tek parmak / ok tuşu oyunu (topla, kaç, yakala, vur, zıpla, bilgi yarışması) → aşağıdaki tek sayfalık iskelet; telefonda hemen açılır. «.exe», 3 boyut, çok bölüm, fizik bulmacası → Godot.

## Tek sayfalık oyun
Boş dosyadan başlama; açılış, puan, can, yeniden başlatma, rekor, duraklatma, ses ve dokunma iskelette HAZIR. Sen yalnız kuralı ve çizimi yaz:
1. `python -m bilgin_ekip.uzman.sinema sablon oyun-uzay oyun.js` → bir kez oku, konuyu kendi oyununa çevir (gemi / göktaşı bırakma).
2. `python -m bilgin_ekip.uzman.sinema yap oyun.js` → program oyunu gerçekten oynar (boş durarak, rastgele, senin `bot()`unla), `oyun.html` ve `oyun-kareler.jpg` verir. Resme `bilgin_resme_bak` ile bak: ne olduğu anlaşılıyor mu?
```js
OYUN({ ad: 'Ekmek Avı', anlatim: 'Ekmekleri sepete topla, yanığa dokunma', can: 3, renk: '#ffb347',       // ekran 900 x 1500; ortası 0,0; y aşağı
  kur(r) { return { x: 0, dus: [], sonra: 1 }; },
  adim(S, dt, g, o) { /* g.x parmak, g.basili, g.dokundu, g.yon (-1 0 1 ok tuşu), g.yukari, g.ates · o.puan += 1 · o.canGit() · o.ses('cin') · o.yazi(x, y, '+1') · o.zorluk 1'den yavaşça artar */ },
  bot(S, o) { return { x: S.dus[0] ? S.dus[0].x : 0 }; },       // o anki iyi hamle; denetçi bununla oynar
  arka(c, S, t) {}, ciz(c, S, t) {} });
```
Çizim yardımcıları «sinematik» becerisiyle aynıdır: `Y.arkaplan Y.parilti Y.kure Y.golgeli Y.sac / Y.parcacikAdim / Y.parcacikCiz Y.gurultu Y.gecis Y.yazi`. Rastgele: `S.r()`. Sesler: `cin vurus hisirti tik dusus`.
Güzel oyun: ilk 10 saniye kolay, zorluk `o.zorluk` ile artsın · her kazanışta ses + parıltı + `o.yazi` · çarpınca kısa dokunulmazlık · çarpışma alanı çizimden biraz küçük · titreşim (vibrate) KULLANMA.

## Godot (paket: oyun · Godot 4.7)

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
