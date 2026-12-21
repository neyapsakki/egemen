import asyncio, httpx
from playwright.async_api import async_playwright
U="http://127.0.0.1:5800"
c=httpx.Client(base_url=U); c.post("/api/giris",json={"ad":"furkan","parola":"deneme.parola1"})
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"])
        ctx=await b.new_context(viewport={"width":400,"height":860}); 
        await ctx.add_cookies([{"name":k,"value":v,"url":U} for k,v in c.cookies.items()])
        pg=await ctx.new_page(); hata=[]; pg.on("pageerror", lambda e: hata.append(str(e)))
        await pg.goto(U+"/#ekip"); await pg.wait_for_timeout(1200)
        print("mikrofon düğmesi:", await pg.is_visible("#ekMik"))
        await pg.click("#ekMik"); await pg.wait_for_timeout(1500)
        print("pencere var:", await pg.query_selector(".pencere") is not None, "| bildirim:", [await x.inner_text() for x in await pg.query_selector_all(".bildirim")])
        print("guvenli:", await pg.evaluate("[window.isSecureContext, !!window.AudioWorkletNode, !!navigator.mediaDevices]"))
        if await pg.query_selector(".pencere"):
            print("pencere:", (await pg.inner_text(".pencere"))[:80].replace("\n"," | ")); await pg.click(".pencere [data-v]")
        print("sayfa hataları:", hata)
        await b.close()
asyncio.run(main())
