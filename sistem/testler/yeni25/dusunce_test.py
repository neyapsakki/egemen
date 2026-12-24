"""2.9.3: ajanın düşüncesi adımlar arasında korunur; sunucu kabul etmezse eski düzen; gerçek HTTP üzerinden, akışla."""
import http.server, json, os, sys, tempfile, threading, urllib.request
from pathlib import Path
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, kodcu as K
ayar.klasorleri_hazirla(); hata = 0; GEL = []; RED = [False]
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
class S(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *a): pass
    def do_POST(s):
        g = s.rfile.read(int(s.headers["Content-Length"])); GEL.append(json.loads(g)); n = len(GEL)
        if RED[0] and b"reasoning_content" in g: v = b'{"error":"olmaz"}'; s.send_response(500); s.send_header("Content-Length", str(len(v))); s.end_headers(); s.wfile.write(v); return
        p = [{"reasoning_content": "Önce Oturum'u "}, {"reasoning_content": "düzelteceğim %d." % n}, {"tool_calls": [{"index": 0, "id": "c%d" % n, "function": {"name": "read", "arguments": '{"filePath":"a.kt"}'}}]}]
        v = b"".join(b"data: " + json.dumps({"choices": [{"index": 0, "delta": x, "finish_reason": None}]}).encode() + b"\n\n" for x in p) + b'data: {"choices":[{"index":0,"delta":{},"finish_reason":"tool_calls"}]}\n\ndata: [DONE]\n\n'
        s.send_response(200); s.send_header("Content-Type", "text/event-stream"); s.send_header("Content-Length", str(len(v))); s.end_headers(); s.wfile.write(v)
sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S); threading.Thread(target=sv.serve_forever, daemon=True).start()
V = K.Vekil("http://127.0.0.1:%d" % sv.server_address[1], seviye="low", butce=512, en_cok=1000)
T = [{"type": "function", "function": {"name": "read", "parameters": {}}}]
def sor(m): r = urllib.request.urlopen(urllib.request.Request(V.adres + "/v1/chat/completions", data=json.dumps({"messages": m, "tools": T, "stream": True}).encode(), headers={"Content-Type": "application/json"}), timeout=20); return r.status, r.read()
M = [{"role": "system", "content": "s"}, {"role": "user", "content": "düzelt"}]; sor(M)
A = lambda n: [{"role": "assistant", "content": None, "tool_calls": [{"id": "c%d" % n, "type": "function", "function": {"name": "read", "arguments": "{}"}}]}, {"role": "tool", "tool_call_id": "c%d" % n, "content": "x"}]
sor(M + A(1)); a = [x for x in GEL[1]["messages"] if x["role"] == "assistant"][0]; d("önceki düşünce geri konur", a.get("reasoning_content") == "Önce Oturum'u düzelteceğim 1.", a)
sor(M + A(1) + A(2)); d("bütün adımlarınki, aynı hâliyle", [x.get("reasoning_content") for x in GEL[2]["messages"] if x["role"] == "assistant"] == ["Önce Oturum'u düzelteceğim 1.", "Önce Oturum'u düzelteceğim 2."])
sor(M + A(1) + [{"role": "user", "content": "yeni istek"}]); d("yeni istekten önceki düşünceler gönderilmez", not [x for x in GEL[3]["messages"] if "reasoning_content" in x])
RED[0] = True; n = len(GEL); k, v = sor(M + A(1)); d("sunucu kabul etmezse düşüncesiz yeniden sorulur, istek düşmez", k == 200 and b"tool_calls" in v and len(GEL) == n + 2 and V.dusunce_kapali, (k, len(GEL) - n)); sor(M + A(1)); d("sonra hiç gönderilmez", "reasoning_content" not in json.dumps(GEL[-1]))
# resim için model inerken yarım kalan akış
class S2(S):
    def do_POST(s):
        s.rfile.read(int(s.headers["Content-Length"])); s.send_response(200); s.send_header("Content-Type", "text/event-stream"); s.send_header("Transfer-Encoding", "chunked"); s.end_headers()
        p = b"data: " + json.dumps({"choices": [{"index": 0, "delta": {"tool_calls": [{"index": 0, "id": "r1", "function": {"name": "bilgin_resim_uret", "arguments": '{"istem":"ekmek"}'}}]}, "finish_reason": None}]}).encode() + b"\n\n"
        s.wfile.write(b"%x\r\n%s\r\n" % (len(p), p)); s.wfile.flush(); time.sleep(BEK[0]); s.connection.close(); s.close_connection = True
    def finish(s): pass
BEK = [1]; import time; sv2 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), S2); sv2.handle_error = lambda *a: None; threading.Thread(target=sv2.serve_forever, daemon=True).start(); V.kapat()
IND = []; V = K.Vekil("http://127.0.0.1:%d" % sv2.server_address[1], seviye="low", butce=512, en_cok=1000, kart=lambda i: IND.append((i, V.acik)) or True)
t = time.time(); k, v = sor(M); d("yarım kalan akış düzgün bitirilir (%.1f sn)" % (time.time() - t), k == 200 and time.time() - t < 6 and b'"finish_reason":"tool_calls"' in v and v.rstrip().endswith(b"[DONE]"), v[-300:])
BEK[0] = 2; th = threading.Thread(target=sor, args=(M,)); th.start(); time.sleep(.5); V.kart_islemi("birak"); d("kart, süren akış bitmeden boşaltılmaz", IND[-1] == ("birak", 0), IND); V.kart_islemi("al")
V.kapat(); print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
