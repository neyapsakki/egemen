#!/bin/bash
# Boş Depo → PostgreSQL'e taşı → bütün API testleri + Egemen ekranı + eşzamanlı yazma PostgreSQL kipinde
T=/home/claude/testler; W=/home/claude/dtas
dur() { kill $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 4; kill -9 $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 0.5; }
bas() { (cd $V && exec python3 -m depo > $V/program-$1.log 2>&1) & echo $! > /home/claude/dgor/pid; for i in $(seq 80); do curl -s 127.0.0.1:5800/saglik >/dev/null && break; sleep 0.3; done; }
V=$(mktemp -d /tmp/depopg2_XXXX); mkdir -p $V/BilginDepo/{Notlar,Blog,Dosyalar,Ses,KORGUN-YEDEK,.sistem,.cop,Uyeler/ornek} $V/korgun $V/uyevt; echo '{"kimlik":"d"}' > $V/BilginDepo/.bilgin-depo
export DEPO_KOK=$V/BilginDepo DEPO_DENEME=1 DEPO_YEREL_AG=0 DEPO_GIZLI_DOSYA=$V/gizli.json PYTHONPATH=$W no_proxy=localhost,127.0.0.1 DEPO_KORGUN=$V/korgun DEPO_UYE_VT=$V/uyevt DEPO_PG_AYAR=$V/veritabani.json
(cd $V && python3 -c "from depo import kimlik as K, vt, ayar; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1'); ayar.gizli_yaz(pg_parola='denemeparola')")
psql -h 127.0.0.1 -p 5433 -U postgres -q -c "DROP DATABASE IF EXISTS bilgindepo" -c "CREATE DATABASE bilgindepo OWNER bilgindepo"
(cd $V && python3 -m depo pg-tasi | tail -1)
bas pg; grep -c "" $V/program-pg.log >/dev/null
echo "== eklenti"; python3 $T/eklenti_api_test.py 2>&1 | grep -v "^✔" | tail -3
echo "== egemen api"; python3 $T/jarvis/api_test.py $V 2>&1 | grep -v "^OK" | tail -3
echo "== ekip api"; python3 $T/ekip_api_test.py $V 2>&1 | grep -v "^✔" | tail -4
echo "== eşzamanlı"; python3 $T/pg/eszamanli.py
echo "== ekran"; (python3 /tmp/sahte_bulut.py &) ; sleep 1
python3 -c "
import httpx; c=httpx.Client(base_url='http://127.0.0.1:5800'); c.post('/api/giris',json={'ad':'furkan','parola':'deneme.parola1'})
c.post('/api/jarvis/ayar',json={'adres':'http://127.0.0.1:8097/v1','etkin':True},headers={'X-Depo':'1'})"
python3 $T/jarvis/egemen_ekran.py /tmp/egekran_pg 2>&1 | grep -v "^ \+\(-\|waiting\|[0-9]\+ ×\)" | tail -3
pkill -f sahte_bulut.py
echo "== sunucu günlüğünde hata"; grep -ci "traceback" $V/program-pg.log; grep -B2 -A8 -i "traceback" $V/program-pg.log | head -40
dur; echo $V
