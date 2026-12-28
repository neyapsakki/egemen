"""Telegram kanalı + zamanlanmış görev — gerçek Depo (sandbox) + sahte Telegram API."""
import json, os, sys, tempfile, time
from pathlib import Path
import httpx
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, telegram, zamanli, depo as D
ayar.klasorleri_hazirla()
ayar.yaz({"depo": {"internet": U, "yerel": ""}})
c = httpx.Client(base_url=U); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
kod = c.post("/api/ekip/kod", headers=X).json()["kod"]
dp = D.Depo(); dp.eslestir(kod, {"ad": "Asıl bilgisayar", "mac": "aa:bb:cc:00:11:22"}) if hasattr(dp, "eslestir") else None
hata = []
def ok(k, ad, e=""): print(("✔ " if k else "✘ ") + ad, "" if k else str(e)[:300]); k or hata.append(ad)
giden = []
def sahte(yontem, veri=None, sure=70):
    if yontem == "sendMessage": giden.append((veri["chat_id"], veri["text"])); return {}
    return {"username": "ornek_bot"}
telegram._cagir = sahte
ayar.gizli_yaz("telegram.token", "123:abc")
kd = telegram.bagla_kodu_uret(); ayar.yaz({"telegram": {"etkin": True}})
k = telegram.Kanal(dp)
k.isle({"chat": {"id": 999}, "text": "merhaba"})
ok(not giden, "bağlanmamış kişiye cevap yok, iş açılmaz")
k.isle({"chat": {"id": 555}, "text": "/bagla 000000"})
ok(not giden and 555 not in telegram.ayarlar()["izinli"], "yanlış kod reddedildi")
k.isle({"chat": {"id": 555}, "text": "/bagla " + kd})
ok(555 in telegram.ayarlar()["izinli"] and "Bağlandı" in giden[-1][1] and not telegram.ayarlar()["bagla_kodu"], "doğru kod bağladı, kod bir kez geçerli")
k.isle({"chat": {"id": 555}, "text": "Masaüstündeki faturaları say"})
ok("sıraya alındı" in giden[-1][1], "mesaj iş oldu", giden[-1])
iid = int(giden[-1][1].split("#")[1].split()[0])
isler = c.get("/api/ekip/isler").json()["isler"]
x = [i for i in isler if i["id"] == iid]
ok(x and x[0].get("kaynak") == "telegram", "Depo listesinde kaynak: Telegram", x)
telegram.is_bitti(iid, "dogrulandi", "12 fatura var.", U)
ok(giden[-1][0] == 555 and "12 fatura" in giden[-1][1] and "#ekip/%d" % iid in giden[-1][1], "sonuç Telegram'a döndü", giden[-1])
ok(not telegram.is_bitti(iid, "dogrulandi", "x"), "ikinci kez gönderilmez")
k.isle({"chat": {"id": 555}, "photo": [{}], "text": ""})
ok("Depo" in giden[-1][1], "fotoğraf: Depo'ya yönlendirdi")
# zamanlanmış görev
g = zamanli.gorevler()
ok(g and g[0]["ad"] == "Sabah bülteni" and "zamanli" in ayar.oku(), "sabah bülteni hazır geldi")
sabah = time.mktime(time.strptime(time.strftime("%Y-%m-%d") + " 07:40", "%Y-%m-%d %H:%M"))
ok(zamanli.denetle(dp, sabah) == 0, "07:40 → henüz değil")
ok(zamanli.denetle(dp, sabah + 600) == 1, "07:50 → iş açıldı")
ok(zamanli.denetle(dp, sabah + 1200) == 0, "aynı gün ikinci kez açılmaz")
ok(any("SABAH BÜLTENİ" in (i.get("metin") or "") for i in c.get("/api/ekip/isler").json()["isler"]), "bülten işi Depo'da")
e = telegram._esleme(); ok(555 in e.values(), "bülten sonucu Telegram'a da gidecek")
ayar.yaz({"zamanli": [dict(zamanli.SABAH_BULTENI, ad="Hafta içi", gunler="hafta_ici", saat="07:00")]})
cumartesi = sabah
while time.localtime(cumartesi).tm_wday != 5: cumartesi += 86400
ok(zamanli.denetle(dp, cumartesi + 3600) == 0, "hafta içi görevi cumartesi açılmaz")
# Depo saatlik sınır
A = {"X-Depo": "1", "X-Ekip-Anahtar": ayar.gizli_oku("isci.anahtar")}
r = [httpx.post(U + "/api/ekip/isci/is-ekle", json={"metin": "deneme %d" % i, "kaynak": "telegram"}, headers=A).status_code for i in range(32)]
ok(429 in r, "saatte 30 iş sınırı", r[-5:])
ok(httpx.post(U + "/api/ekip/isci/is-ekle", json={"metin": "x"}, headers={"X-Depo": "1", "X-Ekip-Anahtar": "yanlis"}).status_code == 401, "anahtarsız iş açılamaz")
print("SONUÇ:", "HATASIZ" if not hata else hata)
