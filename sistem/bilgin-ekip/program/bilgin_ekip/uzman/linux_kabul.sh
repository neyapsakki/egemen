# Linux gerçekten kullanılıyor mu? Fare ve klavyeyle, insan gibi dener; her adımın resmini çeker. Çıktı: «OLDU ad» / «OLMADI ad (neden)»
D=~/.kabul; mkdir -p $D; rm -f $D/*; T=~/Belgeler/kabul; mkdir -p $T; rm -rf $T/*
bak() { if [ "$2" = "$3" ]; then echo "OLDU $1"; else echo "OLMADI $1 (beklenen «$3», çıkan «$(echo "$2" | head -c 260)»)"; fi; }
resim() { scrot -o $D/$1.png 2>/dev/null; }
bekle() { for i in $(seq 40); do xdotool search --onlyvisible --class "$1" >/dev/null 2>&1 && break; sleep .25; done; sleep 1; }
yaz() { xdotool type --delay 45 -- "$1"; sleep .4; }
resim 1-masaustu
# uçbirim + Türkçe harf
xfce4-terminal --geometry=90x24+40+40 >/dev/null 2>&1 & bekle xfce4-terminal
xdotool search --onlyvisible --class xfce4-terminal windowactivate --sync 2>/dev/null; sleep .5
setxkbmap tr 2>/dev/null; sleep .5
yaz "echo 'Çığ öşü İĞÜ' > $T/tr.txt"; xdotool key Return; sleep .8; bak "klavyeyle Türkçe harf" "$(cat $T/tr.txt 2>/dev/null)" "Çığ öşü İĞÜ"
setxkbmap us 2>/dev/null; sleep .4
# Tab tamamlar
yaz "cp $T/tr."; xdotool key Tab; sleep .8; yaz "$T/tab.txt"; xdotool key Return; sleep .8; bak "Tab tuşu" "$(cat $T/tab.txt 2>/dev/null)" "Çığ öşü İĞÜ"
# Ctrl+C çalışanı durdurur
yaz "sleep 99; echo hayir > $T/c.txt"; xdotool key Return; sleep .7; xdotool key ctrl+c; sleep .5; yaz "echo durdu > $T/ctrlc.txt"; xdotool key Return; sleep .8; bak "Ctrl+C durdurur" "$(cat $T/ctrlc.txt 2>/dev/null)$(cat $T/c.txt 2>/dev/null)" "durdu"
resim 2-ucbirim
yaz "exit"; xdotool key Return; sleep 1
# düzenleyici: kopyala-yapıştır, kaydet
printf 'kopya\n' > $T/not.txt; mousepad $T/not.txt >/dev/null 2>&1 & bekle mousepad
xdotool search --onlyvisible --class mousepad windowactivate --sync 2>/dev/null; sleep .6
xdotool key ctrl+a; sleep .2; xdotool key ctrl+c; sleep .3; xdotool key ctrl+End; sleep .2; xdotool key ctrl+v; sleep .3; xdotool key ctrl+s; sleep 1
bak "Ctrl+C / Ctrl+V" "$(tr -d '\n' < $T/not.txt)" "kopyakopya"
# sağ tık menüsü ve Esc
W=$(xdotool search --onlyvisible --class mousepad | tail -1); once=$(xdotool search --onlyvisible --class mousepad | wc -l)
eval $(xdotool getwindowgeometry --shell $W); xdotool mousemove $((X+WIDTH/2)) $((Y+HEIGHT/2)) click 3; sleep 1; acik=$(xdotool search --onlyvisible --class mousepad | wc -l); resim 3-sagtik
xdotool key Escape; sleep .8; kapali=$(xdotool search --onlyvisible --class mousepad | wc -l)
bak "sağ tık menüsü" "$([ $acik -gt $once ] && echo acildi || echo "pencere $once-$acik")" "acildi"; bak "Esc kapatır" "$([ $kapali -eq $once ] && echo kapandi || echo "$kapali")" "kapandi"
xdotool key ctrl+q; sleep 1; pkill -x mousepad
# sürükle bırak: dosya yöneticisinde klasöre
mkdir -p $T/a/hedef; echo tasindi > $T/a/zdosya.txt; thunar $T/a >/dev/null 2>&1 & bekle Thunar; sleep 1
W=$(xdotool search --onlyvisible --class Thunar | tail -1); xdotool windowsize --sync $W 900 560 windowmove $W 60 60 2>/dev/null; sleep 1; xdotool key ctrl+2; sleep 1; resim 4-dosyalar
xdotool key ctrl+a; sleep .2; xdotool key Escape
eval $(xdotool getwindowgeometry --shell $W)
for dx in 240 300; do for y1 in 83 95 72 110 125; do [ -f $T/a/hedef/zdosya.txt ] && break 2
  xdotool mousemove $((X+dx)) $((Y+y1+27)) mousedown 1; sleep .3; for k in 6 12 18 27; do xdotool mousemove $((X+dx)) $((Y+y1+27-k)); sleep .15; done; sleep .5; xdotool mouseup 1; sleep 1; done; done
resim 5-surukle; bak "sürükle bırak" "$(cat $T/a/hedef/zdosya.txt 2>/dev/null)" "tasindi"
pkill -x thunar; pkill -x Thunar
# programlar
bak "Python çalışır" "$(python3 ~/Belgeler/merhaba.py 2>&1 | grep -c 'Linux çalışıyor')" "1"
PE=$(timeout 120 pip install --disable-pip-version-check cowsay 2>&1 | tail -2 | tr '\n' ' ')
bak "pip kurar" "$(python3 -c 'import cowsay; print("var")' 2>/dev/null || echo "$PE")" "var"
cd $T && git init -q g 2>/dev/null; cd g && git -c commit.gpgsign=false -c user.name=a -c user.email=a@a commit -q --allow-empty -m ilk; bak "Git kaydeder" "$(git log --oneline 2>/dev/null | wc -l)" "1"
bak "kod düzenleyici var" "$(command -v geany >/dev/null && echo var)" "var"
bak "masaüstü boyutu değişir" "$(xrandr --fb 900x1600 2>/dev/null; xdpyinfo | awk '/dimensions/{print $2}'; xrandr --fb 1280x720 2>/dev/null)" "900x1600"
echo "kapaninca duruyor mu" > $T/kalici.txt; sync; echo BITTI
