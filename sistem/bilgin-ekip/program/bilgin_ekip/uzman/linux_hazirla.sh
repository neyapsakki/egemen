#!/bin/bash
# Egemen'in Linux'u: masaüstü, Python, pip, Git, terminal, editör. İki kez çalışsa da bozulmaz; kullanıcının dosyalarına dokunmaz.
set -e
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
adim() { echo "ADIM $1 $2"; }
adim 43 "Linux'un internet bağlantısı deneniyor"
ag() { timeout 20 curl -4 -fsS -o /dev/null http://archive.ubuntu.com/ubuntu/dists/noble/InRelease 2>/tmp/ag.txt; }
if ! ag; then      # Windows'un ad çözücüsü Linux'a cevap vermeyebilir (Windows 10, VPN): genel ad çözücü + küçük paket
  grep -q generateResolvConf /etc/wsl.conf || printf '[network]\ngenerateResolvConf=false\n' >> /etc/wsl.conf
  rm -f /etc/resolv.conf; printf 'nameserver 1.1.1.1\nnameserver 8.8.8.8\noptions timeout:3\n' > /etc/resolv.conf
  ag || { ip link set eth0 mtu 1280 2>/dev/null; ag; } || {
    echo "internet yok: $(tail -1 /tmp/ag.txt) · yol: $(ip -4 route 2>/dev/null | head -2 | tr '\n' ' ') · doğrudan: $(timeout 6 bash -c 'exec 3<>/dev/tcp/1.1.1.1/443' 2>/dev/null && echo var || echo yok) · geçit: $(timeout 4 ping -c1 -W2 $(ip -4 route | awk '/default/{print $3}') >/dev/null 2>&1 && echo var || echo yok)"; exit 3; }
fi
A="-o Acquire::ForceIPv4=true -o Acquire::http::Timeout=25 -o Acquire::Retries=3"
adim 45 "Paket listesi alınıyor"
timeout 400 apt-get $A -o APT::Update::Error-Mode=any update -qq
adim 50 "Masaüstü ve programlar iniyor"
apt-get $A install -y -qq --no-install-recommends --download-only xfce4 xfce4-terminal xfce4-taskmanager thunar-archive-plugin mousepad geany ristretto tigervnc-standalone-server tigervnc-common dbus-x11 x11-utils x11-xserver-utils xdotool socat scrot locales \
  language-pack-tr language-pack-gnome-tr adwaita-icon-theme-full fonts-noto-core fonts-dejavu-core fonts-noto-color-emoji python3 python3-pip python3-venv python3-tk idle3 git nano vim-tiny curl wget unzip zip file build-essential sudo htop bash-completion man-db ca-certificates tzdata >/dev/null
adim 70 "Programlar kuruluyor"
apt-get install -y -qq --no-install-recommends xfce4 xfce4-terminal xfce4-taskmanager thunar-archive-plugin mousepad geany ristretto tigervnc-standalone-server tigervnc-common dbus-x11 x11-utils x11-xserver-utils xdotool socat scrot locales \
  language-pack-tr language-pack-gnome-tr adwaita-icon-theme-full fonts-noto-core fonts-dejavu-core fonts-noto-color-emoji python3 python3-pip python3-venv python3-tk idle3 git nano vim-tiny curl wget unzip zip file build-essential sudo htop bash-completion man-db ca-certificates tzdata >/dev/null
adim 88 "Türkçe ve ayarlar yapılıyor"
locale-gen tr_TR.UTF-8 >/dev/null 2>&1; ln -sf /usr/share/zoneinfo/Europe/Istanbul /etc/localtime
id egemen >/dev/null 2>&1 || useradd -m -s /bin/bash -G sudo egemen
echo 'egemen ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/egemen; chmod 440 /etc/sudoers.d/egemen
printf 'LANG=tr_TR.UTF-8\nLC_ALL=tr_TR.UTF-8\n' > /etc/default/locale
printf 'export LANG=tr_TR.UTF-8 LC_ALL=tr_TR.UTF-8\nexport PATH="$HOME/.local/bin:$PATH"\nalias python=python3\n' > /etc/profile.d/egemen.sh
grep -q egemen.sh /home/egemen/.bashrc 2>/dev/null || echo '. /etc/profile.d/egemen.sh' >> /home/egemen/.bashrc
ln -sf /usr/bin/python3 /usr/local/bin/python
H=/home/egemen; X=$H/.config/xfce4/xfconf/xfce-perchannel-xml; mkdir -p $H/.config/pip $X $H/Masaüstü $H/Belgeler
printf '[global]\nbreak-system-packages = true\nuser = true\n' > $H/.config/pip/pip.conf      # «pip install» düz yazılınca çalışsın
printf 'XDG_DESKTOP_DIR="$HOME/Masaüstü"\nXDG_DOCUMENTS_DIR="$HOME/Belgeler"\nXDG_DOWNLOAD_DIR="$HOME/İndirilenler"\n' > $H/.config/user-dirs.dirs; mkdir -p $H/İndirilenler
[ -f $X/xsettings.xml ] || cat > $X/xsettings.xml <<'X'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0"><property name="Net" type="empty"><property name="ThemeName" type="string" value="Adwaita-dark"/><property name="IconThemeName" type="string" value="Adwaita"/></property>
<property name="Gtk" type="empty"><property name="FontName" type="string" value="Noto Sans 11"/><property name="MonospaceFontName" type="string" value="DejaVu Sans Mono 11"/><property name="CursorThemeSize" type="int" value="28"/></property></channel>
X
[ -f $X/xfwm4.xml ] || cat > $X/xfwm4.xml <<'X'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfwm4" version="1.0"><property name="general" type="empty"><property name="use_compositing" type="bool" value="false"/><property name="title_font" type="string" value="Noto Sans Bold 11"/><property name="workspace_count" type="int" value="1"/></property></channel>
X
for p in xfce4-terminal geany thunar; do f=$(ls /usr/share/applications/$p.desktop 2>/dev/null); [ -n "$f" ] && cp -n $f $H/Masaüstü/ && chmod +x $H/Masaüstü/$p.desktop; done
printf '# İlk Python programın: Geany içinde F5 ile çalıştır\nprint("Merhaba Furkan, Linux çalışıyor!")\n' > /tmp/i.py; cp -n /tmp/i.py $H/Belgeler/merhaba.py
cat > /usr/local/bin/egemen-masa <<'M'
#!/bin/bash
# Masaüstünü açar; açıksa dokunmaz (açık programlar durur). Ekran yalnız bu Linux'un içinden, dosya kapısıyla görülür; ağ kapısı açılmaz.
export LANG=tr_TR.UTF-8 LC_ALL=tr_TR.UTF-8 HOME=/home/egemen USER=egemen XDG_RUNTIME_DIR=/tmp/egemen-ekran DISPLAY=:7
mkdir -p $XDG_RUNTIME_DIR; chmod 700 $XDG_RUNTIME_DIR; cd $HOME; exec 9>$XDG_RUNTIME_DIR/kilit; flock -w 30 9
if ! timeout 5 xdpyinfo >/dev/null 2>&1; then
  pkill -u egemen -x Xtigervnc; rm -f /tmp/.X7-lock /tmp/.X11-unix/X7 $XDG_RUNTIME_DIR/ekran
  setsid Xtigervnc :7 -rfbport=-1 -rfbunixpath $XDG_RUNTIME_DIR/ekran -rfbunixmode 0600 -SecurityTypes None -nolisten tcp -geometry 1280x720 -depth 24 -AlwaysShared -AcceptSetDesktopSize -desktop Egemen >$XDG_RUNTIME_DIR/x.log 2>&1 9>&- &
  for i in $(seq 60); do xdpyinfo >/dev/null 2>&1 && break; sleep .25; done
fi
if ! pgrep -u egemen -x xfce4-session >/dev/null; then
  setsid dbus-launch --exit-with-session xfce4-session >$XDG_RUNTIME_DIR/xfce.log 2>&1 9>&- &
  for i in $(seq 80); do pgrep -u egemen -x xfdesktop >/dev/null && break; sleep .25; done
fi
xset s off -dpms 2>/dev/null
[ -S $XDG_RUNTIME_DIR/ekran ] && echo HAZIR
M
chmod 755 /usr/local/bin/egemen-masa; chown -R egemen:egemen $H; apt-get clean
adim 95 "Deneniyor"
