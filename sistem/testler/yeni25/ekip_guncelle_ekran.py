"""Ayarlar → «Bilgisayardaki yapay zekâ» kartı (390 ve 340 px): sahte GitHub + gerçek Depo + gerçek nabız. Önce: DEPO_GUNCELLE_API=http://127.0.0.1:5899 bash testler/arac/sunucu.sh basla. python … <klasör>"""
import asyncio, http.server, httpx, json, os, sys, tempfile, threading, time
from playwright.async_api import async_playwright
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; O = sys.argv[1]; os.makedirs(O, exist_ok=True); hata = []; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, R + "/bilgin-ekip/program"); from bilgin_ekip import ayar as EA, depo as DP
J = json.load(open(R + "/surum.json", encoding="utf-8")); J["ekip"] = "9.0.1"; J.setdefault("ekip_dosyalar", {"ekip/a": "0" * 64}); J["yenilikler"] = ["Program açma birkaç saniye", "Kısa araştırma yarım dakika", "Bilgisayardaki yapay zekâyı telefondan güncelleme"]
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s): b = b"a" * 40 if s.path == "/commits/main" else json.dumps(J).encode(); s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5899), B).serve_forever, daemon=True).start()
c = httpx.Client(base_url=U); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); EA.yaz({"depo": {"internet": U, "yerel": ""}}); dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:09", "ip": "192.168.1.9"})
DP.SURUM = "2.5.8"; G = {"suruyor": False}; gelen = []
def isci():
    while True:
        n = dp.nabiz({"ip": "192.168.1.9", "model_durum": "hazır", "guncelleme": dict(G)})
        if n.get("guncelle"): gelen.append(n["guncelle"]); G.update(suruyor=True, asama="İndi. Süren iş bitince kurulacak…", hedef="9.0.1")
        time.sleep(.5)
threading.Thread(target=isci, daemon=True).start(); time.sleep(1.5)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for g in (390, 340):
            G.clear(); G.update(suruyor=False); DP.SURUM = "2.5.8"; gelen.clear(); await asyncio.sleep(1.2)
            x = await b.new_context(viewport={"width": g, "height": 844}, device_scale_factor=2); await x.add_cookies([{"name": k, "value": v, "url": U} for k, v in c.cookies.items()]); s = await x.new_page(); s.on("pageerror", lambda e: hata.append((g, str(e))))
            async def ac():
                await s.goto(U + "/#ayarlar"); await s.reload(); await s.wait_for_timeout(1500); return s.locator(".kart", has=s.locator("h2", has_text="Bilgisayardaki yapay zekâ")).last
            k = await ac(); await k.get_by_text("Yeni sürüm var mı?").click(); await s.wait_for_timeout(1500); t = await k.inner_text(); ("Bu seferlik bilgisayardan" in t and "Güncelle" not in t.split("Yeni")[1]) or hata.append((g, "eski sürüm", t)); await k.screenshot(path=O + "/1-eski-%d.png" % g)
            DP.SURUM = "2.5.9"; await asyncio.sleep(1.2); k = await ac(); await k.get_by_text("Yeni sürüm var mı?").click(); await s.wait_for_timeout(1500); await k.screenshot(path=O + "/2-var-%d.png" % g)
            d = k.locator("button.ana-d"); await d.click(); await s.wait_for_timeout(500); (not gelen) or hata.append((g, "tek dokunuşta gitti")); await k.screenshot(path=O + "/3-emin-%d.png" % g); await d.click(); await s.wait_for_timeout(3500)
            gelen == [{"surum": "9.0.1"}] or hata.append((g, "istek", gelen)); await s.wait_for_timeout(5000); t = await k.inner_text(); "Süren iş bitince" in t or hata.append((g, "aşama", t)); await k.screenshot(path=O + "/4-suruyor-%d.png" % g)
            DP.SURUM = "9.0.1"; G.clear(); G.update(suruyor=False, hedef="9.0.1", bitti=True, tamam=True, t=int(time.time())); await s.wait_for_timeout(9000); t = await k.inner_text(); "9.0.1 kuruldu" in t or hata.append((g, "kuruldu", t)); await k.screenshot(path=O + "/5-bitti-%d.png" % g)
            w = await s.evaluate("[document.documentElement.scrollWidth, innerWidth]"); w[0] <= w[1] or hata.append((g, "taşma", w))
        await b.close()
asyncio.run(main()); print("SONUÇ", "HATASIZ" if not hata else hata); os._exit(bool(hata))
