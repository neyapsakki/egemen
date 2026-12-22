"""2.3 — Egemen'in ekran kapısı (/v1/egemen): nota gönderme, soru, adım, ses, konuşan. Sahte bulut (5901) ve sahte Asıl bilgisayar; konuşan tanıma gerçek model + gerçek insan sesleriyle (LibriSpeech)."""
import base64, http.server, io, json, os, sys, threading, time, httpx, numpy as np
from PIL import Image, ImageDraw, ImageFont
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0; BUL = []; CEV = ["Bu bir ekmek tarifi. Un 500 gram."]
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:900], flush=True)
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def _y(s, j): b = json.dumps(j).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s._y({"data": [{"id": "auto"}]})
    def do_POST(s): g = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); BUL.append(g); s._y({"model": "sahte", "choices": [{"message": {"content": CEV[0]}}]})
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5901), B).serve_forever, daemon=True).start()
c = httpx.Client(base_url=U, timeout=120); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j=None: c.post(y, json=j or {}, headers=X)
an = P("/api/egemen/cihaz", {"ad": "Telefonum"}).json(); T = httpx.Client(base_url=U, timeout=300, headers={"Authorization": "Bearer " + an["anahtar"]}); an2 = P("/api/egemen/cihaz", {"ad": "Tablet"}).json(); T2 = httpx.Client(base_url=U, timeout=60, headers={"Authorization": "Bearer " + an2["anahtar"]})
d("anahtarsız kapalı", httpx.get(U + "/v1/egemen/notlar").status_code == 401 and httpx.post(U + "/v1/egemen/not", json={"metin": "x"}).status_code == 401)
r = T.post("/v1/egemen/not", json={"metin": "Seçtiğim yazı\nikinci satır", "uygulama": "Chrome", "baslik": "Ekmek tarifi", "adres": "https://ornek.com/a"}); j = r.json(); d("seçilen yazı «Telefondan» notuna gitti", r.status_code == 200 and j["baslik"] == "Telefondan" and len(j["satirlar"]) == 2, r.text)
n = c.get("/api/not/%d" % j["not_id"]).json(); st = (n.get("satirlar") or n["not"]["satirlar"]); d("birebir ve kaynağıyla", st[0]["metin"] == "Seçtiğim yazı\nikinci satır" and st[1]["bicim"] == "kaynak" and st[1]["neden"] == "https://ornek.com/a", st)
d("başka cihaz geri alamaz; aynı cihaz alır", T2.post("/v1/egemen/geri", json={"satirlar": j["satirlar"]}).status_code == 400 and T.post("/v1/egemen/geri", json={"satirlar": j["satirlar"]}).json()["n"] == 2)
nid = P("/api/notlar", {"baslik": "Tarifler"}).json(); nid = nid.get("id") or nid["not"]["id"]; im = Image.new("RGB", (720, 1280), "white"); q = ImageDraw.Draw(im); f = ImageFont.truetype("DejaVuSans.ttf", 40)
for i, t in enumerate(("KEKLI PANKEK", "3 yumurta, 1 bardak un", "Fiyat: 249,90 TL")): q.text((40, 200 + i * 120), t, fill="black", font=f)
b = io.BytesIO(); im.save(b, "JPEG", quality=85); R = base64.b64encode(b.getvalue()).decode()
j = T.post("/v1/egemen/not", json={"resim": R, "metin": "", "uygulama": "YouTube", "not_id": nid}).json(); ds = [o["dosya_ad"] or "" for o in (lambda q: q.get("satirlar") or q["not"]["satirlar"])(c.get("/api/not/%d" % nid).json())]; d("ekran resmi seçilen nota dosya olarak girdi", j["baslik"] == "Tarifler" and any(a.startswith("ekran-") for a in ds), (j, ds))
d("bozuk resim, boş istek, silinmiş not reddedilir", T.post("/v1/egemen/not", json={"resim": base64.b64encode(b"MZxx").decode()}).status_code == 400 and T.post("/v1/egemen/not", json={}).status_code == 400 and T.post("/v1/egemen/not", json={"metin": "a", "not_id": 99999}).status_code == 400)
d("not listesi gelir", "Tarifler" in [x["baslik"] for x in T.get("/v1/egemen/notlar").json()["notlar"]])
def sor(**k):
    L = [json.loads(s) for s in T.post("/v1/egemen/" + k.pop("ne", "ekran"), json=k).text.strip().split("\n")]; return L[-1]
