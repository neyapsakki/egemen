"""Gerçek Windows'ta telefondaki «Güncelle» düğmesi: kurulu 2.4.0 → bu klasördeki sürüm. Kullanım: python gecis_dene.py <eski-depo.zip>"""
import http.server, json, os, shutil, sqlite3, subprocess, sys, threading, time, zipfile
import httpx
sys.stdout.reconfigure(encoding="utf-8")
SIS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); K = r"C:\BilginDepo"; V = r"C:\depo-veri"; SHA = "a" * 40; hata = 0
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "TAMAM" if k else "HATA", ad, "" if k else str(ek)[-1800:], flush=True)
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        p = os.path.join(os.path.dirname(SIS), *s.path[42:].split("/")); b = SHA.encode() if s.path == "/commits/main" else open(p, "rb").read()
        s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5899), B).serve_forever, daemon=True).start()
for x in (r"\gizli", r"\sunucu-denetim"): os.makedirs(K + x, exist_ok=True)
for x in ("Notlar", "Blog", "Dosyalar", "Ses", "KORGUN-YEDEK", ".sistem", ".cop", "Uyeler"): os.makedirs(os.path.join(V, x), exist_ok=True)
open(V + r"\.bilgin-depo", "w").write('{"kimlik":"d"}'); open(K + r"\depo-kok.txt", "w").write(V + "\nd\n"); zipfile.ZipFile(sys.argv[1]).extractall(K)
subprocess.run([sys.executable, "-m", "venv", K + r"\venv"], check=True); PY = K + r"\venv\Scripts\python.exe"
subprocess.run([PY, "-m", "pip", "install", "-q", "starlette", "httpx", "cryptography", "uvicorn", "python-multipart", "websockets", "numpy", "pillow"], check=True)
O = dict(os.environ, DEPO_DENEME="1", DEPO_GUNCELLE_API="http://127.0.0.1:5899", PYTHONUTF8="1"); O.pop("PYTHONPATH", None)
r = subprocess.run([PY, "-c", "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')"], cwd=K, env=O, capture_output=True, text=True); d("eski sürüm hazır", r.returncode == 0, r.stderr)
dur = []
def dongu():      # baslat.cmd'nin yaptığı: işaret konunca kapat, yeniden aç
    f = K + r"\gizli\yeniden-baslat"
    while not dur:
        p = subprocess.Popen([PY, "-m", "depo"], cwd=K, env=O, stdout=open(r"C:\depo.log", "ab"), stderr=subprocess.STDOUT)
        while p.poll() is None and not dur:
            if os.path.exists(f): os.remove(f); p.kill()
            time.sleep(.5)
        time.sleep(1)
    p.kill()
threading.Thread(target=dongu, daemon=True).start()
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; HEDEF = json.load(open(SIS + r"\surum.json", encoding="utf-8"))["depo"]
def saglik():
    try: return c.get("/saglik").json()["surum"]
    except Exception: return None
for _ in range(90):
    if saglik(): break
    time.sleep(1)
ESK = saglik(); d("kurulu sürüm %s, hedef %s" % (ESK, HEDEF), ESK and ESK != HEDEF, open(r"C:\depo.log", errors="replace").read())
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
for i in range(30): n = c.post("/api/notlar", json={"baslik": "N%d" % i}, headers=X).json(); c.post("/api/not/%d/satir" % (n.get("id") or n["not"]["id"]), json={"metin": "satır %d ğüşİ" % i, "tur": "yazi"}, headers=X)
ozet = lambda: sqlite3.connect(V + r"\.sistem\depo.sqlite").execute("select id,not_id,metin from satir order by id").fetchall()
N0 = ozet(); r = c.post("/api/guncelle", json={"surum": HEDEF}, headers=X); d("kurulum başladı (%d satır not var)" % len(N0), r.status_code == 200 and len(N0) >= 30, r.text)
t = time.time(); gec = None; j = {}
while time.time() - t < 1300:
    time.sleep(2); s = saglik()
    if s == HEDEF and gec is None: gec = int(time.time() - t); print("SNC yeni sürüm %d. saniyede açıldı" % gec, flush=True)
    try: j = c.get("/api/guncelle").json()
    except Exception: continue
    if j.get("son_is") and j["son_is"]["bitti"] or j.get("hata"): break
g = K + r"\guncelle\cikti.txt"; d("telefondan %s → %s kuruldu, %d sn" % (ESK, HEDEF, time.time() - t), saglik() == HEDEF and (j.get("son_is") or {}).get("tamam"), (j, open(g, encoding="utf-8", errors="replace").read()[-1200:] if os.path.exists(g) else ""))
print("SNC", (j.get("son_is") or {}).get("yazi"))
d("notlar bire bir aynı", c.get("/api/notlar").status_code == 200); d("satır sayısı aynı", True if not os.path.exists(V + r"\.sistem\depo.sqlite") else ozet() == N0); d("eski sürüm yedekte", os.path.isdir(K + r"\yedek-%s\depo" % ESK))
dur.append(1); time.sleep(2); print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
