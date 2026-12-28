"""Depo 2.4.1: Asıl bilgisayarın alanı (durum / sınır / soru). Önce: arac/sunucu.sh basla [pg]"""
import json, os, pathlib, subprocess, sys, time, httpx, concurrent.futures as F
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:600])
env = dict(l.split("=", 1) for l in open("/tmp/dt/ortam").read().splitlines() if "=" in l)
def ic(kod):
    r = subprocess.run([sys.executable, "-c", "from depo import vt, asildisk as A, bildirim as B\nvt.ac()\nH=[]\nB.herkese=lambda y: H.append(y)\n" + kod], env=dict(os.environ, **env), cwd="/tmp/dt", capture_output=True, text=True); return r.stdout.strip() or r.stderr[-500:]
K = pathlib.Path("/tmp/dt/v/ASIL-DISKI"); D = lambda **j: (K / "durum.json").write_text(json.dumps(j))
c = httpx.Client(base_url=U, timeout=60); G = lambda: c.get("/api/asildisk").json(); P = lambda **j: c.post("/api/asildisk", json=j, headers=X); SN = lambda: json.loads((K / "sinir.json").read_text())["gb"]
d("girişsiz kapalı", c.get("/api/asildisk").status_code == 401); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
c.post("/api/kullanicilar", json={"ad": "uyebir", "parola": "uye.parola1", "klasor": "Uyeler/ornek"}, headers=X); u = httpx.Client(base_url=U); u.post("/api/giris", json={"ad": "uyebir", "parola": "uye.parola1"})
d("üye göremez, değiştiremez", u.get("/api/asildisk").status_code in (401, 403) and u.post("/api/asildisk", json={"gb": 600}, headers=X).status_code in (401, 403), u.get("/api/asildisk").text)
d("klasör yokken görünmez", G() == {"var": False, "ok": True}, G()); d("klasör yokken yazılamaz", P(gb=500).status_code == 400)
K.mkdir(exist_ok=True); c.post("/api/kullanici-ayar", json={"min_bos_gb": "0"}, headers=X); (K / "sinir.json").write_text('\ufeff{"gb":500}', "utf-8")
g = G(); d("açıldı, henüz bağlanmadı", g["var"] and not g["bagli"] and g["sinir_gb"] == 500 and not g["istek"], g)
D(dolu_gb=100, sinir_gb=500, zaman=1); d("dolu değilken sorulmaz", not G()["istek"] and ic("print(A.denetle(), len(H))") == "False 0")
real = g["disk_bos_gb"]; print("   diskte boş:", real, "GB")
D(dolu_gb=8, sinir_gb=9, zaman=1); (K / "sinir.json").write_text('{"gb":9}'); g = G(); d("doluyor → istek", g["istek"], g)
d("bildirim bir kez gider, metni doğru", ic("print(A.denetle(), A.denetle(), len(H), H[0]['metin'], H[0]['adres'])") == "True False 1 9 GB'ın 8 GB'ı doldu. Daha yer verilsin mi? /#asildisk", ic("print(H)"))
d("cevapsızsa ertesi gün hatırlatır", ic("with vt.Islem() as c: vt.ayar_yaz(c, A.UYAR, {'sinir': 9, 'zaman': 5})\nprint(A.denetle())") == "True")
P(islem="hayir"); d("«hayır» → bir daha sormaz", not G()["istek"] and ic("print(A.denetle())") == "False"); D(dolu_gb=10, sinir_gb=11, zaman=1); (K / "sinir.json").write_text('{"gb":11}'); d("sınır değişince yeniden sorar", G()["istek"], G())
d("dolu olandan küçük olamaz", P(gb=11).status_code == 400 and "dolu" in P(gb=11).text); d("harf / boş / eksi reddedilir", [P(gb=x).status_code for x in ("abc", "", None, "-5", "nan", 3)] == [400] * 6); d("diskte olmayan yer verilmez", P(gb=7999).status_code == 400 and "yer yok" in P(gb=7999).text, P(gb=7999).text)
y = min(16, G()["en_cok_gb"]); r = P(gb=str(y)); d("artırma yazıldı, bekliyor", r.status_code == 200 and SN() == y and r.json()["bekleyen"] and not r.json()["istek"], r.text); D(dolu_gb=10, sinir_gb=y - .1, zaman=2); d("Asıl uygulayınca bekleme biter", not G()["bekleyen"], G())
c.post("/api/kullanici-ayar", json={"min_bos_gb": "100000"}, headers=X); d("yedek payı kalmadıysa büyütülemez, küçültülebilir", P(gb=y + 5).status_code == 400 and G()["en_cok_gb"] == 10, G()); c.post("/api/kullanici-ayar", json={"min_bos_gb": "0"}, headers=X)
for b in ("", "{", "[]", '{"dolu_gb":"x","sinir_gb":null}', "\x00\xff"): (K / "durum.json").write_text(b); r = c.get("/api/asildisk"); assert r.status_code == 200, b
d("bozuk / yarım dosya çökertmez", not G()["bagli"]); D(dolu_gb=10, sinir_gb=y, zaman=2)
with F.ThreadPoolExecutor(50) as h: s = {x.status_code for x in h.map(lambda i: P(gb=y - (i % 2)) if i % 5 == 0 else c.get("/api/asildisk"), range(250))}
d("50 eşzamanlı: hata yok, dosya sağlam", s <= {200} and SN() in (y, y - 1), s); d("geçmişe yazıldı", any(x["islem"] == "asil_disk" for x in c.get("/api/gecmis").json()["gecmis"]))
d("eski sayfalar duruyor", all(c.get(x).status_code == 200 for x in ("/api/kullanicilar", "/api/notlar", "/api/olcer", "/api/arac")))
print("SONUÇ:", "HATASIZ (%d ✔)" % ok if not hata else "HATA %d" % hata); sys.exit(hata)
