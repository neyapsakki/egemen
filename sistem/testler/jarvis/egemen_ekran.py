import httpx, asyncio, sys, json, os
from playwright.async_api import async_playwright
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
c = httpx.Client(base_url=U); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
hata = []
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        for gen, yuk, ad in ((390, 844, "telefon"), (1280, 860, "masaustu")):
            ctx = await b.new_context(viewport={"width": gen, "height": yuk}, device_scale_factor=2)
            await ctx.add_cookies([{"name": k_, "value": v_, "url": U} for k_, v_ in c.cookies.items()])
            pg = await ctx.new_page(); konsol = []; pg.on("pageerror", lambda e: konsol.append(str(e)))
            await pg.goto(U + "/#egemen"); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/{ad}-1-acilis.png")
            for m in ["Not al: un siparişi 40 çuval", "yarın 7'de su faturasını hatırlat", "Türkiye'nin başkenti neresi?"]:
                await pg.fill("#egYazi", m); await pg.click("#egGonder"); await pg.wait_for_timeout(900)
            await pg.screenshot(path=f"{OUT}/{ad}-2-sohbet.png")
            t = await pg.evaluate("[...document.querySelectorAll('.eg-balon')].map(b=>b.innerText)")
            any("Not aldım" in x for x in t) or hata.append(ad + ": not cevabı yok")
            any("hatırlatacağım" in x for x in t) or hata.append(ad + ": hatırlatma cevabı yok")
            any("Ankara" in x for x in t) or hata.append(ad + ": bulut cevabı yok")
            await pg.fill("#egYazi", "son eklediğin notu sil"); await pg.click("#egGonder"); await pg.wait_for_timeout(900)
            await pg.screenshot(path=f"{OUT}/{ad}-3-onay.png")
            on = pg.locator(".eg-onay button.tehlike").last
            await on.click(); await pg.wait_for_timeout(300)
            (await on.inner_text()).startswith("Emin") or hata.append(ad + ": ilk dokunuş «emin misiniz» olmadı")
            await on.click(); await pg.wait_for_timeout(1000)
            t = await pg.evaluate("[...document.querySelectorAll('.eg-balon')].map(b=>b.innerText)")
            any("çöp kutusuna" in x for x in t) or hata.append(ad + ": onaydan sonra silinmedi")
            await pg.click("#egMik"); await pg.wait_for_timeout(1500)
            vis = await pg.evaluate("!document.querySelector('#egCanli').hidden && document.querySelector('#egMik').classList.contains('acik')")
            print(ad, "mikrofon (kum havuzunda ses modeli yok):", vis)
            await pg.screenshot(path=f"{OUT}/{ad}-4-dinliyor.png")
            if await pg.is_visible("#egIptal"): await pg.click("#egIptal")
            await pg.wait_for_timeout(500)
            sw = await pg.evaluate("[document.documentElement.scrollWidth, innerWidth, document.querySelector('.eg').scrollWidth, document.querySelector('.eg').clientWidth]")
            (sw[0] <= sw[1] and sw[2] <= sw[3]) or hata.append(ad + ": yatay taşma %s" % sw)
            # uzun metin ve 9999 taşma denetimi
            await pg.fill("#egYazi", "Not al: " + "çokuzunbirkelimeboşluksuz" * 8 + " 9999 9999 9999"); await pg.click("#egGonder"); await pg.wait_for_timeout(900)
            sw = await pg.evaluate("[document.documentElement.scrollWidth, innerWidth, document.querySelector('.eg-akis').scrollWidth, document.querySelector('.eg-akis').clientWidth]")
            (sw[0] <= sw[1] and sw[2] <= sw[3]) or hata.append(ad + ": uzun metinde taşma %s" % sw)
            # ayarlar: Egemen kartı + telefon bağla QR
            await pg.goto(U + "/#ayarlar"); await pg.wait_for_timeout(1200)
            await pg.locator("#egTelBagla").scroll_into_view_if_needed(); await pg.screenshot(path=f"{OUT}/{ad}-5-ayar-kart.png")
            await pg.click("#egTelBagla"); await pg.wait_for_timeout(300); await pg.click("[data-t]"); await pg.wait_for_timeout(1200)
            (await pg.locator(".eg-qr svg").count()) == 1 or hata.append(ad + ": QR çizilmedi")
            await pg.screenshot(path=f"{OUT}/{ad}-6-qr.png")
            konsol and hata.append(ad + ": sayfa hatası " + "; ".join(konsol))
            await ctx.close()
        await b.close()
asyncio.run(main())
print("HATALAR:", hata or "yok")
