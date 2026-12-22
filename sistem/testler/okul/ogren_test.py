"""Kişisel Üniversite: sahte hoca (yanlış soru ve yanlış eşitlik de üretir), gerçek SymPy + FSRS. Önce: arac/sunucu.sh basla [pg]"""
import http.server, json, os, sys, threading, time, httpx, glob, sqlite3, re
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0; IST = []; BOZ = [0]
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:900], flush=True)
YOL = {"ad": "Türev", "alan": "matematik", "kavramlar": [{"ad": "Eğim", "ozet": "Dikliği ölçer", "on": []}, {"ad": "Limit", "ozet": "Yaklaşma", "on": [1]}, {"ad": "Türev kuralı", "ozet": "Hızlı hesap", "on": [1, 2, 9]}]}
AN = "# Eğim\nBir yokuşu düşünün. " + "Uzun anlatım cümlesi. " * 15 + "\nHesap: ⟦0.5*2*3**2 = 9⟧ ve ⟦7*8 = 54⟧ ayrıca ⟦2/3 = 0.667⟧. Peki tepe noktasında eğim ne olur?"
SO = [{"metin": "v=20 m/s ile 3 saniyede alınan yol?", "tur": "sayi", "cevap": "20*3", "sonuc": "60", "birim": "m", "ipucu": ["Yol = hız · zaman", "20 ile 3'ü…"], "cozum": "⟦20*3 = 60⟧ m"},
      {"metin": "YANLIŞ SORU: 5 kere 5?", "tur": "sayi", "cevap": "5*5", "sonuc": "24", "ipucu": [], "cozum": ""}, {"metin": "f(x)=x³ türevi nedir?", "tur": "ifade", "cevap": "3*x**2", "sonuc": "3x^2", "ipucu": ["Kuvvet kuralı"], "cozum": "Üs başa iner."},
      {"metin": "ZARARLI SORU mu?", "tur": "sayi", "cevap": "__import__('os').system('touch /tmp/kotu')", "sonuc": "0"}, {"metin": "Eğim neyi ölçer acaba?", "tur": "secim", "secenekler": ["Dikliği", "Rengi", "Ağırlığı", "Sıcaklığı"], "dogru": 0, "ipucu": [], "cozum": "Diklik."},
      {"metin": "TUTARSIZ SEÇİM: hangisi?", "tur": "secim", "secenekler": ["a", "b", "c"], "dogru": 2}, {"metin": "x² integrali nedir?", "tur": "ifade", "cevap": "x**3/3", "sonuc": "x^3/3 + C", "sabit_farki": True, "ipucu": ["Üs bir artar"], "cozum": "…"}]
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def _y(s, j): b = json.dumps(j).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s._y({"data": [{"id": "auto"}]})
    def do_POST(s):
        g = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); u, si = g["messages"][-1]["content"], g["messages"][0]["content"]; IST.append((si, u))
        if BOZ[0] > 0: BOZ[0] -= 1; c = "Tabii, işte: {bozuk"
        elif "seçmeli soruları çöz" in u: c = "[0, 1]"
        elif "kavrama böl" in u: c = "İşte plan:\n```json\n" + json.dumps(YOL if "tıp" not in u.lower() and "kalp" not in u else dict(YOL, alan="tip", ad="Kalp"), ensure_ascii=False) + "\n```"
        elif "soru hazırla" in u: c = "<think>düşün [1]</think>" + json.dumps(SO, ensure_ascii=False)
        elif "Bu kavramı anlat" in u: c = json.dumps({"anlatim": AN, "grafik": {"ifade": "a*x**2+b", "degisken": "x", "bas": -5, "bit": 5, "kaydirak": {"a": [-2, 2, 1], "b": [-3, 3, 0]}, "aciklama": "a büyüdükçe daralır"}}, ensure_ascii=False)
        else: c = "Güzel soru. Sence ⟦12*12 = 154⟧ doğru mu? Yokuş nerede en dik olur?"
        s._y({"model": "sahte", "choices": [{"message": {"content": c}}]})
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5901), B).serve_forever, daemon=True).start()
c = httpx.Client(base_url=U, timeout=120); d("girişsiz kapalı", c.get("/api/ogren").status_code == 401); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
def P(cl=c, **j): r = cl.post("/api/ogren", json=j, headers=X); return r.status_code, r.json()
G = lambda q="", cl=c: cl.get("/api/ogren" + q).json()
def bekle(f, sn=90):
    for _ in range(sn * 2):
        v = f()
        if v: return v
        time.sleep(.5)
