"""Depo 2.4.2: ev Wi-Fi'sindeyken bağlanan telefona dışarıda da çalışan (internet) adresi verilir. Önce: arac/sunucu.sh basla"""
import sys, httpx
U = "http://127.0.0.1:5800"; ok = hata = 0
sys.path.insert(0, "/tmp/dt")
from depo import ayar
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:400])
c = httpx.Client(base_url=U, timeout=60); g = c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); ck = "; ".join("%s=%s" % x for x in g.cookies.items())
def bagla(host, koken=None):
    b = {"X-Depo": "1", "Host": host, "Cookie": ck}
    if koken: b["Origin"] = koken
    r = httpx.post(U + "/api/egemen/cihaz", json={"ad": "Dnm"}, headers=b); j = r.json() if r.status_code == 200 else {"adres": r.text, "qr": "", "anahtar": "?"}; return j
IN = "https://" + ayar.TUNEL_AD
j = bagla(ayar.TUNEL_AD); d("internetten bağlanınca internet adresi", j["adres"] == IN + "/v1", j)
for h in (ayar.YEREL_AD, ayar.YEREL_AD + ":443", ayar.YEREL_AD.upper(), ayar.YEREL_AD + ":%d" % ayar.PORT_YEREL):
    j = bagla(h); d("ev ağından bağlanınca da internet adresi (%s)" % h, j["adres"] == IN + "/v1" and j["qr"] == j["adres"] + "#anahtar=" + j["anahtar"], j)
j = bagla("127.0.0.1:5800"); d("deneme bilgisayarında kendi adresi", j["adres"] == "http://127.0.0.1:5800/v1", j)
d("verilen anahtar geçerli", httpx.get(U + "/v1/models", headers={"Authorization": "Bearer " + j["anahtar"]}).json()["data"][0]["id"] == "egemen")
print("SONUÇ", ok, "geçti", hata, "kaldı"); sys.exit(bool(hata))
