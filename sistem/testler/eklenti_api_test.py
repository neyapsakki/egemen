"""Depo 1.9 Bilgin Kaydet sunucu tarafı: anahtarın kapsamı, sınırlar, yarım kayıt olmaması, aynı anda kayıt."""
import httpx, base64, io, sys, concurrent.futures as cf
from PIL import Image
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = []
def ok(k, ad):
    print(("✔ " if k else "✘ ") + ad)
    if not k: hata.append(ad)
c = httpx.Client(base_url=U, timeout=60); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
an = c.post("/api/eklenti/bagla", json={"cihaz": "Android"}, headers=X).json()["anahtar"]
E_ = dict(X, **{"X-Depo-Anahtar": an}); e = httpx.Client(base_url=U, timeout=60)
ok(e.get("/api/eklenti/durum", headers=E_).json().get("ok"), "anahtar /api/eklenti/ yolunda geçer")
for y in ["/api/notlar", "/api/durum", "/api/cihazlar", "/api/ekip/isler", "/api/kullanicilar"]:
    r = e.get(y, headers=E_)
    ok(r.status_code in (401, 403) or r.json().get("ok") is False, "anahtar %s yoluna giremez" % y)
ok(e.post("/api/eklenti/bagla", json={}, headers=E_).json().get("ok") is False, "anahtar kendini çoğaltamaz (yeni anahtar üretemez)")
nid = e.post("/api/eklenti/notlar", json={"baslik": "ÖRNEK eklenti sınama"}, headers=E_).json()["id"]
def png(w=40, h=30):
    b = io.BytesIO(); Image.new("RGB", (w, h), (10, 20, 30)).save(b, "PNG"); return base64.b64encode(b.getvalue()).decode()
K = {"baslik": "ÖRNEK sayfa", "adres": "https://ornek.site/a"}
r = e.post("/api/eklenti/kaydet", json={"not_id": nid, "parcalar": [{"bicim": "h", "metin": "Başlık"}, {"resim": {"mime": "image/png", "veri": png(), "ad": "x.png"}}], "kaynak": K}, headers=E_).json()
ok(r.get("ok") and r["eklenen"] == 2 and r["kayit_no"] == 1, "başlık + resim kaydedildi")
n0 = len(c.get(f"/api/not/{nid}").json()["not"]["satirlar"])
kotu = [
  ({"not_id": nid, "parcalar": [{"metin": "a"}, {"resim": {"mime": "image/svg+xml", "veri": png()}}], "kaynak": K}, "svg reddi"),
  ({"not_id": nid, "parcalar": [{"metin": "a"}, {"resim": {"mime": "image/png", "veri": "!!bozuk!!"}}], "kaynak": K}, "bozuk resim reddi"),
  ({"not_id": nid, "parcalar": [{"metin": "x" * 1000}] * 401, "kaynak": K}, "400 bin karakter sınırı"),
  ({"not_id": nid, "parcalar": [{"metin": "a"}] * 301, "kaynak": K}, "300 parça sınırı"),
  ({"not_id": nid, "parcalar": [{"resim": {"mime": "image/png", "veri": png()}}] * 31, "kaynak": K}, "30 resim sınırı"),
  ({"not_id": nid, "parcalar": [{"metin": "a"}], "kaynak": {"adres": "javascript:alert(1)"}}, "adres yoksa / zararlı adres reddi"),
  ({"not_id": 999999, "parcalar": [{"metin": "a"}], "kaynak": K}, "olmayan not reddi"),
]
for g, ad in kotu:
    ok(e.post("/api/eklenti/kaydet", json=g, headers=E_).json().get("ok") is False, ad)
ok(len(c.get(f"/api/not/{nid}").json()["not"]["satirlar"]) == n0, "reddedilen kayıtlardan hiçbir satır yazılmadı (yarım kayıt yok)")
r = e.post("/api/eklenti/kaydet", json={"not_id": nid, "parcalar": [{"metin": "<script>alert(1)</script>", "bicim": "zararli"}], "kaynak": K}, headers=E_).json()
st = c.get(f"/api/not/{nid}").json()["not"]["satirlar"]
ok(r.get("ok") and st[-2]["bicim"] == "p" and st[-2]["metin"] == "<script>alert(1)</script>", "bilinmeyen biçim paragrafa döner; yazı olduğu gibi (ekranda kaçışlı)")
# aynı nota aynı anda 10 kayıt: karışmaz
def tek(i):
    return e.post("/api/eklenti/kaydet", json={"not_id": nid, "parcalar": [{"metin": "eşzamanlı %d-a" % i}, {"metin": "eşzamanlı %d-b" % i}], "kaynak": K}, headers=E_).json().get("ok")
with cf.ThreadPoolExecutor(10) as h:
    sonuc = list(h.map(tek, range(10)))
ok(all(sonuc), "10 eşzamanlı kayıt başarılı")
st = [s["metin"] for s in c.get(f"/api/not/{nid}").json()["not"]["satirlar"] if (s["metin"] or "").startswith("eşzamanlı")]
cift = all(st[i].endswith("-a") and st[i + 1] == st[i][:-1] + "b" for i in range(0, len(st), 2))
ok(len(st) == 20 and cift, "eşzamanlı kayıtların parçaları birbirine karışmadı")
ok(c.get("/api/notlar").json().get("ok"), "notlar sayfası sağlam")
md = c.post("/api/disari", json={"ogeler": ["n%d" % nid], "bicim": "md"}, headers=X)
print("   (dışarı ver denemesi:", md.status_code, ")")
# xpi yükleme (imzasız deneme dosyası; kimlik ve sürüm içinden okunur)
import glob, os as _os
z = open(glob.glob("/home/claude/bk/dist/*.zip")[0], "rb").read()
r = c.post("/api/eklenti/yukle", content=z, headers=dict(X, **{"Content-Type": "application/x-xpinstall"})).json()
ok(r.get("ok") and r["surum"] == "1.0.0" and r["imzali"] is False, "xpi yüklendi, imzasız olduğu bildirildi")
ok(c.post("/api/eklenti/yukle", content=b"PK\x03\x04bozuk", headers=X).json().get("ok") is False, "bozuk dosya reddi")
ok(e.post("/api/eklenti/yukle", content=z, headers=E_).json().get("ok") is False, "eklenti anahtarı yükleme yapamaz")
ok(httpx.get(U + "/eklenti/guncelleme.json").json()["addons"]["bilgin-kaydet@bilgin.biz.tr"]["updates"][0]["version"] == "1.0.0", "güncelleme bilgisi yüklenen dosyayı gösterir")
for f in glob.glob("/home/claude/dtas/eklenti-dosyalari/*"): _os.remove(f)
_os.rmdir("/home/claude/dtas/eklenti-dosyalari")
print("\nSONUÇ:", "HATASIZ" if not hata else "%d HATA: %s" % (len(hata), hata)); sys.exit(1 if hata else 0)
