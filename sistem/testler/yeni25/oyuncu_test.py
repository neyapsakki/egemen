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
print("SONUÇ", "HATA %d" % len(h) if h else "HATASIZ"); sys.exit(bool(h))
