# Telefondaki «Güncelle» düğmesi, GERÇEK eski sürümden bugünküne: Sunucu'da kurulu sürüm git'ten alınır (varsayılan 2.4.0).
# 23.12.2026: 2.4.0 → 2.4.4 Sunucu'da «cannot import name 'asildisk'» ile durdu; eski deneme aynı kodun numarasını değiştirdiği için görmemişti.
. /tmp/o.sh; export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 S=/tmp/sim no_proxy=127.0.0.1; unset BILGIN_EKIP_KOK PYTHONPATH; H=$(cd "$(dirname "$0")" && pwd); export ESKI=${ESKI:-e46d1e1}
kill $(cat /tmp/dt/pid) 2>/dev/null; bash $H/../kurulum/_benzetim_ortami.sh; mv $S/BilginEkip $S/yokekip; export PATH=$S/bin:$PATH DEPO_GUNCELLE_API=http://127.0.0.1:5899
find $S -name __pycache__ -prune -exec rm -rf {} +
mkdir -p $S/gh/sistem/kurulum $S/gh/sistem/bilgin-ekip/program/bilgin_ekip; cp -r $S/pkt/depo $S/gh/sistem/depo; cp $S/pkt/sim.ps1 $S/gh/sistem/kurulum/egemen-kur.ps1; cp $H/../../bilgin-ekip/program/bilgin_ekip/__init__.py $S/gh/sistem/bilgin-ekip/program/bilgin_ekip/; cp $H/../../kurulum/surum_yap.py $S/gh/sistem/kurulum/; python $S/gh/sistem/kurulum/surum_yap.py deneme >/dev/null
(cd $S/BilginDepo && DEPO_KOK=$S/v/BilginDepo DEPO_DENEME=1 DEPO_GIZLI_DOSYA=$S/BilginDepo/gizli/depo-gizli.json python -c "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')"); (setsid bash $S/BilginDepo/dongu.sh >/dev/null 2>&1 &)
python $H/gercek_gecis_test.py; k=$?; touch $S/dur; pkill -f "sim/BilginDepo/dongu"; pkill -f "^python -m depo$"; exit $k
