import http.server, threading, httpx, time, os, re, subprocess, sys, json, glob, hashlib
S = "/tmp/sim"; G = S + "/gh"; SHA = ["a" * 40]; IST = []; ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:1200], flush=True)
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        IST.append(s.path)
        if s.path == "/commits/main": b = SHA[0].encode()
        else:
            p = G + s.path[41:]
            if not s.path.startswith("/" + SHA[0]) or not os.path.isfile(p): s.send_response(404); s.end_headers(); return
            b = open(p, "rb").read()
        s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5899), B).serve_forever, daemon=True).start()
def surum(v):
    for p in (G + "/sistem/depo/ayar.py",): t = open(p, encoding="utf-8").read(); open(p, "w", encoding="utf-8").write(re.sub(r'(?m)^SURUM = ".+"', 'SURUM = "%s"' % v, t))
yay = lambda *a: subprocess.run([sys.executable, G + "/sistem/kurulum/surum_yap.py", *a], check=True, capture_output=True)
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}
def saglik():
    try: return c.get("/saglik").json()["surum"]
    except Exception: return None
for _ in range(60):
    if saglik(): break
    time.sleep(1)
c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); ESK = saglik()
for i in range(40): n = c.post("/api/notlar", json={"baslik": "N%d" % i}, headers=X).json(); c.post("/api/not/%d/satir" % (n.get("id") or n["not"]["id"]), json={"metin": "satır %d ğüşİ" % i, "tur": "yazi"}, headers=X)
def notlar(): import sqlite3; return hashlib.md5(repr(sqlite3.connect(S + "/v/BilginDepo/.sistem/depo.sqlite").execute("select id,not_id,metin from satir order by id").fetchall()).encode()).hexdigest()
N0 = notlar(); bak = lambda: c.get("/api/guncelle?bak=1"); P = lambda v: c.post("/api/guncelle", json={"surum": v}, headers=X)
def bekle(sn=240):
    b = time.time(); j = None
    while time.time() - b < sn:
        time.sleep(1.5)
        try: j = c.get("/api/guncelle").json()
        except Exception: continue
        if not j["suruyor"]: return j
    return j
yay("x"); j = bak().json(); d("aynı sürümde «güncel»", j["yeni"] == "" and j["son"] == ESK, j); d("güncelken kurulum reddedilir", P(ESK).status_code == 400)
surum("1.0.0"); yay("x"); d("eski sürüm önerilmez, kurulmaz", bak().json()["yeni"] == "" and P("1.0.0").status_code == 400)
surum("9.0.1"); yay("iPhone yedeği", "<b>x</b>"); j = bak().json(); d("yeni sürüm ve yenilikleri görünür", j["yeni"] == "9.0.1" and j["yenilikler"][0] == "iPhone yedeği", j); d("başka sürüm istenirse kurulmaz", P("9.0.2").status_code == 400)
open(G + "/sistem/depo/ayar.py", "a").write("\n# bozuldu\n"); r = P("9.0.1"); j = bekle(60); d("özeti tutmayan dosya: hiçbir şey değişmedi", "aynı değil" in j["hata"] and saglik() == ESK and not os.path.exists(S + "/BilginDepo/guncelle/is.json"), j)
yay("a"); jj = json.load(open(G + "/sistem/surum.json")); jj["dosyalar"]["depo/../../kotu.py"] = "0" * 64; json.dump(jj, open(G + "/sistem/surum.json", "w")); r = bak(); d("klasör dışına yazan liste reddedilir", r.status_code == 400, r.text)
yay("iPhone yedeği"); IST.clear(); r = P("9.0.1"); d("başladı", r.status_code == 200 and r.json()["suruyor"], r.text); d("ikinci istek reddedilir", P("9.0.1").status_code == 400); j = bekle(); s = j["son_is"]
d("telefondan güncellendi: 9.0.1 çalışıyor", saglik() == "9.0.1" and s["bitti"] and s["tamam"], (j, open(S + "/BilginDepo/guncelle/cikti.txt", errors="replace").read()[-1500:])); d("yalnız değişen dosyalar indi", len([x for x in IST if "/depo/" in x or x.endswith("ps1")]) == 2, IST); d("notlar bire bir aynı, giriş açık", notlar() == N0 and c.get("/api/notlar").status_code == 200)
d("eski sürüm yedekte", os.path.isdir(S + "/BilginDepo/yedek-%s/depo" % ESK)); time.sleep(11); d("sonuç bir kez bildirildi", os.path.exists(S + "/BilginDepo/guncelle/bildirildi"))
SHA[0] = "b" * 40; surum("9.0.2"); open(G + "/sistem/depo/__main__.py", "w").write("raise SystemExit('bozuk')\n"); p = G + "/sistem/kurulum/egemen-kur.ps1"; t = open(p, encoding="utf-8-sig", newline="").read(); open(p, "w", encoding="utf-8-sig", newline="").write(t.replace(" 180)", " 25)")); yay("bozuk")
P("9.0.2"); j = bekle(); d("bozuk sürüm: eskisi kendiliğinden döndü ve bunu söylüyor", saglik() == "9.0.1" and j["son_is"]["bitti"] and not j["son_is"]["tamam"], j); d("notlar yine aynı", notlar() == N0)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
