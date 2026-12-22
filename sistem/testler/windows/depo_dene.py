"""Gerçek Windows: C:\\BilginDepo'da eski Depo çalışırken egemen-kur.ps1 (telefon parçası, iTunes, adb dahil), sonra telefondan «Güncelle» (sahte GitHub)."""
import http.server, json, os, re, shutil, socket, subprocess, sys, threading, time, traceback, urllib.request, http.cookiejar
from pathlib import Path
S = Path(__file__).resolve().parents[2]; K = Path(r"C:\BilginDepo"); V = Path(r"C:\veri\BilginDepo"); h = 0
def d(ad, k, ek=""):
    global h
    h += not k; print("SNC", "OK " if k else "HATA", ad, str(ek)[-1500:].replace("\n", " / ") if not k or ek else "", flush=True)
def kos(*a, **k): return subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
for p in ("Notlar", "Blog", "Dosyalar", "Ses", "KORGUN-YEDEK", ".sistem", ".cop", "Uyeler"): (V / p).mkdir(parents=True, exist_ok=True)
(V / ".bilgin-depo").write_text('{"kimlik":"d"}'); (K / "gizli").mkdir(parents=True); (K / "sunucu-denetim").mkdir(); (K / "depo-kok.txt").write_text(str(V) + "\nd\n")
a = subprocess.run(["git", "archive", "--format=zip", "-o", r"C:\eski.zip", "f164584", "sistem/depo"], cwd=S.parent); shutil.unpack_archive(r"C:\eski.zip", r"C:\eski"); shutil.copytree(r"C:\eski\sistem\depo", K / "depo")
kos(sys.executable, "-m", "venv", K / "venv"); PY = K / "venv/Scripts/python.exe"
r = kos(PY, "-m", "pip", "install", "-q", "starlette", "httpx", "cryptography", "uvicorn", "python-multipart", "websockets", "numpy", "pillow", "faster-whisper", "onnxruntime", "tokenizers", "psutil"); print(r.stderr[-300:])
E = dict(os.environ, DEPO_DENEME="1", DEPO_GUNCELLE_API="http://127.0.0.1:5899", PYTHONUTF8="1", DEPO_YEREL_AG="0"); E.pop("PYTHONPATH", None)
r = kos(PY, "-c", "from depo import kimlik as K, vt; vt.ac(); K.kullanici_ekle('furkan','deneme.parola1')", cwd=K, env=E); print(r.stdout[-300:], r.stderr[-800:])
def dongu():
    while not DUR:
        with open(K / "gunluk.txt", "ab") as f: subprocess.run([str(PY), "-m", "depo"], cwd=K, env=E, stdout=f, stderr=f, stdin=subprocess.DEVNULL)
        time.sleep(5)
DUR = []; threading.Thread(target=dongu, daemon=True).start()
A = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def ist(y, j=None, zor=True):
    q = urllib.request.Request("http://127.0.0.1:5800" + y, None if j is None else json.dumps(j).encode(), {"Content-Type": "application/json", "X-Depo": "1"})
    try:
        with A.open(q, timeout=120) as c: return json.loads(c.read())
    except urllib.error.HTTPError as e: return {"HATA": e.code, "g": e.read().decode("utf-8", "replace")[:300]}
def saglik():
    try: return ist("/saglik")["surum"]
    except Exception: return None
def bekle(f, sn):
    b = time.time()
    while time.time() - b < sn:
        try:
            x = f()
            if x: return x
        except Exception: pass
        time.sleep(2)
