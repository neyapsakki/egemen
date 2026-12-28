#!/bin/bash
# SQLite'ta veri oluştur → durdur → PostgreSQL'e taşı → PG ile aç → aynı mı → PG'de testler → gece yedeği (SQLite) → geri dönüş
set -u
T=/home/claude/testler; W=/home/claude/dtas
dur() { kill $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 4; kill -9 $(cat /home/claude/dgor/pid) 2>/dev/null; for i in $(seq 40); do curl -s -m 1 127.0.0.1:5800/saglik >/dev/null || break; sleep 0.3; done; if curl -s -m 1 127.0.0.1:5800/saglik >/dev/null; then echo "!!! eski sunucu kapanmadı"; exit 1; fi; }
bas() { (cd $V && exec python3 -m depo > $V/program-$1.log 2>&1) & echo $! > /home/claude/dgor/pid; for i in $(seq 80); do curl -s 127.0.0.1:5800/saglik >/dev/null && break; sleep 0.3; done; }
dur
V=$(mktemp -d /tmp/depopg_XXXX); mkdir -p $V/BilginDepo/{Notlar,Blog,Dosyalar,Ses,KORGUN-YEDEK,.sistem,.cop,Uyeler/ornek} $V/korgun $V/uyevt; echo '{"kimlik":"d"}' > $V/BilginDepo/.bilgin-depo
export DEPO_KOK=$V/BilginDepo DEPO_DENEME=1 DEPO_YEREL_AG=0 DEPO_GIZLI_DOSYA=$V/gizli.json PYTHONPATH=$W no_proxy=localhost,127.0.0.1 DEPO_KORGUN=$V/korgun DEPO_UYE_VT=$V/uyevt DEPO_PG_AYAR=$V/veritabani.json
(cd $V && python3 -c "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')"); bas sqlite1
echo "== 1) SQLite'ta veri"; python3 $T/pg/veri_doldur.py
python3 $T/eklenti_api_test.py 2>&1 | tail -1; python3 $T/jarvis/api_test.py $V 2>&1 | tail -1; python3 $T/ekip_api_test.py $V 2>&1 | grep -v "^✔" | tail -6
python3 $T/pg/anlik.py $V/once.json
dur
echo "== 2) Taşıma"; psql -h 127.0.0.1 -p 5433 -U postgres -q -c "DROP DATABASE IF EXISTS bilgindepo" -c "CREATE DATABASE bilgindepo OWNER bilgindepo"
(cd $V && python3 -c "from depo import ayar; ayar.gizli_yaz(pg_parola='denemeparola')")
T0=$(date +%s.%N); (cd $V && python3 -m depo pg-tasi); echo "çıkış: $? süre: $(echo "$(date +%s.%N) - $T0" | bc) sn"
ls $V/BilginDepo/.sistem/ | grep -i "tasindi\|sqlite"; cat $V/veritabani.json
echo "== 3) PostgreSQL ile açılış"; bas pg1; grep -i "error\|hata\|traceback" $V/program-pg1.log | head -5
python3 $T/pg/anlik.py $V/sonra.json
python3 - "$V" <<'P'
import json,sys
a=json.load(open(sys.argv[1]+"/once.json")); b=json.load(open(sys.argv[1]+"/sonra.json"))
f=[k for k in a if a[k]!=b.get(k) and k!="gecmis_sayi"]
print("TAŞIMA KARŞILAŞTIRMA:", "BİREBİR AYNI" if not f else "FARK: %s"%f)
for k in f: print(" ",k,"\n   önce:",str(a[k])[:300],"\n   sonra:",str(b[k])[:300])
P
echo "== 4) taşınan veride yazma (PostgreSQL)"
python3 - <<'P'
import httpx
c=httpx.Client(base_url="http://127.0.0.1:5800"); c.post("/api/giris",json={"ad":"furkan","parola":"deneme.parola1"}); X={"X-Depo":"1"}
nid=c.post("/api/notlar",json={"baslik":"PostgreSQL'de açılan not"},headers=X).json()["id"]
print("yeni not no:", nid, c.post("/api/not/%d/satir"%nid,json={"metin":"Taşımadan sonra yazıldı: çuvallar sayıldı"},headers=X).json()["ok"])
print("arama çuval:", [n["id"] for n in c.get("/api/notlar",params={"q":"cuvallar"}).json()["notlar"]])
P
python3 $T/eklenti_api_test.py 2>&1 | tail -1
python3 $T/pg/anlik.py $V/pg-son.json
grep -i "traceback\|error" $V/program-pg1.log | head -5
echo "== 5) gece yedeği (PostgreSQL → SQLite dosyası)"
(cd $V && python3 -c "
from depo import vt, yedek
import os, sqlite3, glob
yedek.gece_veritabani() if hasattr(yedek,'gece_veritabani') else None
h='$V/yedek-deneme.sqlite'; vt.yedekle(h)
c=sqlite3.connect(h); print('yedek dosyası:', os.path.getsize(h),'bayt | not:',c.execute('select count(*) from not_').fetchone()[0],'| satır:',c.execute('select count(*) from satir').fetchone()[0],'| quick_check:',c.execute('pragma quick_check').fetchone()[0], '| ara MATCH çuval:', c.execute(\"select count(*) from ara where ara match '\\\"cuval\\\"*'\").fetchone()[0])
")
dur
echo "== 6) geri dönüş (PostgreSQL → SQLite)"; (cd $V && python3 -m depo pg-geri)
ls $V/BilginDepo/.sistem/ | head; ls $V/ | grep veritabani
bas sqlite2; python3 $T/pg/anlik.py $V/geri.json
python3 - "$V" <<'P'
import json,sys
a=json.load(open(sys.argv[1]+"/pg-son.json")); b=json.load(open(sys.argv[1]+"/geri.json"))
f=[k for k in a if a[k]!=b.get(k) and k!="gecmis_sayi"]
print("GERİ DÖNÜŞ KARŞILAŞTIRMA:", "BİREBİR AYNI" if not f else "FARK: %s"%f)
for k in f: print(" ",k,"\n   pg:",str(a[k])[:300],"\n   sqlite:",str(b[k])[:300])
P
echo $V > /tmp/vdir.txt
