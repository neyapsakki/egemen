#!/bin/bash
# Depo 2.0.1 + Bilgin Ekip 2.0: SQLite kipi ve PostgreSQL kipinde ekip akışı (sütun ekleme dahil)
T=/home/claude/testler; W=/home/claude/dtas; mkdir -p /home/claude/dgor
dur() { kill $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 4; kill -9 $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 0.5; }
bas() { (cd $V && exec python3 -m depo > $V/program-$1.log 2>&1) & echo $! > /home/claude/dgor/pid; for i in $(seq 80); do curl -s 127.0.0.1:5800/saglik >/dev/null && break; sleep 0.3; done; }
hazirla() { V=$(mktemp -d /tmp/deporeg_XXXX); mkdir -p $V/BilginDepo/{Notlar,Blog,Dosyalar,Ses,KORGUN-YEDEK,.sistem,.cop,Uyeler/ornek} $V/korgun $V/uyevt; echo '{"kimlik":"d"}' > $V/BilginDepo/.bilgin-depo
export DEPO_KOK=$V/BilginDepo DEPO_DENEME=1 DEPO_YEREL_AG=0 DEPO_GIZLI_DOSYA=$V/gizli.json PYTHONPATH=$W no_proxy=localhost,127.0.0.1 DEPO_KORGUN=$V/korgun DEPO_UYE_VT=$V/uyevt DEPO_PG_AYAR=$V/veritabani.json
(cd $V && python3 -c "from depo import kimlik as K, vt, ayar; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1'); ayar.gizli_yaz(pg_parola='denemeparola')"); }
kos() { echo "== [$1] akış";   (cd $T && timeout 900 python3 ekip/akis_test.py 2>&1 | tail -1)
        echo "== [$1] onaysız"; (cd $T && timeout 600 python3 ekip/onaysiz_test.py 2>&1 | tail -1)
        echo "== [$1] ekip api"; (cd $T && timeout 900 python3 ekip_api_test.py $W 2>&1 | grep -v "^✔" | tail -2)
        echo "== [$1] kritik + motor kaydı"; python3 - <<'P'
import httpx, json
c = httpx.Client(base_url="http://127.0.0.1:5800"); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); X = {"X-Depo": "1"}
j = c.post("/api/ekip/isler", json={"metin": "kritik deneme", "tur": "kod", "kritik": True}, headers=X).json()
from depo import vt
with vt.ana():
    r = vt.tek("SELECT kritik, motor FROM ekip_is WHERE id = ?", j["id"])
print("kritik sütunu:", "TAMAM" if r and r["kritik"] == 1 else "HATA %r" % r)
P
        echo "== [$1] sunucu günlüğünde traceback:"; grep -ci "traceback" $V/program-$1.log; }
(cd $T/ekip && exec python3 sahte_model.py 8099 > /tmp/sahte_model.log 2>&1) & SM=$!; sleep 1
hazirla; bas sqlite; kos sqlite; dur
hazirla; psql -h 127.0.0.1 -p 5433 -U postgres -q -c "DROP DATABASE IF EXISTS bilgindepo" -c "CREATE DATABASE bilgindepo OWNER bilgindepo"
(cd $V && python3 -m depo pg-tasi | tail -1); bas pg; kos pg; dur
kill $SM
