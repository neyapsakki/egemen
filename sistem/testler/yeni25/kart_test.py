"""2.9.17: ekran kartı sağlığı — yalnız kanıtı olan söylenir."""
import os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, kart as KA
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
IYI = {"name": "NVIDIA GeForce RTX 4090", "driver_version": "591.10", "temperature.gpu": 48.0, "clocks.mem": 10251.0, "clocks.max.mem": 10501.0, "power.limit": 450.0, "power.default_limit": 450.0, "olay": [], "tdr": 0, "program": []}
s, l = KA.yorumla(IYI); d("sağlam kart", not s and "görünmüyor" in l[0] and "591.10" in l[-1], l)
s, l = KA.yorumla(dict(IYI, **{"clocks.max.mem": 11501.0, "program": ["MSIAfterburner"]})); d("bellek hızlandırması", s and "11501 MHz" in l[0] and "MSIAfterburner" in l[1], l)
s, l = KA.yorumla(dict(IYI, olay=[{"t": "2026-12-25 02:39:59", "id": 13, "m": "x"}, {"t": "2026-12-24 23:00:00", "id": 153, "m": "y"}], tdr=2)); d("sürücü hataları sayılır", s and "2 hata kaydı" in l[0] and "2026-12-25 02:39:59" in l[0] and "2 kez durup" in l[1], l)
s, l = KA.yorumla({}); d("ölçülemezse iddia yok", not s and l == [], l)
for m in ("Ekran kartım sağlıklı mı?", "ekran kartında sorun var mı", "GPU durumu nasıl"): d("soru: " + m, KA.soru_mu(m))
for m in ("Ekran kartı fiyatlarını araştır", "Bana ekran kartı sorunlarını anlatan 10 sayfalık bir rapor hazırla, kaynaklarıyla birlikte Word olarak ver", "Kartım nasıl"): d("karışmaz: " + m[:40], not KA.soru_mu(m))
x = KA.bak(); d("yazılır", (ayar.GUNLUK / "kart.json").is_file() and isinstance(x["soz"], list), x)
if os.name == "nt": d("Windows günlüğü okunur", isinstance(x["olay"], (list, dict)) and isinstance(x["program"], (list, str)), x)
print("HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
