"""2.9.19: hedef kilidi — dokunulmayan dosya «değiştirilmiş» sayılmaz (Windows satır sonu), değiştirilen geri yazılır."""
import os, stat, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import kabul as KA
b = N(calisma=K / "7"); p, oz = KA.kilit_yaz(b, {"metin": "a\nb"}, [{"no": "M1", "metin": "x", "kontrol": None}], ["y"]); ic = p.read_text("utf-8")
h = 0
def d(ad, k): global h; h += not k; print("SNC", "✔" if k else "✘", ad, flush=True)
d("dokunulmadıysa uyarı yok", KA.kilit_denetle(b, oz, ic) is False); os.chmod(p, stat.S_IWRITE | stat.S_IREAD); p.write_bytes(b"{}"); d("değişince geri yazılır", KA.kilit_denetle(b, oz, ic) is True); d("geri yazılan özgün hâli", KA.kilit_denetle(b, oz, ic) is False)
print("HATASIZ" if not h else "HATA %d" % h, flush=True); os._exit(bool(h))
