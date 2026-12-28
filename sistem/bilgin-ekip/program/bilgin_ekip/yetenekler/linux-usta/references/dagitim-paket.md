# Dağıtımlar ve paketler

## Aileler
- **Debian** (kararlı, `apt/.deb`) → Ubuntu (LTS 2 yılda bir, 5 yıl destek), Mint, Pop!_OS, Raspberry Pi OS
- **Red Hat** (`dnf/.rpm`) → Fedora (6 ayda bir, yeni), RHEL → Rocky / Alma (10 yıl)
- **Arch** (`pacman`, sürekli güncellenen) → EndeavourOS, Manjaro, SteamOS
- **openSUSE** (`zypper`): Tumbleweed sürekli, Leap kararlı
- **Alpine** (`apk`, musl + busybox, çok küçük; konteyner) · **Void** (`xbps`, runit) · **Gentoo** (`emerge`, kaynaktan) · **NixOS** (sistem tek ayar dosyasından kurulur, geri alınır) · **Slackware**

Seçim: ilk masaüstü → Linux Mint ya da Ubuntu LTS / Fedora · sunucu → Debian ya da Ubuntu Server · Linux'u öğrenme → Arch (elle kurulum) sonra Gentoo / LFS · eski / zayıf bilgisayar → Mint XFCE, Debian + XFCE/LXQt · kapsayıcı → Alpine, Debian slim · oyun → Fedora türevi (Bazzite), CachyOS. Güncel sürümü `python -m bilgin_ekip.uzman.iso bul debian` gösterir (ezberden sürüm yazma).

## Karşılıklar
| İş | apt | dnf | pacman | apk |
|---|---|---|---|---|
| Listeyi yenile + güncelle | `apt update && apt upgrade` | `dnf upgrade` | `pacman -Syu` | `apk update && apk upgrade` |
| Kur | `apt install X` | `dnf install X` | `pacman -S X` | `apk add X` |
| Kaldır (ayarla birlikte) | `apt purge X` | `dnf remove X` | `pacman -Rns X` | `apk del X` |
| Ara | `apt search X` | `dnf search X` | `pacman -Ss X` | `apk search X` |
| Bilgi | `apt show X` | `dnf info X` | `pacman -Si X` | `apk info -a X` |
| Dosya hangi pakette | `dpkg -S /yol` · `apt-file search ad` | `dnf provides ad` | `pacman -Qo /yol` · `pacman -F ad` | `apk info -W /yol` |
| Paketin dosyaları | `dpkg -L X` | `rpm -ql X` | `pacman -Ql X` | `apk info -L X` |
| Gereksizleri at | `apt autoremove` | `dnf autoremove` | `pacman -Qdtq \| pacman -Rns -` | — |
| Sürümü tut | `apt-mark hold X` | `dnf versionlock add X` | `IgnorePkg` | `apk add X=1.2` |
| Yerel dosya | `apt install ./x.deb` | `dnf install ./x.rpm` | `pacman -U x.pkg.tar.zst` | `apk add --allow-untrusted x.apk` |

## Yabancı depo (Debian / Ubuntu, güncel yöntem — `apt-key` kaldırıldı)
```
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://ORNEK/anahtar.asc | sudo tee /etc/apt/keyrings/ornek.asc >/dev/null
printf 'Types: deb\nURIs: https://ORNEK/apt\nSuites: stable\nComponents: main\nSigned-By: /etc/apt/keyrings/ornek.asc\n' | sudo tee /etc/apt/sources.list.d/ornek.sources
sudo apt update
```
Ayarlar: `/etc/apt/sources.list.d/*.sources`, `/etc/yum.repos.d/*.repo`, `/etc/pacman.conf`, `/etc/apk/repositories`.

## Dağıtımdan bağımsız
**Flatpak** (Flathub): `flatpak install flathub org.gimp.GIMP` · **Snap** (Ubuntu) · **AppImage** (`chmod +x`, çalıştır) · **AUR** (Arch; kullanıcı tarifleri: PKGBUILD'i OKU, `makepkg -si`) · **distrobox** (başka dağıtımı kapsayıcıda, masaüstüyle bütün) · Python programı: `pipx install X` (sistem pip'ini bozma; «externally-managed-environment» hatasında `python3 -m venv`).

## Bozulursa
apt: `sudo dpkg --configure -a && sudo apt -f install`. dnf: `dnf history` → `dnf history undo N`. pacman: önbellekten eski sürüm `pacman -U /var/cache/pacman/pkg/…`; imza hatası: `pacman -Sy archlinux-keyring && pacman -Su`. Alpine: `apk fix`.
