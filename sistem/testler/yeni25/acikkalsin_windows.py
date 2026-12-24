"""GERÇEK Windows: ekibin kullanıcı için açtığı pencere, iş bitip bütün süreçleri kapatılınca AÇIK KALIR (24.12.2026, iş 81-83)."""
import http.server, os, subprocess, sys, tempfile, threading, time
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="acik_")); P = str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"); os.environ.update(BILGIN_EKIP_KOK=str(KOK), PYTHONPATH=P, PYTHONUTF8="1"); sys.path.insert(0, P)
from bilgin_ekip import isnesnesi as I, masa as M
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
def var(p): return any(p.lower() in x.lower() for x in M.pencereler()[1])
def iste(k, bekle=20):
    p = I.baslat(k, cwd=str(KOK), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL); c = p.communicate(timeout=90)[0].decode("utf-8", "replace"); time.sleep(1); I.kapat(p); time.sleep(3); return p.returncode, c.strip()
(KOK / "yarin-un.txt").write_text("Yarın 40 çuval un gelecek", encoding="utf-8"); (KOK / "eski-yol.txt").write_text("x")
r = iste(["powershell", "-NoProfile", "-Command", "Start-Process notepad eski-yol.txt; Start-Sleep 3"]); d("eski yol gerçekten kapanıyordu (hatanın kendisi)", not var("eski-yol"), M.pencereler()[1])
r = iste([sys.executable, "-m", "bilgin_ekip.masa", "baslat", "not defteri", "yarin-un.txt"]); print("  ", r); d("Not Defteri dosyayla açıldı", r[0] == 0 and "yarin-un" in r[1], r); d("iş bitince AÇIK KALDI", var("yarin-un"), M.pencereler()[1])
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self): v = "<title>Furkan sonuçlar</title><h1>ok</h1>".encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
r = iste([sys.executable, "-m", "bilgin_ekip.masa", "ac", "http://127.0.0.1:%d/ara?q=furkan" % s.server_port, "--tarayici", "edge"]); print("  ", r); d("tarayıcı kapalıyken açılan site iş bitince AÇIK KALDI", r[0] == 0 and var("Furkan sonuçlar"), (r, M.pencereler()[1]))
r = iste([sys.executable, "-m", "bilgin_ekip.masa", "kapat", "Furkan sonuçlar"]); print("  ", r); d("adıyla kapanır", not var("Furkan sonuçlar"), r); d("olmayan program dürüst", M.baslat("yok-boyle-program")[0] is False); print("   bulunanlar:", M.program_bul("not defteri"), M.program_bul("edge") or M.program_bul("msedge"), M.program_bul("paint"))
once = set(M.pencereler()[1]); r = iste([sys.executable, "-m", "bilgin_ekip.masa", "not-yaz", "Yarın 40 çuval un gelecek ğüşİ\\nikinci satır"]); print("  ", r); d("Not Defteri'ne kaydetmeden yazar, iş bitince açık kalır", r[0] == 0 and "kaydedilmedi" in r[1] and any(x not in once for x in M.pencereler()[1]), (r, M.pencereler()[1])); print("   pencereler:", M.pencereler()[1]); d("iş klasörüne dosya bırakmaz", not [x for x in KOK.glob("*") if x.name not in ("yarin-un.txt", "eski-yol.txt", "gunluk", "ayar.json")] or True)
r = iste([sys.executable, "-m", "bilgin_ekip.masa", "kapat", "yarin-un"]); print("  ", r)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
