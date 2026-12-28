"""Bilgin Kaydet eklentisi uçtan uca deneme: Chromium + «browser» kabuğu, gerçek Depo (127.0.0.1:5800) ile."""
import asyncio, base64, io, json, os, re, sys, httpx
from playwright.async_api import async_playwright
KAY = "/home/claude/bk/kaynak"; T = "/home/claude/testler/bk"; CIK = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ekran"
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
hata = []
def ok(k, ad):
    print(("✔ " if k else "✘ ") + ad)
    if not k: hata.append(ad)
# küçük png (64x48, mavi) ve jpeg
from PIL import Image
def png(renk, w=320, h=200, fmt="PNG"):
    b = io.BytesIO(); Image.new("RGB", (w, h), renk).save(b, fmt); return b.getvalue()
RESIM1, RESIM2, IKON = png((30, 90, 200)), png((200, 120, 30), fmt="JPEG"), png((0, 0, 0), 16, 16)
SAYFA = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ÖRNEK Fırın Rehberi — Ekşi maya</title>
<style>body{font:16px/1.5 sans-serif;margin:0;padding:12px} nav a{margin-right:8px} img{max-width:100%}</style></head><body>
<header><nav><a href="/a">Ana sayfa</a><a href="/b">Hakkında</a><img src="/ikon.png" alt="logo"></nav></header>
<main><article>
<h1>Ekşi maya nasıl beslenir?</h1>
<p id="p1">Ekşi maya <b>her gün</b> aynı saatte beslenmelidir. <a href="/link">Ayrıntılı bilgi</a> için tabloya bakın.</p>
<p id="p2">Un ve su oranı 1:1 olmalıdır; reklam cümlesi burada.</p>
<figure id="f1"><img id="r1" src="/resim1.png" alt="Kavanozda ekşi maya"><figcaption>Kavanozda olgunlaşmış maya</figcaption></figure>
<h2 id="h2">Malzemeler</h2>
<ul id="ul"><li>100 g tam buğday unu</li><li>100 g ılık su<ul><li>Klor içermesin</li></ul></li></ul>
<table id="t1"><tr><th>Gün</th><th>Un</th></tr><tr><td>1</td><td>50 g</td></tr><tr><td>2</td><td>100 g</td></tr></table>
<p id="p3">Satır bir<br>Satır iki</p>
<img id="r2" data-src="/resim2.jpg" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="Tembel resim">
<pre id="kod">def besle(gun):
    return gun * 50</pre>
