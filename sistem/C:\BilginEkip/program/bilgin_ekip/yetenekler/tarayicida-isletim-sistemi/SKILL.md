---
name: tarayicida-isletim-sistemi
description: Tarayıcının içinde GERÇEK Linux (ya da DOS / küçük işletim sistemi) çalıştırma, kendi Linux kalıbını yapma; ayrıca tarayıcıda masaüstü görünümlü (pencereli) uygulama.
tetik: (tarayıcı|html|web|sayfa).{0,50}(linux|işletim sistemi|\bdos\b|sanal|emülatör|terminal)|(linux|işletim sistemi|\bdos\b).{0,50}(tarayıcı|html|web sayfa)|\bv86\b|webvm|web masaüstü
oncelik: 70
---
# Tarayıcıda işletim sistemi

Önce hangisi istendiğini ayır ve söyle:
- **Gerçek işletim sistemi** (komut yazılan, çekirdeği olan Linux): v86 = tarayıcıda çalışan x86 bilgisayar. → A
- **Linux gibi komut satırı** (kendi yazılan ls, cd, cat…; çekirdek yok, internetsiz, tek dosya): → D
- **Masaüstü görünümü** (pencereler, simgeler, not defteri; altında gerçek sistem yok): → B
- Hız / masaüstü Linux / uzun iş isteniyorsa tarayıcı doğru yer değildir → `sanal-bilgisayar` becerisi.

Kullanıcının Bilgin Depo'sunda hazır bir **Linux** sayfası zaten var (telefondan da açılır). Yalnız denemek istiyorsa ona yönlendir.

## A. Gerçek Linux
Hazır, denenmiş üretici (yönetici izni, Docker, Linux gerektirmez; resmî Alpine depolarından indirir, her paketin özetini denetler):
```
python -m bilgin_ekip.uzman.tarayici_linux HEDEF --takim sade            (14 MB: bash nano htop strace tmux e2fsprogs…)
python -m bilgin_ekip.uzman.tarayici_linux HEDEF --takim tam --paket nodejs,rust-analyzer    (50 MB: + python3 git vim tcc sqlite man…)
```
HEDEF'te `linux.html` + `libv86.js` + `v86.wasm` + çekirdek + kök dosya sistemi oluşur. Sayfa `file://` ile AÇILMAZ (wasm); yanına `baslat.cmd` koy:
```
@echo off
chcp 65001 >nul
start "" http://127.0.0.1:8860/linux.html
python -m http.server 8860 --bind 127.0.0.1
```
Kendi komutunu / dosyanı kalıba koymak: `--dosya usr/local/bin/ad=ad.sh` (birden çok verilebilir; `bin` altındakiler çalıştırılabilir olur). Betik `#!/bin/sh` ile başlasın, satır sonları LF olsun.

Bilmen gerekenler (sınandı):
- 32 bit (i686) makinedir: yalnız x86 paketleri çalışır, 64 bit program çalışmaz. Bellek 256–640 MB ver. İşlem hızı gerçek bilgisayarın yaklaşık 1/20–1/50'si; masaüstü (GNOME) uygun değil.
- Çekirdek satırı: `tsc=reliable mitigations=off random.trust_cpu=on console=ttyS0`. Uçbirim seri kapıdır: `serial0-output-byte` olayı + `serial_send_bytes(0, …)`; ekranda xterm.js.
- İlk açılış 20–60 sn. `save_state()` → gzip → IndexedDB; sonraki açılış `initial_state` ile 1–2 sn. Kalıp değişince eski kayıt geçersiz sayılmalı (damga).
- Dosya alışverişi: `filesystem: {}` + konukta `mount -t 9p -o trans=virtio,version=9p2000.L host9p /mnt/paylas`; sayfada `create_file / read_file / fs9p.read_dir("/")`.
- İnternet kapalıdır (tarayıcı ham ağ açamaz); `apk add` çalışmaz, paket kalıba baştan konur. Ağ istenirse bir aktarıcı sunucu (wisp) gerekir: güvenlik ve kurulum bedelini söyle, sormadan kurma.
- Başka kalıplar: disk imajı `hda`, disket `fda`, CD `cdrom` (`{url, async:true, size}`). DOS / FreeDOS, KolibriOS, ReactOS, Windows 98 yeteneğindedir; Windows için kullanıcının KENDİ lisanslı imajı gerekir, internetten imaj arama.

Sına (kendi deneme betiğini YAZMA, bu hazır ve denenmiş): `python -m bilgin_ekip.uzman.html denetle HEDEF/linux.html` — internet kapalıyken Linux'u açar, komut yazar, cevabını görür, `…-calisiyor.png` resmini bırakır (yaklaşık yarım dakika). «✔» çıktıysa iş bitmiştir; yeniden deneme.
Kendin bakacaksan: `serial0-output-byte` olayı her seferinde TEK bayt (sayı) verir, dizi değil; `bilgin_tarayici` ile `yaz` (alan=terminal) uçbirime yazar.

## B. Masaüstü görünümlü uygulama
`tarayici-programi` kurallarıyla tek HTML. Pencere: `position:absolute`, sürükleme `pointerdown/move/up` + `setPointerCapture`, öne alma z sayacı, telefonda pencere tam ekran. Dosyalar IndexedDB'de `{yol, tur, icerik}`. Uygulamalar ayrı işlev: Not Defteri, Dosyalar, Hesap, Ayarlar. Kapanınca yer / boy kaydedilir. Gerçek uçbirim istenirse A'daki Linux `<iframe>` ile pencereye konur.

## C. Sıfırdan küçük işletim sistemi yazma
Öğrenme işi: NASM ile 512 baytlık açılış kesimi (`org 0x7c00`, son iki bayt `0x55AA`), sonra korumalı kip + C çekirdeği. v86'da `fda` olarak dene. Her adımda çalışan imaj teslim et; `bilgin_belge_ara` ve osdev kaynaklarına bak.

## D. Linux gibi komut satırı (tek HTML)
Denenmiş, çalışan örnek: `scripts/komut-satiri.html` (6 KB; ls -l, cd, pwd, mkdir -p, touch, cat, echo > >>, cp, mv, rm -r, grep -i, |, help, clear, yukarı ok, kayıt). **Baştan yazma: kopyala, isteneni ekle, dene.** Dosya düzeni iç içe ağaç değil düz sözlüktür: `{"/": null, "/firin": null, "/firin/a.txt": "metin"}` (null = klasör); yeni komut `K` nesnesine bir satır eklenerek konur.
`python -m bilgin_ekip.uzman.html dene terminal.html "yaz=mkdir firin" "tus=Enter" "yaz=cd firin" "tus=Enter" "yaz=echo ekmek15 > a.txt" "tus=Enter" "yenile" "yaz=cat firin/a.txt" "tus=Enter" "gor=ekmek15"`
