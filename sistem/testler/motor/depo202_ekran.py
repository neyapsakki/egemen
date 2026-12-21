"""Depo 2.0.2 telefon görünümü (360 px): kabul listesi kartı, «Teslim» ve «Bitti ama doğrulanamadı + Kabul ediyorum», düzelt formu.
Örnek adlar uydurmadır."""
import httpx, asyncio, sys, json
from playwright.async_api import async_playwright
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
c = httpx.Client(base_url=U); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
k = c.post("/api/ekip/kod", headers=X).json()["kod"]
A = dict(X, **{"X-Ekip-Anahtar": httpx.post(U + "/api/ekip/isci/eslestir", json={"kod": k, "ad": "Asıl bilgisayar", "mac": "aa:bb:cc:dd:ee:ff"}, headers=X).json()["anahtar"]})
httpx.post(U + "/api/ekip/isci/nabiz", json={"surum": "2.1.0", "bilgi": {"model": "Qwen4-35B-A3B"}}, headers=A)
isler = []
for m_, t_ in [("ÖRNEK MÜŞTERİ 1 için haftalık satış raporunu rapor.docx olarak hazırla; toplamları 9999 TL'ye kadar doğru yaz", "belge"),
               ("hesap.py'deki KDV hatasını düzelt; var olan testler geçsin", "kod")]:
    isler.append(c.post("/api/ekip/isler", json={"metin": m_, "tur": t_}, headers=X).json()["id"])
maddeler = [
    [{"no": "M1", "metin": "«rapor.docx» dosyası oluşturulmuş", "durum": "kesin_gecti", "kanit": "var"},
     {"no": "M2", "metin": "Her günün satış toplamı yazılmış", "durum": "denetci_gecti", "kanit": "alıntı: «Pazartesi: 1.240 TL» (ana_1:evet, ana_2:evet, ek_denetci:evet)"},
     {"no": "M3", "metin": "Haftanın genel toplamı 9.999 TL olarak yazılmış ve günlerin toplamına eşit", "durum": "belirsiz", "kanit": "denetçiler anlaşamadı (ana_1:evet, ana_2:hayır, ek_denetci:evet)"},
     {"no": "M4", "metin": "Belgede doldurulmamış yer tutucu yok", "durum": "kesin_gecti", "kanit": "Word açılıyor, yer tutucu yok"}],
    [{"no": "M1", "metin": "kdv(x) %20 KDV ekliyor", "durum": "kesin_gecti", "kanit": "var olan proje testleri geçti"},
     {"no": "M2", "metin": "Var olan testler değiştirilmemiş", "durum": "kesin_gecti", "kanit": "test dosyalarının özeti aynı"}]]
sonuclar = [("dogrulanamadi", "Rapor hazır: rapor.docx\n\n🔎 Lütfen bakın: denetçilerin anlaşamadığı madde: M3.\n\n— ⏱ 6 dk 12 sn · kademe 1 · 2 ajan çalıştırması · kanıt: kesin testi yok · 3.1 Wh", "destek"),
            ("dogrulandi", "hesap.py düzeltildi; testler geçti.\n\n— ⏱ 3 dk 40 sn · kademe 2 · 2 ajan çalıştırması · kanıt: kesin · 1.9 Wh", "kesin")]
for iid, mm, (dur_, son, kanit) in zip(isler, maddeler, sonuclar):
    j = httpx.post(U + "/api/ekip/isci/al", headers=A).json()["is"]
    httpx.post(U + "/api/ekip/isci/is/%d" % j["id"], json={"islem": "kabul", "maddeler": mm}, headers=A)
    httpx.post(U + "/api/ekip/isci/is/%d" % j["id"], json={"islem": "olay", "metin": "✅ Kesin kapı: 2/2 geçti; 1 madde kanıt bekliyor."}, headers=A)
    r = httpx.post(U + "/api/ekip/isci/is/%d" % j["id"], json={"islem": "bitir", "durum": dur_, "sonuc": son, "dogrulama": "KESİN KONTROLLER:\n✔ ...",
                                                                "dogrulama_gecti": kanit == "kesin", "motor": {"kanit": kanit, "kademe": 1, "maddeler": mm}}, headers=A)
    print("bitir:", r.json().get("durum"))


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 360, "height": 900}, device_scale_factor=2)
        await ctx.add_cookies([{"name": k_, "value": v_, "url": U} for k_, v_ in c.cookies.items()])
        pg = await ctx.new_page()
        await pg.goto(U + "/#ekip/%d" % isler[0]); await pg.wait_for_timeout(2000)
        await pg.screenshot(path=sys.argv[1] + "/D202-is-bakin.png", full_page=True)
        print("taşma (is-bakin):", await pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"))
        await pg.click("#eiKabDuz"); await pg.wait_for_timeout(400)
        await pg.screenshot(path=sys.argv[1] + "/D202-kabul-duzelt.png", full_page=True)
        await pg.click("#eiKabul"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=sys.argv[1] + "/D202-kabul-ilk-dokunus.png", full_page=False)
        await pg.click("#eiKabul"); await pg.wait_for_timeout(1500)
        print("kabul sonrası durum:", c.get("/api/ekip/is/%d" % isler[0]).json()["is"]["durum"])
        await pg.goto(U + "/#ekip/%d" % isler[1]); await pg.wait_for_timeout(2000)
        await pg.screenshot(path=sys.argv[1] + "/D202-is-dogrulandi.png", full_page=True)
        print("taşma (dogrulandi):", await pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"))
        await pg.goto(U + "/#ekip"); await pg.wait_for_timeout(1800)
        await pg.screenshot(path=sys.argv[1] + "/D202-liste.png")
        await b.close()
asyncio.run(main())
