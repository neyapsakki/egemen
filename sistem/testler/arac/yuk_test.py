"""2.1 — 50 eşzamanlı kullanıcı + 600 not: veri kaybı / çakışma / tepki süresi (yeni özellikler açıkken)."""
import asyncio, httpx, random, time, statistics as st
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
K = "ekmek un maya hamur fırın müşteri sipariş teslimat fatura elektrik kamyonet lastik okul doktor ilaç tatil otel bilgisayar ekran kablo batarya panel yağmur kira banka vergi".split()
async def ana():
    async with httpx.AsyncClient(base_url=U, timeout=120, limits=httpx.Limits(max_connections=60)) as c:
        print((await c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})).json())
        R = random.Random(1); t = time.time()
        async def nota(i):
            n = (await c.post("/api/notlar", json={"baslik": "Not %d %s" % (i, R.choice(K))}, headers=X)).json(); nid = n.get("id") or n["not"]["id"]
            for s in range(3): await c.post("/api/not/%d/satir" % nid, json={"metin": " ".join(R.choices(K, k=14)) + " işaret%d_%d" % (i, s), "tur": "yazi"}, headers=X)
        s = asyncio.Semaphore(50)
        async def sinirli(f):
            async with s: return await f
        await asyncio.gather(*[sinirli(nota(i)) for i in range(600)]); print("600 not + 1800 satır, 50 eşzamanlı: %.1f sn" % (time.time() - t))
        a = await c.post("/api/arac", json={"kur": "anlam"}, headers=X)
        while (j := (await c.get("/api/arac")).json())["anlam"]["is"]["suruyor"]: await asyncio.sleep(1)
        print("anlam modeli:", j["anlam"]); t = time.time()
        sur = []
        while time.time() - t < 200:      # arka planda dizinlenirken kullanıcı istekleri
            t0 = time.time(); r = (await c.get("/api/notlar")).json(); sur.append(time.time() - t0)
            y = (await c.get("/api/ara", params={"q": "araç bakımı masrafı"})).json().get("yakin"); await asyncio.sleep(1.5)
            if time.time() - t > 100 and y: break
        print("dizinlenirken not listesi: orta %.0f ms, en kötü %.0f ms (%d ölçüm)" % (st.median(sur) * 1000, max(sur) * 1000, len(sur)))
        async def is_(i):
            l = []
            for _ in range(6):
                t0 = time.time(); k = R.random()
                if k < .4: r = await c.get("/api/ara", params={"q": " ".join(R.choices(K, k=2))})
                elif k < .7: r = await c.get("/api/notlar")
                elif k < .85: r = await c.get("/api/takip")
                else: r = await c.post("/api/notlar", json={"baslik": "Yük %d" % i}, headers=X)
                assert r.json()["ok"], r.text[:200]; l.append(time.time() - t0)
            return l
        t = time.time(); l = sorted(x for y in await asyncio.gather(*[is_(i) for i in range(50)]) for x in y)
        print("50 kullanıcı × 6 istek: %.1f sn, orta %.0f ms, %%95 %.0f ms, en kötü %.0f ms" % (time.time() - t, st.median(l) * 1000, l[int(len(l) * .95)] * 1000, l[-1] * 1000))
        n = (await c.get("/api/notlar")).json()["notlar"]; ozgun = [x for x in n if x["baslik"].startswith("Not ")]
        print("VERİ:", "TAM" if len(ozgun) == 600 and all(x["satir_sayisi"] == 3 for x in ozgun) else "EKSİK", len(ozgun))
asyncio.run(ana())
