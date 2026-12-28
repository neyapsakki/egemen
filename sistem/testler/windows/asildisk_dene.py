import json, os, sys, tempfile, threading, time
from pathlib import Path
S = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(S)); T = Path(tempfile.mkdtemp()); V = T / "BilginDepo"
for a in ("Notlar", "Blog", "Dosyalar", "Ses", ".sistem", ".cop"): (V / a).mkdir(parents=True)
(V / ".bilgin-depo").write_text('{"kimlik":"d"}'); os.environ.update(DEPO_KOK=str(V), DEPO_DENEME="1", DEPO_GIZLI_DOSYA=str(T / "g.json"))
from depo import vt, asildisk as A
vt.ac(); print("SNC", "OK  " if A.durum() == {"var": False} else "HATA", "Depo: klasör yokken")
K = T / "ASIL-DISKI"; K.mkdir(); (K / "sinir.json").write_bytes(b'\xef\xbb\xbf{"gb":12}'); (K / "durum.json").write_text('{"dolu_gb":5,"sinir_gb":12,"zaman":1}')
with vt.Islem() as c: vt.ayar_yaz(c, "uye_min_bos_gb", 0)
f = open(K / "sinir.json"); threading.Timer(1, f.close).start(); t = time.time(); d = A.sinir_yaz(14, "x"); print("SNC", "OK  " if d["bekleyen"] and json.loads((K / "sinir.json").read_text())["gb"] == 14 and time.time() - t > .3 else "HATA", "Depo: Asıl okurken de sınır yazılıyor %.1f sn" % (time.time() - t), d)
