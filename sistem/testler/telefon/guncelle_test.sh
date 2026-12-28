# «Güncelle» düğmesi: sahte GitHub + gerçek Depo + gerçek egemen-kur.ps1 (Windows komutları taklit)
. /tmp/o.sh; export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 S=/tmp/sim no_proxy=127.0.0.1; unset BILGIN_EKIP_KOK PYTHONPATH; H=$(cd "$(dirname "$0")" && pwd)
kill $(cat /tmp/dt/pid) 2>/dev/null; bash $H/../kurulum/_benzetim_ortami.sh; mv $S/BilginEkip $S/yokekip; export PATH=$S/bin:$PATH DEPO_GUNCELLE_API=http://127.0.0.1:5899
rm -rf $S/BilginDepo/depo; cp -r $H/../../depo $S/BilginDepo/depo; find $S -name __pycache__ -prune -exec rm -rf {} +
mkdir -p $S/gh/sistem/kurulum; cp -r $S/BilginDepo/depo $S/gh/sistem/; cp $S/pkt/sim.ps1 $S/gh/sistem/kurulum/egemen-kur.ps1; mkdir -p $S/gh/sistem/bilgin-ekip/program/bilgin_ekip; cp $H/../../bilgin-ekip/program/bilgin_ekip/__init__.py $S/gh/sistem/bilgin-ekip/program/bilgin_ekip/; cp $H/../../kurulum/surum_yap.py $S/gh/sistem/kurulum/
(cd $S/BilginDepo && DEPO_KOK=$S/v/BilginDepo DEPO_DENEME=1 DEPO_GIZLI_DOSYA=$S/BilginDepo/gizli/depo-gizli.json python -c "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')"); (setsid bash $S/BilginDepo/dongu.sh >/dev/null 2>&1 &)
python $H/guncelle_test.py; k=$?; touch $S/dur; pkill -f "sim/BilginDepo/dongu"; pkill -f "^python -m depo$"; exit $k
