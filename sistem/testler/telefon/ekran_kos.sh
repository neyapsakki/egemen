#!/bin/bash
H=$(cd "$(dirname "$0")" && pwd); . /tmp/o.sh; export DEPO_KONUSAN=/tmp/ks/m.onnx DEPO_MODEL=${DEPO_MODEL:-/tmp/wh}
bash $H/../arac/sunucu.sh basla $1; python $H/ekran_test.py; k=$?; grep -v "\^\^\^" /tmp/dt/gunluk.txt | grep -A14 Traceback | tail -40; bash $H/../arac/sunucu.sh dur; exit $k
