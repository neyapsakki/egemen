#!/bin/bash
# kos.sh [pg] — telefon yedeği denemesi. Önce: python3 -m venv /tmp/tv && /tmp/tv/bin/pip install pymobiledevice3==11.82.0
H=$(cd "$(dirname "$0")" && pwd); . /tmp/o.sh; mkdir -p /tmp/tf/bin
printf '#!/bin/bash\nexport PYTHONPATH=%s/sahte\nexec /tmp/tv/bin/python "$@"\n' "$H" > /tmp/tf/bin/python; chmod +x /tmp/tf/bin/python
export DEPO_TELEFON_ORTAM=/tmp/tf DEPO_ADB=$H/sahte_adb.py
bash $H/../arac/sunucu.sh basla $1; python $H/telefon_test.py; k=$?; grep -A12 Traceback /tmp/dt/gunluk.txt | head -40; bash $H/../arac/sunucu.sh dur; exit $k
