"""2.9.1: iş döngüsünün sırası — bekleyen iş, kendi çalışmalarının arkasında birikmez; boşken kendi çalışması sürer."""
import os, shutil, sys, tempfile, threading, time
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, gelisim as G, guncelle as GU, hedef as H, isci as I, telegram as T, zamanli as Z
ayar.klasorleri_hazirla(); hata = 0; IZ = []; KUY = []; HEM = [1, 1, 1]; HED = [1] * 50
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
x = I.Isci.__new__(I.Isci); x._dur = threading.Event(); x.sohbet_ayri = True; x.model_yonet = False; x.sohbette = None; x.calisan = None; x.model_durum = ""
for a in ("nabiz", "model_ac", "sohbet_dongusu", "_nabiz_dongusu", "_anayasa", "_saglam", "_canli_indir", "bekleyen_sonuclari_gonder", "_programi_koru"): setattr(x, a, lambda *a_, **k_: None)
x._iyilestirmeler = lambda: False; ayar.gizli_oku = lambda *a: "x"; ayar.goc = lambda: []; I.Kilit = lambda: N(al=lambda: True); T.Kanal = lambda *a: N(baslat=lambda: False); Z.denetle = lambda d_: None; G.not_al = lambda i: None; G.uygun = lambda s: False; H.tohum = lambda: 0; GU.suruyor = lambda: False
def al(t):
    IZ.append("al") if KUY else None
    return {"id": KUY.pop(0)} if KUY else None
def is_yap(i): IZ.append("iş%d" % i["id"])
def hemen(s):
    if HEM: HEM.pop(); IZ.append("onar"); return True
    return False
def sira(s):
    if HED: HED.pop(); IZ.append("hedef"); (KUY.append(9) if len([z for z in IZ if z == "hedef"]) == 3 else None); return True
    return False
x.depo = N(al=al); x.is_yap = is_yap; G.hemen = hemen; H.sira = sira; KUY[:] = [1, 2]
threading.Thread(target=x.calis, daemon=True).start(); time.sleep(4); x._dur.set(); time.sleep(.5); iz = [z for z in IZ if z != "al"]
d("açılışta önce bekleyen iş", iz[0] == "iş1", iz[:12]); d("iki iş arasına en çok bir kendi çalışması girer", iz.index("iş2") == 2 and iz[1] == "onar", iz[:12]); i9 = iz.index("iş9") if "iş9" in iz else 999; d("boşken kendi çalışması art arda sürer", iz.count("hedef") >= 5, iz[:20]); d("sonradan gelen iş hemen ardından alınır", iz[i9 - 1] == "hedef" and [z for z in iz[:i9]].count("hedef") == 3, iz[:20])
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