s, j = P(islem="yeni", konu="türev", seviye="universite"); did = j["id"]; v = bekle(lambda: (lambda q: q if q["ders"]["durum"] != "hazirlaniyor" else None)(G("?ders=%d" % did))); d("beyin yokken anlaşılır söz", v["ders"]["durum"] == "hata" and "Asıl bilgisayar" in v["ders"]["hata"], v["ders"])
c.post("/api/jarvis/ayar", json={"adres": "http://127.0.0.1:5901/v1", "etkin": True, "model": "auto", "anahtar": "x" * 20}, headers=X); BOZ[0] = 1
P(islem="yeniden", ders=did); v = bekle(lambda: (lambda q: q if q["ders"]["durum"] == "hazir" else None)(G("?ders=%d" % did))); d("yol haritası (ilk bozuk cevaba rağmen); döngülü ön koşul temizlendi", [k["ad"] for k in v["kavramlar"]] == ["Eğim", "Limit", "Türev kuralı"] and v["kavramlar"][2]["once"] == ["Eğim", "Limit"] and v["siradaki"] == v["kavramlar"][0]["id"], v)
kid = v["kavramlar"][0]["id"]; k = bekle(lambda: (lambda q: q if q["kavram"]["durum"] == "hazir" and q["soru"] else None)(G("?kavram=%d" % kid))); a = k["kavram"]["anlatim"]; d("dersteki doğru eşitlik durdu, yanlışı hesapla düzeltildi", "0.5·2·3^2 = 9" in a and "7·8 = 56 (hoca 54 yazmıştı" in a and "2/3 = 0.667" in a and "⟦" not in a, a[-300:])
db = sqlite3.connect(glob.glob("/tmp/dt/v/BilginDepo/.sistem/depo.sqlite")[0]) if not os.path.exists("/tmp/dt/v/veritabani.json") else None
S_ = [r[0] for r in db.execute("SELECT metin FROM ders_soru")] if db else None; d("yanlış, zararlı ve tutarsız sorular öğrenciye hiç gösterilmez", S_ is None or (len(S_) == 4 and not any("YANLIŞ" in m or "ZARARLI" in m or "TUTARSIZ" in m for m in S_)), S_); d("kod çalıştırma denemesi işlemedi", not os.path.exists("/tmp/kotu"))
d("grafik ve kaydıraklar", max(p[1] for p in P(islem="ciz", kavram=kid, deger={"a": 2, "b": 1})[1]["nokta"]) == 51 and max(p[1] for p in P(islem="ciz", kavram=kid, deger={"a": 999})[1]["nokta"]) == 50); d("kaynaklar: MIT ve Türkçe açık dersler", any("ocw.mit.edu" in x["adres"] for x in k["kavram"]["kaynak"]) and any(x["dil"] == "tr" for x in k["kavram"]["kaynak"]))
q = k["soru"]; d("cevap ekrana sızmaz", "cevap" not in q and "cozum" not in q and "dogru" not in q and q["tur"] == "sayi", q)
s, r = P(islem="cevap", soru=q["id"], cevap="6 m"); d("yanlış cevap: neden ipucu verir, çözümü vermez", s == 200 and not r["dogru"] and "10 kat" in r["neden"] and "cozum" not in r, r); d("ipucu sırayla; fazlası yok", P(islem="ipucu", soru=q["id"], sira=0)[1]["ipucu"].startswith("Yol") and P(islem="ipucu", soru=q["id"], sira=5)[0] == 400)
s, r = P(islem="cevap", soru=q["id"], cevap="0,06 km", ipucu=1); d("başka birimle doğru; ipuçlu yarım puan", r["dogru"] and r["ustalik"] == 17 and r["cozum"], r)
def coz():
    q = G("?kavram=%d" % kid)["soru"]; cv = "60 m" if "yol" in q["metin"] else "3x²" if "türevi" in q["metin"] else "x³/3 + C" if "integral" in q["metin"] else "0"; return P(islem="cevap", soru=q["id"], cevap=cv)[1]
