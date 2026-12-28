"""Gerçek internetle tek deneme (yalnız elle / CI): Vikipedi, programın kendini tanıtmasını kabul ediyor mu, Türkçe adres açılıyor mu."""
import os, sys, tempfile, types
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
for x in (sys.stdout, sys.stderr): x.reconfigure(encoding="utf-8", errors="replace")
from bilgin_ekip import arama as A, araclar as R
for ad, f in (("Vikipedi", A.vikipedi), ("DuckDuckGo", A.duckduckgo)):
    try: r = f("ekmek fırını enerji tasarrufu", 5); print("SNC", ad, len(r), r[:3])
    except Exception as h: print("SNC", ad, "HATA", repr(h)[:200])
from pathlib import Path
b = types.SimpleNamespace(kanitlar=[], kok=None, calisma=Path(tempfile.mkdtemp()))
try: print("SNC sayfa", R.web_oku(b, "https://tr.wikipedia.org/wiki/Enerji_verimliliği")[:300].replace("\n", " "))
except Exception as h: print("SNC sayfa HATA", repr(h)[:300])
