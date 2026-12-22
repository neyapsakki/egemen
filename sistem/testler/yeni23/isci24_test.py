"""2.4 — İşçi ↔ gerçek Depo: toplantı (gerçek ses, gerçek konuşma tanıma), karşı görüş, sesli özet, sözler, uyku ayarı. Dil modeli yerine sahte sunucu (cevapları burada). Önce: arac/sunucu.sh basla [pg]"""
import http.server, json, os, re, sys, tempfile, threading, time, wave, httpx
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ek24_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}, "model": {"adres": "http://127.0.0.1:8099"}, "medya": {"whisper": "small"}}), encoding="utf-8")
from bilgin_ekip import depo as DP, isci as IS, ayar, uyku, bilgin_mcp as BM, okunus
gorulen = []
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'{"status":"ok"}')
    def do_POST(s):
        g = json.loads(s.rfile.read(int(s.headers["content-length"]))); sis, kul = g["messages"][0]["content"], g["messages"][-1]["content"]; gorulen.append((sis[:60], g))
        if "Bir toplantı" in sis:
            no = lambda k: next((int(m[1]) for m in re.finditer(r"\[(\d+)\] \S+ (.*)", kul) if k in m[2].lower()), 0)
            c = json.dumps({"ozet": "Un alımı konuşuldu.", "kararlar": [{"no": no("cumartesi"), "metin": "Un cumartesi günü alınacak"}, {"no": 1, "metin": "Yeni kamyon alınacak"}], "sozler": [{"no": no("para"), "kim": "Ahmet", "ne": "Parayı getirecek", "ne_zaman": "cumaya"}, {"no": no("para"), "kim": "Hüseyin", "ne": "Kamyonu yıkayacak", "ne_zaman": "yarın"}], "acik": []})
        elif "KARŞI ÇIKAN" in sis:
            c = "Düşündüm.\n```json\n" + json.dumps({"itirazlar": [{"baslik": "Notunuzla çelişiyor", "neden": "Notunuzda kapasitenin yarısının boş olduğu yazıyor.", "kaynak": "K2", "alinti": "fırının kapasitesi yarı yarıya boş", "onlem": "Önce satışı artırın."}, {"baslik": "Uydurma", "neden": "Faiz yüzde 48 olduğu için ödenemez.", "kaynak": "genel", "alinti": ""}], "bilinmeyen": ["Fırının garantisi var mı?"]}, ensure_ascii=False) + "\n```"
        elif "ÜÇ kısa" in sis: c = "Karşı görüş hazır. Notunuzda kapasitenin yarı yarıya boş olduğu yazıyor."
        else: c = "tamam"
        s.send_response(200); s.send_header("Content-Type", "application/json"); s.end_headers(); s.wfile.write(json.dumps({"choices": [{"message": {"content": c}, "finish_reason": "stop"}], "usage": {}}).encode())
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 8099), S).serve_forever, daemon=True).start()
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = []; n = 0
def ok(k, ad, ek=""):
    global n; n += bool(k); print(("✔ " if k else "✘ ") + ad + ("" if k else " " + str(ek)[:600]), flush=True)
    if not k: hata.append(ad)
c = httpx.Client(base_url=U, timeout=60); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
d = DP.Depo(); d.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:09", "ip": "192.168.1.61"})
i = IS.Isci(depo=d, model_yonet=False); i.nabiz()
ok(ayar.oku()["telefon"]["uyku_dk"] == 30, "düğmeler nabızla geldi, yazıldı")
c.post("/api/dugme", json={"ad": "sema", "deger": False}, headers=X); i.nabiz(); ok("sema_ciz" not in BM.profil_araclari("belge") and "plan_yap" in BM.profil_araclari("belge"), "kapatılan araç ajana verilmiyor"); c.post("/api/dugme", json={"ad": "sema", "deger": True}, headers=X); i.nabiz(); ok("sema_ciz" in BM.profil_araclari("belge"), "açınca geri geliyor")
# gerçek ses
(KOK / "modeller").mkdir(exist_ok=True); os.symlink(os.path.expanduser("~/.cache/huggingface/hub"), KOK / "modeller" / "whisper")
from piper import PiperVoice; from piper.config import SynthesisConfig; import numpy as np
v = PiperVoice.load("/home/claude/film/tr_TR-dfki-medium.onnx"); ses = []
for m in ("Arkadaşlar toplantıya başlıyoruz.", "Elimizde on çuval un kaldı.", "Tamam, unu cumartesi günü alıyoruz, karar verildi.", "Ahmet parayı cumaya kadar getirecek.", "Başka konu yoksa bitirelim."):
    ses += [np.concatenate([x.audio_int16_array for x in v.synthesize(m, SynthesisConfig(noise_scale=0.0, noise_w_scale=0.0))]), np.zeros(v.config.sample_rate, np.int16)]
