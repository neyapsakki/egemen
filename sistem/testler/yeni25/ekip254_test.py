"""Bilgin Ekip 2.5.4 + Depo 2.4.3: sohbet uzun işi beklemez, model çökünce hemen açılır, güvenli ayar, «Durdur» hemen işler, geçmiş bülten açılmaz.
Önce: arac/sunucu.sh basla [pg]"""
import http.server, json, os, stat, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ekip254_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK); os.environ["no_proxy"] = "127.0.0.1,localhost"
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"); sys.path.insert(0, P)
SAHTE = KOK / "llama.py"      # sahte llama-server: -fa on iken uzun metinde, «COK» yazınca her zaman CUDA hatasıyla kapanır
SAHTE.write_text('''#!%s
import http.server, json, os, sys, time
a = sys.argv[1:]; v = lambda x: a[len(a) - 1 - a[::-1].index(x) + 1] if x in a else ""
open(%r, "a").write(" ".join(a) + "\\n"); time.sleep(1)
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *x): pass
    def _y(s, o): b = json.dumps(o).encode(); s.send_response(200); s.send_header("Content-Type", "application/json"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s._y({"status": "ok"})
    def do_POST(s):
        g = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); m = str(g["messages"][-1]["content"])
        if m.startswith("COK") or (v("-fa") == "on" and len(m) > 60000): print("ggml-cuda.cu:117: CUDA error", flush=True); os._exit(3)
        time.sleep(.2); s._y({"choices": [{"message": {"content": "Evet, dinliyorum."}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 9, "completion_tokens": 4}, "timings": {"predicted_per_second": 150.0, "prompt_per_second": 7000.0}})
http.server.ThreadingHTTPServer(("127.0.0.1", int(v("--port"))), H).serve_forever()
''' % (sys.executable, str(KOK / "acilis.txt")), "utf-8"); SAHTE.chmod(0o755); (KOK / "m.gguf").write_text("x")
from bilgin_ekip import ayar, depo as DP, isci as IS, kodcu, model as MO, zamanli as Z
import httpx
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}, "zamanli": [Z.SABAH_BULTENI], "model": {"adres": "http://127.0.0.1:8099", "sunucu": str(SAHTE), "dosya": str(KOK / "m.gguf"), "baslatma_sn": 30, "bayraklar": ayar.BAYRAK_21, "bayrak_surum": "2.1"}}), "utf-8"); ayar._on["a"] = None
ok = hata = 0
def d(ad, k, e=""):
    global ok, hata; ok += bool(k); hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
def bekle(f, sn=30):
    b = time.time()
    while time.time() - b < sn:
        if f(): return time.time() - b
        time.sleep(.2)
    return None
# ---- geçmiş görev
t = lambda sa, dk: time.mktime(time.strptime("2026-12-24 %02d:%02d" % (sa, dk), "%Y-%m-%d %H:%M"))
d("bülten: 07:44 yok, 07:45 var, 10:45 var, 10:46 ve 23:00 atlanır", [len(Z.zamani_gelenler(t(*x))[0]) for x in ((7, 44), (7, 45), (10, 45), (10, 46), (23, 0))] == [0, 1, 1, 0, 0])
Z.gorevler = lambda: []
# ---- güvenli ayar: karta sığan ilk aday
BOS = {("65536", "1024"): 1400, ("65536", "512"): 90, ("65536", "256"): 400, ("49152", "512"): 300, ("49152", "256"): 1100}
def nv():
    son = (KOK / "acilis.txt").read_text().splitlines()[-1].split() if (KOK / "acilis.txt").exists() else []
    s = lambda x: son[len(son) - 1 - son[::-1].index(x) + 1] if x in son else ""
    return {"ad": "RTX 4090", "toplam_mb": 24000, "bos_mb": BOS.get((s("-c"), s("-ub")), 2000), "surucu": "1", "sicaklik": 40, "kullanim": 0}
