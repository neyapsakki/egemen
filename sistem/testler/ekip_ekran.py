import httpx, asyncio, sys
from playwright.async_api import async_playwright
U="http://127.0.0.1:5800"; X={"X-Depo":"1"}
c=httpx.Client(base_url=U); c.post("/api/giris",json={"ad":"furkan","parola":"deneme.parola1"})
k=c.post("/api/ekip/kod",headers=X).json()["kod"]
A=dict(X,**{"X-Ekip-Anahtar":httpx.post(U+"/api/ekip/isci/eslestir",json={"kod":k,"ad":"Asıl bilgisayar","mac":"aa:bb:cc:dd:ee:ff"},headers=X).json()["anahtar"]})
httpx.post(U+"/api/ekip/isci/nabiz",json={"surum":"0.1","bilgi":{"model":"Qwen4-35B-A3B · RTX 4090"}},headers=A)
for m,t in [("İndirilenler klasöründeki PDF'leri aylara göre klasörle","bilgisayar"),("Depo için yedek listesini Markdown tablo olarak çıkaran Python betiği yaz ve test et","kod"),("RTX 4090 için en iyi llama.cpp ayarlarını araştır, notuma yaz","arastirma")]:
    c.post("/api/ekip/isler",json={"metin":m,"tur":t},headers=X)
j=httpx.post(U+"/api/ekip/isci/al",headers=A).json()["is"]
for t in ["Yönetici işi 2 adıma böldü: 1) PDF'leri bul 2) aylara taşı","Bilgisayar uzmanı: 37 PDF bulundu (C:\\Users\\furkan\\Downloads)","Plan: 2026-10, 2026-11, 2026-12 klasörleri açılacak"]:
    httpx.post(U+f"/api/ekip/isci/is/{j['id']}",json={"islem":"olay","metin":t},headers=A)
httpx.post(U+f"/api/ekip/isci/is/{j['id']}",json={"islem":"onay","soru":"37 PDF 3 klasöre taşınsın mı?","ayrinti":"Taşıma geri alınabilir; işlem günlüğü tutulur."},headers=A)
j2=httpx.post(U+"/api/ekip/isci/al",headers=A).json()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":400,"height":860},device_scale_factor=2)
        await ctx.add_cookies([{"name":k_,"value":v_,"url":U} for k_,v_ in c.cookies.items()])
        pg=await ctx.new_page(); await pg.goto(U+"/#ekip"); await pg.wait_for_timeout(1800)
        await pg.screenshot(path=sys.argv[1]+"/asistan-liste.png")
        await pg.goto(U+"/#ekip/%d"%j["id"]); await pg.wait_for_timeout(1800)
        await pg.screenshot(path=sys.argv[1]+"/asistan-is.png")
        sw=await pg.evaluate("document.documentElement.scrollWidth"); print("scrollWidth",sw)
        await pg.goto(U+"/#ekip"); await pg.wait_for_timeout(1500); await pg.click("#ekMenu"); await pg.wait_for_timeout(400)
        await pg.screenshot(path=sys.argv[1]+"/asistan-menu.png")
        await pg.goto(U+"/#ayarlar"); await pg.wait_for_timeout(1800)
        el=await pg.query_selector("text=Bilgin Kaydet (Firefox eklentisi)")
        if el: await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(300)
        await pg.screenshot(path=sys.argv[1]+"/ayarlar-kaydet.png")
        await b.close()
asyncio.run(main())
