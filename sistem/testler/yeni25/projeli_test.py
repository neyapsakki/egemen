"""2.9.28 — kopyalanan projede değişen dosya varsa projenin kendisi de denetlenir (kalan denemeyle «hazır» denmesin)."""
import os, sys, tempfile
from pathlib import Path
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"))
from bilgin_ekip import uzman as U
h = 0
def k(ad, ok, *e):
    global h
    print("✔" if ok else "✘", ad, *(() if ok else e)); h += not ok
T = Path(tempfile.mkdtemp()); s = T / "proje/app/src/main/java/com/x"; s.mkdir(parents=True); a = s / "A.kt"; a.write_text("x"); g = T / "proje/settings.gradle"; g.write_text("")
l = U.projeli([str(a)]); k("Kotlin değişti → proje eklendi", l[0] == str(g) and str(a) in l, l); k("iki kez eklenmez", U.projeli([str(a), str(g)]).count(str(g)) == 1); k("projesiz dosyaya karışmaz", U.projeli([str(T / "b.kt"), str(T / "c.py")]) == [str(T / "b.kt"), str(T / "c.py")])
sor = []; U.denetle = lambda p, *a_, **q: (sor.append(str(p)), (False, "studyo", "✘ 2 deneme kaldı\n- OturumTest") if str(p).endswith("settings.gradle") else (None, "", ""))[1]
r = U.kontroller([str(a)]); k("kalan deneme işin «kaldı» sayılmasını sağlar", r and r[0][1] is False and "OturumTest" in r[0][2], r)
print("HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)