MO.nvidia = nv; MO.Sunucu.cuda_denetle = lambda s, taban=None: ""
sv = MO.Sunucu(); x = sv.guvenli_kur(); m = ayar.oku()["model"]
d("güvenli ayar: sığan en geniş pencere seçildi, çöken yol kapandı", x and (x["baglam"], x["ub"]) == (49152, 256) and m["baglam"] == 49152 and MO._bayrak_deger(m["bayraklar"], "-fa") == "off" and MO._bayrak_deger(m["bayraklar"], "-ub") == "256" and "draft-mtp" in m["bayraklar"], (x, m))
d("ikinci kez aramaz", sv.guvenli_kur() is None); sv.baslat("ana"); son = (KOK / "acilis.txt").read_text().splitlines()[-1]; d("model yeni ayarla açılıyor", "-c 49152" in son and "-fa off" in son, son); sv.durdur()
BOS.update({k: 50 for k in list(BOS) + [("40960", "256"), ("32768", "256")]}); ayar.yaz({"model": {"guvenli_surum": "", "baglam": 65536, "bayraklar": ayar.BAYRAK_21}}); d("hiçbiri sığmazsa eski ayar kalır, sonra yine denenir", sv.guvenli_kur() is None and ayar.oku()["model"]["bayraklar"] == ayar.BAYRAK_21 and ayar.oku()["model"]["guvenli_surum"] == "")
BOS.clear(); sv.baslat("ana"); 
def sor(m, a="http://127.0.0.1:8099"): return json.loads(urllib.request.urlopen(urllib.request.Request(a + "/v1/chat/completions", data=json.dumps({"messages": [{"role": "user", "content": m}]}).encode(), headers={"Content-Type": "application/json"}), timeout=60).read())
try: sor("x" * 70000)
except OSError: pass
time.sleep(.5); s = sv.bekci_bak(); d("eski ayarda çökünce kendisi güvenli ayara geçti", "yeniden açıldı" in s and MO._bayrak_deger(ayar.oku()["model"]["bayraklar"], "-fa") == "off" and sv.calisiyor_mu(), s)
for _ in range(2):
    MTP = "draft-mtp" in ayar.oku()["model"]["bayraklar"]
    try: sor("COK")
    except OSError: pass
    time.sleep(.5); s = sv.bekci_bak()
d("güvenli ayarda bir kez çökerse hızlandırıcı durur", MTP); d("güvenli ayarda iki kez çökerse hızlandırıcı kapanır", "yeniden açıldı" in s and "draft-mtp" not in ayar.oku()["model"]["bayraklar"] and sv.calisiyor_mu(), s); sv.durdur(); d("bilerek kapatılan model geri açılmaz", sv.bekci_bak() == "" and not sv.calisiyor_mu())
# ---- işçi + gerçek Depo
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; c = httpx.Client(base_url=U, timeout=60); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:02", "ip": "192.168.1.61"})
i = IS.Isci(depo=dp, sunucu=MO.Sunucu()); IS.Isci._anayasa = lambda s: None; IZ = {"basla": 0, "vekil": None}
def uzun(self, is_, b):      # sessiz uzun iş: 60 sn, yalnız b.iptal'e bakar; «COKERT» ise modeli düşürüp vekilden istek yapar
    IZ["basla"] = time.time()
    if "COKERT" in is_["metin"]:
        v = kodcu.Vekil("http://127.0.0.1:8099")
        try: sor("COK")
        except OSError: pass
        t0 = time.time(); IZ["vekil"] = (sor("merhaba", v.adres)["choices"][0]["message"]["content"], time.time() - t0); v.kapat(); return {"durum": "cevap", "sonuc": "tamam", "dogrulama": "", "dogrulama_gecti": False}
    for _ in range(300):
        if b.iptal: return {"durum": "iptal", "sonuc": "durduruldu", "dogrulama": "", "dogrulama_gecti": False}
        time.sleep(.2)
    return {"durum": "cevap", "sonuc": "bitti", "dogrulama": "", "dogrulama_gecti": False}
