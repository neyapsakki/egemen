"""2.6.4 — not anlama gerçek deneme Depo'sunda (testler/arac/sunucu.sh basla)."""
import http.cookiejar, json, os, urllib.request
B = "http://127.0.0.1:5800"; h = 0
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), urllib.request.ProxyHandler({}))
def ist(y, yol, g=None):
    r = urllib.request.Request(B + yol, data=json.dumps(g).encode() if g is not None else None, headers={"X-Depo": "1", "Content-Type": "application/json"}, method=y)
    try:
        with op.open(r, timeout=60) as c: return json.loads(c.read())
    except urllib.error.HTTPError as e: return {"hata": e.read().decode()[:300]}
def k(ad, ok, *e):
    global h
    print("✔" if ok else "✘", ad, *(() if ok else e)); h += not ok
ist("POST", "/api/giris", {"ad": "furkan", "parola": "deneme.parola1"})
s = lambda m, o="n1": (ist("POST", "/api/jarvis/sor", {"metin": m, "oturum": o}).get("cevap") or "")
s("Veli usta salı günü gelecek"); r = s("az önce söylediğimi not et"); k("az önce söylediğim yazılır", "Not aldım: «Veli usta salı günü gelecek»" in r, r)
r = s("aklında tut kepenk ustasının adı Veli"); k("aklında tut", "Not aldım: «kepenk ustasının adı Veli»" in r, r)
r = s("not al"); k("tek başına: sorar", r == "Ne yazayım?", r)
r = s("un 20 çuval, maya 5 paket"); k("sonraki söz nota gider", "Not aldım: «un 20 çuval, maya 5 paket»" in r, r)
r = s("un kaç çuval kaldı acaba"); k("bir daha gitmez", "Not aldım" not in r, r)
r = s("bunu not et"); k("sorudan sonra «bunu»: hangisi diye sorar", "Neyi yazayım" in r, r)
s("not al"); r = s("vazgeç"); k("vazgeç", "almadım" in r, r)
s("not al"); r = s("yarın 9'da babamı hatırlat"); k("arada hatırlatma: not olmaz", "atırlat" in r and "Not aldım" not in r, r)
s("Kapı kilidi değişecek", "n2"); r = s("bunu not et", "n3"); k("başka oturumun sözü yazılmaz", r == "Ne yazayım?", r)
r = s("bunu not et", "n2"); k("kendi oturumunda yazılır", "Kapı kilidi değişecek" in r, r)
for m in ("kaydettiğim videoları göster", "not ortalaması nasıl hesaplanır", "not alma"): r = s(m, "n4"); k("karışmaz: " + m, "Not aldım" not in r, r)
r = s("son eklediğin notu sil", "n2"); k("silinir (iki adım)", "silinsin mi" in r, r)
print("HATASIZ" if not h else "HATA %d" % h); os._exit(h > 0)
