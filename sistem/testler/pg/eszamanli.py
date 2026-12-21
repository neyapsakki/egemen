"""PostgreSQL kipinde aynı anda yazma: 20 istemci × 15 satır = 300 satır; kayıp / çift kayıt / sıra bozulması olmamalı."""
import httpx, concurrent.futures as cf, time
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
c = httpx.Client(base_url=U, timeout=60); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
nid = c.post("/api/notlar", json={"baslik": "Eşzamanlı yazma"}, headers=X).json()["id"]
def isci(i):
    k = httpx.Client(base_url=U, timeout=60, cookies=c.cookies); t = []
    for j in range(15):
        t0 = time.time(); r = k.post("/api/not/%d/satir" % nid, json={"metin": "i%02d-s%02d" % (i, j)}, headers=X).json(); t.append(time.time() - t0)
        assert r.get("ok"), r
    return t
t0 = time.time()
with cf.ThreadPoolExecutor(20) as ex: sureler = sum(ex.map(isci, range(20)), [])
sat = c.get("/api/not/%d" % nid).json()["not"]["satirlar"]; m = [s["metin"] for s in sat]
sureler.sort()
print("satır:", len(m), "| farklı:", len(set(m)), "| beklenen 300 | toplam %.1f sn | orta %.0f ms | %%95 %.0f ms | en kötü %.0f ms" % (
    time.time() - t0, sureler[len(sureler) // 2] * 1000, sureler[int(len(sureler) * .95)] * 1000, sureler[-1] * 1000))
print("ESZAMANLI:", "TAMAM" if len(m) == 300 and len(set(m)) == 300 else "HATA")
