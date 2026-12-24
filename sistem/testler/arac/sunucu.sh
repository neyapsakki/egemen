#!/bin/bash
# kullanım: sunucu.sh basla [pg] | dur        (deneme Depo'su 127.0.0.1:5800)
W=/tmp/dt; if [ "$1" = dur ]; then kill $(cat $W/pid) 2>/dev/null; exit 0; fi
kill $(cat $W/pid 2>/dev/null) 2>/dev/null; sleep 1; rm -rf $W; mkdir -p $W/v/BilginDepo/{Notlar,Blog,Dosyalar,Ses,KORGUN-YEDEK,.sistem,.cop,Uyeler/ornek} $W/v/korgun $W/v/uyevt; cp -r /home/claude/egemen-repo/sistem/depo $W/depo; echo '{"kimlik":"d"}' > $W/v/BilginDepo/.bilgin-depo
export DEPO_KOK=$W/v/BilginDepo DEPO_DENEME=1 DEPO_YEREL_AG=0 DEPO_GIZLI_DOSYA=$W/v/gizli.json PYTHONPATH=$W no_proxy=localhost,127.0.0.1 DEPO_KORGUN=$W/v/korgun DEPO_UYE_VT=$W/v/uyevt DEPO_PG_AYAR=$W/v/veritabani.json DEPO_KANUN_SITE=http://127.0.0.1:9
cd $W; python -c "from depo import kimlik as K, vt, ayar; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1'); ayar.gizli_yaz(pg_parola='denemeparola')"
if [ "$2" = pg ]; then psql -h 127.0.0.1 -p 5433 -U postgres -q -c "DROP DATABASE IF EXISTS bilgindepo" -c "CREATE DATABASE bilgindepo OWNER bilgindepo"; python -m depo pg-tasi | tail -1; fi
env > $W/ortam; cat > $W/bas.py <<'P'
# deneme ortamı internete yalnız vekille çıkıyor: takip'in getirme işlevi vekilli hâliyle değiştirilir (adres denetimi aynen çalışır)
import httpx, runpy, sys
from depo import takip as T
_ad = T._adres_denetle
def g(u, i=None):
    p, k = _ad(u); T._izinli_ip(p.hostname) if p.hostname.replace(".", "").isdigit() else None
    if p.hostname in ("127.0.0.1", "localhost"): raise T.Hata("Bu adrese bakılamaz (ev ağı / iç adres).")
    r = httpx.get(u, follow_redirects=True, timeout=30, headers={"User-Agent": T.UA}); return str(r.url), r.text
T.getir = g; sys.argv = ["depo"]; runpy.run_module("depo", run_name="__main__")
P
(python $W/bas.py > $W/gunluk.txt 2>&1 & echo $! > $W/pid); for i in $(seq 60); do curl -s 127.0.0.1:5800/saglik && break; sleep 0.3; done; echo
