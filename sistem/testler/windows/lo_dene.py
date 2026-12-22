import os, subprocess, sys, tempfile, json
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"; sys.path.insert(0, str(R))
from bilgin_ekip.uzman import excel
g = Path(tempfile.mkdtemp()); d = g / "ornek.xlsm"; env = dict(os.environ, PYTHONPATH=str(R), PYTHONUTF8="1")
print(subprocess.run([sys.executable, str(R / "bilgin_ekip/yetenekler/excel-program/scripts/ornek_program.py"), str(d)], capture_output=True, text=True, env=env))
for b in ("kartsiz", "gorunmez", "eski"):
    print("EN", b, json.dumps(excel._calistir(d, [{"makro": "Program.SelfTest"}, {"tara": 1}], True, 120, b)), flush=True)
print("EN denetle", excel.denetle(d)); Path(r"C:\sonuc").mkdir(exist_ok=True); Path(r"C:\sonuc\x.txt").write_text("x")
