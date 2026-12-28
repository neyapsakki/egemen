"""Sunuculu uygulama iskeleti: API, 50 eşzamanlı kullanıcı, bozuk veri, eski kayıt korunması ve gerçek tarayıcıda telefon ekranı."""
import json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request as u
from concurrent.futures import ThreadPoolExecutor
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bilgin-ekip", "program"); sys.path.insert(0, P)
T = tempfile.mkdtemp(); app = os.path.join(T, "app.py"); shutil.copy(os.path.join(P, "bilgin_ekip", "yetenekler", "sunuculu-uygulama", "scripts", "iskelet.py"), app)
hata = 0
def d(ad, ok, ek=""):
    global hata
    print("SNC", "✔" if ok else "✘", ad, str(ek)[:200]); hata += not ok
K = "8793"; A = "http://127.0.0.1:" + K; Y = A + "/api/siparisler"
def ac():
    p = subprocess.Popen([sys.executable, app, K], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); p.stdout.readline(); return p
def is_(yol, m="GET", v=None, tur="application/json"):
    r = u.Request(yol, data=(v if isinstance(v, bytes) else json.dumps(v).encode()) if v is not None else None, method=m, headers={"Content-Type": tur})
    try:
        with u.urlopen(r, timeout=30) as c: h = c.read(); return c.status, (json.loads(h) if "json" in c.headers["Content-Type"] else h.decode("utf-8-sig"))
    except urllib.error.HTTPError as h: return h.code, json.loads(h.read())
