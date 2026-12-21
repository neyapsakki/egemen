"""İşçi + gerçek Depo + YENİ motor (sahte OpenCode): iş alınır, motor çalışır, sonuç + motor kaydı + dosya Depo'ya gider."""
import json, os, sys, threading, time, tempfile, httpx
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ekipm_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""},
    "model": {"adres": "http://127.0.0.1:8099", "baslatma_sn": 5}, "izinli_klasorler": [str(KOK / "isler")],
    "kod": {"opencode": "/home/claude/testler/motor/sahte_opencode.py"}}), encoding="utf-8")
os.environ.update(SAHTE_SENARYO="duzeltme", SAHTE_KAYIT=str(KOK / "k.jsonl"))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import depo as DP, isci as IS, motor as M
M.FREN.update(hizli_sn=30)
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = []
def ok(k, ad, ek=""):
    print(("✔ " if k else "✘ ") + ad, "" if k else str(ek)[:600])
    if not k: hata.append(ad)
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
kod = c.post("/api/ekip/kod", headers=X).json()["kod"]
d = DP.Depo(); d.eslestir(kod, {"mac": "aa:bb:cc:dd:ee:02", "ip": "192.168.1.61"})
i = IS.Isci(depo=d, model_yonet=False)
iid = c.post("/api/ekip/isler", json={"metin": "hesap.py'de kdv(x) %20 KDV eklesin, test yaz", "tur": "kod", "kritik": True}, headers=X).json()["id"]
th = threading.Thread(target=i.calis, daemon=True); th.start()
for _ in range(300):
    j = c.get(f"/api/ekip/is/{iid}").json()["is"]
    if j["durum"] in ("dogrulandi", "cevap", "dogrulanamadi", "basarisiz", "danisma", "iptal"): break
    time.sleep(0.5)
ok(j["durum"] == "dogrulandi", "yeni motorla iş doğrulandı", j.get("durum"))
ok("kademe 2" in (j.get("sonuc") or ""), "sonuçta kademe satırı", (j.get("sonuc") or "")[-300:])
from depo import vt
with vt.ana():
    r = vt.tek("SELECT kritik, motor FROM ekip_is WHERE id = ?", iid)
m = json.loads(r["motor"] or "{}")
ok(r["kritik"] == 1 and m.get("kademe") == 2 and m.get("test_sonucu") == "gecti", "Depo'da kritik + motor kaydı", r)
ok(any("hesap.py" in str(x) for x in (j.get("dosyalar") or [])) or "hesap.py" in json.dumps(c.get(f"/api/ekip/is/{iid}").json(), ensure_ascii=False), "dosya Depo'da")
ol = c.get(f"/api/ekip/is/{iid}").json()["is"].get("olaylar") or []
ok(any("Test kapısı" in o.get("metin", "") for o in ol), "olaylarda test kapısı", [o.get("metin") for o in ol][-8:])
i.dur = True
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % len(hata))
os._exit(0)
