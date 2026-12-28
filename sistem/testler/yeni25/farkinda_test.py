"""Depo 2.5.0: kendi işlerinin farkında (neler yaptın, yaptığın X'i aç, dur, devam et, bitince haber ver, hatırlatmalarım) + tekrarlayan hatırlatma.
Önce: arac/sunucu.sh basla [pg]. İşçi, gerçek HTTP kapısından konuşan küçük bir taklitle oynanır."""
import json, os, sys, tempfile, time
from datetime import datetime, timedelta
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="farkinda_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK); os.environ["no_proxy"] = "127.0.0.1,localhost"
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); sys.path.insert(0, os.path.join(B, "../.."))
import httpx
from bilgin_ekip import depo as DP
from depo import bildirim as BL, farkinda as F, jarvis as J
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}}))
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
H = {"Authorization": "Bearer " + c.post("/api/egemen/cihaz", json={"ad": "Tel"}, headers=X).json()["anahtar"]}
def web(m): return c.post("/api/jarvis/sor", json={"metin": m, "oturum": "f1"}, headers=X).json()
def tel(m):
    r = c.post("/v1/chat/completions", json={"model": "egemen", "messages": [{"role": "user", "content": m}]}, headers=H).json(); return r["choices"][0]["message"]["content"]
dp = DP.Depo(); dp.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:05", "ip": "192.168.1.61"}); dp.nabiz({"surum": "2.5.7", "bilgi": {}})
def is_ver(m, kim=None): return c.post("/api/ekip/isler", json={"metin": m, "tur": "otomatik"}, headers=X).json()
def yap(sonuc, durum="teslim", dosya=()):
    i = dp.al(); i = i.get("is") or i
    for ad, v in dosya: p = KOK / ad; p.write_text(v); dp.dosya_gonder(i["id"], str(p))
    dp.bitir(i["id"], durum, sonuc); return i["id"]
d("hiç iş yokken dürüst", "yok" in web("dün gece neler yaptın")["cevap"], web("dün gece neler yaptın")); d("iş yokken «dur»", "süren bir iş yok" in web("dur")["cevap"]); d("hatırlatma yok", "yok" in web("hatırlatmalarım neler")["cevap"])
is_ver("Fırın için fire takip uygulaması yap"); a = yap("hazır", dosya=[("fire_takip.html", "<p>x"), ("beni-oku.txt", "a")]); is_ver("Kasa kapanış sayfası hazırla, telefonda açılsın"); b = yap("hazır", "dogrulanamadi", [("kasa.html", "<p>y")]); is_ver("Ekmeklik un ile böreklik un farkını anlat"); u = yap("fark şu")
s = web("bugün neler yaptın")["cevap"]; d("bugün neler yaptın: üç iş, dosyalar, durum", "3 iş" in s and "fire_takip.html" in s and "bakmanız" in s and "https://" in s and "#ekip" in s, s); d("telefondan da aynı", "3 iş" in tel("ne yaptın bugün"), tel("ne yaptın bugün"))
for m, no, ad in (("yaptığın kasa uygulamasını aç", b, "kasa.html"), ("fire uygulamasını nereye koydun", a, "fire_takip.html"), ("Yaptığın fire takibi göster", a, "fire_takip"), ("az önce yaptığın dosyayı göster", b, "kasa.html")):
    s = web(m)["cevap"]; d(m, s.rstrip().endswith("#ekip/%d" % no) and ad in s, s)
