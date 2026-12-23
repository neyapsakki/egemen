"""Depo 2.4.6 + Ekip 2.5.5 (24.12.2026): beyin nerede olduğunu bilir, «bilgisayarımdan YouTube'u aç» orada açılır, açıkken uyandırma göndermez, adımlar beklemez.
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
        time.sleep(.2); son = m.split("<ekran")[0]; c = "[[BILGISAYAR]]" if "PCDE" in son else "[[YAP]]" if "TELDE" in son else "Claude'u başlatıyorum, birazdan açılır." if "aç hadi" in son and "Sıradaki" not in m else json.dumps({"eylem": "bitti", "metin": "ok"}) if "Sıradaki tek adım" in m else "Evet, dinliyorum."; open(%r, "a").write(json.dumps(g, ensure_ascii=False) + "\\n"); s._y({"choices": [{"message": {"content": c}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 9, "completion_tokens": 4}, "timings": {"predicted_per_second": 150.0, "prompt_per_second": 7000.0}})
http.server.ThreadingHTTPServer(("127.0.0.1", int(v("--port"))), H).serve_forever()
''' % (sys.executable, str(KOK / "acilis.txt"), str(KOK / "sorular.txt")), "utf-8"); SAHTE.chmod(0o755); (KOK / "m.gguf").write_text("x")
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

MO.Sunucu.cuda_denetle = lambda s, taban=None: ""; MO.nvidia = lambda: None; Z.gorevler = lambda: []; AC = []; import webbrowser; webbrowser.open = lambda a: AC.append(a) or True
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; c = httpx.Client(base_url=U, timeout=60); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
T = c.post("/api/egemen/cihaz", json={"ad": "Tel"}, headers=X).json()["anahtar"]; H = {"Authorization": "Bearer " + T}
def ek(ne, **g):
    t0 = time.time(); r = c.post("/v1/egemen/" + ne, json=g, headers=H); j = json.loads(r.text.strip().split("\n")[-1]); return j, time.time() - t0
E = {"yazi": "Bir sayfa açık, içinde uzunca bir yazı bulunuyor burada görünüyor.", "uygulama": "Chrome", "paket": "com.android.chrome"}
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:05", "ip": "192.168.1.61"})
i = IS.Isci(depo=dp, sunucu=MO.Sunucu()); IS.Isci._anayasa = lambda s: None; IS.Isci._asil_is = lambda s, is_, b: {"durum": "cevap", "sonuc": "yapıldı", "dogrulama": "", "dogrulama_gecti": False}
threading.Thread(target=i.calis, daemon=True).start(); d("işçi açıldı", bekle(lambda: i.model_durum == "hazır" and i.sohbet_bekle == 20, 60) is not None, (i.model_durum, i.sohbet_bekle)); time.sleep(2.5)
son = lambda: json.loads((KOK / "sorular.txt").read_text("utf-8").splitlines()[-1])["messages"]
sr = [ek("ekran", soru="Bu sayfada ne var?", **E)[1] for _ in range(6)]; d("soru cevabı hızlı (en yavaş %.2f sn, ortalama %.2f)" % (max(sr), sum(sr) / 6), sum(sr) / 6 < .9, sr)
ad = [ek("adim", istek="dene", ogeler=[{"n": 1, "yazi": "A", "tikla": True}], **E)[1] for _ in range(6)]; d("adım başına bekleme (ortalama %.2f sn)" % (sum(ad) / 6), sum(ad) / 6 < .9, ad)
d("beyin bilgisayarın açık olduğunu ve üstünde çalıştığını biliyor", "AÇIK ve bağlı" in son()[0]["content"] or any("AÇIK ve bağlı" in m["content"] for m in json.loads((KOK / "sorular.txt").read_text("utf-8").splitlines()[3])["messages"][:1]), son()[0])
M = "Yanlış yerdesin. Ben diyorum ki senin şu an bağlı bulunduğun bilgisayarda aç diyorum. Oradan YouTube yaz tarayıcı yapıyorum."
j, t = ek("ekran", soru=M, **E); d("kullanıcının 01:09'daki cümlesi: bilgisayarda YouTube açıldı (%.1f sn)" % t, AC == ["https://www.youtube.com/"] and "Asıl bilgisayarda YouTube açıldı" in j["cevap"], (j, AC)); AC.clear()
j, t = ek("ekran", soru="Asıl bilgisayarımdan tarayıcıyı aç, YouTube'a Furkan yaz", **E); d("bilgisayarda arama (%.1f sn)" % t, AC == ["https://www.youtube.com/results?search_query=furkan"] and "«Furkan»" in j["cevap"] and t < 3, (j, AC)); AC.clear()
j, t = ek("ekran", soru="bilgisayarı aç", **E); d("açıkken uyandırma göndermez, açık olduğunu söyler", "zaten açık" in j["cevap"], j)
n0 = len(c.get("/api/ekip/isler").json().get("isler", [])); j, t = ek("ekran", soru="bilgisayarımda bir Python programı yap", **E); d("büyük iş ekibe verildi", "İşe koyuldum" in j["cevap"], j)
j, t = ek("ekran", soru="PCDE bir şey halletsene", **E); d("kalıba uymayan cümle: beyin «bilgisayar işi» dedi, iş kullanıcının sözüyle açıldı", "İşe koyuldum: PCDE bir şey halletsene" in j["cevap"], j)
j, t = ek("ekran", soru="TELDE bir şey halletsene", yonet_olur=True, **E); d("yeni uygulama: telefonda yapılacak iş", j.get("yonet") is True, j); j, t = ek("ekran", soru="TELDE bir şey halletsene", **E); d("eski uygulamada işaret görünmez", "[[" not in j["cevap"] and not j.get("yonet"), j)
M = "Tiktok'u aç oraya, orada benim profilime gir. Oradan profilimden herhangi bir videoya bak bakalım, gir bakalım. TELDE"
import base64 as B4; from PIL import Image as IM; import io; b_ = io.BytesIO(); IM.new("RGB", (60, 90), "white").save(b_, "JPEG"); RS = B4.b64encode(b_.getvalue()).decode()
j, t = ek("ekran", soru=M, yonet_olur=True, resim=RS, **E); d("01:17'deki TikTok cümlesi iş sayıldı, resim için gören model açılmadı (%.1f sn)" % t, j.get("yonet") is True and not i.sunucu.goz_acik, j)
Y = "Ben sadece şu an telefonunda açık olan uygulamaya bakabiliyorum. Bilgisayarına uzaktan bağlanıp tarayıcı açma imkanım yok."
j, t = ek("ekran", soru="Bu sayfa kimin sayfası böyle? " + Y, gecmis=[{"role": "user", "content": "x"}, {"role": "assistant", "content": Y}], **E); q = son()[-1]["content"]; d("mikrofonun duyduğu kendi cevabı sorudan ayıklandı", "Bu sayfa kimin" in q and "imkanım yok" not in q.split("<ekran")[0], q)
r = c.post("/v1/chat/completions", json={"model": "egemen", "messages": [{"role": "user", "content": "bilgisayarımdan YouTube'u aç, Kek Tarifi yaz"}]}, headers=H).json(); d("sohbetten de açılır", AC == ["https://www.youtube.com/results?search_query=kek+tarifi"], (r, AC)); AC.clear()
d("başka adres açılmaz", IS._site_ac({"adres": "https://kotu.example/x"})[0] == "basarisiz" and IS._site_ac({"adres": "file:///C:/x"})[0] == "basarisiz" and not AC)
# ---- 2.4.8: yapmadığını yapmış gibi söylemez
GC = [{"role": "user", "content": "Cloud'u aç"}, {"role": "assistant", "content": "Claude'ı mı istediniz?"}]
j, t = ek("ekran", soru="Tamam, aç hadi.", gecmis=GC, **E); d("01:59: eski uygulamada «başlatıyorum» demez, ne söyleneceğini yazar", "başlatıyorum" not in j["cevap"] and "tek cümlede" in j["cevap"], j)
j, t = ek("ekran", soru="Tamam, aç hadi.", gecmis=GC, yonet_olur=True, **E); d("yeni uygulamada iş olarak yapılır", j.get("yonet") is True, j)
j, t = ek("adim", istek="Tamam, aç hadi.", gecmis=GC, ogeler=[{"n": 1, "yazi": "Claude", "tikla": True}], **E); q = son()[-1]["content"]; d("adım, önceki konuşmayı da görür", "ÖNCEKİ KONUŞMA" in q and "Cloud'u aç" in q and "Claude'ı mı" in q, q[:300])
# ---- 2.4.7: konuşmayı nota ekleme
def notu(b="Egemen konuşmaları"):
    n = [x for x in c.get("/api/notlar").json()["notlar"] if x["baslik"] == b]
    if not n: return []
    j = c.get("/api/not/%d" % n[0]["id"]).json(); return [s["metin"] for s in (j.get("satirlar") or j["not"]["satirlar"])]
G = [{"role": "user", "content": "un kaç para"}, {"role": "assistant", "content": "Çuvalı 900 lira demiştiniz."}]
j, t = ek("ekran", soru="Kendi konuştuklarımızı notlara ekle", gecmis=G, **E); y = notu(); d("panelden: konuşma nota eklendi", "eklendi" in j["cevap"] and j.get("not", {}).get("satirlar") and y and "Ben: un kaç para" in y[-1] and "Egemen: Çuvalı 900 lira" in y[-1] and "uzunca bir yazı" not in y[-1], (j, y))
j, t = ek("geri", satirlar=j["not"]["satirlar"]); d("geri alınabiliyor", j.get("n") == 1 and not notu(), (j, notu()))
j, t = ek("ekran", soru="son cevabını nota ekle", gecmis=G, **E); y = notu(); d("yalnız son cevap", y and "Çuvalı 900" in y[-1] and "un kaç para" not in y[-1], (j, y))
j, t = ek("ekran", soru="konuşmamızı nota kaydet", **E); d("konuşma yokken anlaşılır söz", "Henüz" in j["cevap"], j)
r = c.post("/v1/chat/completions", json={"model": "egemen", "messages": G * 8 + [{"role": "user", "content": "bu sohbeti notlarıma ekle"}]}, headers=H).json(); y = notu(); d("sohbet ekranından: bütün konuşma (16 söz)", "16 söz" in str(r) and y[-1].count("Ben: ") == 8, (r, y[-1:]))
q = c.post("/api/jarvis/sor", json={"metin": "Beni dinliyor musun?", "oturum": "k1"}, headers=X).json(); bekle(lambda: c.get("/api/ekip/is/%d" % q["is_id"]).json()["is"]["durum"] == "cevap", 20); c.get("/api/jarvis/cevaplar?oturum=k1"); r = c.post("/api/jarvis/sor", json={"metin": "konuştuklarımızı nota ekle", "oturum": "k1"}, headers=X).json(); y = notu(); d("Depo'daki sohbetten", "eklendi" in str(r) and "Ben: Beni dinliyor musun?" in y[-1], (r, y[-1:]))
n0 = len(notu()); j, t = ek("ekran", soru="bunu not al", **E); d("«bunu not al» eskisi gibi ekranı yazar", len(notu()) == n0 and "notuna ekledim" in j["cevap"], j)
from bilgin_ekip import ayar as _a
ek("ekran", soru="Bir soru burada nedir?", **E); a0 = len(notu()) == n0; c.post("/api/dugme", json={"ad": "konusma", "deger": True}, headers=X); ek("ekran", soru="Bir soru daha burada nedir?", **E); y = notu(); c.post("/api/dugme", json={"ad": "konusma", "deger": False}, headers=X); d("ayar kapalıyken yazmaz, açıkken her konuşmayı kendisi yazar", a0 and len(y) == n0 + 1 and "Bir soru daha" in y[-1], (a0, n0, len(y), y[-1:]))
L = []; T_ = [threading.Thread(target=lambda n=n: L.append(ek("ekran", soru="Soru %d nedir burada?" % n, **E))) for n in range(20)]; t0 = time.time(); [x.start() for x in T_]; [x.join() for x in T_]; d("aynı anda 20 soru: hepsi cevaplandı (%.1f sn)" % (time.time() - t0), len(L) == 20 and all("dinliyorum" in x[0]["cevap"] for x in L), [x[0] for x in L][:3])
i.dur(); time.sleep(1); print("SONUÇ", ok, "geçti", hata, "kaldı"); i.sunucu.durdur(); os._exit(bool(hata))
