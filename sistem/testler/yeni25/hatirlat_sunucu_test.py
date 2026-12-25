"""Depo 2.6.3: anlamadan «tamam» demez; telefon hatırlatmaları kendi içine alır. Gerçek deneme Depo'suyla (sunucu.sh basla)."""
import json, sqlite3, sys, time, httpx
from datetime import datetime, timedelta
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = 0
def d(ad, k, ek=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(ek)[:900], flush=True)
c = httpx.Client(base_url=U, timeout=60); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); P = lambda y, j=None: c.post(y, json=j or {}, headers=X)
def cihaz(ad): return httpx.Client(base_url=U, timeout=60, headers={"Authorization": "Bearer " + P("/api/egemen/cihaz", {"ad": ad}).json()["anahtar"]})
T, T2 = cihaz("Telefonum"), cihaz("Tablet")
def soyle(m, t=T): return json.loads(t.post("/v1/egemen/ekran", json={"soru": m, "yazi": "Ana ekran", "uygulama": "x", "paket": "x", "yonet_olur": True}).text.strip().split("\n")[-1])["cevap"]
liste = lambda t=T: t.get("/v1/egemen/hatirlatmalar").json()["hatirlatmalar"]
yarin = (datetime.now() + timedelta(days=1)).date(); an = lambda x: datetime.fromtimestamp(x["ms"] / 1000)
r = soyle("yarın saat 9'da berberi hatırlat"); l = liste(); d("sade söz hemen kurulur, geri söylenir", "Yarın" in r and "09:00" in r.replace("9'da", "09:00") and len(l) == 1 and an(l[0]) == datetime(yarin.year, yarin.month, yarin.day, 9), (r, l))
r = soyle("yarın 8'den 18'e kadar saat başı Claude'u sıfırlamayı hatırlat"); l = [x for x in liste() if "sıfırla" in x["metin"]]; d("saat başı: 11 ayrı çalma telefona gider", "saat başı" in r and len(l) == 11 and [an(x).hour for x in l] == list(range(8, 19)), (r, l))
r = soyle("yarın 8'de başla saat başı su içmeyi hatırlat"); d("bitiş söylenmediyse nerede biteceği söylenir", "22:00" in r and "Bitişini söylemediniz" in r, r)
n = len(liste()); r = soyle("eve gelince süt almayı hatırlat"); d("koşullu söz: «tamam» yok, soru var", "?" in r and "Tamam" not in r and len(liste()) == n, r)
r = soyle("yarın 8'de"); d("cevap önceki sözle birleşir (Asıl kapalıyken de kaybolmaz, uydurmaz)", "Tamam" not in r and "?" in r, r)
r = soyle("yarın saat 7'de, yok 8'de sütçüyü hatırlat"); d("emin değilse anladığını söyleyip sorar", "Şöyle anladım" in r and "08:00" in r and len(liste()) == n, r)
r = soyle("evet"); l = liste(); d("panelde «evet» işi gerçekten yapar", "Tamam" in r and any(x["metin"] == "Sütçüyü" and an(x).hour == 8 for x in l), (r, l[-3:]))
r = soyle("yarın 10'da olmazsa 11'de kargoyu hatırlat"); r2 = soyle("hayır"); d("«hayır» deyince kurulmaz", "Vazgeçildi" in r2 and not any("argo" in x["metin"] for x in liste()), (r, r2))
gc = datetime.now() - timedelta(hours=1)
if 13 <= gc.hour <= 22: r = soyle("bugün saat %d:%02d'de ilacı hatırlat" % (gc.hour, gc.minute)); d("geçmiş saate «tamam» demez", "Tamam" not in r and "geçti" in r, r)
# telefondan basılan düğmeler
l = [x for x in liste() if "sıfırla" in x["metin"]]; i = l[2]
y = T.post("/v1/egemen/hatirlatmalar", json={"isler": [dict(i, ne="bitir")]}).json()["hatirlatmalar"]; d("«Bugünlük yeter» o günün kalanını siler, ötekilere dokunmaz", not any("sıfırla" in x["metin"] for x in y) and any("erber" in x["metin"] for x in y), y)
T.post("/v1/egemen/hatirlatmalar", json={"isler": [dict(i, ne="bitir")] * 2 + [{"bozuk": 1}, "x"]}); d("aynı düğme iki kez / bozuk kayıt gelirse zararsız", any("erber" in x["metin"] for x in liste()))
b = next(x for x in liste() if "erber" in x["metin"]); y = T.post("/v1/egemen/hatirlatmalar", json={"isler": [dict(b, ne="tamam")]}).json()["hatirlatmalar"]; d("«Tamam» tek seferliği kapatır", not any("erber" in x["metin"] for x in y), y)
d("anahtarsız verilmez", httpx.get(U + "/v1/egemen/hatirlatmalar").status_code == 401)
r = soyle("her gün saat 9'da ilacı hatırlat"); l = [x for x in liste() if "lac" in x["metin"]]; d("her gün: 30 günün hepsi önceden telefonda", len(l) in (30, 31), len(l))
for k in range(60): soyle("yarın %d:%02d'de iş %d hatırlat" % (10 + k % 10, k % 60, k + 100)) if k < 3 else None
t0 = time.time(); [liste() for _ in range(20)]; d("liste hızlı", (time.time() - t0) / 20 < .25, (time.time() - t0) / 20)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
