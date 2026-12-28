"""Depo 2.6.0 + Ekip 2.9.9: çok dosyalı sayfa (Linux gibi) Yapılanlar'dan açılıp çalışır. Önce: arac/sunucu.sh basla [pg]. İsteğe bağlı: argüman = gerçek linux klasörü."""
import io, json, os, shutil, sys, tempfile, time, zipfile
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="site_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK); os.environ["no_proxy"] = "127.0.0.1,localhost"
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); sys.path.insert(0, os.path.join(B, "../.."))
import httpx
from bilgin_ekip import ayar, depo as DP, site_paketi as SP
from depo import site_kutu as SK
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
s = KOK / "isler/5/oyun"; s.mkdir(parents=True); (s / "veri").mkdir()
(s / "oyun.html").write_text('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="s.css"><p id="p">bekle</p><script src="a.js"></script>', "utf-8"); (s / "s.css").write_text("p{color:rgb(1,2,3)}")
(s / "a.js").write_text("fetch('veri/x.json').then(r=>r.json()).then(j=>{var c='';try{c=parent.document.title}catch(e){c='kilitli'}fetch('/v1/yap/x/liste').then(r=>r.text()).catch(()=>'kapali').then(t=>{document.getElementById('p').textContent=j.a+' '+c+' '+(t==='kapali'?'kapali':'acik')})})"); (s / "veri/x.json").write_text('{"a":"çalıştı"}', "utf-8"); (s / "baslat.cmd").write_text("x")
(KOK / "isler/5/tek.html").write_text("<p>tek</p><a href='https://x.y/z.js'>a</a>")
p = SP.paketle(s / "oyun.html", KOK / "c"); n = zipfile.ZipFile(p).namelist(); d("paket: yanındakiler var, .cmd yok, başlangıç yazılı", p.name == "oyun.site.zip" and "veri/x.json" in n and "baslat.cmd" not in n and SK.denetle(str(p)) == "oyun.html", n)
d("tek dosyalı sayfa paketlenmez", SP.paketle(KOK / "isler/5/tek.html", KOK / "c") is None)
def zipla(l): b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); [z.writestr(a, v) for a, v in l]; z.close(); return b.getvalue()
def olmaz(v):
    try: SK.denetle(v); return False
    except SK.Hata: return True
d("kötü paketler reddedilir", olmaz(zipla([("../a.html", "x")])) and olmaz(zipla([("a.txt", "x")])) and olmaz(b"xx") and olmaz(zipla([("C:/a.html", "x")])))
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}}))
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
H = {"Authorization": "Bearer " + c.post("/api/egemen/cihaz", json={"ad": "Tel"}, headers=X).json()["anahtar"]}
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:77", "ip": "192.168.1.77"}); dp.nabiz({"ozellik": {}})
def is_yap(metin, dosyalar):
    c.post("/api/ekip/isler", json={"metin": metin, "tur": "otomatik"}, headers=X); i = dp.al(); i = i.get("is") or i
    for x in dosyalar: dp.dosya_gonder(i["id"], str(x))
    dp.bitir(i["id"], "teslim", "hazır"); return i["id"]
i1 = is_yap("yanında dosyaları olan oyun yap", [s / "oyun.html", p]); y = [x for x in c.get("/api/ekip/yapilanlar").json()["liste"] if x["id"] == i1][0]
d("Yapılanlar'da paket önde, çalışmayan .html gizli", [z["ad"] for z in y["dosyalar"]] == ["oyun.site.zip"] and y["tur"] == "sayfa", y)
yol = c.post("/v1/bilet", headers=H).json()["yol"]; j = c.post(yol + "site/%d/oyun.site.zip" % i1, json={}).json(); a = j["yol"].rsplit("/", 1)[0]
r = c.get(a + "/veri/x.json", headers={"Range": "bytes=0-3"}); d("parça parça da verilir, yanlış anahtar olmaz", r.status_code == 206 and len(r.content) == 4 and httpx.get("http://127.0.0.1:5800/v1/yap/site/yok/oyun.html").status_code == 404 and c.get(a + "/yok.js").status_code == 404 and c.get(a + "/%2e%2e/%2e%2e/bilet").status_code in (404, 405, 401), (r.status_code, c.get(a + "/%2e%2e/%2e%2e/bilet").status_code))
d("biletsiz adres alınmaz", httpx.post("http://127.0.0.1:5800/v1/yap/yok/site/%d/oyun.site.zip" % i1, json={}).status_code == 401)
dp.dosya_gonder(i1, str(p)); d("yeniden gönderilebilir", True)
# eski işler
(KOK / "isler/5/kayit.json").write_text(json.dumps({"durum": "teslim"})); G = []
class DD:
    def dosya_gonder(s, i, p): G.append((i, os.path.basename(p)))
class DE:
    def dosya_gonder(s, i, p): raise DP.DepoHata("Dosya boş ya da çok büyük (en çok 15 MB).", 400)
d("Depo eski sürümdeyse sonra yeniden denenir", SP.eskileri_gonder(DE(), lambda: False) == -1)
SP.eskileri_gonder(DD(), lambda: False); SP.eskileri_gonder(DD(), lambda: False); d("eski işin sayfası bir kez gider", G == [(5, "oyun.site.zip")], G)
if os.environ.get("TARAYICI", "1") == "1":
    from playwright.sync_api import sync_playwright
    L = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    i2 = is_yap("tarayıcıda çalışan gerçek Linux yap", [L / "linux.html", SP.paketle(L / "linux.html", KOK / "c")]) if L else None
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"]); t = b.new_context(viewport={"width": 393, "height": 852}, device_scale_factor=2); s_ = t.new_page(); HT = []
        s_.on("pageerror", lambda e: HT.append(str(e))); s_.on("console", lambda m: HT.append(m.text) if m.type == "error" else None)
        s_.goto("http://127.0.0.1:5800" + yol); s_.wait_for_selector("text=yanında dosyaları olan oyun"); k = s_.locator(".k.i", has_text="yanında dosyaları"); k.get_by_role("button", name="Çalıştır").click()
        f = s_.frame_locator("#ic iframe"); f.locator("#p", has_text="çalıştı").wait_for(timeout=15000); y_ = f.locator("#p").text_content(); renk = f.locator("#p").evaluate("e=>getComputedStyle(e).color")
        d("telefonda açılır, çalışır; Depo'ya ulaşamaz", y_ == "çalıştı kilitli kapali" and renk == "rgb(1, 2, 3)", (y_, renk, HT))
        if L:
            s_.go_back(); t0 = time.time(); s_.locator(".k.i", has_text="gerçek Linux").get_by_role("button", name="Çalıştır").click(); f = s_.frame_locator("#ic iframe"); f.locator(".xterm").first.wait_for(timeout=30000)
            ok = False
            for _ in range(150):
                time.sleep(1); m = f.locator(".xterm-rows").first.inner_text()
                if "#" in m or "$" in m: ok = True; break
            f.locator(".xterm-helper-textarea").first.focus(); s_.keyboard.type("echo $((6*7))kirkiki\n", delay=60)
            for _ in range(20):
                time.sleep(1); m = f.locator(".xterm-rows").first.inner_text()
                if "42kirkiki" in m: break
            s_.screenshot(path=str(Path(os.environ.get("RESIM", str(KOK))) / "linux-telefon.png")); d("Linux telefonda açılır, komuta cevap verir (%.0f sn)" % (time.time() - t0), ok and "42kirkiki" in m, (m[-400:], HT[-5:]))
        b.close()
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