p = ac()
try:
    k = is_(Y, "POST", {"musteri": "Ahmet ığüşöç", "adet": "5", "gun": "2026-12-31"}); d("ekle", k[0] == 201 and k[1]["adet"] == 5 and k[1]["id"] == 1, k)
    d("listele", is_(Y)[1][0]["musteri"] == "Ahmet ığüşöç"); d("ana sayfa", "Siparişler" in is_(A)[1])
    for ad, v, ara in (("boş ad", {"musteri": " ", "adet": 1}, "boş"), ("harfli adet", {"musteri": "a", "adet": "beş"}, "sayı"), ("eksi adet", {"musteri": "a", "adet": -1}, "küçük"), ("bozuk tarih", {"musteri": "a", "adet": 1, "gun": "31.12"}, "tarih"), ("liste geldi", [1], "okunamadı"), ("bozuk json", b"{", "JSON"), ("nan", {"musteri": "a", "adet": "nan"}, "küçük")):
        r = is_(Y, "POST", v); d(ad + " kabul edilmez", r[0] == 400 and ara in r[1]["hata"], r)
    d("başka siteden form kabul edilmez", is_(Y, "POST", b"musteri=a&adet=1", "application/x-www-form-urlencoded")[0] == 400)
    d("çok büyük gövde", is_(Y, "POST", b"x" * 200000)[0] == 400)
    d("düzelt", is_(Y + "/1", "PUT", {"durum": 1, "adet": 7})[1]["adet"] == 7 and is_(Y)[1][0]["durum"] == 1); d("olmayan kayıt", is_(Y + "/99", "PUT", {"adet": 1})[0] == 404 and is_(A + "/yok")[0] == 404)
    t = time.time()
    with ThreadPoolExecutor(50) as h: s = list(h.map(lambda i: is_(Y, "POST", {"musteri": "M%d" % i, "adet": 1})[0], range(1000)))
    l = is_(Y)[1]; d("50 kişi 1000 kayıt: hepsi yazıldı", s.count(201) == 1000 and len(l) == 1001 and len({x["id"] for x in l}) == 1001, "%.1f sn" % (time.time() - t))
    with ThreadPoolExecutor(50) as h: s = list(h.map(lambda i: is_(Y + "/%d" % (2 + i % 5), "PUT", {"adet": i})[0], range(300)))
    d("aynı kayda aynı anda yazma", s.count(200) == 300)
    d("sil", is_(Y + "/2", "DELETE")[1]["silindi"] == 1 and is_(Y + "/2", "DELETE")[1]["silindi"] == 0)
    is_(Y, "POST", {"musteri": '=HYPERLINK("x")', "adet": 1}); c = is_(A + "/liste.csv")[1]; d("Excel'e aktarma, formül etkisiz", "Müşteri;Adet;Teslim günü" in c and "'=HYPER" in c)
    p.kill(); p.wait(); t = open(app, encoding="utf-8").read().replace('("gun", "Teslim günü", "date", False, None),', '("gun", "Teslim günü", "date", False, None),\n    ("tur", "Tür", "secim", False, ["Tam", "Yarım"]),'); open(app, "w", encoding="utf-8").write(t)
    p = ac(); d("kapatıp açınca ve alan eklenince kayıtlar durur", len(is_(Y)[1]) == 1001 and "tur" in is_(Y)[1][0]); d("seçenek denetimi", is_(Y, "POST", {"musteri": "a", "adet": 1, "tur": "x"})[0] == 400)
    p.kill(); p.wait(); [os.remove(os.path.join(T, f)) for f in os.listdir(T) if f.startswith("app.db")]; p = ac()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as w:
        b = w.chromium.launch(); g = b.new_page(viewport={"width": 390, "height": 800}); hs = []; g.on("pageerror", lambda e: hs.append(str(e)))
        g.goto(A); g.wait_for_selector("text=Henüz kayıt yok")
        for a, n in (("<img src=x onerror=alert(1)>", "3"), ("Ayşe Hanım", "2,5")): g.fill("[name=musteri]", a); g.fill("[name=adet]", n); g.fill("[name=gun]", "2026-12-30"); g.click("text=Ekle"); g.wait_for_selector("b:text-is('%s')" % a.replace("'", ""))
        d("ekranda toplam ve tarih", "5,5" in g.inner_text("#o") and "30.12.2026" in g.inner_text("#l"), g.inner_text("#o")); d("yazı kod olarak çalışmaz", g.query_selector("#l img") is None)
        g.click(".k:has-text('Ayşe') >> text=Teslim edildi"); g.wait_for_selector(".k.t"); d("teslim işareti", "1 bekleyen, 1 tamam" in g.inner_text("#o"))
        g.click(".k:has-text('Ayşe') >> text=Düzelt"); g.fill("[name=adet]", "9"); g.click("text=Kaydet"); g.wait_for_selector(".k:has-text('Adet: 9')"); d("düzeltme", True)
        g.screenshot(path=os.path.join(T, "telefon.png")); tas = g.evaluate("document.documentElement.scrollWidth-innerWidth"); d("telefonda taşma yok", tas <= 0, tas)
        s = g.locator(".k:has-text('Ayşe') >> text=Sil"); s.click(); g.wait_for_selector("text=Emin misiniz?"); d("ilk dokunuş silmez", len(is_(Y)[1]) == 2); g.click("text=Emin misiniz?"); g.wait_for_function("document.querySelectorAll('.k').length==1"); d("ikinci dokunuş siler", len(is_(Y)[1]) == 1)
        p.kill(); p.wait(); g.fill("[name=musteri]", "Kopuk"); g.fill("[name=adet]", "1"); g.click("text=Ekle"); g.wait_for_selector("text=Bağlantı yok"); d("bağlantı kopunca yazılan durur", g.input_value("[name=musteri]") == "Kopuk"); d("sayfa hatası yok", not hs, hs); b.close()
    print("resim", os.path.join(T, "telefon.png"))
    from bilgin_ekip import beceri
    for m, ist in (("server.py adında tek dosyalık bir Python internet uygulaması yap. /api/siparis adresi listeyi JSON versin", 1), ("siparişleri tutacağım bir internet uygulaması yap: app.py, SQLite", 1), ("stok.py yap, kayıtlar stok.json dosyasında dursun", 0), ("kasa.html sayfası yap telefonda çalışsın", 0)):
        d("beceri: " + m[:50], ("sunuculu-uygulama" in [x if isinstance(x, str) else x.get("ad", "") if isinstance(x, dict) else x[0] for x in beceri.sec(m)]) == bool(ist), beceri.sec(m))
finally:
    p.kill()
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