p = KOK / "toplanti.wav"
with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(v.config.sample_rate); w.writeframes(np.concatenate(ses).tobytes())
iid = c.post("/api/ekip/isler", json={"metin": "Bu toplantı kaydını özetle", "tur": "toplanti", "ek_var": True}, headers=X).json()["id"]
c.post("/api/ekip/is/%d/ek?ad=toplanti.wav" % iid, content=p.read_bytes(), headers=X); c.post("/api/ekip/is/%d" % iid, json={"islem": "ekler_tamam"}, headers=X)
x = d.al(); t = time.time(); i.is_yap(x); r = c.get("/api/ekip/is/%d" % iid).json()["is"]; print("   (%.0f sn)" % (time.time() - t), r["sonuc"][:700].replace("\n", " / "))
print("   DÖKÜM:", (KOK / "isler" / str(iid) / "toplanti-dokumu.txt").read_text().replace("\n", " / "))
ok(r["durum"] == "cevap" and "Un cumartesi günü alınacak" in r["sonuc"] and re.search(r"alınacak · 0:0\d", r["sonuc"]), "toplantı: karar, dakikasıyla", r["sonuc"])
ok("**Ahmet**: Parayı getirecek" in r["sonuc"], "söz: kişi ve iş", r["sonuc"]); ok("kamyon" not in r["sonuc"].lower() and "Hüseyin" not in r["sonuc"], "söylenmeyen karar / söz atıldı")
ok({q["ad"] for q in r["dosyalar"]} == {"toplanti-ozeti.md", "toplanti-dokumu.txt"}, "özet ve döküm dosyaları geldi", r["dosyalar"])
a = c.get("/api/sozler").json()["aday"]; import datetime as D; ok(len(a) == 1 and a[0]["kim"] == "Ahmet" and D.date.fromisoformat(a[0]["tarih"]).weekday() == 4, "söz telefona aday gitti (cuma)", a)
ok("ozet" in json.loads(r["motor"]), "sesli özet geldi", r["motor"])
# karşı görüş
nt = c.post("/api/notlar", json={"baslik": "Fırın kapasitesi"}, headers=X).json(); c.post("/api/not/%d/satir" % (nt.get("id") or nt["not"]["id"]), json={"metin": "Şu anki fırının kapasitesi yarı yarıya boş.", "tur": "yazi"}, headers=X)
iid = c.post("/api/ekip/isler", json={"metin": "İkinci fırını alayım mı?", "karsi": True}, headers=X).json()["id"]; x = d.al(); i.is_yap(x); r = c.get("/api/ekip/is/%d" % iid).json()["is"]
ok("Notunuzla çelişiyor" in r["sonuc"] and "Notunuz: Fırın kapasitesi" in r["sonuc"] and "Uydurma" not in r["sonuc"] and "1 itiraz elendi" in r["sonuc"], "karşı görüş: dayanaklı itiraz kaldı, uydurma rakamlı atıldı", r["sonuc"])
ok("Notunuzla" in json.loads(r["motor"])["ozet"] or json.loads(r["motor"])["ozet"].startswith("Karşı görüş hazır"), "uzun sonuç üç cümleye indi", r["motor"]); ok(not any("tools" in g for _, g in gorulen), "bu yollarda modele araç verilmedi")
# uyku mantığı
L = []; tut = L.append; ayar.yaz({"uyku": {"dk": 30}}); uyku._D.update(son_bak=0, tutuyor=False); uyku.APOLLO[:] = [str(KOK / "ap.log")]
uyku.bak(5, tut, 1000); ok(L == [True], "iş varken uyku tutulur", L); uyku.bak(None, tut, 1100); ok(L == [True, False], "iş bitince bırakılır", L)
(KOK / "ap.log").write_text("[x] CLIENT CONNECTED\n"); uyku.bak(None, tut, 1200); ok(L[-1] is True and uyku.durum()["neden"] == "Moonlight bağlı", "Moonlight bağlıyken tutulur"); (KOK / "ap.log").write_text("CLIENT CONNECTED\nCLIENT DISCONNECTED\n"); uyku.bak(None, tut, 1300); ok(L[-1] is False, "Moonlight kopunca bırakılır")
(KOK / "modeller").mkdir(exist_ok=True); (KOK / "modeller" / "x.yarim").write_text("a"); uyku.bak(None, tut, 1400); ok(L[-1] is True and "indirme" in uyku.durum()["neden"], "indirme sürerken tutulur"); os.utime(KOK / "modeller" / "x.yarim", (1, 1)); uyku.bak(None, tut, 1500); ok(L[-1] is False, "indirme durunca bırakılır")
P = {"STANDBYIDLE": 1200, uyku.GOZETIMSIZ: 120}
def pw(*a):
    if a[0] == "/setacvalueindex": P[a[3]] = int(a[4]); return 0, ""
    if a[0] == "/query": return 0, "Güç Ayarı GUID: x\n  Olası En Az: 0x00000000\n Geçerli AC: 0x%08x\n Geçerli DC: 0x00000384\n" % P[a[3]]
    return 0, ""
uyku._pw = pw; ayar.yaz({"uyku": {"dk": 0}}); ok(uyku.kur(30) == "" and set(P.values()) == {1800}, "uyku 30 dakika: iki süre de ayarlandı", P); uyku.kur(60); ok(uyku.kur(0) == "" and P["STANDBYIDLE"] == 1200 and P[uyku.GOZETIMSIZ] == 120, "kapatınca ilk günkü değerler geri kondu", P)
print("SONUÇ:", "HATASIZ (%d ✔)" % n if not hata else hata); sys.exit(bool(hata))
