"""Depo 2.6.2 (iş 215, 219): telefon aynı isteği yeniden gönderirse iş iki kez yapılmaz, söz kaybolmaz. Gerçek deneme Depo'suyla (127.0.0.1:5800)."""
import http.server, json, sys, threading, time, uuid, httpx
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = 0; BUL = []; BEKLE = [0.0]; KIR = [False]
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(ek)[:700], flush=True)
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def _y(s, j, k=200): b = json.dumps(j).encode(); s.send_response(k); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s._y({"data": [{"id": "auto"}]})
    def do_POST(s):
        g = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); BUL.append(g); time.sleep(BEKLE[0]); s._y({"model": "sahte", "choices": [{"message": {"content": "Bu bir ekmek tarifi. Un 500 gram."}}]}) if not KIR[0] else s._y({"error": "x"}, 500)
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5901), B).serve_forever, daemon=True).start()
c = httpx.Client(base_url=U, timeout=120); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j=None: c.post(y, json=j or {}, headers=X)
def cihaz(ad): return httpx.Client(base_url=U, timeout=120, headers={"Authorization": "Bearer " + P("/api/egemen/cihaz", {"ad": ad}).json()["anahtar"]})
T, T2 = cihaz("Telefonum"), cihaz("Tablet"); P("/api/jarvis/ayar", {"adres": "http://127.0.0.1:5901/v1", "etkin": True, "model": "auto", "anahtar": "x" * 20}); time.sleep(1); c.get("/api/jarvis/durum?tazele=1")
def say(): return len([x for x in c.get("/api/notlar").json().get("notlar", [])])
def satir(ad):
    n = next((x for x in T.get("/v1/egemen/notlar").json()["notlar"] if x["baslik"] == "Telefondan"), None)
    if not n: return 0
    j = c.get("/api/not/%d" % n["id"]).json(); return sum((x.get("metin") or "") == ad for x in (j.get("satirlar") or j["not"]["satirlar"]))
i = uuid.uuid4().hex; a = T.post("/v1/egemen/not?istek_id=" + i, json={"metin": "un al"}); b = T.post("/v1/egemen/not?istek_id=" + i, json={"metin": "un al"})
d("aynı istek iki kez gelirse not bir kez yazılır, cevap aynı", a.status_code == b.status_code == 200 and a.json() == b.json() and satir("un al") == 1, (a.text, b.text, satir("un al")))
T.post("/v1/egemen/not", json={"metin": "maya al"}); T.post("/v1/egemen/not", json={"metin": "maya al"}); d("kimliksiz istekler (eski uygulama) ayrı ayrı yapılır", satir("maya al") == 2, satir("maya al"))
b = T2.post("/v1/egemen/not?istek_id=" + i, json={"metin": "tuz al"}); d("başka cihaz ötekinin cevabını almaz", b.status_code == 200 and satir("tuz al") == 1, b.text)
i = uuid.uuid4().hex; a = T.post("/v1/egemen/not?istek_id=" + i, json={}); b = T.post("/v1/egemen/not?istek_id=" + i, json={"metin": "şeker al"}); d("hata veren istek yeniden yapılabilir", a.status_code == 400 and b.status_code == 200 and satir("şeker al") == 1, (a.text, b.text))
d("olmayan yolda işaret kalmaz", [T.post("/v1/egemen/yokyol?istek_id=q1", json={}).status_code for _ in (1, 2)] == [404, 404])
SO = {"soru": "Ne yazıyor?", "yazi": "Kısa tarif metni burada yazıyor ve yeterince uzun olsun diye sürüyor.", "uygulama": "Chrome", "paket": "com.android.chrome"}
son = lambda r: json.loads(r.text.strip().split("\n")[-1])
i = uuid.uuid4().hex; BEKLE[0] = 3; BUL.clear(); S = []
def sor(): S.append(son(T.post("/v1/egemen/ekran?istek_id=" + i, json=SO)))
l = [threading.Thread(target=sor) for _ in range(2)]; l[0].start(); time.sleep(.8); l[1].start(); [x.join() for x in l]; n = len(BUL)
d("soru sürerken yeniden gelirse ilkinin cevabı beklenir, beyin iki kez çalışmaz", len(S) == 2 and S[0] == S[1] and "ekmek" in json.dumps(S[0], ensure_ascii=False).lower() and n <= 2, (S, n)); m = len(BUL); sor(); d("bitmiş sorunun cevabı saklıdır", len(BUL) == m and S[-1] == S[0])
i = uuid.uuid4().hex; BEKLE[0] = 4; BUL.clear()
try:
    with T.stream("POST", "/v1/egemen/ekran?istek_id=" + i, json=SO) as r:
        for _ in r.iter_lines(): break
except httpx.HTTPError: pass
time.sleep(1.5); BEKLE[0] = 0; t = time.time(); r = T.post("/v1/egemen/ekran?istek_id=" + i, json=SO); d("yarıda kopan bağlantıdan sonra aynı soru cevaplanır (%.1f sn)" % (time.time() - t), r.status_code == 200 and "ekmek" in r.text.lower() and time.time() - t < 20, r.text)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
