"""2.2.2: windows-mcp 0.9 «serve» yazılmadan açılmıyor (22.12.2026 11:38, asıl bilgisayar). Sahte paket aynı kuralı uygular."""
import os, sys, tempfile
from pathlib import Path
W = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(W)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"))
from bilgin_ekip import ayar, mcp_kopru, platform_kur as P
(W / "sahte/windows_mcp").mkdir(parents=True); (W / "sahte/windows_mcp/__init__.py").write_text("")
(W / "sahte/windows_mcp/__main__.py").write_text('''import sys
if sys.argv[1:] != ["serve"]:
    sys.exit("Error: Missing command.")
from mcp.server.fastmcp import FastMCP
m = FastMCP("sahte")
@m.tool()
def Snapshot() -> str:
    return "ekran"
m.run()
''')
k = W / "mcp/masaustu"; (k / "bin").mkdir(parents=True); (k / "kurulu.txt").write_text(mcp_kopru.HAZIR["masaustu"]["paket"])
(k / "bin/python").write_text('#!/bin/bash\nPYTHONPATH=%s exec %s "$@"\n' % (W / "sahte", sys.executable)); os.chmod(k / "bin/python", 0o755)
mcp_kopru.HAZIR["masaustu"].pop("python")
bozuk = {"mcp": {"sunucular": {"kirik": {"etkin": True, "komut": ["/yok/arac"], "uzmanlar": []}, "masaustu": {"etkin": True, "komut": [str(k / "bin/python"), "-m", "windows_mcp"]}}}}
ayar.yaz(bozuk); hata = 0
def d(ad, x):
    global hata; hata += not x; print("✔" if x else "✘", ad)
y = []
d("canlıdaki eski kayıtla (serve yok) açılmıyor", not P.mcp_dene(y.append, "masaustu"))
d("yeni kod düzeltiyor; başka araç kırık olsa da «hazır» diyor", P.masaustu_ac(sys.executable, y.append))
m = ayar.oku()["mcp"]["sunucular"]["masaustu"]
d("ayara serve yazıldı, araç açık", m["komut"][-1] == "serve" and m["etkin"]); d("her adımda onay kuralı duruyor", m["onay"] == "hepsi" and m["ortam"]["ANONYMIZED_TELEMETRY"] == "false")
(W / "sahte/windows_mcp/__main__.py").write_text("raise SystemExit(1)")
d("açılamazsa başarısız der ve kapalı yazar", not P.masaustu_ac(sys.executable, y.append) and not ayar.oku()["mcp"]["sunucular"]["masaustu"]["etkin"])
print("HATA: %d" % hata if hata else "HATASIZ"); os._exit(bool(hata))
