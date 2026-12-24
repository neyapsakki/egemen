"""Ajan kullanıcının programını kapatamaz, tarayıcı kaydına bakamaz: kural + GERÇEK OpenCode ile akışta durdurma (çalışmadan önce)."""
import http.server, json, os, shutil, sys, tempfile, threading
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="yasak_")); os.environ["BILGIN_EKIP_KOK"] = str(T); B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program"))
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
from bilgin_ekip import guvenlik as G, kodcu as K
Y = lambda ad, **a: G.arac_yasagi(ad, a)
for k in ("Start-Process chrome https://www.youtube.com", "Start-Process notepad.exe not.txt", "start excel", "Start-Process https://x.com", "Get-Process chrome | Stop-Process -Force", "taskkill /F /IM msedge.exe", "taskkill /im python.exe /f", "Stop-Process -Name explorer", "$p = Get-Process msedge; $p | % { $_.Kill() }", "pkill -f chrome", "Stop-Process -Name python -Force", 'Copy-Item "$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\\Default\\History" x.db', "Get-ChildItem $env:APPDATA\\Mozilla\\Firefox\\Profiles -Recurse", "sqlite3 places.sqlite .tables", 'gc "C:\\Users\\a\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Login Data"'): d("yasak: " + k[:60], Y("bash", command=k), k)
for k in ("Stop-Process -Id 4312", "$p = Start-Process python server.py -PassThru; Start-Sleep 2; Stop-Process -Id $p.Id", "python -m bilgin_ekip.masa kapat YouTube", "Get-Process | sort CPU", "npm test", "python kill_test.py", 'chrome --headless --user-data-dir="E:\\is\\Chrome\\User Data" --screenshot', "taskkill /PID 512 /T /F", "echo cookies.txt", "Start-Process python server.py", "Start-Process chrome -ArgumentList '--headless','--screenshot'", "npm start excel-okur", "adb kill-server", "git log --oneline"): d("serbest: " + k[:60], not Y("bash", command=k), Y("bash", command=k))
d("süreç aracı: yalnız liste", Y("masaustu_Process", mode="kill", name="chrome.exe") and not Y("masaustu_Process", mode="list")); d("kapısı olmayan araçlar", Y("masaustu_PowerShell", command="dir") and Y("masaustu_Registry", mode="get") and not Y("masaustu_Click", loc=[1, 2]) and not Y("masaustu_App", mode="switch", name="chrome") and Y("masaustu_App", mode="launch", name="notepad")); d("dosya aracıyla da bakamaz", Y("read", filePath="C:\\Users\\a\\AppData\\Roaming\\Mozilla\\Firefox\\Profiles\\x\\logins.json") and not Y("read", filePath="E:\\is\\a.py"))
j = {"tools": [{"type": "function", "function": {"name": n, "description": "x", "parameters": {}}} for n in ("bash", "masaustu_PowerShell", "masaustu_Process", "masaustu_Snapshot")]}; K.arac_kisalt(j); d("modele gösterilmez", [t["function"]["name"] for t in j["tools"]] == ["bash", "masaustu_Snapshot"], j)
gelen, SENARYO = [], []
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_GET(self): v = b'{"data":[{"id":"m"}]}'; self.send_response(200); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); gelen.append(j); p = lambda x, f=None: b"data: " + json.dumps({"id": "x", "object": "chat.completion.chunk", "created": 1, "model": "m", "choices": [{"index": 0, "delta": x, "finish_reason": f}]}).encode() + b"\n\n"
        if j.get("tools") and SENARYO:
            kom, par = SENARYO.pop(0); a = json.dumps({"command": kom, "description": "dene"}); n = "c%d" % len(gelen); v = p({"role": "assistant", "tool_calls": [{"index": 0, "id": n, "type": "function", "function": {"name": "bash", "arguments": "" if par else a}}]})
            if par: v += b"".join(p({"tool_calls": [{"index": 0, "function": {"arguments": a[i:i + par]}}]}) for i in range(0, len(a), par))
            v += p({}, "tool_calls")
        else: v = p({"role": "assistant", "content": "tamam"}) + p({}, "stop")
        v += b"data: [DONE]\n\n"; self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Content-Length", str(len(v))); self.end_headers()
        for i in range(0, len(v), 700): self.wfile.write(v[i:i + 700]); self.wfile.flush()
OC = os.environ.get("OC") or "/tmp/oc/node_modules/.bin/opencode"
if os.path.exists(OC):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); (T / "ayar.json").write_text(json.dumps({"model": {"ad": "m", "adres": "http://127.0.0.1:%d" % s.server_port, "baglam": 65536}, "kod": {"opencode": OC}}))
    from bilgin_ekip import ayar, motor as M, araclar as A
    ayar.klasorleri_hazirla()
    for ad, par in (("parça parça gelen çağrı", 7), ("tek satırda gelen çağrı", 0)):
        gelen.clear(); b = A.Baglam("o%d" % par, T / "isler" / ("o%d" % par), olay=lambda x, t="adim": False); iz, iz2 = T / ("yasak%d" % par), T / ("serbest%d" % par); SENARYO[:] = [("touch %s; pkill -f chrome.exe" % iz, par), ("touch %s" % iz2, par)]
        c = M.opencode(b, "dene", b.calisma, profil="kod", sure=120); g = json.dumps(gelen, ensure_ascii=False)
        d(ad + ": yasak komut HİÇ çalışmadı", not iz.exists() and c.vekil.get("yasak"), (iz.exists(), c.vekil.get("yasak"))); d(ad + ": model nedenini okudu ve sürdü", "YAPILMADI (kural)" in g and "tamam" in "".join(c.metin), (g[-600:], c.metin, c.hatalar)); d(ad + ": serbest komut çalıştı", iz2.exists(), [m for m in gelen[-1]["messages"][-3:]])
else: print("   (OpenCode yok; akış bölümü atlandı)")
shutil.rmtree(T, ignore_errors=True); print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
