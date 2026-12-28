import json, os, sys, threading, http.server, urllib.request, tempfile
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import kodcu
gelen = []
class U(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        gelen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        for i in range(3):
            self.wfile.write(b"data: {\"i\": %d}\n\n" % i); self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")
    def do_GET(self):
        v = b'{"data":[{"id":"x"}]}'
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), U); threading.Thread(target=s.serve_forever, daemon=True).start()
v = kodcu.Vekil("http://127.0.0.1:%d" % s.server_address[1])
hata = []
def ok(k, ad): print(("✔ " if k else "✘ ") + ad); (not k) and hata.append(ad)
ok(v.adres.startswith("http://127.0.0.1:"), "yalnız 127.0.0.1")
govde = {"model": "x", "stream": True, "messages": [{"role": "user", "content": "a"},
         {"role": "assistant", "content": None, "reasoning_content": None, "tool_calls": [{"id": "1", "type": "function", "function": {"name": "write", "arguments": None}}]},
         {"role": "tool", "tool_call_id": "1", "content": "ok"}]}
r = urllib.request.urlopen(urllib.request.Request(v.adres + "/v1/chat/completions", data=json.dumps(govde).encode(), headers={"Content-Type": "application/json"}))
cikti = r.read().decode()
m = gelen[-1]["messages"][1]
ok(m["content"] == "" and "reasoning_content" not in m and m["tool_calls"][0]["function"]["arguments"] == "{}", "null içerik düzeltildi")
ok(cikti.count("data:") == 4 and "[DONE]" in cikti, "akış olduğu gibi geldi")
ok(json.loads(urllib.request.urlopen(v.adres + "/v1/models").read())["data"][0]["id"] == "x", "GET iletilir")
v.kapat()
try:
    urllib.request.urlopen(v.adres + "/v1/models", timeout=2); ok(False, "kapandı")
except OSError: ok(True, "iş bitince kapandı")
print("SONUÇ:", "HATASIZ" if not hata else hata)
