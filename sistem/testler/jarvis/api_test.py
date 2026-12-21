"""Egemen (JARVIS) Depo tarafı: web API + telefon /v1 kapısı + Asıl bilgisayar sohbet yolu + bulut (sahte) + onay akışı."""
import json, os, sys, threading, time, http.server, urllib.request, http.cookiejar, subprocess
V = sys.argv[1]
os.environ.update(DEPO_KOK=V + "/BilginDepo", DEPO_DENEME="1", DEPO_YEREL_AG="0", DEPO_GIZLI_DOSYA=V + "/gizli.json", DEPO_KORGUN=V + "/korgun")
sys.path.insert(0, "/home/claude/dtas")
from depo import ekip as EP, vt
B = "http://127.0.0.1:5800"
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), urllib.request.ProxyHandler({}))
def ist(y, yol, g=None, bas=None, ham=False):
    h = {"X-Depo": "1", "Content-Type": "application/json", **(bas or {})}
    r = urllib.request.Request(B + yol, data=json.dumps(g).encode() if g is not None else None, headers=h, method=y)
    try:
        with op.open(r, timeout=60) as c: t = c.read().decode()
    except urllib.error.HTTPError as e: t = e.read().decode(); 
    return t if ham else json.loads(t)
S = {"gecti": 0, "kaldi": 0}
def bak(ad, kosul, ek=""):
    S["gecti" if kosul else "kaldi"] += 1; print(("OK  " if kosul else "HATA"), ad, ("" if kosul else ek))