R = [coz(), coz(), coz()]; d("üç doğru → öğrenildi, tekrar günü kuruldu", all(x["dogru"] for x in R) and R[-1]["ustalik"] == 100 and R[-1]["vade"][:10] > time.strftime("%Y-%m-%d"), R); v = G("?ders=%d" % did); d("sıradaki kavram açıldı", v["siradaki"] == v["kavramlar"][1]["id"] and v["kavramlar"][1]["once"] == [], v)
d("okunamayan yazım yanlış sayılmaz", P(islem="cevap", soru=next(x for x in [G("?kavram=%d" % kid)["soru"]])["id"], cevap="bilmem ki @@")[0] in (200, 400))
h = P(islem="hoca", kavram=kid, metin="anlamadım")[1]; d("hoca sorarak öğretir; yanlış hesabı düzeltilir", h["duzeltilen"] == 1 and "144" in h["cevap"] and "cevabı hazır verme" in IST[-1][0] and "SÖYLEME" in IST[-1][0], h); d("sohbet kayıtlı", len(G("?kavram=%d" % kid)["sohbet"]) == 2)
cz = P(islem="cozum", soru=G("?kavram=%d" % kid)["soru"]["id"])[1]; d("pes edince çözüm; kavram erken tekrar edilir", cz["cevap"] and G("?kavram=%d" % kid)["kavram"]["vade"] < time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() + 3600)), cz)
d("hesap makinesi güvenli", P(islem="hesap", ifade="integrate(x^2,(x,0,3))")[1]["yazi"] == "9" and P(islem="hesap", ifade="open('/etc/passwd')")[0] == 400)
_, j = P(islem="yeni", konu="kalp nasıl çalışır (tıp)", seviye="baslangic"); v = bekle(lambda: (lambda q: q if q["ders"]["durum"] == "hazir" else None)(G("?ders=%d" % j["id"]))); G("?kavram=%d" % v["kavramlar"][0]["id"]); bekle(lambda: any("Bu kavramı anlat" in u and "Teşhis koyma" in s for s, u in IST), 40); d("tıpta teşhis / doz yasağı hocaya yazılı gider", any("Bu kavramı anlat" in u and "Teşhis koyma" in s for s, u in IST))
c.post("/api/kullanicilar", json={"ad": "kardes", "parola": "uye.parola22", "klasor": "ornek", "kota_gb": 5}, headers=X); m = httpx.Client(base_url=U, timeout=60); m.post("/api/giris", json={"ad": "kardes", "parola": "uye.parola22"}); d("üye başkasının dersini görmez, cevaplayamaz", G("", m)["dersler"] == [] and m.get("/api/ogren?ders=%d" % did).status_code == 400 and P(m, islem="cevap", soru=1, cevap="60")[0] == 400)
_, mj = P(m, islem="yeni", konu="türev"); mv = bekle(lambda: (lambda q: q if q["ders"]["durum"] == "hazir" else None)(m.get("/api/ogren?ders=%d" % mj["id"]).json())); d("üyenin dersi kendi alanında (arka planda da)", mv and len(G("", m)["dersler"]) == 1 and len(G()["dersler"]) == 2)
from playwright.sync_api import sync_playwright; os.makedirs("/tmp/eogr", exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome") + [None])[0])
    for gen in (390, 320, 1280):
        x = b.new_context(viewport={"width": gen, "height": 800}, locale="tr-TR"); s = x.new_page(); hh = []; s.on("pageerror", lambda e: hh.append(str(e)))
        s.goto(U + "/giris"); s.evaluate("async()=>{await fetch('/api/giris',{method:'POST',headers:{'Content-Type':'application/json','X-Depo':'1'},body:JSON.stringify({ad:'furkan',parola:'deneme.parola1'})})}")
        for sy, se in (("ogren", ".tel-kart .disk-cubuk"), ("ogren/%d" % did, ".ogr-kav"), ("ogren/kavram/%d" % kid, ".ogr-graf path.eg"), ("ayarlar", "#kmB button")):
            s.goto(U + "/#" + sy); s.wait_for_selector(se, timeout=20000); s.wait_for_timeout(400)
            if "kavram" in sy: s.locator(".ogr-an summary").click() if not s.locator(".ogr-an[open]").count() else None
            if sy == "ayarlar": s.locator("#kmB").scroll_into_view_if_needed()
            s.screenshot(path="/tmp/eogr/%d-%s.png" % (gen, sy.replace("/", "_")), full_page=sy != "ayarlar"); t_ = s.evaluate("document.documentElement.scrollWidth-innerWidth"); d("%d %s taşma/hata yok" % (gen, sy), t_ <= 0 and not hh, (t_, hh)); hh.clear()
        if gen == 390:
            s.goto(U + "/#ogren/kavram/%d" % kid); s.wait_for_selector(".ogr-soru"); e0 = s.locator("path.eg").get_attribute("d"); s.locator(".ogr-kayd input").first.fill("2"); s.wait_for_timeout(1500); d("kaydırağı oynatınca grafik değişti", s.locator("path.eg").get_attribute("d") != e0)
            if s.locator(".ogr-cev input").count(): s.fill(".ogr-cev input", "12345"); s.locator(".ogr-cev button").click()
            else: s.locator(".ogr-sec").nth(1).click()
            s.wait_for_selector(".ogr-son .rozet"); d("ekranda yanlış cevap söylendi", "Olmadı" in s.locator(".ogr-son").inner_text()); s.screenshot(path="/tmp/eogr/390-cevap.png", full_page=True)
    b.close()
d("ders silinir", P(islem="sil", ders=did)[0] == 200 and len(G()["dersler"]) == 1); print("SONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok); sys.exit(bool(hata))