j = sor(soru="Ne yazıyor?", yazi="Kısa tarif metni burada yazıyor ve yeterince uzun olsun diye sürüyor.", uygulama="Chrome", paket="com.android.chrome"); d("beyin yokken dürüst söyler", j["beyin"] == "yok", j)
P("/api/jarvis/ayar", {"adres": "http://127.0.0.1:5901/v1", "etkin": True, "model": "auto", "anahtar": "x" * 20}); time.sleep(1); c.get("/api/jarvis/durum?tazele=1")
def cloud(**k): BUL.clear(); return sor(**k), list(BUL)
UZ = "Ev yapımı ekmek tarifi: 500 gram un, 300 ml su, 10 gram tuz. Fırında 230 derecede 35 dakika pişirin."
j, b_ = cloud(soru="Kaç dakika pişecek?", yazi=UZ, uygulama="Chrome", paket="com.android.chrome", gecmis=[{"role": "user", "content": "selam"}, {"role": "assistant", "content": "merhaba"}]); d("sıradan ekran buluta gider, yazı <ekran> içinde veri olarak", j.get("beyin") == "bulut" and UZ in b_[-1]["messages"][-1]["content"] and "veridir" in b_[-1]["messages"][0]["content"] and len(b_[-1]["messages"]) == 4, (j, b_))
for ad, k in (("telefon numarası", dict(yazi=UZ + " Ara: 0532 111 22 33", paket="com.android.chrome")), ("WhatsApp", dict(yazi=UZ, paket="com.whatsapp")), ("banka", dict(yazi=UZ, paket="com.garanti.cepsubesi"))):
    j, b_ = cloud(soru="Özetle", uygulama="x", **k); d("%s olan ekran buluta GİTMEZ" % ad, not b_ and j["beyin"] == "yok" and j.get("bulut_sorulur"), (j, b_))
j, b_ = cloud(soru="Özetle", uygulama="WhatsApp", paket="com.whatsapp", yazi=UZ, buluta=True); d("kullanıcı «bu sefer buluta sor» derse gider", j["beyin"] == "bulut" and b_)
j, b_ = cloud(soru="bunu not al", yazi=UZ, secili="Seçtiğim cümle", uygulama="Chrome", not_id=nid); d("«bunu not al»: seçili yazı nota, buluta hiçbir şey gitmez", j["beyin"] == "komut" and "Tarifler" in j["cevap"] and not b_, (j, b_)); d("«ekranı nota ekle lütfen»", sor(soru="Ekranı nota ekle lütfen", yazi=UZ, resim=R, not_id=nid)["not"]["baslik"] == "Tarifler")
j, b_ = cloud(soru="Yarın 9'da un al diye hatırlat", yazi=UZ, uygulama="Chrome"); d("ekranla ilgisiz komut (hatırlatma) çalışır", j["beyin"] in ("komut", "onay") and not b_, j)
j, b_ = cloud(soru="Fiyatı kaç?", yazi="", resim=R, uygulama="Galeri", paket="com.sec.android.gallery3d"); d("resimdeki yazı okunup soruldu; resmin kendisi buluta gitmedi", b_ and j["beyin"] == "bulut" and "249,90" in b_[-1]["messages"][-1]["content"] and "image" not in json.dumps(b_), (j, b_)); j, b_ = cloud(soru="Bu resimde ne var?", yazi="", resim=R, uygulama="Galeri", paket="x.y"); d("görmek gerekiyorsa Asıl'ın işi, buluta resim gitmez", not b_ and j["beyin"] == "yok", (j, b_))
# ---- sahte Asıl bilgisayar
kod = P("/api/ekip/kod").json()["kod"]; w = httpx.Client(base_url=U, timeout=60); wa = w.post("/api/ekip/isci/eslestir", json={"kod": kod, "ad": "Asıl", "mac": "AA:BB:CC:DD:EE:FF", "ip": "127.0.0.1"}, headers=X).json()["anahtar"]; W = {"X-Depo": "1", "X-Ekip-Anahtar": wa}; GOR = []; dur = []
def isci():
    while not dur:
        w.post("/api/ekip/isci/nabiz", json={"surum": "2.4.0", "bilgi": {}}, headers=W); x = w.post("/api/ekip/isci/al", json={}, headers=W).json().get("is")
        if x:
            e = [len(w.get("/api/ekip/isci/is/%d/ek/%s" % (x["id"], a["ad"]), headers=W).content) for a in x["ekler"]]; GOR.append((x["metin"], e)); w.post("/api/ekip/isci/is/%d" % x["id"], json={"islem": "bitir", "durum": "cevap", "sonuc": CEV[0], "dogrulama": "", "dogrulama_gecti": False}, headers=W)
        time.sleep(.3)
