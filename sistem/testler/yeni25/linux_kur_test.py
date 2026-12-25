"""Ekip 2.9.48: Linux kurulumu — kaynak doğrulama, ayrı kutu, kaldığı yerden sürme (Windows komutları taklit)."""
import hashlib, io, json, os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
os.environ["BILGIN_KOK"] = tempfile.mkdtemp()
from bilgin_ekip import ayar
ayar.KOK = Path(os.environ["BILGIN_KOK"])
from bilgin_ekip.uzman import linux_kur as K
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:500], flush=True)
MSI, UB = b"msi" * 1000, b"ubuntu" * 1000; OZ = {"imza": "Valid\nCN=Microsoft Corporation, O=Microsoft Corporation, L=Redmond", "msi": hashlib.sha256(MSI).hexdigest(), "kutu": "DISK 0\nKAYIT 0\nPE 127\nKAPI yok\nSON", "dene": "PIP TAMAM\nMASAUSTU TAMAM", "kur": 0}
class R(io.BytesIO):
    status = 200; headers = {}
    def __init__(s, b): super().__init__(b); s.headers = {"Content-Length": str(len(b))}
ISTEK = []
def ac(r, timeout=0):
    u = r if isinstance(r, str) else r.full_url; ISTEK.append(u)
    if u == K.WSL_SURUM: return R(json.dumps({"assets": [{"name": "wsl.2.9.1.0.arm64.msi", "browser_download_url": "https://github.com/microsoft/WSL/releases/download/2.9.1/wsl.2.9.1.0.arm64.msi", "digest": "sha256:0"}, {"name": "wsl.2.9.1.0.x64.msi", "browser_download_url": "https://github.com/microsoft/WSL/releases/download/2.9.1/wsl.2.9.1.0.x64.msi", "digest": "sha256:" + OZ["msi"]}]}).encode())
    if u.endswith(".x64.msi"): return R(MSI)
    if u.endswith("SHA256SUMS"): return R(("%s *%s\n" % (hashlib.sha256(UB).hexdigest(), K.UBUNTU_AD)).encode())
    if u.endswith(K.UBUNTU_AD): return R(UB)
    raise AssertionError(u)
K.urllib.request.urlopen = ac
D = {"wsl": False, "dagitim": False}; KOM = []
def kos(k, girdi=None, sure=120, satir=None):
    KOM.append((k, girdi)); s = " ".join(k)
    if k[1:2] == ["--version"]: return (0, "WSL sürümü: 3.0.5.0") if D["wsl"] else (1, "Usage: wsl.exe")
    if k[0] == "powershell": return 0, OZ["imza"]
    if k[0] == "msiexec.exe": D["wsl"] = OZ["kur"] in (0, 3010); return OZ["kur"], ""
    if k[1:3] == ["-l", "-q"]: return 0, K.AD if D["dagitim"] else ""
    if "--import" in k: D["dagitim"] = True; return 0, ""
    if "hazirla.sh" in s: [satir(x) for x in ("ADIM 45 Paket listesi alınıyor", "bir şey", "ADIM 95 Deneniyor")]; return 0, ""
    time.sleep = lambda *_: None
    if "/proc/mounts" in s: return 0, OZ["kutu"]
    if "egemen-masa" in s: return 0, "HAZIR"
    if "pgrep -fx" in s: return 0, "VAR"
    if "PIP TAMAM" in s: return 0, OZ["dene"]
    return 0, ""
K._kos = kos
def temizle(): K._D.clear(); D.update(wsl=False, dagitim=False); KOM.clear(); ISTEK.clear(); import shutil; shutil.rmtree(K.yer(), ignore_errors=True)
d("başta kurulu değil", not K.durum()["hazir"] and "kurulmadı" in K.durum()["metin"])
OZ["msi"] = "0" * 64; d("özeti tutmayan paket kurulmaz", K.kur() is False and not any(k[0] == "msiexec.exe" for k, _ in KOM), KOM); OZ["msi"] = hashlib.sha256(MSI).hexdigest()
temizle(); i_, OZ["imza"] = OZ["imza"], "NotSigned\n"; d("imzasız paket kurulmaz", K.kur() is False and not any(k[0] == "msiexec.exe" for k, _ in KOM)); OZ["imza"] = "Valid\nCN=Baska, O=Baska Sirket"; d("başka şirketin imzası kabul edilmez", K.kur() is False and not any(k[0] == "msiexec.exe" for k, _ in KOM)); OZ["imza"] = i_
temizle(); OZ["kutu"] = "DISK 1\nKAYIT 0\nPE 127\nSON"; d("Windows diski görünürse sürmez", K.kur() is False and not any("hazirla.sh" in " ".join(k) for k, _ in KOM) and "ayrılamadı" in K._D["hata"], K._D); OZ["kutu"] = "DISK 0\nKAYIT 1\nPE 0\nSON"; d("Windows programı çalışabiliyorsa sürmez", K.kur() is False and "ayrılamadı" in K._D["hata"]); OZ["kutu"] = "DISK 0\nKAYIT 0\nPE 127\nKAPI yok\nSON"
n = len([u for u in ISTEK if u.endswith(K.UBUNTU_AD)]); OZ["dene"] = "olmadı"; d("deneme geçmezse «hazır» denmez", K.kur() is False and not K.durum()["hazir"]); OZ["dene"] = "PIP TAMAM\nMASAUSTU TAMAM"
d("kaldığı yerden sürer, yeniden indirmez", K.kur() is True and len([u for u in ISTEK if u.endswith(K.UBUNTU_AD)]) == n == 1, (n, ISTEK))
d("hazır yazıldı", K.durum() == {"hazir": True, "metin": "", "yuzde": 100}, K.durum()); K._D.clear(); d("yeniden açılınca hatırlar", K.durum()["hazir"] and K.kur() is True)
kutu = next(g for k, g in KOM if "wsl.conf" in " ".join(k)).decode(); d("kutu ayarı", "[automount]\nenabled=false" in kutu and "[interop]\nenabled=false" in kutu)
k = K.ac(); d("ekrana dosya kapısından bağlanır (ağ kapısı yok)", "UNIX-CONNECT:" in k[-1] and not any("0.0.0.0" in x or "TCP" in x for x in k), k)
s = (Path(K.__file__).with_name("linux_hazirla.sh")).read_text("utf-8"); d("masaüstü ağ kapısı açmaz", "-rfbport=-1" in s and "-rfbunixmode 0600" in s and "\r" not in s)
H = []; K._ham = lambda k, g=None, sure=0: (H.append((k, g)), (0, b"\x89PNG" + b"x"))[1]
f = Path(tempfile.mkdtemp()) / "a b'c.txt"; f.write_bytes(b"\x00\xff veri"); K.ver(f); d("dosya Linux'a bozulmadan gider, ad kaçışlı", H[-1][1] == b"\x00\xff veri" and "a b'\\''c.txt" in H[-1][0], H[-1]); K.ekran(f.with_name("e.png")); d("masaüstü resmi", f.with_name("e.png").read_bytes().startswith(b"\x89PNG"))
import contextlib, io as _io; o = _io.StringIO(); K._D.clear(); K._D.update(hazir=False, metin="iniyor")
with contextlib.redirect_stdout(o): r = K._ana(["ic", "ls"])
d("hazır değilken komut çalıştırmaz, söyler", r == 1 and "hazır değil" in o.getvalue())
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
