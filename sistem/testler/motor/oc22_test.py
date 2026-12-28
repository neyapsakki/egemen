"""2.2 — GERÇEK OpenCode 1.19.3 + sahte model sunucusu: uzmanlık sistem mesajına giriyor mu, uzun istek standart girişten gidiyor mu, yeni araçlar görünüyor mu."""
import http.server, json, os, sys, tempfile, threading, shutil
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="oc22_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
gelen = []
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_GET(self):
        v = b'{"data":[{"id":"m"}]}'; self.send_response(200); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
    def do_POST(self):
        j = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); gelen.append(j)
        son = j["messages"][-1]
        def p(d, f=None): return b"data: " + json.dumps({"id": "x", "object": "chat.completion.chunk", "created": 1, "model": "m", "choices": [{"index": 0, "delta": d, "finish_reason": f}]}).encode() + b"\n\n"
        if j.get("tools") and son["role"] == "user" and "ARACI DENE" in json.dumps(son, ensure_ascii=False):
            v = p({"role": "assistant", "tool_calls": [{"index": 0, "id": "c1", "type": "function", "function": {"name": "bilgin_beceri_ac", "arguments": json.dumps({"ad": "yok-boyle"})}}]}) + p({}, "tool_calls")
        else:
            v = p({"role": "assistant", "content": "tamam"}) + p({}, "stop")
        v += b"data: [DONE]\n\n"
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Content-Length", str(len(v))); self.end_headers(); self.wfile.write(v)
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
sys.path.insert(0, "/home/claude/ekip/program")
OC = os.environ.get("OC", "/tmp/bkok/opencode/1.19.3/opencode")
(T / "ayar.json").write_text(json.dumps({"model": {"ad": "m", "adres": "http://127.0.0.1:%d" % s.server_port, "baglam": 65536}, "kod": {"opencode": OC}}))
from bilgin_ekip import ayar, motor as M, araclar as A
ayar.klasorleri_hazirla()
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:900], flush=True)
b = A.Baglam("o1", T / "isler" / "o1", olay=lambda x, t="adim": False)
c = M.opencode(b, "kısa istek ARACI DENE", b.calisma, profil="kod", kilit_blok="KİLİT\n\n<uzmanlik>EXCEL USTASI METNİ\n</uzmanlik>", sure=120)
ar = [j for j in gelen if j.get("tools")]
d("ajan çalıştı", "tamam" in "".join(c.metin), (c.metin, c.hatalar, c.stderr))
sis = json.dumps(ar[0]["messages"][0], ensure_ascii=False) if ar else ""
d("uzmanlık sistem mesajında", ar and ar[0]["messages"][0]["role"] == "system" and "EXCEL USTASI METNİ" in sis and "KİLİT" in sis, sis[-300:])
ad = {t["function"]["name"] for t in ar[0]["tools"]} if ar else set()
d("yeni araçlar ajanın listesinde", {"bilgin_denetle", "bilgin_beceri_ac", "bilgin_satir_duzenle", "bilgin_diger_arac"} <= ad, ad)      # 2.5: belge_ara, web_ara… «diger_arac» arkasında (istem kısa kalsın)
import bilgin_ekip.bilgin_mcp as _BM; _t = open(_BM.__file__, encoding="utf-8").read(); d("az kullanılanlar «diger_arac» ile çağrılır", all('"%s"' % x in _t for x in ("belge_ara", "belge_oku", "web_ara")))
d("araç çağrısı gerçekten çalıştı", any("Böyle beceri yok" in json.dumps(j, ensure_ascii=False) for j in gelen))
d("araçsız (başlık) istekte uzmanlık yok", all("EXCEL USTASI" not in json.dumps(j, ensure_ascii=False) for j in gelen if not j.get("tools")))
gelen.clear()
uzun = "BAŞ " + "çok uzun belge satırı ğüşıöç %d\n" * 1 % 1 + "x" * 60000 + "\nSON-İŞARET"
c = M.opencode(b, uzun, b.calisma, profil="kod", sure=120)
t = json.dumps([j for j in gelen if j.get("tools")][:1], ensure_ascii=False)
d("60 bin harflik istek eksiksiz ulaştı (standart giriş)", "SON-İŞARET" in t and "x" * 60000 in t and "ğüşıöç" in t, (len(t), c.hatalar, c.stderr[-400:]))
shutil.rmtree(T, ignore_errors=True)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
