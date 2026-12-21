import httpx, asyncio, sys
from playwright.async_api import async_playwright
U="http://127.0.0.1:5800"; X={"X-Depo":"1"}
c=httpx.Client(base_url=U); c.post("/api/giris",json={"ad":"furkan","parola":"deneme.parola1"})
k=c.post("/api/ekip/kod",headers=X).json()["kod"]
A=dict(X,**{"X-Ekip-Anahtar":httpx.post(U+"/api/ekip/isci/eslestir",json={"kod":k,"ad":"Asıl bilgisayar","mac":"aa:bb:cc:dd:ee:ff"},headers=X).json()["anahtar"]})
httpx.post(U+"/api/ekip/isci/nabiz",json={"bilgi":{"model":"Qwen4-35B-A3B","model_durum":"hata: model dosyası bulunamadı E:\\BilginEkip\\modeller\\Qwen4-35B-A3B\\Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"}},headers=A)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":400,"height":700},device_scale_factor=2)
        await ctx.add_cookies([{"name":k_,"value":v_,"url":U} for k_,v_ in c.cookies.items()])
        pg=await ctx.new_page(); await pg.goto(U+"/#ekip"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=sys.argv[1]); print("taşma:", await pg.evaluate("document.documentElement.scrollWidth"))
        await b.close()
asyncio.run(main())
