"""Depo 2.6.22: iş adı listelenirken şifre / PIN rakamları örtülür. Önce: arac/sunucu.sh basla"""
import os, sys, httpx
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from depo.gizli import sir_ort as f
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:400])
for m, yok in (("Ekranı aç, 1234 PIN kodu", "1234"), ("şifrem 987654 bunu yaz", "987654"), ("PIN kodu: 4321", "4321"), ("parola abc 20245", "20245"), ("Onay kodu 554433 geldi", "554433")): d("örtülür: " + m[:14], yok not in f(m), f(m))
for m in ("Yarın 1500 lira öde", "saat 1530'da ara", "2026 yılı planı", "iş 286 bitti mi"): d("dokunulmaz: " + m, f(m) == m, f(m))
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
c.post("/api/ekip/isler", json={"metin": "Bana rapor hazırla, 7788 PIN kodu", "tur": "otomatik"}, headers=X)
an = c.post("/api/egemen/cihaz", json={"ad": "T"}, headers=X).json()["qr"].split("anahtar=")[1]; Y = c.post("/v1/bilet", headers={"Authorization": "Bearer " + an}).json()["yol"]
t = c.get(Y + "liste").text; d("telefondaki listede görünmez", "7788" not in t and "rapor hazırla" in t, t[:400])
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