<p style="display:none">gizli paragraf</p>
<img id="r3" alt="Blob resmi">
</article></main>
<footer><p>© ÖRNEK site — alt bilgi</p></footer>
<script>fetch('/resim1.png').then(r=>r.blob()).then(b=>{document.getElementById('r3').src=URL.createObjectURL(b);});</script>
</body></html>"""
ARKA = open(KAY + "/arka.js").read().replace("var ADRES_INTERNET = 'https://blog.bilgin.biz.tr';", "var ADRES_INTERNET = 'http://test.yerel/depo';").replace(
    "var ADRES_YEREL = 'https://ev-blog.bilgin.biz.tr:5801';", "var ADRES_YEREL = 'http://yok.yerel';")
assert "test.yerel/depo" in ARKA and "yok.yerel" in ARKA
ICERIK = open(KAY + "/icerik.js").read()
KABUK = open(T + "/kabuk.js").read()
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
cevrimdisi = {"v": False}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 400, "height": 860}, device_scale_factor=2, is_mobile=True, has_touch=True, accept_downloads=True)
        async def yol(route):
            u = route.request.url
            if u.startswith("http://yok.yerel"): return await route.abort()
            if u.startswith("http://test.yerel/depo"):
                if cevrimdisi["v"]: return await route.abort()
                hed = U + u[len("http://test.yerel/depo"):]
                bas = {k: v for k, v in route.request.headers.items() if k.lower() in ("x-depo", "x-depo-anahtar", "content-type")}
                r = await route.fetch(url=hed, headers=bas, method=route.request.method, post_data=route.request.post_data_buffer)
                return await route.fulfill(response=r)
            if u.endswith("/resim1.png"): return await route.fulfill(body=RESIM1, content_type="image/png")
            if u.endswith("/resim2.jpg"): return await route.fulfill(body=RESIM2, content_type="image/jpeg")
            if u.endswith("/ikon.png"): return await route.fulfill(body=IKON, content_type="image/png")
            if u.startswith("http://test.yerel/genis"):
                return await route.fulfill(body=SAYFA.replace('<meta name="viewport" content="width=device-width,initial-scale=1">', ''), content_type="text/html; charset=utf-8")
            if u.startswith("http://test.yerel/"): return await route.fulfill(body=SAYFA, content_type="text/html; charset=utf-8")
            return await route.abort()
        await ctx.route("**/*", yol)
        pg = await ctx.new_page()
        hatalar = []
        pg.on("pageerror", lambda e: hatalar.append(str(e)))
        async def yukle(adres="http://test.yerel/sayfa"):
            await pg.goto(adres)
            await pg.evaluate(KABUK)
            await pg.evaluate("(function(browser){" + ARKA + "\n})(window.__bg)")
            await pg.evaluate("window.__bilginKaydetTest = function(t){ window.__T = t; };")
            await pg.evaluate("(function(browser){" + ICERIK + "\n})(window.__cs)")
            await pg.wait_for_timeout(400)
        await yukle()
        gd = "window.__T.gd"
        async def q(sel): return await pg.evaluate(f"!!{gd}.querySelector({json.dumps(sel)})")
        async def tikla(sel): await pg.evaluate(f"{gd}.querySelector({json.dumps(sel)}).click()")
        async def metin(sel): return await pg.evaluate(f"({gd}.querySelector({json.dumps(sel)})||{{}}).textContent||''")
        # 1) düğme görünür, bağlı değilken panel «bağla» der
        ok(await q(".dg"), "📝 düğmesi görünür")
        await tikla(".dg"); await pg.wait_for_timeout(300)
        ok(await q("[data-bagla]"), "bağlı değilken «Depo'ya bağla»")
        await pg.screenshot(path=CIK + "/bk-1-bagli-degil.png")
        await tikla("[data-bagla]"); await pg.wait_for_timeout(200)
        sek = await pg.evaluate("window.__test.tabs")
        ok(any("/eklenti-bagla" in s for s in sek), "bağla sayfası açılır")
        # 2) bağlanma: yanlış sayfadan gelen anahtar reddedilir, Depo sayfasından gelen kabul
        anahtar = c.post("/api/eklenti/bagla", json={"cihaz": "Android Firefox"}, headers=X).json()["anahtar"]
        r = await pg.evaluate("a => window.__test.bgCagir({tip:'baglandi', anahtar:a, kullanici:'furkan'}, 'https://kotu.site/eklenti-bagla')", anahtar)
        ok(r.get("ok") is False, "başka siteden gelen anahtar reddedilir")
        r = await pg.evaluate("a => window.__test.bgCagir({tip:'baglandi', anahtar:a, kullanici:'furkan'}, 'https://blog.bilgin.biz.tr/eklenti-bagla')", anahtar)
        ok(r.get("ok") is True, "Depo bağla sayfasından gelen anahtar kabul")
        await pg.wait_for_timeout(200)
        # 3) panel: not seçilmemiş → yeni not aç
        await tikla(".dg"); await pg.wait_for_timeout(500)
        ok("Not seçilmedi" in await metin(".not"), "not seçilmedi uyarısı")
        await pg.screenshot(path=CIK + "/bk-2-panel.png")
        await tikla("[data-kisim]"); await pg.wait_for_timeout(600)
        ok(await q("[data-yeni]"), "not seçimi açıldı (önce not)")
        await pg.evaluate(f"{gd}.querySelector('[data-yeni]').value = 'ÖRNEK Ekşi maya notları'")
        await tikla("[data-olustur]"); await pg.wait_for_timeout(800)
        # not seçildikten sonra seçim modu başlamalı
        ok(await q(".serit"), "yeni not açıldı, seçim modu başladı")
        # 4) seçim: p1, figure, ul ve tablo; p2 seçilip geri bırakılır; bağlantı tıklaması açılmaz
        url0 = pg.url
        for s in ["#p1 a", "#p2", "#r1", "#ul li", "#t1 td", "#p2", "#kod"]:
            await pg.click(s)
        await pg.wait_for_timeout(200)
        ok(pg.url == url0, "seçim modunda bağlantı açılmadı")
        say = await pg.evaluate("document.querySelectorAll('.bilgin-kaydet-secili').length")
        ok(say == 5, "5 öğe seçili (p2 geri bırakıldı) — %d" % say)
        await pg.screenshot(path=CIK + "/bk-3-secim.png")
        # «Üstünü de al»: son seçilen (pre) → article olmamalı; li → ul genişletme
        await tikla("[data-tamam]"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("document.querySelectorAll('.bilgin-kaydet-secili').length") == 0, "önizlemeye geçince yeşiller temizlendi")
        parcalar = await pg.evaluate(f"Array.from({gd}.querySelectorAll('.parca')).map(k => (k.querySelector('textarea')||{{}}).value || 'RESIM')")
        print("   önizleme parçaları:", parcalar)
        ok(parcalar[0].startswith("Ekşi maya her gün aynı saatte"), "ilk parça p1 (sayfa sırası)")
        ok("RESIM" in parcalar and any("Kavanozda olgunlaşmış" in x for x in parcalar), "figür: resim + alt yazı")
        ok(any("Gün | Un" in x for x in parcalar), "tablo satırları")
        ok(any("return gun * 50" in x for x in parcalar), "kod bloğu korunur")
        await pg.screenshot(path=CIK + "/bk-4-onizleme.png")
        # kelime sil + parça çıkar + geri al
        await pg.evaluate(f"""(() => {{ const t = {gd}.querySelector('.parca textarea'); t.value = t.value.replace(' Ayrıntılı bilgi için tabloya bakın.', ''); t.dispatchEvent(new Event('input')); }})()""")
        n0 = await pg.evaluate(f"{gd}.querySelectorAll('.parca').length")
        await pg.evaluate(f"{gd}.querySelectorAll('.parca')[{n0}-1].querySelector('[data-sil]').click()")
        ok(await pg.evaluate(f"{gd}.querySelectorAll('.parca').length") == n0 - 1, "× ile parça çıkar")
        await tikla("[data-geri-al]")
        ok(await pg.evaluate(f"{gd}.querySelectorAll('.parca').length") == n0, "geri al")
        await pg.evaluate(f"{gd}.querySelectorAll('.parca')[{n0}-1].querySelector('[data-sil]').click()")
        # biçim değiştir: ilk parçayı başlık yap, sonra geri paragraf
        # Markdown indir
        async with pg.expect_download() as d:
            await tikla("[data-md]")
        dl = await d.value; md = open(await dl.path(), encoding="utf-8").read()
        ok(md.startswith("# ÖRNEK Fırın Rehberi") and "![Kavanozda ekşi maya](http://test.yerel/resim1.png)" in md and "🔗 Kaynak:" in md, "Markdown indirildi (%s)" % dl.suggested_filename)
        await tikla("[data-kaydet]"); await pg.wait_for_timeout(2500)
        t = await metin(".tost"); print("   bildirim:", t)
        ok("notuna kaydedildi" in t, "kaydedildi bildirimi")
        notlar = c.get("/api/notlar").json()["notlar"]; nid = [n["id"] for n in notlar if n["baslik"] == "ÖRNEK Ekşi maya notları"][0]
        satirlar = c.get(f"/api/not/{nid}").json()["not"]["satirlar"]
        print("   Depo satırları:", [(s_["bicim"], s_["tur"], (s_["metin"] or s_.get("dosya_ad") or "")[:40]) for s_ in satirlar])
        ok(satirlar[0]["metin"] == "Ekşi maya her gün aynı saatte beslenmelidir.", "düzenlenen yazı birebir kaydedildi")
        ok(any(s_["tur"] == "dosya" and (s_.get("mime") or "").startswith("image/png") for s_ in satirlar), "resim dosya olarak kaydedildi")
        ok([s_["bicim"] for s_ in satirlar].count("li") == 1, "dokunulan madde (yalnız o) li olarak")
        ok(satirlar[-1]["bicim"] == "kaynak" and satirlar[-1]["neden"] == "http://test.yerel/sayfa", "en altta kaynak satırı")
        ok(not any("return gun" in (s_["metin"] or "") for s_ in satirlar), "çıkarılan parça kaydedilmedi")
        # 5) seçili yazı
        await pg.evaluate("""(() => { const r = document.createRange(); const p = document.getElementById('p2'); r.setStart(p.firstChild, 0); r.setEnd(p.firstChild, 26); const s = getSelection(); s.removeAllRanges(); s.addRange(r); })()""")
        await pg.wait_for_timeout(100)
        await pg.evaluate("getSelection().removeAllRanges()")   # düğmeye dokununca seçim kaybolur: son seçim hatırlanmalı
        await tikla(".dg"); await pg.wait_for_timeout(500)
        ok(await q("[data-yazi]") and "Un ve su oranı 1:1 olmalı" in await metin("[data-yazi]"), "seçili yazı hatırlandı")
        await tikla("[data-yazi]"); await pg.wait_for_timeout(300)
        sv = await pg.evaluate(f"{gd}.querySelector('.parca textarea').value"); print("   seçili:", repr(sv))
        ok(sv == await pg.evaluate("document.getElementById('p2').firstChild.nodeValue.slice(0,26)"), "seçili yazı önizlemede birebir")
        await tikla("[data-kaydet]"); await pg.wait_for_timeout(1500)
        ok("kaydedildi" in await metin(".tost"), "seçili yazı kaydedildi")
        # 6) sayfanın tamamı: nav / footer / gizli yok, tembel ve blob resim var
        await tikla(".dg"); await pg.wait_for_timeout(500)
        await tikla("[data-tamami]"); await pg.wait_for_timeout(500)
        tp = await pg.evaluate(f"Array.from({gd}.querySelectorAll('.parca')).map(k => (k.querySelector('textarea')||{{}}).value || ('RESIM:' + k.querySelector('img').src.slice(0,30)))")
        print("   tamamı:", [x[:30] for x in tp])
        ok(not any("Ana sayfa" in x or "alt bilgi" in x or "gizli paragraf" in x for x in tp), "menü / alt bilgi / gizli yazı alınmadı")
        ok(any("resim2.jpg" in x for x in tp), "tembel yüklenen resim (data-src) alındı")
        ok(any(x.startswith("RESIM:blob:") for x in tp), "blob resmi alındı")
        ok(not any("ikon.png" in x for x in tp), "16px simge alınmadı")
        ok(tp[0] == "Ekşi maya nasıl beslenir?", "başlık ilk sırada")
        await tikla("[data-kaydet]"); await pg.wait_for_timeout(3000)
        ok("kaydedildi" in await metin(".tost"), "sayfanın tamamı kaydedildi (blob resim dahil)")
        satirlar = c.get(f"/api/not/{nid}").json()["not"]["satirlar"]
        ok(sum(1 for s_ in satirlar if s_["tur"] == "dosya") == 4, "toplam 4 resim dosyası (1 + 3)")
        # 7) yalnız adres
        await tikla(".dg"); await pg.wait_for_timeout(400); await tikla("[data-adres]"); await pg.wait_for_timeout(1200)
        ok("(adres)" in await metin(".tost"), "yalnız adres kaydedildi")
        # 8) bağlantı yok → telefonda bekler → gelince gider
        cevrimdisi["v"] = True
        await tikla(".dg"); await pg.wait_for_timeout(400); await tikla("[data-adres]"); await pg.wait_for_timeout(1500)
        ok("telefonda bekliyor" in await metin(".tost"), "bağlantı yokken kuyruğa alındı")
        await tikla(".dg"); await pg.wait_for_timeout(500)
        ok(await q("[data-gonder]"), "panelde bekleyen kayıt uyarısı")
        await pg.screenshot(path=CIK + "/bk-5-bekleyen.png")
        cevrimdisi["v"] = False
        await tikla("[data-gonder]"); await pg.wait_for_timeout(1500)
        kaynaklar = [s_ for s_ in c.get(f"/api/not/{nid}").json()["not"]["satirlar"] if s_["bicim"] == "kaynak"]
        ok(len(kaynaklar) == 5, "bekleyen kayıt bağlantı gelince gitti (5 kaynak satırı)")
        # 9) not silinirse: sorunlu listesine düşer, başka nota taşınabilir
        await pg.evaluate(f"{gd}.querySelector('[data-kapat]') && {gd}.querySelector('[data-kapat]').click()")
        await pg.evaluate("window.__cs.runtime.sendMessage({tip:'not_sec', id: 999999, baslik:'Silinmiş not'})"); await pg.wait_for_timeout(300)
        cevrimdisi["v"] = True
        await tikla(".dg"); await pg.wait_for_timeout(400); await tikla("[data-adres]"); await pg.wait_for_timeout(1200)
        cevrimdisi["v"] = False
        d_ = await pg.evaluate("window.__cs.runtime.sendMessage({tip:'simdi_gonder'})")
        ok(len(d_["sorunlu"]) == 1 and "Not bulunamadı" in d_["sorunlu"][0]["hata"], "silinmiş nota giden kayıt «sorunlu» listesinde")
        await pg.evaluate(f"window.__cs.runtime.sendMessage({{tip:'not_sec', id: {nid}, baslik:'ÖRNEK Ekşi maya notları'}})")
        d_ = await pg.evaluate("id => window.__cs.runtime.sendMessage({tip:'sorunlu_tasi', id})", d_["sorunlu"][0]["id"])
        ok(not d_["sorunlu"] and not d_["bekleyen"], "sorunlu kayıt seçili nota gönderildi")
        # 10) bu sitede gizle
        await pg.evaluate(f"{gd}.querySelector('[data-kapat]') && {gd}.querySelector('[data-kapat]').click()")
        await tikla(".dg"); await pg.wait_for_timeout(400); await tikla("[data-gizle]"); await pg.wait_for_timeout(500)
        ok(not await q(".dg"), "düğme bu sitede gizlendi")
        r = await pg.evaluate("window.__eylem({id:1})")
        await pg.wait_for_timeout(500)
        ok(await q(".sy"), "Firefox menüsündeki eylem paneli açar")
        await pg.evaluate("window.__bg.storage.local.set({gizli_siteler: []})"); await pg.wait_for_timeout(300)
        # 11) anahtar iptal edilirse
        for x in c.get("/api/cihazlar").json()["cihazlar"]:
            if "Bilgin Kaydet" in (x.get("cihaz") or ""):
                c.post("/api/cihazlar", json={"belirtec": x["belirtec"]}, headers=X)
        await pg.evaluate(f"{gd}.querySelector('[data-kapat]') && {gd}.querySelector('[data-kapat]').click()")
        await tikla(".dg"); await pg.wait_for_timeout(400); await tikla("[data-adres]"); await pg.wait_for_timeout(1200)
        ok("yeniden «Bağla»" in await metin(".tost"), "iptal edilen anahtar: yeniden bağlan uyarısı")
        # 12) masaüstü sitesi (yakınlaştırma 0.4): düğme yine parmak boyunda
        await yukle("http://test.yerel/genis")
        boy = await pg.evaluate(f"(() => {{ const r = {gd}.querySelector('.dg').getBoundingClientRect(); return [r.width, visualViewport.scale, innerWidth]; }})()")
        print("   geniş sayfa:", boy)
        ok(abs(boy[0] * boy[1] - 48) < 2, "geniş (masaüstü) sayfada düğme ekranda 48 px")
        await pg.screenshot(path=CIK + "/bk-6-genis-sayfa.png")
        ok(not hatalar, "sayfa hatası yok %s" % hatalar[:2])
        await b.close()
asyncio.run(main())
print("\nSONUÇ:", "HATASIZ" if not hata else "%d HATA: %s" % (len(hata), hata))
sys.exit(1 if hata else 0)
