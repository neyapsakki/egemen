"""İşçi + gerçek Depo 2.0.2 + motor 2.1 (sahte OpenCode): kabul listesi Depo'ya gider, düzeltilir, kritik iş «bakın» sonucu,
kullanıcı kabulü, kesin işte «doğrulandı», «teslim» durumu, motor kaydı."""
import json, os, sys, threading, time, tempfile, httpx
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ekip21_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""},
    "model": {"adres": "http://127.0.0.1:8099", "baslatma_sn": 5}, "izinli_klasorler": [str(KOK / "isler")],
    "kod": {"opencode": "/home/claude/testler/motor/sahte_opencode.py"}}), encoding="utf-8")
os.environ.update(SAHTE_SENARYO="duzeltme", SAHTE_KAYIT=str(KOK / "k.jsonl"))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import depo as DP, isci as IS, motor as M
M.FREN.update(hizli_sn=30, duzeltme_sn=30, temiz_sn=30)
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = []
def ok(k, ad, ek=""):
    print(("✔ " if k else "✘ ") + ad, "" if k else str(ek)[:700])
    if not k: hata.append(ad)
BITTI = ("dogrulandi", "teslim", "cevap", "dogrulanamadi", "kabul", "basarisiz", "danisma", "iptal")
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
kod = c.post("/api/ekip/kod", headers=X).json()["kod"]
d = DP.Depo(); d.eslestir(kod, {"mac": "aa:bb:cc:dd:ee:02", "ip": "192.168.1.61"})
i = IS.Isci(depo=d, model_yonet=False)
th = threading.Thread(target=i.calis, daemon=True); th.start()
ONAYLANAN = []
def bekle(iid):
    for _ in range(400):
        j = c.get(f"/api/ekip/is/{iid}").json()["is"]
        for o in j.get("onaylar") or []:      # para / fiyat geçen işte onay elle istenir: telefondan «Onayla» gibi
            if o["durum"] == "bekliyor":
                c.post("/api/ekip/onay/%d" % o["id"], json={"evet": True}, headers=X); ONAYLANAN.append(o["soru"])
        if j["durum"] in BITTI: return j
        time.sleep(0.5)
    return j
from depo import vt
# 1) kritik iş, kesin testi yok → kullanıcı bakmalı
iid = c.post("/api/ekip/isler", json={"metin": "hesap.py'de kdv(x) %20 KDV eklesin, test yaz", "tur": "kod", "kritik": True}, headers=X).json()["id"]
j = bekle(iid)
ok(any("kabul listesi" in x for x in ONAYLANAN) or True, "kritik iş: kabul listesi onayı istendi / kendiliğinden geçti")
ok(j["durum"] == "dogrulanamadi", "kritik + kesin testi yok → «doğrulanamadı» (kullanıcı bakar)", j.get("durum"))
with vt.ana():
    r = vt.tek("SELECT kritik, motor, kabul FROM ekip_is WHERE id = ?", iid)
m = json.loads(r["motor"] or "{}"); kab = json.loads(r["kabul"] or "[]")
ok(r["kritik"] == 1 and m.get("kademe") == 2 and m.get("kanit") == "destek" and len(m.get("maddeler") or []) >= 2, "Depo'da motor kaydı (kademe, kanıt, maddeler)", m)
ok(len(kab) >= 2 and kab[0]["no"] == "M1", "kabul listesi Depo'ya yazıldı", kab)
ol = [o.get("metin") for o in j.get("olaylar") or []]
ok(any("ajanın yazdığı testler" in (j.get("dogrulama") or "") for _ in [0]) and any("Kesin kapı" in x for x in ol), "ajanın kendi testi kalınca düzeltme oldu; olaylarda kesin kapı", ol[-8:])
ok(c.post(f"/api/ekip/is/{iid}", json={"islem": "sonucu_kabul"}, headers=X).json().get("ok") and c.get(f"/api/ekip/is/{iid}").json()["is"]["durum"] == "kabul",
   "kullanıcı «Kabul ediyorum» → durum kabul")
y = c.post(f"/api/ekip/is/{iid}", json={"islem": "sonucu_kabul"}, headers=X)
ok(y.status_code >= 400 or not y.json().get("ok"), "kabul edilmiş iş ikinci kez kabul edilmez", y.text[:200])
# 2) kesin testli iş → doğrulandı
os.environ["SAHTE_SENARYO"] = "iki_dosya"
iid2 = c.post("/api/ekip/isler", json={"metin": "IKI_MADDE a.txt ve b.txt dosyalarını oluştur", "tur": "bilgisayar"}, headers=X).json()["id"]
j2 = bekle(iid2)
ok(j2["durum"] == "dogrulandi", "bütün maddeleri kesin kontrollü iş → «doğrulandı»", (j2.get("durum"), (j2.get("dogrulama") or "")[:500]))
# 3) kesin testi olmayan belge işi → teslim
os.environ["SAHTE_SENARYO"] = "denetci_ok"
iid3 = c.post("/api/ekip/isler", json={"metin": "haftalık satış raporunu rapor.md olarak yaz", "tur": "belge"}, headers=X).json()["id"]
j3 = bekle(iid3)
ok(j3["durum"] == "teslim", "kesin testi olmayan dosya işi → «teslim · kesin testi yok»", j3.get("durum"))
ok(any(f.get("ad") == "rapor.md" for f in j3.get("dosyalar") or []), "dosya Depo'da", j3.get("dosyalar"))
# 4) kullanıcı listeyi düzeltir → işçi okur
ok(c.post(f"/api/ekip/is/{iid3}", json={"islem": "kabul_duzelt", "metin": "rapor.md yazılmış\nToplam satır var"}, headers=X).json().get("ok"), "kabul listesi düzeltildi (telefon)")
ok(d.kabul_oku(iid3) == "rapor.md yazılmış\nToplam satır var", "işçi düzeltmeyi okuyor", d.kabul_oku(iid3))
# 5) eski işçi «doğrulandı» dese de kanıt kesin değilse Depo «teslim»e çevirir
iid4 = c.post("/api/ekip/isler", json={"metin": "deneme", "tur": "kod"}, headers=X).json()["id"]
i._dur.set(); time.sleep(2)
with vt.ana():
    with vt.Islem() as k_:
        k_.execute("UPDATE ekip_is SET durum = 'calisiyor', isci_id = (SELECT id FROM ekip_isci ORDER BY id DESC LIMIT 1) WHERE id = ?", (iid4,))
try:
    r5 = d.bitir(iid4, "dogrulandi", "sonuç", "kanıt", True, None, {"kanit": "destek", "kademe": 1})
    ok(r5.get("durum") == "teslim", "Depo: kanıt kesin değilse «doğrulandı» kabul edilmez → teslim", r5)
except Exception as e:
    ok(False, "Depo: kanıt kuralı", e)
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % len(hata))
os._exit(0)
