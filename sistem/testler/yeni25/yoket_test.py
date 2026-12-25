"""Ekip 2.9.75: kalıcı silme yalnız adı verilen kenar klasörlerine ve eski program yedeklerindeki çıkarılmış parçalara dokunur."""
import json, os, stat, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program"))
from pathlib import Path
from bilgin_ekip import ayar, iyilestir, kenara as K
k = Path(tempfile.mkdtemp()); R = k / "BilginEkip"; ayar.KOK, ayar.COP = R, R / "cop"; iyilestir.kl = lambda ad: R / "iyilestirme" / ad; (R / "iyilestirme").mkdir(parents=True)
def yap(p, ic="x"): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(ic)
yap(R / "cop/kenar-linux-6/linux/disk.tar"); os.chmod(R / "cop/kenar-linux-6/linux/disk.tar", stat.S_IREAD); yap(R / "cop/kenar-linux-6/linux/wsl.3.0.5.0.x64.msi"); yap(R / "cop/kenar-baska/a"); yap(R / "cop/onemli/a"); yap(R / "isler/1/a")
yap(R / "program-yedek-1/bilgin_ekip/uzman/linux_kur.py"); yap(R / "program-yedek-1/bilgin_ekip/uzman/canli.py"); O = k / "EgemenAI-kaynak/ham-soz"; yap(O / "k1/a"); yap(O / "k9/a"); yap(O / "yok-et.json", json.dumps(["kenar-linux-6", "../isler", "onemli", "kenar-yok", "."]))
h = []
def d(ad, s, x=""): print("✔" if s else "✘", ad, "" if s else x); h.append(1) if not s else None
K.yok_et(); r = json.loads((R / "iyilestirme/YOK-ET.json").read_text("utf-8")); print(r)
d("istenen silindi", not (R / "cop/kenar-linux-6").exists() and not (O / "k1").exists()); d("başkasına dokunulmadı", all((x).exists() for x in (R / "cop/kenar-baska/a", R / "cop/onemli/a", R / "isler/1/a", O / "k9/a", O / "yok-et.json")))
d("eski yedekteki parça silindi, ötekiler durur", not (R / "program-yedek-1/bilgin_ekip/uzman/linux_kur.py").exists() and (R / "program-yedek-1/bilgin_ekip/uzman/canli.py").exists()); d("kaldırma denendi, kayıt var", "windows parcasi" in r and r["kenar-linux-6"]["silindi"]); K.yok_et(); d("ikinci kez zararsız", (R / "cop/kenar-baska/a").exists())
print("SONUÇ", "HATA %d" % len(h) if h else "HATASIZ"); sys.exit(bool(h))
