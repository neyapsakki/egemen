. /tmp/o.sh; export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; unset BILGIN_EKIP_KOK PYTHONPATH; export S=/tmp/sim ESKI=a46e397
bash /tmp/sim.sh; mv $S/BilginDepo /tmp/sim/yok; export PATH=/tmp/sim/bin:$PATH
E=$S/BilginEkip; mkdir -p $E/foto3b; echo '{}' > $E/foto3b/hazir.json
cat > $E/ayar.json <<'J'
{"model":{"dosya":"/x.gguf","bayraklar":["-fa","on"],"ad":"Qwen4-35B-A3B"},"mcp":{"sunucular":{"git":{"etkin":true},"masaustu":{"etkin":true,"komut":["p","-m","windows_mcp"]}}},"isci_ad":"Benim ş"}
J
cat > $E/venv/Scripts/python.exe <<'P'
#!/bin/bash
echo "PY $*" >> /tmp/sim/cagri.txt
case "$*" in
 "-m pip"*) exit 0;;
 *"bilgin_ekip ayar-bul") [ -f /tmp/sim/modelhata ] && { echo "✘ Hiçbir ayar çalışmadı. Ayrıntı: x"; exit 1; }; /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'olcum':{'secilen':'temel'}})"; echo; echo "✔ Seçilen: temel (otomatik sığdırma) — üretim 90.1 / sn, okuma 2000 / sn"; exit 0;;
 *masaustu-ac*) /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'mcp':{'sunucular':{'masaustu':{'etkin':True,'komut':['p','-m','windows_mcp','serve']}}}})"; exit 0;;
 *dis-akil-kur*) n=$(cat /tmp/sim/dis 2>/dev/null || echo 0); echo $((n+1)) > /tmp/sim/dis; [ $n -lt 1 ] && { echo "  ✘ Claude Code kurulamadı: ad çözümlenemedi"; exit 2; }; /home/claude/v/bin/python -c "from bilgin_ekip import ayar; ayar.yaz({'dis_akil':{'claude_yol':'c','gemini_yol':'g'}})"; echo "  ✔ Claude Code kuruldu"; exit 0;;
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
s=s.replace("function Get-CimInstance { }","function Get-CimInstance { if ((\"$args\" -match 'powershell') -and (Test-Path /tmp/sim/oteki)) { [pscustomobject]@{CommandLine='powershell -File E:\\x\\program\\kurulum\\kur.ps1 -Sessiz';ProcessId=1} } }\nfunction Start-Sleep {}")
open(p,'w',encoding='utf-8-sig').write(s)
P
touch $S/oteki
echo "=== 1. öteki pencere indirirken"; timeout 200 pwsh -NoProfile -File $S/pkt/sim.ps1 </dev/null; cat $S/gorev.txt; ls $E | cat; grep -E 'isci_ad' $E/ayar.json; grep SURUM $E/program/bilgin_ekip/__init__.py
echo "=== 2. yine basılırsa"; : > $S/cagri.txt; timeout 200 pwsh -NoProfile -File $S/pkt/sim.ps1 </dev/null | tail -8; grep -v pip $S/cagri.txt | cut -c1-120
echo "=== 3. öteki pencere bitmiş, model hatası"; rm $S/oteki; touch $S/modelhata; python3 -c "
import json;p='$E/ayar.json';a=json.load(open(p));a.pop('olcum');json.dump(a,open(p,'w'))"; timeout 280 pwsh -NoProfile -File $S/pkt/sim.ps1 </dev/null | tail -18
