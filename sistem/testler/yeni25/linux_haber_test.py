"""Depo 2.6.35: Linux hazır olunca telefona bir kez haber gider. Önce: arac/sunucu.sh basla."""
import os, sys, httpx
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../.."))
os.environ.update(DEPO_KOK="/tmp/dt/v/BilginDepo", DEPO_DENEME="1", DEPO_GIZLI_DOSYA="/tmp/dt/v/gizli.json", DEPO_PG_AYAR="/tmp/dt/v/veritabani.json")
from depo import farkinda as F, linux_masa as L
from depo.jarvis import duz
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:400])
for m in ("Şu Linuks açılınca bana haber et, ben o ara başka işe bakayım.", "Linux hazır olunca haber ver", "Linus kurulunca söyle bana"): d(m, F.ne_soruyor(duz(m)) == "linux_haber", F.ne_soruyor(duz(m)))
for m in ("Linux nedir", "iş bitince haber ver", "Linux'u aç"): d("değil: " + m, F.ne_soruyor(duz(m)) != "linux_haber")
c = httpx.Client(base_url="http://127.0.0.1:5800", timeout=60); X = {"X-Depo": "1"}; c.post("/api/giris", json={"ad": "furkan", "parola": "deneme.parola1"}); c.get("/api/ekip/isler", headers=X)
s = c.post("/api/jarvis/sor", json={"metin": "Linux açılınca bana haber et", "oturum": "l1"}, headers=X).json()["cevap"]; d("söz verir, durumu söyler", "bildirim" in s and "durum" in s, s)
l0 = c.get("/api/hatirlatma").json()["hatirlatmalar"]
d("hazır olunca kurulur", L._hazir_oldu() is True); d("ikinci kez kurulmaz", L._hazir_oldu() is False)
l = c.get("/api/hatirlatma").json()["hatirlatmalar"]; d("bir kayıt eklendi", len(l) == len(l0) + 1 and "Linux hazır" in l[-1]["metin"], l)
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
