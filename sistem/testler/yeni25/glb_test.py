"""2.7.2 (iş 142): glTF metre + Y yukarıdır; doğru GLB'ye «0,08 birim» denmez, STEP yanlış denetçiye gitmez."""
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program")); os.chdir(tempfile.mkdtemp()); import trimesh
from bilgin_ekip import uzman; from bilgin_ekip.uzman import ucboyut as U
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:500], flush=True)
b = trimesh.creation.box((80, 60, 70)); b.export("k.stl"); U.cevir("k.stl", "iyi.glb"); b.export("mm.glb")
r = U.denetle("iyi.glb", [80, 60, 70]); d("doğru GLB mm olarak okunur", r[0] and "80 × 60 × 70 mm" in r[2][0], r); r = U.denetle("mm.glb", [80, 60, 70]); d("mm yazılmış GLB: ölçü tamam, uyarı var", r[0] and any("1000 kat" in x for x in r[2]), r)
r = U.denetle("iyi.glb", [80, 60, 75]); d("yanlış ölçü yine yakalanır", not r[0], r); d("STL aynı", U.denetle("k.stl", [80, 60, 70])[0]); Path("x.step").write_text("bozuk"); d("STEP stüdyo denetçisine gider", U.main(["denetle", "x.step"]) in (0, 1) and uzman._modul("x.step") == "studyo")
print("HATASIZ" if not hata else "HATA"); sys.exit(bool(hata))
