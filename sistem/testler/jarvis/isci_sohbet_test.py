"""Egemen sorusu → Asıl bilgisayar işçisi (sohbet hızlı yolu) → cevap ekranda; ağır iş zincirine girmez."""
import json, os, sys, time, tempfile, threading, httpx
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ekipsoh_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
(KOK / "ayar.json").write_text(json.dumps({"depo": {"internet": "http://127.0.0.1:5800", "yerel": ""}, "model": {"adres": "http://127.0.0.1:8099", "baslatma_sn": 5},
    "izinli_klasorler": [str(KOK / "isler")], "adim_siniri": 12, "danisman": {"kip": "yerel"}}), encoding="utf-8")
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import depo as DP, isci as IS
U = "http://127.0.0.1:5800"; X = {"X-Depo": "1"}; hata = []
def ok(k, ad, ek=""):
    print(("✔ " if k else "✘ ") + ad + ("" if k else " " + str(ek)[:300]))
    if not k: hata.append(ad)
c = httpx.Client(base_url=U, timeout=30); c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"})
c.post("/api/jarvis/ayar", json={"etkin": False}, headers=X)
d = DP.Depo(); ok(d.eslestir(c.post("/api/ekip/kod", headers=X).json()["kod"], {"mac": "aa:bb:cc:dd:ee:09", "ip": "192.168.1.61"}), "işçi eşleşti")
i = IS.Isci(depo=d, model_yonet=False); ok(i.model_ac(), "model hazır"); i.nabiz()
r = c.post("/api/jarvis/sor", json={"metin": "Fırın için kısa bir slogan öner", "oturum": "isc"}, headers=X).json()
ok(r["beyin"] == "bekliyor" and r.get("is_id"), "soru Asıl bilgisayar sırasında", r)
x = d.al(); ok(x and x["tur"] == "sohbet", "işçi sohbet işini aldı", x and x["tur"])
t0 = time.time(); i.is_yap(x); ok(time.time() - t0 < 5, "tek model çağrısı (%.2f sn)" % (time.time() - t0))
dd = c.get("/api/jarvis/durum?oturum=isc").json()
ok(any("Yerel model cevabı: Fırın için kısa bir slogan" in y["cevap"] for y in dd["yeni"]), "cevap Egemen ekranına geldi", dd)
is_ = c.get("/api/ekip/is/%d" % r["is_id"]).json()["is"]
ok(is_["durum"] == "cevap" and not any("Yönetici" in o["metin"] for o in is_["olaylar"]), "iş zinciri (yönetici/uzman) çalışmadı", is_["olaylar"])
print("SONUÇ:", "HATASIZ" if not hata else hata)