IS.Isci._asil_is = uzun; threading.Thread(target=i.calis, daemon=True).start(); d("işçi açıldı, model hazır", bekle(lambda: i.model_durum == "hazır", 40) is not None, i.model_durum)
IS_ = lambda n: c.get("/api/ekip/is/%d" % n).json()["is"]; yeni = lambda m: c.post("/api/ekip/isler", json={"metin": m, "tur": "belge"}, headers=X).json()["id"]
j1 = yeni("uzun rapor"); bekle(lambda: IS_(j1)["durum"] == "calisiyor"); time.sleep(1); t0 = time.time(); q = c.post("/api/jarvis/sor", json={"metin": "Beni dinliyor musun?", "oturum": "o1"}, headers=X); q = q.json(); sr = bekle(lambda: IS_(q["is_id"])["durum"] == "cevap", 30)
d("uzun iş sürerken sohbet hemen cevaplandı (%.1f sn)" % (sr or 99), sr is not None and sr < 6 and IS_(j1)["durum"] == "calisiyor", q); 
t0 = time.time(); r = c.post("/api/ekip/is/%d" % j1, json={"islem": "iptal"}, headers=X); sr = bekle(lambda: IS_(j1)["durum"] == "iptal", 30); d("sessiz işte «Durdur» işledi (%.1f sn)" % (sr or 99), sr is not None and sr < 9, (r.text, IS_(j1)["durum"]))
j2 = yeni("COKERT"); bekle(lambda: IS_(j2)["durum"] == "cevap", 60); d("model iş sırasında çöktü: bekçi açtı, istek kaybolmadı", IZ["vekil"] and IZ["vekil"][0].startswith("Evet") and IZ["vekil"][1] < 20 and any("yeniden açıldı" in (o["metin"] or "") for o in IS_(j2)["olaylar"]), (IZ, [o["metin"] for o in IS_(j2)["olaylar"]]))
# resim üretilirken model bilerek kapalı: sohbet modeli geri yüklemez, açılınca cevaplar
j3 = yeni("uzun"); bekle(lambda: IS_(j3)["durum"] == "calisiyor"); i.sunucu.birakildi = True; i.sunucu.durdur(); q = c.post("/api/jarvis/sor", json={"metin": "Merhaba, nasılsın?", "oturum": "o1"}, headers=X).json(); time.sleep(5); a = i.sunucu.calisiyor_mu(); i.sunucu.birakildi = False; i.sunucu.hazirla("ana"); sr = bekle(lambda: IS_(q["is_id"])["durum"] == "cevap", 20); d("resim üretilirken model geri yüklenmedi; sonra cevaplandı", not a and sr is not None)
# 20 soru art arda + iş sürüyor: hepsi cevaplanır, hiçbiri iki kez
L = [c.post("/api/jarvis/sor", json={"metin": "Soru %d nedir?" % n, "oturum": "o2"}, headers=X).json()["is_id"] for n in range(20)]; sr = bekle(lambda: all(IS_(n)["durum"] == "cevap" for n in L), 60); d("20 soru iş sürerken cevaplandı (%.0f sn), iş kesilmedi" % (sr or 99), sr is not None and IS_(j3)["durum"] == "calisiyor" and all(sum("işi aldı" in (o["metin"] or "") for o in IS_(n)["olaylar"]) == 1 for n in L), [IS_(n)["durum"] for n in L])
c.post("/api/ekip/is/%d" % j3, json={"islem": "iptal"}, headers=X); bekle(lambda: IS_(j3)["durum"] == "iptal", 30)
# yarım kalan sohbet: işçi yeniden başlarsa geri alınır; eski işçi (yalniz bilmeyen) eskisi gibi tek sırada alır
i.dur(); time.sleep(4); q = c.post("/api/jarvis/sor", json={"metin": "Yarım kalan soru?", "oturum": "o3"}, headers=X).json()["is_id"]; k = yeni("belge işi"); a = dp.al("sohbet"); b = dp.al("sohbet"); d("yarım kalan sohbet yine sohbet kolunda", a["id"] == b["id"] == q); e = dp.al("is"); d("iş kolu sohbeti almaz", e["id"] == k, e); dp.bitir(q, "cevap", "tamam", "", False, None); dp.bitir(k, "cevap", "tamam", "", False, None)
q = c.post("/api/jarvis/sor", json={"metin": "Eski işçi sorusu?", "oturum": "o3"}, headers=X).json()["is_id"]; k = yeni("belge 2"); a = dp.al(); d("eski işçi: sohbet önde, tek sıra", a["id"] == q, (q, k, a)); dp.bitir(q, "cevap", "x", "", False, None); a = dp.al(); d("eski işçi: sonra iş", a["id"] == k); dp.bitir(k, "cevap", "x", "", False, None)
n = dp.nabiz({"ip": "192.168.1.61"}); d("Depo ayrı kolu bildirir", n.get("sohbet_ayri") is True, n)
print("SONUÇ", ok, "geçti", hata, "kaldı"); i.sunucu.durdur(); os._exit(bool(hata))
