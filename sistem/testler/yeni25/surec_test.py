"""2.8.1: dış programın torunları da kapanır — süre dolunca, normal bitince ve başlatan süreç öldürülünce (iş 167'nin indirmesi derleyici kilidini saatlerce tuttu)."""
import os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
K = Path(tempfile.mkdtemp()); P = str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"); sys.path.insert(0, P); os.environ["BILGIN_EKIP_KOK"] = str(K)
from bilgin_ekip import surec
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:600], flush=True)
iz = K / "iz.txt"; TORUN = "import time,sys\nwhile 1:\n open(r'%s','a').write('x'); time.sleep(.1)" % iz
(K / "t.py").write_text(TORUN); ANA = "import subprocess,sys,time; subprocess.Popen([sys.executable, r'%s']); print('ana', flush=True); time.sleep(%%s)" % (K / "t.py")
def yasiyor():
    a = iz.stat().st_size if iz.exists() else 0; time.sleep(1.2); return (iz.stat().st_size if iz.exists() else 0) > a
kod, o, e = surec.kos([sys.executable, "-c", "import sys; print(sys.stdin.read()+'ç'); sys.exit(3)"], girdi=b"abc", env=dict(os.environ, PYTHONIOENCODING="utf-8")); d("çıktı, girdi, çıkış kodu", kod == 3 and o.decode("utf-8").strip() == "abcç", (kod, o, e))
t = time.time()
try: surec.kos([sys.executable, "-c", ANA % 60], sure=2); d("süre", False)
except subprocess.TimeoutExpired: d("süre dolunca biter (%.1f sn)" % (time.time() - t), time.time() - t < 6)
d("süre dolunca torun da kapanır", iz.exists() and not yasiyor())
t = time.time(); r = surec.kos([sys.executable, "-c", ANA % 1], sure=30); d("bitince arkada süreç kalmaz (%.1f sn)" % (time.time() - t), not yasiyor())
import threading, types; bb = types.SimpleNamespace(iptal=False); surec.ISLER.append(bb); threading.Timer(1.5, lambda: setattr(bb, "iptal", True)).start(); t = time.time()
try: surec.kos([sys.executable, "-c", ANA % 60], sure=60); d("bırakma", False)
except subprocess.TimeoutExpired: d("iş bırakılınca beklenen program hemen kapanır (%.1f sn)" % (time.time() - t), time.time() - t < 5 and not yasiyor())
surec.ISLER.clear()
if os.name == "nt":      # başlatan süreç (araç sunucusu) zorla kapatılınca da
    p = subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, r'%s'); from bilgin_ekip import surec; surec.kos([sys.executable, '-c', %r], sure=60)" % (P, ANA % 60)]); time.sleep(4); v = yasiyor(); p.kill(); time.sleep(1); d("başlatan öldürülünce torunlar da ölür", v and not yasiyor())
    s = K / "studyo" / "x"; s.mkdir(parents=True); shutil.copy2(r"C:\Windows\System32\PING.EXE", s / "eskikalan.exe"); p = subprocess.Popen([str(s / "eskikalan.exe"), "-n", "60", "127.0.0.1"], stdout=subprocess.DEVNULL); time.sleep(1); l = surec.artik_temizle(K); d("açılışta stüdyodan kalan kapatılır", "eskikalan.exe" in l and p.wait(5) is not None, l); d("başkasına dokunmaz", surec.artik_temizle(K) == [])
from bilgin_ekip.uzman import studyo
d("stüdyo aynı yoldan", studyo.kos([sys.executable, "-c", "print('merhaba')"]) == (0, "merhaba") and studyo.kos(["olmayan-program"])[0] == 127 and studyo.kos([sys.executable, "-c", "import time; time.sleep(9)"], sure=1)[0] == 124)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
