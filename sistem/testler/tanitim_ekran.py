import httpx, asyncio, sys
from playwright.async_api import async_playwright
U="http://127.0.0.1:5800"; X={"X-Depo":"1"}
c=httpx.Client(base_url=U); c.post("/api/giris",json={"ad":"furkan","parola":"deneme.parola1"})
k=c.post("/api/ekip/kod",headers=X).json()["kod"]
A=dict(X,**{"X-Ekip-Anahtar":httpx.post(U+"/api/ekip/isci/eslestir",json={"kod":k,"ad":"Asıl bilgisayar","mac":"aa:bb:cc:dd:ee:77"},headers=X).json()["anahtar"]})
oz={"goz":True,"ocr":True,"ses":True,"seslendirme":True,"kod_ajani":True,"beceri":9,"claude":True,"gemini":False,"youtube":False,"mcp":["getir","git","context7"],"oturumda":True,"bulut":False,"telegram":True,"zamanli":["Sabah bülteni"],"hafiza":0}
print(httpx.post(U+"/api/ekip/isci/nabiz",json={"surum":"1.0.0","bilgi":{"model":"Qwen4-35B-A3B","ozellik":oz}},headers=A).json())
hata=[]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=2)
        await ctx.add_cookies([{"name":k_,"value":v_,"url":U} for k_,v_ in c.cookies.items()])
        pg=await ctx.new_page(); konsol=[]; pg.on("pageerror", lambda e: konsol.append(str(e)))
        await pg.goto(U+"/#ayarlar"); await pg.wait_for_timeout(1500)
        el=await pg.query_selector("text=Asistan: neler yapabilir?")
        if el: await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(300)
        await pg.screenshot(path=sys.argv[1]+"/1-ayarlar-karti.png")
        await pg.click("text=Tanıtımı aç"); await pg.wait_for_timeout(1800)
        await pg.screenshot(path=sys.argv[1]+"/2-tanitim-ust.png")
        sw=await pg.evaluate("document.documentElement.scrollWidth"); print("scrollWidth",sw); sw<=390 or hata.append("taşma %s"%sw)
        n=await pg.evaluate("document.querySelectorAll('.tanitim-satir').length"); print("satır",n); n==22 or hata.append("satır %s"%n)
        r=await pg.evaluate("[...document.querySelectorAll('.tanitim-satir')].map(x=>x.querySelector('b').textContent+': '+x.querySelector('.rozet').textContent)")
        print("\n".join(r))
        "Claude'a / Gemini'ye sorar: hazır" in r or hata.append("claude durumu")
        "YouTube videosunu özetler: kapalı / kurulmadı" in r or hata.append("youtube durumu")
        await pg.evaluate("document.querySelectorAll('.tanitim-satir')[5].scrollIntoView()"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=sys.argv[1]+"/3-tanitim-liste.png")
        v=await pg.evaluate("(async()=>{const v=document.querySelector('video');v.muted=true;await v.play();await new Promise(r=>setTimeout(r,1500));return [v.currentTime,v.videoWidth,v.duration]})()")
        print("video oynuyor:",v); (v[0]>0.5 and v[1]==720) or hata.append("video")
        await pg.click("button:has-text(\"Asistana yaz\") >> nth=0"); await pg.wait_for_timeout(1500)
        t=await pg.evaluate("document.querySelector('#ekMetin').value"); print("taslak:",t); "PDF" in t or hata.append("taslak")
        await pg.screenshot(path=sys.argv[1]+"/4-asistan-taslak.png")
        konsol and hata.append("js hatası: %s"%konsol)
        await b.close()
asyncio.run(main())
print("SONUÇ:", "HATASIZ" if not hata else hata)