s = web("yaptığın uçak simülasyonunu aç")["cevap"]; d("olmayan iş uydurulmaz", "bulamadım" in s, s)
is_ver("Bir milyon satırlık tablo üret"); k = dp.al(); k = (k.get("is") or k)["id"]; dp.olay(k, "çalışıyor"); s = web("bitince bana haber ver")["cevap"]; d("bitince haber ver zaman sormaz", "milyon" in s and "bildirim" in s, s)
s = web("dur")["cevap"]; d("dur: süren iş durur", "Durdurdum" in s and "milyon" in s, s); d("işçiye iptal gider", dp.is_durumu(k).get("iptal"), dp.is_durumu(k)); s = web("devam et")["cevap"]; d("işçi daha bırakmadıysa bekletir", "birkaç saniye" in s, s); dp.bitir(k, "iptal", "durduruldu")
s = tel("devam et"); d("devam et: iş yeniden başlar", "Sürdürüyorum" in s, s); k2 = dp.al(); d("aynı iş geri gelir", (k2.get("is") or k2)["id"] == k, k2); s = web("devam et")["cevap"]; d("sürerken «devam et»", "Zaten sürüyor" in s, s); dp.bitir(k, "teslim", "tamam")
is_ver("Sıradaki iş örneği"); s = web("vazgeç")["cevap"]; d("sıradaki iş de durdurulur", "Durdurdum" in s and "Sıradaki" in s, s); d("sırada iş kalmadı", not (dp.al() or {}).get("is") and not (dp.al() or {}).get("id"))
s = web("her sabah 6'da beni uyandır")["cevap"]; d("her sabah", "Her gün saat 06:00" in s and "İlki" in s, s); web("her sabah 6'da beni uyandır"); d("aynı tekrar iki kez kurulmaz", web("hatırlatmalarım neler")["cevap"].count("06:00") == 1)
d("saat ekleri", [J.saat_de(x)[5:] for x in ("06:00", "07:00", "08:40", "10:00", "15:30", "00:00", "13:00", "20:00")] == ["'da", "'de", "'ta", "'da", "'da", "'da", "'te", "'de"]); s = web("pazartesi günleri un siparişini hatırlat")["cevap"]; d("haftalık", "Her pazartesi" in s, s); s = tel("her ayın birinde kirayı hatırlat"); d("aylık", "Her ayın 1. günü" in s, s); web("yarın 7'de su faturasını hatırlat")
s = web("hatırlatmalarım neler")["cevap"]; d("hepsi listelenir", all(q in s for q in ("her gün 06:00", "her pazartesi 09:00", "her ayın 1. günü 09:00", "yarın 07:00: Su faturasını")), s); s = web("yarınki hatırlatmaları söyle")["cevap"]; d("yarınkiler", "Su faturasını" in s and "Kira" not in s or datetime.now().day >= 30, s)
l = c.get("/api/hatirlatma").json()["hatirlatmalar"]; d("listede tekrar yazısı", sorted(x["tekrar_yazi"] for x in l) == ["", "her ayın 1. günü", "her gün", "her pazartesi"], l)
r = c.post("/api/hatirlatma", json={"metin": "ilaç", "zaman": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d 08:00"), "tekrar": "0,1,2,3,4,5,6"}, headers=X).json(); d("bozuk tekrar reddedilir", c.post("/api/hatirlatma", json={"metin": "a", "zaman": "2027-01-01 08:00", "tekrar": "9"}, headers=X).status_code >= 400)
t = time.time(); v = []
while time.time() - t < 75:
    v = [x for x in c.get("/api/hatirlatma").json()["hatirlatmalar"] if x["metin"] == "ilaç"]
    if len(v) == 2: break
    time.sleep(1)
g = {x["durum"]: x for x in v}; d("gelen tekrar: biri gönderildi, sıradaki kuruldu, yığılma yok", set(g) == {"gonderildi", "bekliyor"} and g["bekliyor"]["zaman"] > time.strftime("%Y-%m-%d %H:%M") and g["bekliyor"]["tekrar_yazi"] == "her gün" and not g["gonderildi"]["tekrar_yazi"], v)
c.post("/api/hatirlatma/%d" % g["bekliyor"]["id"], json={"islem": "ertele", "dakika": 60}, headers=X); v = [x for x in c.get("/api/hatirlatma").json()["hatirlatmalar"] if x["metin"] == "ilaç" and x["durum"] == "bekliyor"]
d("tekrarlayan ertelenince saat kaymaz", len(v) == 2 and sorted(bool(x["tekrar_yazi"]) for x in v) == [False, True] and next(x for x in v if x["tekrar_yazi"])["zaman"][11:] == "08:00", v)
s = web("kalan hatırlatmaları listele")["cevap"]; d("liste sözü", "ilaç" in s, s)
z = lambda s_: datetime.strptime(s_, "%Y-%m-%d %H:%M")
for a_, t_, s_, bek in (("2027-01-31 09:00", "ay:31", "2027-01-31 09:00", "2027-02-28 09:00"), ("2027-01-30 09:00", "ay:30", "2027-01-30 09:01", "2027-02-28 09:00"), ("2027-02-28 09:00", "ay:30", "2027-02-28 09:01", "2027-03-30 09:00"), ("2026-12-24 06:00", "0,1,2,3,4,5,6", "2027-01-10 07:00", "2027-01-11 06:00"), ("2026-12-25 06:00", "4", "2026-12-25 06:00", "2027-01-01 06:00"), ("2026-12-25 06:00", "0,1,2,3,4", "2026-12-25 06:01", "2026-12-28 06:00"), ("2028-02-29 10:00", "ay:29", "2028-02-29 10:00", "2028-03-29 10:00")):
    d("sonraki %s %s" % (a_, t_), BL.sonraki(a_, t_, z(s_)) == bek, BL.sonraki(a_, t_, z(s_)))
S = datetime(2026, 12, 24, 9, 10)
for m, bek in (("her sabah 6da uyandır", ("2026-12-25 06:00", "0,1,2,3,4,5,6")), ("hafta içi her gün 07:30'da servis hatırlat", ("2026-12-25 07:30", "0,1,2,3,4")), ("her ayın on beşinde saat 10'da elektrik faturasını hatırlat", ("2027-01-15 10:00", "ay:15")), ("ayın 5'inde saat 14:00'te noter hatırlat", ("2027-01-05 14:00", None)), ("31 aralık saat 20:00 yılbaşı hatırlat", ("2026-12-31 20:00", None)), ("cumartesi üçte berber hatırlat", ("2026-12-26 15:00", None)), ("hafta sonu 11de anneme uğramayı hatırlat", ("2026-12-26 11:00", None)), ("10 dakika sonra fırını hatırlat", ("2026-12-24 09:20", None)), ("perşembeleri 15:00 pazar kurulumu hatırlat", ("2026-12-24 15:00", "3"))):
    n = J.niyet(m, S); d("söz: " + m, (n["zaman"], n["tekrar"]) == bek, (n["zaman"], n["tekrar"]))
for m in ("durum nasıl", "bana dur işareti olan bir resim yap", "filmde ne yaptın demiş", "devam eden projeler için excel yap", "müşteri iptal etti ne yapayım", "hatırlat bana dur demeyi yarın 7'de", "ekmeği nerede saklamalıyım", "bu konuşmayı nota ekle", "yaptıklarımızı nota ekle", "kasa nerede açılır diye araştır"):
    d("karışmaz: " + m, J.niyet(m, S)["tur"] != "farkinda", J.niyet(m, S))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
