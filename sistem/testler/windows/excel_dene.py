import os, subprocess, sys, tempfile, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"; sys.path.insert(0, str(R)); K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
from bilgin_ekip.uzman import excel
x = K / "ornek.xlsm"; subprocess.run([sys.executable, str(R / "bilgin_ekip/yetenekler/excel-program/scripts/ornek_program.py"), str(x)], env=dict(os.environ, PYTHONPATH=str(R), PYTHONUTF8="1"), check=True)
g = 0; ILK = excel._calistir; say = []
def sayan(*a): say.append(1); return ILK(*a)
excel._calistir = sayan
for i in range(10):
    b = time.time(); n = len(say); r = excel.makro_dene(x, ["Program.SelfTest"]); iyi = r and r[0].get("sonuc") is True; g += bool(iyi); print("SNC", "OK" if iyi else "HATA", i, "açılış", len(say) - n, "%.1f sn" % (time.time() - b), "" if iyi else r, flush=True)
d = excel.denetle(x); print("SNC denetle", d[0], str(d)[:300]); print("SNC SONUÇ %d/10" % g); sys.exit(0 if g == 10 and d[0] is True else 1)
