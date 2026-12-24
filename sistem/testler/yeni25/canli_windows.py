"""Gerçek motor (sd-cli, Windows): 2.8 komutundaki bütün seçenekleri tanıyor mu; model adresleri yerinde ve boyları doğru mu. (Ekran kartı yok: üretim denenmez.)"""
import os, shutil, sys, tempfile, urllib.request, zipfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip.uzman import canli as C, resim as R
from bilgin_ekip.uzman.iso import indir_dogrula
h = 0
def d(a, k, e=""):
    global h; h += not k; print("SNC", "✔" if k else "✘", a, "" if k else str(e)[-1500:], flush=True)
for a, (u, oz, b) in C.MODEL.items():
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"Range": "bytes=0-99", "User-Agent": "BilginEkip"}), timeout=60); d("adres ve boy: " + a, r.headers["Content-Range"].endswith("/%d" % b), r.headers["Content-Range"])
ad, u, oz = R._surum()[0]; indir_dogrula(u, oz, K / ad, lambda m: None); zipfile.ZipFile(K / ad).extractall(R.KLASOR / "motor")
print(R.motor())
from PIL import Image; Image.new("RGB", (1088, 1920), "white").save(K / "a.png")
for t in (False, True):
    kod, e = C._kos(C.komut("steam rises", K / "o.webm", "dikey", 5, 7, K / "a.png", K / "a.png", taslak=t), 300); print(e[-1200:])
    d("seçenekler tanınıyor (taslak=%s)" % t, kod != 0 and "unknown argument" not in e.lower() and "invalid" not in e.lower() and any(x in e for x in ("ltx-2.3", "gemma", "load")), e)
C.kur.__call__ if 0 else None
print("HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
