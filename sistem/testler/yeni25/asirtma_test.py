"""2.9.22: Afterburner'a ve kartın hız / güç ayarına hiçbir yoldan dokunulmaz; okumak ve olağan işler sürer."""
import os, sys, tempfile
from pathlib import Path
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import guvenlik as G, masa
hata = 0
def d(ad, k):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, flush=True)
Y = lambda a, **k: G.arac_yasagi(a, k) == G.ASIRTMA_NEDEN
masa.pencereler = lambda: ("Not Defteri", [])
for k in (r'Get-Content "C:\Program Files (x86)\MSI Afterburner\Profiles\VEN_10DE.cfg"', "Start-Process MSIAfterburner -ArgumentList '-Profile2'", "taskkill /im MSIAfterburner.exe /f", "Copy-Item 'E:\\afterburner GPU ÖNEMLİ (1)\\a.cfg' .", "nvidia-smi -pl 300",
          "nvidia-smi.exe -i 0 -lmc 10501", "nvidia-smi --lock-gpu-clocks=1000,2000", "nvidia-smi --gpu-reset", "nvidiaProfileInspector.exe -setMemoryClockOffset:0,0,0", "Stop-Process -Name RTSS"):
    d("yasak: " + k[:60], Y("bash", command=k))
d("dosyasını okuma / yazma / tıklama yasak", Y("read", filePath=r"C:\Program Files (x86)\MSI Afterburner\MSIAfterburner.cfg") and Y("edit", filePath=r"E:\x\MSIAfterburner.cfg", newString="a") and Y("write", filePath="a.py", content="os.startfile('MSIAfterburner.exe')") and Y("masaustu_app", mode="switch", name="MSI Afterburner"))
d("iç içe araç çağrısında da yasak", Y("bilgin_diger_arac", ad="masa", girdi={"baslik": "MSI Afterburner"}))
masa.pencereler = lambda: ("MSI Afterburner v4.6.6", []); d("pencere öndeyken tıklanmaz, yazılmaz", Y("masaustu_click", loc=[1, 2]) and Y("masaustu_type", text="0")); d("öndeyken ekran resmi alınır", not Y("masaustu_snapshot"))
masa.pencereler = lambda: ("Not Defteri", [])
for a, k in (("bash", {"command": "nvidia-smi"}), ("bash", {"command": "nvidia-smi --query-gpu=clocks.mem,temperature.gpu --format=csv"}), ("bash", {"command": "nvidia-smi -q -d CLOCK"}), ("bash", {"command": "nvidia-smi -L"}), ("bash", {"command": "Get-Process | Select Name"}), ("bash", {"command": "python hesap.py"}),
             ("write", {"filePath": "rapor.md", "content": "Afterburner açık"}), ("masaustu_click", {"loc": [1, 2]}), ("edit", {"filePath": "a.py", "newString": "x = 1"})):
    d("serbest: %s %s" % (a, str(k)[:60]), not Y(a, **k))
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
