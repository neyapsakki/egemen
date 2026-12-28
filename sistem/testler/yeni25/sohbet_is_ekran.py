"""Egemen sayfası: iş verme, sonucun gelmesi, dokununca açılan adres (390 ve 340 px). Önce: arac/sunucu.sh basla. python sohbet_is_ekran.py <klasör>"""
import asyncio, os, sys, tempfile, threading, time, httpx
from playwright.async_api import async_playwright
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; O = sys.argv[1]; os.makedirs(O, exist_ok=True); hata = []
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program")); from bilgin_ekip import ayar as EA, depo as DP
c = httpx.Client(base_url=U); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); EA.yaz({"depo": {"internet": U, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:09", "ip": "192.168.1.9"})
def isci():
    while True:
        dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır", "calisan_is": 7}); x = dp.al()
        if x: time.sleep(1 if x["tur"] == "sohbet" else 5); dp.bitir(x["id"], "cevap", "[[IS]] Bugünkü un fiyatlarını internette araştır" if x["tur"] == "sohbet" else "50 kg un 1.234 TL.\nKaynak: https://ornek.example/cok/uzun/bir/adres/un-fiyatlari-aralik-2026-guncel-liste\n<b>kalın değil</b>", "", False, None)
        time.sleep(.5)
threading.Thread(target=isci, daemon=True).start(); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for g in (390, 340):
            x = await b.new_context(viewport={"width": g, "height": 844}, device_scale_factor=2); await x.add_cookies([{"name": k, "value": v, "url": U} for k, v in c.cookies.items()]); s = await x.new_page(); kon = []; s.on("pageerror", lambda e: kon.append(str(e)))
            await s.goto(U + "/#egemen"); await s.wait_for_timeout(1200)
            await s.fill("#egYazi", "YouTube'u açıp Furkan yazar mısın?"); await s.click("#egGonder"); await s.wait_for_timeout(1200); h = await s.eval_on_selector_all(".eg-bag", "l=>l.map(a=>[a.href,a.textContent])"); (h and "search_query=Furkan" in h[0][0] and "YouTube" in h[0][1]) or hata.append((g, "adres", h))
            await s.fill("#egYazi", "Bugünkü un fiyatlarını araştırır mısın?"); await s.click("#egGonder"); await s.wait_for_timeout(4600); t = await s.inner_text("#egAkis"); "İşe koyuldum" in t or hata.append((g, "iş yazısı", t)); await s.screenshot(path="%s/%d-is.png" % (O, g))
            await s.wait_for_timeout(8000); t = await s.inner_text("#egAkis"); ("1.234 TL" in t and "İşe koyuldum" not in t and "<b>kalın" in t) or hata.append((g, "sonuç", t)); (await s.eval_on_selector_all(".eg-balon.bekliyor", "l=>l.length")) == 0 or hata.append((g, "bekliyor kaldı"))
            w = await s.evaluate("[document.documentElement.scrollWidth, innerWidth, document.querySelector('.eg').scrollWidth, document.querySelector('.eg').clientWidth, document.querySelector('.eg-ad').getClientRects().length, document.querySelector('.eg-ad').offsetHeight]"); (w[0] <= w[1] and w[2] <= w[3] and w[5] < 30) or hata.append((g, "taşma", w)); await s.screenshot(path="%s/%d-sonuc.png" % (O, g)); kon and hata.append((g, kon))
        await b.close()
asyncio.run(main()); print("SONUÇ", "HATASIZ" if not hata else hata); os._exit(bool(hata))
