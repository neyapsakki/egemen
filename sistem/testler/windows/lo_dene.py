import os, subprocess, sys, tempfile, json, time
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"; sys.path.insert(0, str(R))
from bilgin_ekip.uzman import excel
g = Path(tempfile.mkdtemp()); d = g / "ornek.xlsm"; env = dict(os.environ, PYTHONPATH=str(R), PYTHONUTF8="1")
subprocess.run([sys.executable, str(R / "bilgin_ekip/yetenekler/excel-program/scripts/ornek_program.py"), str(d)], capture_output=True, text=True, env=env)
L = R / "bilgin_ekip/uzman/_lo.py"; asil = L.read_text(encoding="utf-8")
def dene(etiket, bicim, metin=asil, n=4):
    L.write_text(metin.replace('"bicim": bicim', '"bicim": bicim').replace("cik = {\"tamam\": False", "t00 = time.time(); cik = {\"tamam\": False").replace("        if \"disposed\" in cik[\"hata\"]", "        cik['an'] = round(time.time() - t00, 1); cik['asil'] = str(e)[:200]\n        if \"disposed\" in cik[\"hata\"]"), encoding="utf-8")
    for i in range(n):
        t = time.time(); r = excel._calistir(d, [{"makro": "Program.SelfTest"}], True, 120, bicim)
        print("EN", etiket, i, "%.1f" % (time.time() - t), json.dumps(r)[:420], flush=True)
dene("eski", "eski"); dene("gorunmez", "gorunmez"); dene("kartsiz", "kartsiz")
dene("yalniz-ortam", "kartsiz", asil.replace("            f.write(XCU)", "            f.write(XCU.split('<item')[0] + '</oor:items>')"))
dene("yalniz-xcu", "kartsiz", asil.replace("        ortam.update(KARTSIZ)", "        pass"))
dene("gizli-ac", "kartsiz", asil.replace("Hidden=not g.get(\"makro_izni\")", "Hidden=True"))
Path(r"C:\sonuc").mkdir(exist_ok=True); Path(r"C:\sonuc\x.txt").write_text("x")
