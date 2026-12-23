"""Gece denemesi sorumlusu: gerçek Depo + gerçek işçi, sahte beyin ve sahte iş üretimi. Önce: arac/sunucu.sh basla"""
import json, os, shutil, subprocess, sys, time, threading
from pathlib import Path
HZ = os.path.dirname(os.path.abspath(__file__)); s = open(HZ + "/durum_test.py", encoding="utf-8").read(); exec(s[s.index("import http.server"):s.index("son = lambda")].replace('os.path.abspath(__file__)', 'os.path.abspath(%r)' % (HZ + "/x.py")))
shutil.copytree(HZ + "/../../bilgin-ekip/program", KOK / "program"); G = KOK / "gece"; shutil.copytree(HZ + "/../../deneme-sorumlusu", G); shutil.rmtree(G / "sonuc", ignore_errors=True)
SV = "import sys,json,http.server\nL=[]\nclass H(http.server.BaseHTTPRequestHandler):\n def log_message(s,*a):pass\n def y(s,b):s.send_response(200);s.end_headers();s.wfile.write(b)\n def do_GET(s):s.y(json.dumps(L,ensure_ascii=False).encode() if 'api' in s.path else b'<html>')\n def do_POST(s):L.append(json.loads(s.rfile.read(int(s.headers['Content-Length']))));s.y(b'{}')\nhttp.server.HTTPServer(('127.0.0.1',int(sys.argv[1])),H).serve_forever()\n"
ONAY = []
def uret(self, is_, b):
    m = is_["metin"]; c = "Hazır, kullanabilirsiniz."
    if "un.py" in m: (b.calisma / "un.py").write_text("import sys\nk=int(sys.argv[1])*50\nprint(k,'kilo',int(k*1.3/.25),'ekmek')", "utf-8")
    if "server.py" in m: (b.calisma / "server.py").write_text(SV, "utf-8")
    if "DONAN" in m: time.sleep(35)
    if "ONAYLI" in m: t0 = time.time(); ONAY.append((b.onay("Dosya silinsin mi?"), time.time() - t0))
    (b.calisma / "kayit.json").write_text(json.dumps({"durum": "teslim", "cevap": c, "motor": {"denemeler": [{"adim": "ajan", "sure_sn": 1}], "adimlar": []}}), "utf-8"); return {"durum": "teslim", "sonuc": c, "dogrulama": "", "dogrulama_gecti": False}
IS.Isci._asil_is = uret
I = json.loads((G / "isler.json").read_text("utf-8")); al = lambda ad: next(x for x in I["isler"] if x["ad"].startswith(ad))
json.dump({"beyin": [{"ad": "b1", "sistem": "x", "soru": "selam", "bekle": "dinliyorum", "olmasin": "```", "en_uzun": 100}], "isler": [al("K1"), al("O2"), dict(al("K1"), ad="yanlış dosya", sina=[{"tur": "dosya", "dosya": "yok.txt"}]), {"ad": "donan", "is": "DONAN iş", "sina": [{"tur": "cevapta", "ara": "Hazır"}]}, {"ad": "onaylı", "is": "ONAYLI iş", "sina": [{"tur": "cevapta", "ara": "Hazır"}]}]}, open(G / "isler.json", "w"))
B0 = len(c.get("/api/bildirim/gunluk").json().get("liste", [])) if c.get("/api/bildirim/gunluk").status_code == 200 else None
p = subprocess.Popen([sys.executable, "gece.py"], cwd=G, env=dict(os.environ, BILGIN_EKIP_KOK=str(KOK), GECE_SESSIZ="12"), stdout=open(KOK / "gece.txt", "w"), stderr=subprocess.STDOUT)
R = lambda: {x["ad"]: x for x in map(json.loads, (G / "sonuc" / "sonuclar.jsonl").read_text("utf-8").splitlines())} if (G / "sonuc" / "sonuclar.jsonl").exists() else {}
bekle(lambda: len(R()) >= 6, 260); r = R(); g = (KOK / "gece.txt").read_text("utf-8")
d("beyin sorusu", r.get("b1", {}).get("gecti"), g); d("Python işi sınandı", r.get("K1 un hesabı (Python)", {}).get("gecti"), r.get("K1 un hesabı (Python)")); d("sunuculu uygulama açıldı, sipariş gitti geldi", r.get("O2 küçük internet uygulaması (sunuculu)", {}).get("gecti"), r.get("O2 küçük internet uygulaması (sunuculu)"))
d("olmayan dosya kaldı yazıldı", r.get("yanlış dosya", {}).get("gecti") is False, r.get("yanlış dosya")); d("donan iş fark edildi", r.get("donan", {}).get("takildi", 0) >= 1 and list((G / "sonuc").glob("takildi-is*.txt")), r.get("donan")); d("onay isteyen adım geceyi durdurmadı", ONAY and ONAY[0][1] < 5, ONAY)
L = json.load(open(G / "isler.json")); L["isler"].append({"ad": "sonradan", "is": "sonradan eklenen", "sina": [{"tur": "cevapta", "ara": "Hazır"}]}); json.dump(L, open(G / "isler.json", "w")); d("sonradan eklenen işi kendisi gördü", bekle(lambda: "sonradan" in R(), 60) is not None)
(G / "dur").touch(); d("DURDUR işledi", bekle(lambda: p.poll() is not None, 40) is not None); d("sunucu süreçleri kapandı", "server.py" not in subprocess.run(["ps", "aux"], capture_output=True, text=True).stdout)
d("durum dosyası", json.loads((G / "sonuc" / "durum.json").read_text("utf-8")).get("ekip"))
i.dur(); print("SONUÇ", ok, "geçti", hata, "kaldı"); i.sunucu.durdur(); os._exit(bool(hata))
