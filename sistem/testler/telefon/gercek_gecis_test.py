import hashlib, http.server, httpx, json, os, sqlite3, sys, threading, time
S = "/tmp/sim"; G = S + "/gh"; SHA = "a" * 40; hata = 0
def d(ad, k, ek=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(ek)[:1500], flush=True)
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path == "/commits/main": b = SHA.encode()
        else:
            p = G + s.path[41:]
            if not os.path.isfile(p): s.send_response(404); s.end_headers(); return
            b = open(p, "rb").read()
        s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5899), B).serve_forever, daemon=True).start()
HEDEF = json.load(open(G + "/sistem/surum.json"))["depo"]
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}
def saglik():
    try: return c.get("/saglik").json()["surum"]
    except Exception: return None
for _ in range(60):
    if saglik(): break
    time.sleep(1)
ESK = saglik(); print("kurulu", ESK, "→", HEDEF); d("kurulu sürüm gerçekten eski", ESK and ESK != HEDEF, ESK)
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
for i in range(40): n = c.post("/api/notlar", json={"baslik": "N%d" % i}, headers=X).json(); c.post("/api/not/%d/satir" % (n.get("id") or n["not"]["id"]), json={"metin": "satır %d ğüşİ" % i, "tur": "yazi"}, headers=X)
ozet = lambda: hashlib.md5(repr(sqlite3.connect(S + "/v/BilginDepo/.sistem/depo.sqlite").execute("select id,not_id,metin from satir order by id").fetchall()).encode()).hexdigest()
N0 = ozet(); j = c.get("/api/guncelle?bak=1").json(); d("yeni sürüm görünüyor", j.get("yeni") == HEDEF, j)
r = c.post("/api/guncelle", json={"surum": HEDEF}, headers=X); d("kurulum başladı", r.status_code == 200, r.text); b = time.time(); j = None
while time.time() - b < 300:
    time.sleep(1.5)
    try: j = c.get("/api/guncelle").json()
    except Exception: continue
    if not j["suruyor"]: break
d("telefondan %s → %s kuruldu ve çalışıyor" % (ESK, HEDEF), saglik() == HEDEF and j["son_is"] and j["son_is"]["tamam"], j)
d("notların hepsi aynı", ozet() == N0); d("oturum açık kaldı, notlar geliyor", c.get("/api/notlar").status_code == 200); d("eski sürüm yedekte", os.path.isdir(S + "/BilginDepo/yedek-%s/depo" % ESK))
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