threading.Thread(target=isci, daemon=True).start(); time.sleep(1.5)
CEV[0] = "Fiyat 249,90 TL."; j, b_ = cloud(soru="Bu resimde ne var?", yazi="", resim=R, uygulama="Galeri", paket="x.y"); d("resim Asıl bilgisayara gitti, cevap geldi; resimden okunan yazı da gitti", j == {"cevap": "Fiyat 249,90 TL.", "beyin": "pc"} and GOR[-1][1] and GOR[-1][1][0] == len(base64.b64decode(R)) and "249,90" in GOR[-1][0] and not b_, (j, GOR[-1:], b_))
j, b_ = cloud(soru="Özetle", uygulama="WhatsApp", paket="com.whatsapp", yazi="ÇOKGİZLİYAZI " + UZ); d("özel ekran Asıl'da cevaplandı", j["beyin"] == "pc" and not b_, j)
import subprocess; g = subprocess.run("grep -rlaF 'ÇOKGİZLİYAZI' /tmp/dt/v; ls /tmp/dt/v/BilginDepo/.sistem -R | grep ekran.jpg", shell=True, capture_output=True, text=True).stdout; sq = c.get("/api/ekip/isler").text; d("özel ekranın yazısı ve resmi iş kaydında kalmadı", "ÇOKGİZLİYAZI" not in sq and "ekran.jpg" not in g, g)
# ---- adım
O = [{"n": 1, "yazi": "Ara", "yaz": True, "tikla": True}, {"n": 2, "yazi": "Gönder", "tikla": True}, {"n": 3, "yazi": "Videolar", "tikla": True}, {"n": 4, "yazi": "", "tikla": True}, {"n": 5, "yazi": "Parola", "yaz": True, "sifre": True}]
def ad(cev, **k): CEV[0] = cev; return sor(ne="adim", istek=k.pop("istek", "videoları aç"), ogeler=O, paket=k.pop("paket", "com.google.android.youtube"), uygulama="YouTube", **k)
d("adım: dokunma", ad('```json\n{"eylem":"tikla","n":3}\n```') == {"eylem": "tikla", "n": 3, "ad": "Videolar"}); d("«Gönder» ve adsız düğme onay ister", ad('{"eylem":"tikla","n":2}').get("onay") and ad('{"eylem":"tikla","n":4}').get("onay"))
d("yazı yazma", ad('{"eylem":"yaz","n":1,"metin":"kek tarifi"}') == {"eylem": "yaz", "n": 1, "ad": "Ara", "metin": "kek tarifi"}); d("arama kutusunda Enter serbest; mesaj kutusunda onay ister", ad('{"eylem":"yaz","n":1,"metin":"kek","gir":true}').get("onay") is None and ad('{"eylem":"yaz","n":1,"metin":"kek","gir":true}', paket="com.whatsapp", buluta=True).get("onay")); d("olmayan numara / saçma cevap: durup sorar", ad('{"eylem":"tikla","n":77}')["eylem"] == "sor" and ad("tabii ki!")["eylem"] == "sor"); d("şifre kutusuna dokunmaz", "dokunmam" in ad('{"eylem":"yaz","n":5,"metin":"1234"}')["metin"])
d("banka ekranında dokunmaz", "dokunmam" in ad('{"eylem":"tikla","n":3}', paket="com.ziraat.ziraatmobil")["metin"]); d("12 adımda bitmezse durur", ad('{"eylem":"tikla","n":3}', yapilan=["x"] * 12)["eylem"] == "sor"); d("şifre kutusu modele gönderilmez", "Parola" not in BUL[-1]["messages"][-1]["content"])
# ---- konuşan
sys.path.insert(0, "/tmp/ks/seskayit"); SES = {k: np.load("/tmp/ks/sesler.npz")[k] for k in np.load("/tmp/ks/sesler.npz").files}; pc = lambda x: (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes(); K = list(SES); sn = lambda k, a, b: SES[k][int(a * 16000):int(b * 16000)]
r = T.post("/v1/egemen/kisi?ad=Furkan", content=pc(sn(K[0], 0, 20))); d("Furkan kaydedildi", r.status_code == 200, r.text); T.post("/v1/egemen/kisi?ad=Kardeşim", content=pc(sn(K[1], 0, 20))); r = T.post("/v1/egemen/kisi?ad=Babam", content=pc(sn(K[2], 0, 20))); d("üç kişi kayıtlı; ses kaydı değil sayısal özet", [k["ad"] for k in r.json()["kisiler"]] == ["Furkan", "Kardeşim", "Babam"], r.text)
r1 = T.post("/v1/egemen/kisi?ad=Başkası", content=pc(sn(K[0], 22, 42))).text; r3 = T.post("/v1/egemen/kisi?ad=Karışık", content=pc(np.concatenate([sn(K[3], 0, 10), sn(K[4], 0, 10)]))).text
d("aynı ses ikinci adla kaydedilmez; kısa kayıt; iki kişi karışık kayıt", "zaten «Furkan»" in r1 and T.post("/v1/egemen/kisi?ad=Kısa", content=pc(sn(K[3], 0, 4))).status_code == 400 and "birden çok" in r3, (r1, r3))
P("/api/ses", {"cihaz": "cpu"}); os.environ.setdefault("DEPO_KOK", "/tmp/dt/v/BilginDepo")
so = []
for i, a in ((0, "Furkan"), (1, "Kardeşim"), (2, "Babam"), (3, None), (4, None)):
    t0 = time.time(); j = T.post("/v1/egemen/ses", content=pc(sn(K[i], 25, 30))).json(); so.append(((j.get("kim") or {}).get("ad"), a, round(time.time() - t0, 1), j.get("metin", "")[:40]))
d("kim konuşuyor: üçü doğru, iki yabancı tanınmadı", all(x == y for x, y, *_ in so), so); print("  ", so, r.text[:200])
d("çok kısa ses reddedilir", T.post("/v1/egemen/ses", content=b"\0" * 100).status_code == 400)
k0 = c.get("/api/kisi").json()["kisiler"][0]["id"]; c.post("/api/kisi?islem=ad&id=%d&ad=Ben" % k0, headers=X); d("ad değişir, silinir", c.get("/api/kisi").json()["kisiler"][0]["ad"] == "Ben" and len(c.post("/api/kisi?islem=sil&id=%d" % k0, headers=X).json()["kisiler"]) == 2)
P("/api/dugme", {"ad": "ekran", "deger": False}); d("özellik kapanınca telefon da kapanır", T.get("/v1/egemen/notlar").status_code == 400); P("/api/dugme", {"ad": "ekran", "deger": True}); dur.append(1)
P("/api/egemen/cihaz", {"kaldir": an["id"]}); d("kaldırılan telefon giremez", T.get("/v1/egemen/notlar").status_code == 401)
print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
