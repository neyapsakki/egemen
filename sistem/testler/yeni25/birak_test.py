"""2.9.21 (iş 234): ajan öldürüldükten sonra arkada kalan program boruyu tutsa da iş biter."""
import os, subprocess, sys, tempfile, threading, time
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, isnesnesi, motor as M
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
# ana süreç kendi iş nesnesinin dışına kaçan (Linux'ta: yeni oturum) bir çocuk bırakır; çocuk boruyu 40 sn tutar
UY = "import time; time.sleep(40)"
ANA = "import subprocess,sys,time,json; f=%s; subprocess.Popen([sys.executable,'-c',%r], **f); print(json.dumps({'part':{'type':'text','text':'selam'}}),flush=True); time.sleep(60)" % ("dict(creationflags=0x01000000|0x8)" if os.name == "nt" else "dict(start_new_session=True)", UY)
def kos(iptal_sn):
    (K / "isler/5").mkdir(parents=True, exist_ok=True); b = N(iptal=False, is_id=5, calisma=K / "isler/5", olay=lambda *a: None); c = M.Calisma() if hasattr(M, "Calisma") else N(oturum=None, metin=[], hatalar=[], araclar=[], son_arac=0, gezilen=set(), buyuk={}, okunan={}, stderr="", son_hatalar=[])
    p = isnesnesi.baslat([sys.executable, "-c", ANA], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)
    if iptal_sn: threading.Timer(iptal_sn, lambda: setattr(b, "iptal", True)).start()
    t = time.time(); M._izle(b, p, c, 100 if iptal_sn else 30); isnesnesi.kapat(p); return time.time() - t, c
s, c = kos(2); d("bırakılan iş %.0f sn'de biter (arkadaki 40 sn sürse de)" % s, s < 22 and c.durma == "iptal" and c.metin == ["selam"], (s, c.__dict__))
# olağan bitişte satır kaybolmaz
p = subprocess.Popen([sys.executable, "-c", "print('\\n'.join('{\"n\":%d}' % i for i in range(500)))"], stdout=subprocess.PIPE); l = list(M._satirlar(p.stdout, lambda: False)); d("olağan bitişte bütün satırlar okunur", len(l) == 500, len(l))
# kapıdaki denetim de bırakılınca hemen biter
from bilgin_ekip import surec, uzman
(K / "isler/6").mkdir(parents=True); (K / "isler/6/yavas.xlsx").write_text("x"); gercek = sys.executable
yav = K / "yavas.py"; yav.write_text("import time; time.sleep(30)")
eski = surec.kos; surec.kos = lambda a, **k: eski([gercek, str(yav)], **k)
b = N(iptal=False); surec.BU.b = b; threading.Timer(2, lambda: setattr(b, "iptal", True)).start(); t = time.time(); r = uzman.denetle(K / "isler/6/yavas.xlsx"); s = time.time() - t
d("denetim bırakılınca %.1f sn'de biter" % s, s < 6 and r[0] is None and r[2] == "iş bırakıldı", (s, r))
surec.kos, b.iptal = eski, False; r = uzman.denetle(K / "isler/6/yavas.xlsx"); d("denetim çıktısı okunur", bool(r[2]), r)
print("HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