try:
    ESK = bekle(saglik, 90); d("eski Depo açık", ESK, (ESK, (K / "gunluk.txt").read_text("utf-8", "replace")[-600:]))
    ist("/api/giris", {"ad": "furkan", "parola": "deneme.parola1"})
    for i in range(20): n = ist("/api/notlar", {"baslik": "N%d" % i}); ist("/api/not/%d/satir" % (n.get("id") or n["not"]["id"]), {"metin": "satır %d ğüşİ" % i, "tur": "yazi"})
    pk = Path(r"C:\pk\EGEMEN-KURULUM"); pk.mkdir(parents=True); shutil.copytree(S / "depo", pk / "depo"); shutil.copy(S / "kurulum/egemen-kur.ps1", pk)
    t = time.time(); r = kos("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", pk / "egemen-kur.ps1", stdin=subprocess.DEVNULL); print("KURULUM %d sn\n" % (time.time() - t), r.stdout[-5000:], r.stderr[-1500:], flush=True)
    d("elle kurulum: 2.3.0 çalışıyor", saglik() == "2.3.0", saglik()); d("iPhone yedeği hazır (iTunes sürücüsü + kütüphane)", "iPhone yedeği hazır" in r.stdout); d("Android yedeği hazır", "Android yedeği hazır" in r.stdout); d("PostgreSQL", "PostgreSQL hazır" in r.stdout)
    j = ist("/api/telefon?cihaz=1"); d("telefon sayfası: üç parça da kurulu, liste boş", j.get("kurulu") == {"iphone": True, "android": True, "surucu": True} and j["cihazlar"] == [], j)
    g = kos("powershell", "-NoProfile", "-Command", "Get-Service 'Apple Mobile Device Service' | % { $_.Status.ToString() + ' ' + $_.StartType }; (Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*' | ? { $_.DisplayName -match 'Apple|iTunes|Bonjour' } | % { $_.DisplayName + ' ' + $_.DisplayVersion }) -join ', '"); print("SNC     apple", g.stdout.replace("\n", " / "))
    # telefon yedeği: taklit iPhone ile Windows'ta baştan sona (uzun yol, süreç, silme, junction)
    T = S / "testler/telefon"; O = K / "telefon-ortami"
    ts = kos(O / "Scripts/python.exe", "-X", "utf8", "-c", "import sys; sys.path.insert(0, r'%s'); import sahte_yedek as Y; print(Y.yap(r'C:\\ty', 'UDID-1', 'abcd1234'))" % T); print(ts.stderr[-600:])
    kod = "import json,sys; sys.stdin=__import__('io').StringIO(json.dumps({'is':'incele','yedek':r'C:\\ty\\UDID-1','sifre':'abcd1234','gecici':r'C:\\ty'})+'\\n'); sys.argv=['x']; import runpy; runpy.run_path(r'%s', run_name='__main__')" % (K / "depo/telefon_kos.py")
    kod2 = json.dumps({"is": "incele", "yedek": r"C:\ty\UDID-1", "sifre": "abcd1234", "gecici": r"C:\ty"}) + "\n"
    r = subprocess.run([str(O / "Scripts/python.exe"), "-X", "utf8", str(K / "depo/telefon_kos.py")], input=kod2.encode(), capture_output=True); s = r.stdout.decode("utf-8", "replace"); d("şifreli yedek Windows'ta açıldı, sayıldı", '"WhatsApp mesajı": 5231' in s and '"eksik": 0' in s, s[-700:] + r.stderr.decode("utf-8", "replace")[-500:]); d("çözülmüş geçici dosya kalmadı", os.listdir(r"C:\ty") == ["UDID-1"], os.listdir(r"C:\ty"))
    # Güncelle düğmesi
    G = Path(r"C:\gh"); shutil.copytree(S, G / "sistem", ignore=shutil.ignore_patterns("tanitim-ham", "testler")); ay = G / "sistem/depo/ayar.py"; ay.write_bytes(re.sub(rb'(?m)^SURUM = "[^"]+"', b'SURUM = "9.0.1"', ay.read_bytes()))
    kos(sys.executable, "-X", "utf8", G / "sistem/kurulum/surum_yap.py", "deneme")
    class B(http.server.BaseHTTPRequestHandler):
        def log_message(s, *a): pass
        def do_GET(s):
            p = G / s.path[42:]
            b = b"a" * 40 if s.path == "/commits/main" else p.read_bytes() if p.is_file() else None
            s.send_response(200 if b is not None else 404); s.send_header("Content-Length", str(len(b or b""))); s.end_headers(); s.wfile.write(b or b"")
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5899), B).serve_forever, daemon=True).start()
    j = ist("/api/guncelle?bak=1"); d("yeni sürüm görüldü", j.get("yeni") == "9.0.1", j); j = ist("/api/guncelle", {"surum": "9.0.1"}); d("telefondan başlatıldı", j.get("suruyor"), j)
    def bit(): j = ist("/api/guncelle"); return None if j["suruyor"] else j
    time.sleep(5); j = bekle(bit, 600); ck = (K / "guncelle/cikti.txt").read_text("utf-8", "replace") if (K / "guncelle/cikti.txt").exists() else ""; d("Depo kendini 9.0.1'e yükseltti", saglik() == "9.0.1" and j and j["son_is"]["tamam"], (saglik(), j, ck[-900:])); print("GÜNCELLEME ÇIKTISI", ck[-1800:])
    n = ist("/api/notlar"); d("20 not yerinde", json.dumps(n, ensure_ascii=False).count('"N') >= 20, str(n)[:200])
except Exception: d("beklenmedik", False, traceback.format_exc())
print((K / "gunluk.txt").read_text("utf-8", "replace")[-1500:]); print("SNC SONUÇ", "HATASIZ" if not h else "HATA %d" % h); DUR.append(1); os._exit(bool(h))
