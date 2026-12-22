"""2.2.1: çalışan modeli yanlışlıkla kapatan ekran kartı denetimi (22.12.2026 11:00, asıl bilgisayar).
Sahte llama-server, gerçek b13029 gibi günlüğe ekran kartını HİÇ yazmaz; sahte nvidia-smi doluluğu bildirir.
Çalıştırma: python ekran_karti_test.py"""
import json, os, stat, sys, tempfile, time
from pathlib import Path
W = Path(tempfile.mkdtemp()); (W / "bin").mkdir()
os.environ["BILGIN_EKIP_KOK"] = str(W / "kok"); os.environ["PATH"] = "%s:%s" % (W / "bin", os.environ["PATH"])
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip" / "program"))
DOLU = W / "dolu"; DOLU.write_text("900")
(W / "bin/nvidia-smi").write_text('#!/bin/bash\nd=$(cat %s)\necho "NVIDIA GeForce RTX 4090, 24564, $((24564-d)), 610.47, 40, 1"\n' % DOLU)
(W / "bin/llama-server").write_text('''#!%s
import http.server, json, os, sys, time
a = sys.argv; port = int(a[a.index("--port") + 1]); kip = open("%s").read().strip()
print("0.00.193.528 I srv    load_model: loading model"); sys.stdout.flush()
if kip == "gec":            # önceki modelin belleği geç boşalıyor
    time.sleep(1.2); open("%s", "w").write("900"); time.sleep(1.5)
if kip != "islemci":
    open("%s", "w").write("21900")
print("0.06.265.023 I srv  server_on_li: listening on http://127.0.0.1:%%d" %% port); sys.stdout.flush()
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *x): pass
    def c(s, j):
        b = json.dumps(j).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.c({"status": "ok"})
    def do_POST(s):
        s.rfile.read(int(s.headers["Content-Length"]))
        s.c({"choices": [{"message": {"content": "tamam"}}], "usage": {"completion_tokens": 5, "prompt_tokens": 5}, "timings": {"predicted_per_second": 90.0 + ("--moe-cache-mib" in a) * -5, "prompt_per_second": 2000.0}})
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
''' % (sys.executable, W / "kip", DOLU, DOLU))
for f in ("nvidia-smi", "llama-server"):
    os.chmod(W / "bin" / f, 0o755)
from bilgin_ekip import ayar, model
(W / "m.gguf").write_text("x")
ayar.yaz({"model": {"sunucu": str(W / "bin/llama-server"), "dosya": str(W / "m.gguf"), "adres": "http://127.0.0.1:8397"}})
hata = 0
def bak(ad, k):
    global hata; hata += not k; print("%s %s" % ("✔" if k else "✘", ad))
def kos(kip, dolu):
    (W / "kip").write_text(kip); DOLU.write_text(str(dolu)); s = model.Sunucu(); ok = s.baslat("ana"); acik = s.calisiyor_mu(); s.durdur(); return ok, acik, s.son_hata
ok, acik, h = kos("kart", 900); bak("günlükte kart yazmasa da kartta çalışan model AÇIK kalıyor", ok and acik)
ok, acik, h = kos("gec", 21900); bak("önceki modelin belleği geç boşalınca yanılmıyor", ok and acik)
ok, acik, h = kos("islemci", 900); bak("gerçekten işlemciye düşen model açılmış sayılmıyor, nedeni yazıyor", not ok and "KULLANMIYOR" in h)
(W / "kip").write_text("kart"); DOLU.write_text("900")
asil = model.Sunucu.durdur      # model kapanınca kart boşalır
def d(self):
    asil(self); DOLU.write_text("900")
model.Sunucu.durdur = d
r = model.ayar_bul(bildir=lambda m: None); bak("hız ölçümü baştan sona bitiyor", r["ok"] and len(r["sonuclar"]) == 6)
bak("en sade hızlı ayar seçilip kaydediliyor", ayar.oku()["olcum"]["secilen"].startswith("temel") and ayar.oku()["model"]["ek_bayraklar"] == [])
os.remove(W / "bin/nvidia-smi"); model.nvidia = lambda: None
ok, acik, h = kos("islemci", 900); bak("kart ölçülemiyorsa çalışan model kapatılmıyor", ok and acik)
print("HATA: %d" % hata if hata else "HATASIZ"); sys.exit(bool(hata))
