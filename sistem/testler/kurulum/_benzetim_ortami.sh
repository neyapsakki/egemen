# Kurulum betiğinin Linux'taki benzetimi: gerçek Depo + gerçek Ekip kodu, Windows'a özgü komutlar taklit
set -e; export S=/tmp/sim; pkill -f "sim/BilginDepo" 2>/dev/null || true; rm -rf $S; mkdir -p $S/bin $S/pkt $S/BilginDepo/{gizli,venv/Scripts,sunucu-denetim} $S/BilginEkip/{venv/Scripts,program,gunluk} $S/temp
R=/home/claude/egemen-repo/sistem; ESKI=${ESKI:-37f3fb6}
cp -r $R/depo $S/pkt/depo; mkdir -p $S/pkt/ekip; cp -r $R/bilgin-ekip/. $S/pkt/ekip/; cp $R/kurulum/egemen-kur.ps1 $S/pkt/
git -C /home/claude/egemen-repo archive $ESKI sistem/depo sistem/bilgin-ekip | tar x -C $S/temp; cp -r $S/temp/sistem/depo $S/BilginDepo/depo; cp -r $S/temp/sistem/bilgin-ekip/program/. $S/BilginEkip/program/
touch $S/BilginDepo/sunucu-denetim/GUNCELLE-2.0.2.cmd
for d in BilginDepo BilginEkip; do printf '#!/bin/bash\nexec /home/claude/v/bin/python "$@"\n' > $S/$d/venv/Scripts/python.exe; chmod +x $S/$d/venv/Scripts/python.exe; done
cat > $S/bin/robocopy <<'P'
#!/bin/bash
mkdir -p "$2" && cp -r "$1/." "$2/" || exit 16; find "$2" -name __pycache__ -prune -exec rm -rf {} +; exit 1
P
printf '#!/bin/bash\nexit 1\n' > $S/bin/winget; chmod +x $S/bin/*
python3 - <<'P'
s=open('/tmp/sim/pkt/egemen-kur.ps1',encoding='utf-8-sig').read()
s=s.replace("'C:\\BilginDepo'","'/tmp/sim/BilginDepo'").replace("@('E:\\BilginEkip', 'C:\\BilginEkip')","@('/tmp/sim/BilginEkip')").replace("$env:TEMP","'/tmp/sim/temp'").replace("C:\\Program Files\\LibreOffice\\program\\soffice.exe","/usr/bin/soffice")
s=s.replace("(Get-PSDrive C).Free","100GB").replace("(Get-PSDrive $K.Substring(0, 1)).Free","100GB")
s=s.replace("L.kur() if not L.bilgi() else None; A.kur() if not A.kurulu() else None; print(''LINUX'', bool(L.bilgi()), L.IS[''hata'']); print(''ANLAM'', A.kurulu(), A.KUR[''hata''])","print(''LINUX True''); print(''ANLAM True'')")      # indirmeler benzetimde atlanır
on='''$PSNativeCommandArgumentPassing = "Legacy"
function Get-CimInstance { }
function Get-ScheduledTask { [pscustomobject]@{Ad='x'} }
function Stop-ScheduledTask { param($InputObject, $ErrorAction) 'dur' | Out-File /tmp/sim/gorev.txt -Append }
function Start-ScheduledTask { param($InputObject) 'basla' | Out-File /tmp/sim/gorev.txt -Append }
'''
s=s.replace("$ErrorActionPreference = 'Stop'\n",on+"$ErrorActionPreference = 'Stop'\n",1)
if __import__('os').environ.get('PGYOK','1')=='1': s=s.replace("function PostgreKur($K, $PY, $DEN, $yeni) {","function PostgreKur($K, $PY, $DEN, $yeni) {\n  throw 'benzetimde kurulmaz'")
open('/tmp/sim/pkt/sim.ps1','w',encoding='utf-8-sig').write(s)
P
# Depo'yu baslat.cmd gibi döngüde çalıştır
mkdir -p $S/v/BilginDepo/{Notlar,Blog,Dosyalar,Ses,KORGUN-YEDEK,.sistem,.cop,Uyeler}; echo '{"kimlik":"d"}' > $S/v/BilginDepo/.bilgin-depo
cat > $S/BilginDepo/dongu.sh <<'P'
#!/bin/bash
cd /tmp/sim/BilginDepo; export DEPO_KOK=/tmp/sim/v/BilginDepo DEPO_DENEME=1 DEPO_GIZLI_DOSYA=/tmp/sim/BilginDepo/gizli/depo-gizli.json
while [ ! -f /tmp/sim/dur ]; do python -m depo >> /tmp/sim/depo.log 2>&1 & p=$!; while kill -0 $p 2>/dev/null; do if [ -f gizli/yeniden-baslat ]; then rm -f gizli/yeniden-baslat; kill -9 $p; fi; sleep 0.5; done; sleep 1; done
P
