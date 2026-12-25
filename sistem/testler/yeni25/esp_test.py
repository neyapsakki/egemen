"""2.9.20: ESP32 derleyicisi arkada iner; iş onu kesmez, hazır değilse «derlendi» denmez."""
import os, sys, tempfile, threading, time
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, isci
from bilgin_ekip.uzman import studyo as S
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
p = S.py("gomulu"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text("x"); G = []; KOD = [1, 1, 0]
def kos(a, cwd=None, sure=600, env=None, girdi=None): G.append((str(a[-1]), sure)); return (KOD.pop(0) if KOD else 0), "RAM: 10%"
S.kos = kos; PR = K / "p"; (PR / "src").mkdir(parents=True); (PR / "src/main.cpp").write_text("void setup(){}void loop(){}"); (PR / "platformio.ini").write_text("[env:e]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\n")
S.ESP_BEKLE = 1; r = S.denetle(PR / "platformio.ini"); d("hazır değilken derlendi denmez, indirme başlatılmaz", r[0] is None and "ilk kez iniyor" in r[1] and not G, (r, G))
d("güncelleme indirmeyi kesmez", not isci._esp_iniyor()); S._ESP_KILIT.acquire(); d("indirme sürerken güncelleme bekler", isci._esp_iniyor() and S.esp_kur() is False); S._ESP_KILIT.release()
dl = S._pio() / ".cache/downloads"; dl.mkdir(parents=True); (dl / "tmpabc").write_bytes(b"0" * 3_000_000); (dl / "aa11").write_text("paket"); (dl / "bb.yarim").write_bytes(b"0"); (dl / "bb.parca").write_text('{"url":"u","boy":400000000,"bitti":[0,1,2]}'); d("inen boy söylenir", "25 / 400 MB" in S.esp_durum(), S.esp_durum()); (dl / "bb.yarim").unlink(); (dl / "bb.parca").unlink()
ok = S.esp_kur(); d("üç kez dener, hazır olunca artıkları siler, paketleri bırakır", ok and S.esp_hazir() and len(G) == 3 and G[0][1] >= 3600 and not (dl / "tmpabc").exists() and (dl / "aa11").exists(), (ok, G)); n = len(G); d("bir daha inmez", S.esp_kur() and len(G) == n)
r = S.denetle(PR / "platformio.ini"); d("hazırken her zamanki gibi derler", r[0] is True, r)
# parçalı indirici: kopan hat, kaldığı yerden sürme, bozuk dosya
import hashlib, http.server, socketserver
sys.path.insert(0, str(S.KIT)); import pio_surdur as PS; PS.PARCA, PS.KOL = 1 << 16, 3; PS.time.sleep = lambda x: None; V = os.urandom(1_000_003); OZ = hashlib.sha256(V).hexdigest(); IS_ = []; KOP = [0]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        r = s.headers.get("Range"); a, b = [int(x) for x in r[6:].split("-")] if r else (0, len(V) - 1); IS_.append((a, b))
        if KOP[0] == 2 and b - a > 0: s.send_response(500); s.end_headers(); return
        s.send_response(206); s.send_header("Content-Range", "bytes %d-%d/%d" % (a, b, len(V))); s.send_header("Content-Length", str(b - a + 1)); s.end_headers()
        if KOP[0] == 1 and b - a > 0 and len(IS_) % 3 == 0: s.wfile.write(V[a:a + 500]); s.connection.close(); return
        s.wfile.write(V[a:b + 1])
W = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=W.serve_forever, daemon=True).start(); u = "http://127.0.0.1:%d/x" % W.server_port
KOP[0] = 1; PS.indir(u, str(K / "x1"), OZ); d("kopan hatta tamamlanır", (K / "x1").read_bytes() == V)
import json; PC = (len(V) + PS.PARCA - 1) // PS.PARCA; (K / "x2.yarim").write_bytes(V[:PS.PARCA * 10] + bytes(len(V) - PS.PARCA * 10)); (K / "x2.parca").write_text(json.dumps({"url": u, "boy": len(V), "bitti": list(range(10))})); KOP[0] = 0; IS_.clear(); PS.indir(u, str(K / "x2"), OZ); d("kaldığı yerden sürer", (K / "x2").read_bytes() == V and len(IS_) == PC - 10 + 1 and not (K / "x2.parca").exists(), (len(IS_), PC))
KOP[0] = 2
try: PS.indir(u, str(K / "x3"), OZ); d("sunucu bozuksa hata", False)
except OSError as e: d("sunucu bozuksa hata, yarım dosya teslim edilmez", "yarım kaldı" in str(e) and not (K / "x3").exists(), e)
KOP[0] = 0
try: PS.indir(u, str(K / "x4"), "0" * 64); d("bozuk özet", False)
except OSError as e: d("özet tutmazsa kabul edilmez", "özet" in str(e) and not (K / "x4").exists() and not (K / "x4.yarim").exists())
print("HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
