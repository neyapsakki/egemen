# Sunucu: Depo ESKI → yeni güncellemesi; notlar korunur, açılmazsa eskisi döner
. /tmp/o.sh; export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1; unset BILGIN_EKIP_KOK PYTHONPATH; export S=/tmp/sim ESKI=${ESKI:-37f3fb6}
kill $(cat /tmp/dt/pid) 2>/dev/null; bash "$(dirname "$0")/_benzetim_ortami.sh"; mv $S/BilginEkip $S/yokekip; export PATH=$S/bin:$PATH
rm -f $S/dur; (cd $S/BilginDepo && DEPO_KOK=$S/v/BilginDepo DEPO_DENEME=1 DEPO_GIZLI_DOSYA=$S/BilginDepo/gizli/depo-gizli.json python -c "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')"); (setsid bash $S/BilginDepo/dongu.sh >/dev/null 2>&1 &)
for i in $(seq 40); do curl -s 127.0.0.1:5800/saglik && break; sleep 1; done; echo
cat > $S/n.py <<'P'
import httpx,sys
c=httpx.Client(base_url="http://127.0.0.1:5800",timeout=60); X={"X-Depo":"1"}; r=c.post("/api/giris",json={"ad":"furkan","parola":"deneme.parola1"}); assert r.status_code==200
if sys.argv[1]=="yaz":
    for i in range(300):
        n=c.post("/api/notlar",json={"baslik":"N%d"%i},headers=X).json(); c.post("/api/not/%d/satir"%(n.get("id") or n["not"]["id"]),json={"metin":"satır %d ğüşİ"%i,"tur":"yazi"},headers=X)
import sqlite3,glob,hashlib; v=sqlite3.connect(glob.glob("/tmp/sim/v/BilginDepo/.sistem/depo.sqlite")[0]); l=v.execute("select id,not_id,metin from satir order by id").fetchall(); print(len(l),hashlib.md5(repr(l).encode()).hexdigest())
P
python $S/n.py yaz; timeout 400 pwsh -NoProfile -File $S/pkt/sim.ps1 </dev/null | tail -14; curl -s 127.0.0.1:5800/saglik; python $S/n.py oku; ls $S/BilginDepo/sunucu-denetim
echo "=== bozuk sürüm → eskisi döner"; echo 'raise SystemExit("bozuk")' > $S/pkt/depo/__main__.py; sed -i 's/^SURUM = .*/SURUM = "9.9.9"/' $S/pkt/depo/ayar.py; sed -i 's/ 180)/ 25)/' $S/pkt/sim.ps1; timeout 400 pwsh -NoProfile -File $S/pkt/sim.ps1 </dev/null | tail -6; sleep 3; curl -s 127.0.0.1:5800/saglik; python $S/n.py oku; touch $S/dur; pkill -f "sim/BilginDepo/dongu" ; pkill -f "^python -m depo$"
