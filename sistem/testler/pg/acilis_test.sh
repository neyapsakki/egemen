#!/bin/bash
# güncelleme betiğinin yolu: «pg-tasi.istek» bırak → yeniden başlat → program kendini taşır; sonra «pg-geri.istek»
T=/home/claude/testler; W=/home/claude/dtas
dur() { kill $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 4; kill -9 $(cat /home/claude/dgor/pid) 2>/dev/null; sleep 0.5; }
bas() { (cd $V && exec python3 -m depo > $V/program-$1.log 2>&1) & echo $! > /home/claude/dgor/pid; for i in $(seq 120); do curl -s 127.0.0.1:5800/saglik >/dev/null && break; sleep 0.3; done; }
V=$(mktemp -d /tmp/depopg3_XXXX); mkdir -p $V/BilginDepo/{Notlar,Blog,Dosyalar,Ses,KORGUN-YEDEK,.sistem,.cop,Uyeler/ornek} $V/korgun $V/uyevt $V/prog; echo '{"kimlik":"d"}' > $V/BilginDepo/.bilgin-depo
export DEPO_KOK=$V/BilginDepo DEPO_DENEME=1 DEPO_YEREL_AG=0 DEPO_GIZLI_DOSYA=$V/gizli.json PYTHONPATH=$W no_proxy=localhost,127.0.0.1 DEPO_KORGUN=$V/korgun DEPO_UYE_VT=$V/uyevt
(cd $V && python3 -c "from depo import kimlik as K, vt, ayar; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1'); ayar.gizli_yaz(pg_parola='denemeparola')")
psql -h 127.0.0.1 -p 5433 -U postgres -q -c "DROP DATABASE IF EXISTS bilgindepo" -c "CREATE DATABASE bilgindepo OWNER bilgindepo"
P=$(python3 -c "from depo import ayar; print(ayar.PROGRAM)")
bas s1; python3 $T/pg/veri_doldur.py; python3 $T/pg/anlik.py $V/a.json; dur
touch $P/pg-tasi.istek; bas p1; echo "--- sonuç dosyası:"; cat $P/sunucu-denetim/VERITABANI-SONUC.txt | grep -v "satır  birebir"
python3 $T/pg/anlik.py $V/b.json; python3 -c "import json;a=json.load(open('$V/a.json'));b=json.load(open('$V/b.json'));print('AÇILIŞTA TAŞIMA:', 'BİREBİR' if all(a[k]==b[k] for k in a if k!='gecmis_sayi') else 'FARK')"
curl -s 127.0.0.1:5800/api/durum -b /dev/null | head -c 100; echo; dur
touch $P/pg-geri.istek; bas s2; cat $P/sunucu-denetim/VERITABANI-SONUC.txt | tail -2
python3 $T/pg/anlik.py $V/c.json; python3 -c "import json;a=json.load(open('$V/b.json'));b=json.load(open('$V/c.json'));print('AÇILIŞTA GERİ:', 'BİREBİR' if all(a[k]==b[k] for k in a if k!='gecmis_sayi') else 'FARK')"
dur; ls $P | grep "istek\|veritabani"; rm -f $P/veritabani.json.once-geri-* $P/pg-*.istek.yapildi-*; rm -f /home/claude/dtas/sunucu-denetim/VERITABANI-SONUC.txt; rmdir /home/claude/dtas/sunucu-denetim
