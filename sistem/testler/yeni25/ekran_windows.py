"""2.6.0: bilgisayar işinde 5 saniyede bir ekran resmi (yalnız iş klasöründe)."""
import os, sys, tempfile, threading, time, subprocess
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import isci, ayar, kabul
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:500], flush=True)
b = N(calisma=K / "isler/5"); b.calisma.mkdir(parents=True); ek = kabul.kilit_klasoru(b) / "ekran"
s = threading.Event(); isci.Isci._ekrani_izle({"tur": "uretim", "metin": "vardiya çizelgesi yap"}, b, s); d("masaüstü işi değilse çekmez", not ek.exists())
t = threading.Thread(target=isci.Isci._ekrani_izle, args=({"tur": "uretim", "metin": "bilgisayarda not defterini aç"}, b, s)); t.start(); time.sleep(7); p = subprocess.Popen(["notepad.exe"]); time.sleep(7); s.set(); t.join(8); p.kill()
l = sorted(ek.glob("*.jpg")); d("ekran değişince yeni resim", 1 <= len(l) <= 4 and all(x.stat().st_size > 3000 for x in l), l); print("SNC", [(x.name, x.stat().st_size) for x in l]); d("iş bitince durur", not t.is_alive())
print("HATASIZ" if not hata else "HATA"); sys.exit(bool(hata))