# sahte bulut (OpenAI uyumlu)
BUL = {"say": 0, "bozuk": False}
class Bulut(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _j(self, d, k=200):
        b = json.dumps(d).encode(); self.send_response(k); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self._j({"data": [{"id": "auto"}]})
    def do_POST(self):
        g = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        BUL["say"] += 1; BUL["son"] = g; BUL["yetki"] = self.headers.get("Authorization")
        if BUL["bozuk"]: return self._j({"error": "kota"}, 429)
        self._j({"model": "sahte-gemini", "choices": [{"message": {"content": "Ankara, Türkiye'nin başkentidir."}}]})
sv = http.server.ThreadingHTTPServer(("127.0.0.1", 8097), Bulut); threading.Thread(target=sv.serve_forever, daemon=True).start()

bak("giriş", ist("POST", "/api/giris", {"ad": "furkan", "parola": "deneme.parola1"})["ok"])
d = ist("GET", "/api/jarvis/durum?oturum=t1")
bak("durum: PC yok, bulut kapalı", d["ok"] and not d["pc"]["var"] and not d["bulut"]["acik"], d)
# 1) komutlar (web)
j = ist("POST", "/api/jarvis/sor", {"metin": "yarın 7'de su faturasını hatırlat", "oturum": "t1", "sesli": True})
bak("hatırlat → hatırlatma kuruldu", j["ok"] and j.get("yapilan", {}).get("tur") == "hatirlatma" and "07:00" in j["cevap"], j)
h = ist("GET", "/api/hatirlatma")
bak("hatırlatma listede", any("Su faturasını" in x["metin"] for x in h["hatirlatmalar"]), h)
j = ist("POST", "/api/jarvis/sor", {"metin": "Not al: un siparişi 40 çuval", "oturum": "t1"})
bak("not al → Egemen notları", j["ok"] and j.get("yapilan", {}).get("tur") == "not", j)
n = ist("GET", "/api/not/%d" % j["yapilan"]["not_id"])
bak("not satırı yazıldı", "40 çuval" in json.dumps(n, ensure_ascii=False), str(n)[:300])
j = ist("POST", "/api/jarvis/sor", {"metin": "son eklediğin notu sil", "oturum": "t1"})
bak("sil → onay kartı (hemen yapılmadı)", j["ok"] and j.get("onay") and j["beyin"] == "onay", j)
n2 = ist("GET", "/api/not/%d" % n["not"]["id"] if "not" in n else "/api/not/1")
bak("onaysız silinmedi", "40 çuval" in json.dumps(n2, ensure_ascii=False))
o = j["onay"]
y = ist("POST", "/api/jarvis/onay/%d" % o["id"], {"belirtec": "yanlis"})
bak("yanlış belirteç reddedildi", not y["ok"], y)
y = ist("POST", "/api/jarvis/onay/%d" % o["id"], {"belirtec": o["belirtec"]})
bak("onay → silindi", y["ok"] and "çöp" in y["cevap"], y)
y2 = ist("POST", "/api/jarvis/onay/%d" % o["id"], {"belirtec": o["belirtec"]})
bak("aynı onay ikinci kez kullanılamaz", not y2["ok"], y2)
# 2) soru: beyin yok
j = ist("POST", "/api/jarvis/sor", {"metin": "Türkiye'nin başkenti neresi?", "oturum": "t1"})
bak("beyin yokken anlaşılır cevap", j["ok"] and j["beyin"] == "yok", j)
# 3) bulut
a = ist("POST", "/api/jarvis/ayar", {"adres": "http://127.0.0.1:8097/v1", "anahtar": "sahte-birlesik-anahtar", "etkin": True})
bak("bulut ayarı: açık, anahtar gösterilmiyor", a["ok"] and a["bulut"]["acik"] and a["bulut"]["anahtar_var"] and "sahte-birlesik" not in json.dumps(a), a)
j = ist("POST", "/api/jarvis/sor", {"metin": "Türkiye'nin başkenti neresi?", "oturum": "t1"})
bak("genel soru → bulut", j["ok"] and j["beyin"] == "bulut" and "Ankara" in j["cevap"] and BUL["yetki"] == "Bearer sahte-birlesik-anahtar", j)
bak("buluta geçmiş gitti (sistem + soru)", BUL["son"]["messages"][0]["role"] == "system" and BUL["son"]["messages"][-1]["content"].startswith("Türkiye"))
k0 = BUL["say"]
j = ist("POST", "/api/jarvis/sor", {"metin": "IBAN'ım TR12 0006 4000 0011 2345 6789 01 doğru mu?", "oturum": "t1"})
bak("kişisel bilgi buluta GİTMEDİ", BUL["say"] == k0 and j["beyin"] in ("yok", "bekliyor"), j)
# 4) Asıl bilgisayar (sahte işçi)
kod = EP.eslestirme_kodu_uret(); bel = EP.eslestir(kod, "Asıl", "aa:bb:cc:dd:ee:ff", "192.168.1.20", {})
isci = EP.isci_bul(bel); EP.nabiz(isci, "2.0", {"model_durum": "hazır"})
BUL["bozuk"] = True
j = ist("POST", "/api/jarvis/sor", {"metin": "Bana kısa bir şiir yaz", "oturum": "t1"})
bak("bulut hata verince → Asıl bilgisayar sırası", j["ok"] and j["beyin"] == "bekliyor" and j.get("is_id"), j)
x = EP.sonraki_is(isci)
bak("işçi önce sohbet işini alır", x and x["tur"] == "sohbet" and json.loads(x["metin"])["soru"] == "Bana kısa bir şiir yaz", x and x["tur"])
EP.bitir(isci, x["id"], "cevap", "Kış geldi, fırın sıcak.", "", None, False)
d = ist("GET", "/api/jarvis/durum?oturum=t1&mesajlar=1")
bak("cevap sohbete işlendi", any(m["mesaj_id"] == j["mesaj_id"] and "fırın" in m["cevap"] for m in d["yeni"]) and any(m["metin"] == "Kış geldi, fırın sıcak." and m["beyin"] == "pc" for m in d["mesajlar"]), d["yeni"])
isl = ist("GET", "/api/ekip/isler")
bak("sohbet işleri Asistan listesinde görünmez", all(i["tur"] != "sohbet" for i in isl["isler"]))
BUL["bozuk"] = False
ist("POST", "/api/jarvis/ayar", {})      # bulut yeniden denensin (hatadan sonra 60 sn bekleme)
# 5) telefon kapısı /v1
c = ist("POST", "/api/egemen/cihaz", {"ad": "OPPO A6 Pro"})
bak("cihaz anahtarı + QR adresi", c["ok"] and c["anahtar"].startswith("egm_") and c["qr"].endswith("#anahtar=" + c["anahtar"]) and c["adres"].endswith("/v1"), c)
Y = {"Authorization": "Bearer " + c["anahtar"]}
m = ist("GET", "/v1/models", bas=Y)
bak("/v1/models", m["data"][0]["id"] == "egemen", m)
bak("/v1 anahtarsız → 401", "Geçersiz" in ist("GET", "/v1/models", ham=True))
bak("/v1 yanlış anahtar → 401", "Geçersiz" in ist("GET", "/v1/models", bas={"Authorization": "Bearer egm_" + "x" * 40}, ham=True))
r = ist("POST", "/v1/chat/completions", {"model": "egemen", "messages": [{"role": "system", "content": "x"}, {"role": "user", "content": "Ankara nerede?"}]}, bas=Y)
bak("/v1 akışsız cevap (bulut)", r["choices"][0]["message"]["content"].startswith("Ankara"), r)
t = ist("POST", "/v1/chat/completions", {"model": "egemen", "stream": True, "messages": [{"role": "user", "content": "10 dakika sonra çayı hatırlat"}]}, bas=Y, ham=True)
parca = [json.loads(l[6:]) for l in t.splitlines() if l.startswith("data: {")]
yazi = "".join(p["choices"][0]["delta"].get("content", "") for p in parca)
bak("/v1 akışlı (SSE) + komut", "hatırlatacağım" in yazi and t.strip().endswith("data: [DONE]") and parca[-1]["choices"][0]["finish_reason"] == "stop", t[:300])
t = ist("POST", "/v1/chat/completions", {"model": "egemen", "messages": [{"role": "user", "content": "son hatırlatmayı sil"}]}, bas=Y)
bak("/v1 silme → «evet» istenir", "evet" in t["choices"][0]["message"]["content"], t)
t = ist("POST", "/v1/chat/completions", {"model": "egemen", "messages": [{"role": "user", "content": "son hatırlatmayı sil"}, {"role": "assistant", "content": "..."}, {"role": "user", "content": "Evet"}]}, bas=Y)
bak("/v1 «evet» → silindi", "silindi" in t["choices"][0]["message"]["content"], t)
t = ist("POST", "/v1/chat/completions", {"model": "egemen", "messages": [{"role": "user", "content": "Evet"}]}, bas=Y)
bak("/v1 bekleyen onay yokken «evet» = normal soru", "silindi" not in t["choices"][0]["message"]["content"], t)
# telefon → Asıl bilgisayar (kişisel), işçi 2 sn sonra cevaplar
def isci_cevapla():
    for _ in range(40):
        x = EP.sonraki_is(isci)
        if x: EP.bitir(isci, x["id"], "cevap", "Kayıtlı IBAN biçimi doğru görünüyor.", "", None, False); return
        time.sleep(0.25)
threading.Thread(target=isci_cevapla, daemon=True).start()
k0 = BUL["say"]; t0 = time.time()
t = ist("POST", "/v1/chat/completions", {"model": "egemen", "stream": True, "messages": [{"role": "user", "content": "IBAN'ım TR12 0006 4000 0011 2345 6789 01 biçimi doğru mu"}]}, bas=Y, ham=True)
yazi = "".join(json.loads(l[6:])["choices"][0]["delta"].get("content", "") for l in t.splitlines() if l.startswith("data: {"))
bak("/v1 kişisel → yalnız Asıl bilgisayar (bulut çağrılmadı)", BUL["say"] == k0 and "IBAN" in yazi, yazi)
cl = ist("GET", "/api/egemen/cihaz")
cid = cl["cihazlar"][0]["id"]
bak("cihaz listesi: son kullanım yazıldı", cl["cihazlar"][0]["son"])
ist("POST", "/api/egemen/cihaz", {"kaldir": cid})
bak("kaldırılan cihaz giremez", "Geçersiz" in ist("GET", "/v1/models", bas=Y, ham=True))
df = ist("GET", "/api/jarvis/defter")
bak("olay defteri dolu (web + telefon)", len(df["kayitlar"]) >= 8 and {k["kaynak"] for k in df["kayitlar"]} >= {"jarvis", "telefon"})
print("SONUC", S["gecti"], "/", S["gecti"] + S["kaldi"])
