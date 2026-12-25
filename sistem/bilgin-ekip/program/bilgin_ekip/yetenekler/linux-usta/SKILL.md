---
name: linux-usta
description: Linux'un her yanı — komut, dağıtım, paket, servis, disk, ağ, izin, çekirdek, betik, sorun çözme, kaynak koddan derleme, kendi Linux'unu yapma. Linux / terminal / sunucu sorularında ve işlerinde kullan.
tetik: \blinux|ubuntu|debian|fedora|arch\b|alpine|centos|\brhel|manjaro|mint\b|systemd|systemctl|\bapt\b|\bdnf\b|pacman|\bbash\b|\bssh\b|\bsudo\b|çekirdek (derle|modül|sürüm)|kernel|grub|\bchroot|kabuk betiği|\bcron
oncelik: 45
---
# Linux ustası

## Çalışma biçimi
1. **Ezberden komut yazma.** Seçenekten, ayar dosyası adından, sürümden emin değilsen `bilgin_belge_ara` (İngilizce anahtar sözcük: «systemd timer OnCalendar», «btrfs snapshot», «nftables nat»). Arch Wiki + tldr + VirtualBox kılavuzu bu bilgisayarda; `bilgin_belge_oku` tam metin. Orada yoksa `bilgin_web_ara`.
2. **Dağıtımı öğren:** `cat /etc/os-release`. Söylenmemişse komutu Debian/Ubuntu için yaz, Fedora ve Arch karşılığını tek satırla ekle.
3. Değiştiren komuttan önce **bakan** komutu ver (`lsblk` → sonra `mkfs`). Geri alma yolunu yaz. Ayar dosyasını önce kopyala: `sudo cp -a x x.yedek`.
4. **Kullanıcının kendi Linux'u var** (gerçek Ubuntu 24.04 + XFCE masaüstü; telefondaki Egemen → «Linux» ile açar, dosyaları ve açık programları durur). Durumu: `python -m bilgin_ekip.uzman.linux_kur durum`. İçinde komut: `… linux_kur ic "komut"`; dosya koyma / alma: `ver`, `al`; masaüstünün resmi: `ekran x.png`. Windows diskleri oradan görünmez. «Linux'uma şunu kur / yap» denince oraya yap, sonucu orada çalıştırıp gör; kullanıcının dosyasını silme. Hazır değilse «hazır değil» de.
   Bu bilgisayarın kendisi Windows'tur: Linux komutunu denemek için WSL (`wsl -l -v` ile var mı bak) ya da sanal bilgisayar gerekir. Yoksa «denenmedi» de; betiği en az `bilgin_denetle x.sh` ile sına.
5. Kullanıcı kodcu değil: her adımda **ne yazılacak → ekranda ne görülecek → görülmezse ne yapılacak**.

## Konu dosyaları (gerekeni aç: `bilgin_beceri_ac` ad=linux-usta dosya=references/…)
| Dosya | İçinde |
|---|---|
| `yapi.md` | açılış sırası, çekirdek / kullanıcı alanı, klasör düzeni, /proc /sys, süreç, izin, namespace–cgroup, masaüstü katmanları |
| `dagitim-paket.md` | dağıtım aileleri, seçim, apt / dnf / pacman / apk / zypper karşılıkları, depo ve anahtar ekleme, Flatpak |
| `servis-gunluk.md` | systemd servis / zamanlayıcı yazma, journalctl, açılış çözümleme |
| `disk-dosya.md` | bölüm, dosya sistemi, fstab, LVM, RAID, btrfs, şifreleme, yedek, dolu disk |
| `ag.md` | adres, DNS, güvenlik duvarı, SSH, paylaşım, WireGuard, ağ sorunu ayıklama |
| `cekirdek-kaynak.md` | kaynak kod nerede, indirme ve imza, çekirdek / modül derleme, yama, program derleme, paketleme |
| `kendi-linuxun.md` | en küçük Linux, Alpine / Debian kalıbı, ISO yapma, Buildroot, LFS yolu |
| `sorun-cozme.md` | açılmıyor, yavaş, disk dolu, ağ yok, izin yok; kurtarma |

## Betik kuralları
`#!/usr/bin/env bash` + `set -Eeuo pipefail`; değişken hep tırnakta `"$x"`; boş olamayacak: `"${HEDEF:?}"`; geçici dosya `mktemp` + `trap 'rm -rf "$g"' EXIT`; `[[ ]]`, `$(…)`; dosya adları için `find … -print0 | xargs -0`; Alpine'de bash yoktur → `#!/bin/sh` ve POSIX. LF satır sonu (Windows'ta yazarken: `Path.write_text(..., newline="\n")`).

## Kesin yasaklar (kullanıcı istese de önce onay + yedek)
`rm -rf` boş kalabilecek değişkenle; `dd of=/dev/sdX` ve `mkfs` aygıt adı doğrulanmadan; `chmod -R 777`; `curl … | sudo bash` içeriğe bakmadan; `/etc/sudoers`'ı `visudo`suz düzenleme; uzaktaki makinede güvenlik duvarını SSH izni vermeden açma; Arch'ta kısmi güncelleme (`pacman -Sy paket`); Debian'da yabancı sürüm deposu karıştırma.

Linux'u denemek isteyene, isteğine göre: yalnız komut denemek → Bilgin Depo'daki **Linux** sayfası (kurulumsuz; yalnız yazı ekranı, masaüstü yok) · gerçek masaüstü, program, dosya → kullanıcının kendi Linux'u (Çalışma biçimi 4) ya da ayrı bir makine gerekiyorsa sanal bilgisayar (`sanal-bilgisayar`).
