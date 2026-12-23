. /tmp/o.sh; export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; unset BILGIN_EKIP_KOK PYTHONPATH; export S=/tmp/sim ESKI=${ESKI:-37f3fb6}
bash "$(dirname "$0")/_benzetim_ortami.sh"; mv $S/BilginDepo /tmp/sim/yok; export PATH=/tmp/sim/bin:$PATH
E=$S/BilginEkip; mkdir -p $E/foto3b; echo '{}' > $E/foto3b/hazir.json
cat > $E/ayar.json <<'J'
{"model":{"dosya":"/x.gguf","bayraklar":["-fa","on","--spec-draft-n-max","1"],"ad":"Qwen4-35B-A3B"},"mcp":{"sunucular":{"git":{"etkin":true},"masaustu":{"etkin":true,"komut":["p","-m","windows_mcp"]}}},"isci_ad":"Benim ş"}
J
cat > $E/venv/Scripts/python.exe <<'P'
#!/bin/bash
echo "PY $*" >> /tmp/sim/cagri.txt
case "$*" in
 "-m pip"*) exit 0;;
 *"bilgin_ekip ayar-bul") [ -f /tmp/sim/modelhata ] && { echo "✘ Hiçbir ayar çalışmadı. Ayrıntı: x"; exit 1; }; /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'olcum':{'secilen':'temel'}})"; echo; echo "✔ Seçilen: temel (otomatik sığdırma) — üretim 90.1 / sn, okuma 2000 / sn"; exit 0;;
 *"bilgin_ekip mtp-dene") /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'olcum':{'mtp':{'secilen':'1'}}})"; echo "✔ Seçilen hızlandırıcı: 1 ileri tahmin (190 ↔ 180; fark değmez)"; exit 0;;
 *masaustu-ac*) /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'mcp':{'sunucular':{'masaustu':{'etkin':True,'komut':['p','-m','windows_mcp','serve']}}}})"; exit 0;;
 *dis-akil-kur*) n=$(cat /tmp/sim/dis 2>/dev/null || echo 0); echo $((n+1)) > /tmp/sim/dis; [ $n -lt 1 ] && { echo "  ✘ Claude Code kurulamadı: ad çözümlenemedi"; exit 2; }; /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'dis_akil':{'claude_yol':'c','gemini_yol':'g'}})"; echo "  ✔ Claude Code kuruldu"; exit 0;;
 *"uzman.resim kur"*) mkdir -p /tmp/sim/BilginEkip/resim; n=$(cat /tmp/sim/rk 2>/dev/null || echo 0); echo $((n+1)) > /tmp/sim/rk; [ $n -lt ${RK:-7} ] && { echo "✘ indirme tamamlanamadı (internet?). İnen 3100 MB duruyor"; exit 1; }; echo "• z_image iniyor"; echo {} > /tmp/sim/BilginEkip/resim/hazir.json; echo "✔ resim üretme hazır"; exit 0;;
 *"uzman.resim yap"*) echo "✔ x.png (tohum 1)"; exit 0;;
 *"bilgin_ekip anayasa") n=$(cat /tmp/sim/an 2>/dev/null || echo 0); echo $((n+1)) > /tmp/sim/an; [ -f /tmp/sim/anhata ] && [ $n -ge 1 ] && { echo "✘ 3 Kendini tekrar edince durma: bozuk"; exit 1; };;
esac
exec /home/claude/v/bin/python "$@"
P
cat > $S/bin/winget <<'P'
#!/bin/bash
echo "WINGET $*" >> /tmp/sim/cagri.txt
[ "$1" = list ] && { [ -f /tmp/sim/free ] && echo "FreeLLMAPI 1"; exit 0; }
k=/tmp/sim/w_$4; n=$(cat $k 2>/dev/null || echo 0); echo $((n+1)) > $k; [ $n -lt 1 ] && exit 137
case "$4" in *3.14) touch /tmp/sim/py314;; *Free*) touch /tmp/sim/free;; esac; exit 0
P
printf '#!/bin/bash\n[ -f /tmp/sim/py314 ] && { echo "C:\\\\Python314\\\\python.exe"; exit 0; }; exit 1\n' > $S/bin/py; chmod +x $S/bin/*
python3 - <<'P'
p='/tmp/sim/pkt/sim.ps1'; s=open(p,encoding='utf-8-sig').read()
s=s.replace("function Get-CimInstance { }","function Get-CimInstance { if ((\"$args\" -match 'powershell') -and (Test-Path /tmp/sim/oteki)) { [pscustomobject]@{CommandLine='powershell -File E:\\x\\program\\kurulum\\kur.ps1 -Sessiz';ProcessId=1}; Remove-Item /tmp/sim/oteki } }\nfunction Start-Sleep {}")
assert s.count('studyo kur hepsi')==1; s=s.replace('studyo kur hepsi','studyo liste')      # stüdyonun kendisi gerçek Windows'ta denenir: windows/studyo_kur_dene.ps1
open(p,'w',encoding='utf-8-sig').write(s)
P
G="timeout 280 pwsh -NoProfile -File $S/pkt/sim.ps1"; V() { grep '^SURUM' $E/program/bilgin_ekip/__init__.py; }
cp -r $S/pkt/ekip $S/ekip.saglam; cp -r $E/program $S/eski
echo "=== A. paketteki bir kabiliyet bozuk → hiçbir şey değişmemeli"; python3 - <<'P'
p='/tmp/sim/pkt/ekip/program/bilgin_ekip/tekrar.py'; s=open(p,encoding='utf-8').read(); open(p,'w',encoding='utf-8').write(s+"\ndef dongu(*a, **k):\n    return None\n")
P
$G </dev/null | tail -6; V; diff -rq -x __pycache__ $E/program $S/eski && echo AYNI
cp $S/ekip.saglam/program/bilgin_ekip/tekrar.py $S/pkt/ekip/program/bilgin_ekip/
echo "=== B. yerine konduktan sonra denetim kalırsa → eski geri gelmeli"; rm -f $S/an; touch $S/anhata; $G </dev/null | tail -6; V; $E/venv/Scripts/python.exe -c "import sys;sys.path.insert(0,'$E/program');import bilgin_ekip.motor;print('eski açılıyor')"; rm -f $S/anhata $S/an
echo "=== C. öteki pencere indirirken"; touch $S/oteki; $G </dev/null; cat $S/gorev.txt | tr '\n' ' '; ls $E | cat; grep isci_ad $E/ayar.json; V
echo "=== D. yeniden basılınca (resim kaldığı yerden)"; : > $S/cagri.txt; $G </dev/null | tail -12; grep -v pip $S/cagri.txt | cut -c1-120
echo "=== E. üçüncü kez: yapılacak iş yok"; : > $S/cagri.txt; $G </dev/null | tail -8; grep -c "resim\|ayar-bul\|mtp-dene\|masaustu-ac\|dis-akil" $S/cagri.txt
