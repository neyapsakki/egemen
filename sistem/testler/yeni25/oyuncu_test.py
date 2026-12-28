"""Ekip 2.9.69: sinema oyuncusu — indirme listesi, kare sayısı, ses işi (sahte ortamla)."""
import os, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_KOK", tempfile.mkdtemp())
from bilgin_ekip.uzman import oyuncu as O, canli
from bilgin_ekip import isci
h = []
def d(ad, k, x=""): print("✔" if k else "✘", ad, "" if k else x); h.append(1) if not k else None
l = {**O.SES, **O.GORUNTU}
d("bütün dosyaların özeti ve boyu var", all(len(z) == 64 and b > 1e8 and a.startswith("https://huggingface.co/") for a, z, b in l.values()))
d("indirici tanıyor", all(canli._kunye(a) == l[a] for a in l)); d("hiçbiri yokken hazır değil", not O.ses_hazir() and not O.goruntu_hazir() and O.yuzde() == 0)
d("kare sayısı 17k+5, söz sığar", all((O.kare_sayisi(s) - 5) % 17 == 0 and (O.kare_sayisi(s) >= s * 24 or s > 15) and 73 <= O.kare_sayisi(s) <= 362 for s in (.5, 3, 3.04, 4.7, 8, 11.3, 14.9, 15, 20)))
try: O.seslendir([{"metin": "a", "cikti": "x"}]); d("inmeden ses istenirse söyler", False)
except O.Hata as e: d("inmeden ses istenirse söyler", "inmedi" in str(e))
# --- 2.9.79: ses üretimi yarıda bırakılabilir
import json as js_, sys as sy_, time as ti_, tempfile as te_
from pathlib import Path as Pt_
sa = Pt_(te_.mkdtemp()) / "_oyuncu_ses.py"; sa.write_text("import json,sys,time\nj=json.load(sys.stdin)\nfor x in j['isler']:\n    print(json.dumps({'cikti':x['cikti'],'sn':1.5}),flush=True); time.sleep(float(x.get('bekle') or 0))\n", "utf-8")
O.ses_hazir, O._py, O.__file__ = lambda: True, lambda: sy_.executable, str(sa.with_name("oyuncu.py"))
r_ = O.seslendir([{"metin": "a", "cikti": "x"}, {"metin": "b", "cikti": "y"}]); d("ses listesi döner", r_ == {"x": 1.5, "y": 1.5}, r_)
t_ = ti_.time(); r_ = O.seslendir([{"metin": "a", "cikti": "x", "bekle": 30}, {"metin": "b", "cikti": "y"}], iptal=lambda: ti_.time() - t_ > 1); d("«dur» denince hemen kesilir, biten kalır", ti_.time() - t_ < 6 and r_ == {"x": 1.5}, (ti_.time() - t_, r_))
print("SONUÇ", "HATA %d" % len(h) if h else "HATASIZ"); sys.exit(bool(h))
