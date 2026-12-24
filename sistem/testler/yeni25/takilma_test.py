"""Kapanmayan program: baştan engellenir, «dene» komutuyla sınanır, yine de takılan komut kesilir ve iş sürer (24.12.2026, iş 86)."""
import http.server, json, os, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="takil_")); P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"); os.environ.update(BILGIN_EKIP_KOK=str(T), PYTHONPATH=os.path.abspath(P), PYTHONUTF8="1", no_proxy="127.0.0.1"); sys.path.insert(0, P)
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
from bilgin_ekip import dene as D, guvenlik as G
SRV = '''import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
L = []
class H(BaseHTTPRequestHandler):
    def _y(s, k, o): v = json.dumps(o, ensure_ascii=False).encode(); s.send_response(k); s.send_header("Content-Type", "application/json; charset=utf-8"); s.send_header("Content-Length", str(len(v))); s.end_headers(); s.wfile.write(v)
    def do_GET(s): s._y(200, L)
    def do_POST(s): L.append(json.loads(s.rfile.read(int(s.headers["Content-Length"])))); s._y(201, {"durum": "eklendi"})
    def log_message(s, *a): pass
ThreadingHTTPServer(("127.0.0.1", KAPI), H).serve_forever()
'''
K = T / "is"; K.mkdir(); (K / "server.py").write_text(SRV.replace("KAPI", "int(sys.argv[1])"), encoding="utf-8"); (K / "sabit.py").write_text(SRV.replace("KAPI", "18437"), encoding="utf-8"); (K / "bozuk.py").write_text("import yok_boyle_modul\nx.serve_forever()"); (K / "un.py").write_text("print(4)")
o, m = D.sunucu(str(K / "server.py"), ["GET /", 'POST /api/siparis {"ad":"Ahmet","adet":5}', "GET /api"]); d("sunucu denenir ve kapanır", o and "201" in m and '"ad": "Ahmet"' in m.split("GET /api →")[1] and "kapatıldı" in m, m)
o, m = D.sunucu(str(K / "sabit.py"), []); d("sabit kapılı program da bulunur", o and "18437" in m, m); o, m = D.sunucu(str(K / "bozuk.py"), []); d("açılmayan programın hatası söylenir", not o and "yok_boyle_modul" in m, m)
r = subprocess.run([sys.executable, "-m", "bilgin_ekip.dene", "sunucu", "server.py", "GET /"], cwd=K, capture_output=True, text=True, encoding="utf-8", timeout=60); d("komut satırından", r.returncode == 0 and "Açıldı" in r.stdout, r)
Y = lambda k: G.arac_yasagi("bash", {"command": k}, str(K)); d("açıkta başlatma engellenir", all(map(Y, ("python server.py 8080", "Start-Process python server.py -NoNewWindow", "cd . ; python -u server.py 8080 &", "Start-Process -FilePath python -ArgumentList 'server.py','8080'; python server.py 1"))), [Y("python server.py 8080")]); d("sıradan program serbest", not any(map(Y, ("python un.py 4", "python -m bilgin_ekip.dene sunucu server.py", "python -m py_compile server.py", "type server.py"))), [Y(k) for k in ("python un.py 4", "python -m py_compile server.py", "type server.py")])
OC = os.environ.get("OC") or "/tmp/oc/node_modules/.bin/opencode"; gelen, SEN = [], []
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_GET(self): v = b'{"data":[{"id":"m"}]}'; self.send_response(200); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); gelen.append(j); p = lambda x, f=None: b"data: " + json.dumps({"id": "x", "object": "chat.completion.chunk", "created": 1, "model": "m", "choices": [{"index": 0, "delta": x, "finish_reason": f}]}).encode() + b"\n\n"
        if j.get("tools") and SEN: v = p({"role": "assistant", "tool_calls": [{"index": 0, "id": "c%d" % len(gelen), "type": "function", "function": {"name": "bash", "arguments": json.dumps(SEN.pop(0))}}]}) + p({}, "tool_calls")
        else: v = p({"role": "assistant", "content": "tamam"}) + p({}, "stop")
        v += b"data: [DONE]\n\n"; self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
if os.path.exists(OC):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start(); (T / "ayar.json").write_text(json.dumps({"model": {"ad": "m", "adres": "http://127.0.0.1:%d" % s.server_port, "baglam": 65536}, "kod": {"opencode": OC}}))
    from bilgin_ekip import ayar, motor as M, araclar as A
    ayar.klasorleri_hazirla(); M.FREN["takilma_sn"] = 8; ol = []; b = A.Baglam("t1", T / "isler" / "t1", olay=lambda x, t="adim": ol.append(x)); SEN[:] = [{"command": "sleep 90", "timeout": 80000, "description": "x"}]; M.max = lambda *a: 8 if len(a) == 2 and a[0] == 8 else __builtins__.max(*a); t0 = time.time(); c = M.opencode(b, "dene", b.calisma, profil="kod", sure=120); del M.max
    d("takılan komut kesilir", c.durma == "komut_takildi" and time.time() - t0 < 60 and any("geri dönmedi" in x for x in ol), (c.durma, time.time() - t0, ol)); print("   durma:", c.durma, "%.0f sn" % (time.time() - t0))
    SEN[:] = [{"command": "sleep 12; echo bitti", "timeout": 60000, "description": "x"}]; c = M.opencode(b, "dene", b.calisma, profil="kod", sure=120); d("izin verilen süre içindeki uzun komut kesilmez", not c.durma or c.durma == "bitti", c.durma)
shutil.rmtree(T, ignore_errors=True); print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
