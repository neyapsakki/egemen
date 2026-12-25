"""2.9.20: ESP32 derleyicisi arkada iner; iş onu kesmez, hazır değilse «derlendi» denmez."""
import os, sys, tempfile, threading, time
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, isci
from bilgin_ekip.uzman import studyo as S
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700], flush=True)
p = S.py("gomulu"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text("x"); G = []; KOD = [1, 1, 0]
def kos(a, cwd=None, sure=600, env=None, girdi=None): G.append((str(a[-1]), sure)); return (KOD.pop(0) if KOD else 0), "RAM: 10%"
S.kos = kos; PR = K / "p"; (PR / "src").mkdir(parents=True); (PR / "src/main.cpp").write_text("void setup(){}void loop(){}"); (PR / "platformio.ini").write_text("[env:e]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\n")
S.ESP_BEKLE = 1; r = S.denetle(PR / "platformio.ini"); d("hazır değilken derlendi denmez, indirme başlatılmaz", r[0] is None and "ilk kez iniyor" in r[1] and not G, (r, G))
d("güncelleme indirmeyi kesmez", not isci._esp_iniyor()); S._ESP_KILIT.acquire(); d("indirme sürerken güncelleme bekler", isci._esp_iniyor() and S.esp_kur() is False); S._ESP_KILIT.release()
dl = S._pio() / ".cache/downloads"; dl.mkdir(parents=True); (dl / "tmpabc").write_bytes(b"0" * 3_000_000); (dl / "aa11").write_text("paket"); d("inen boy söylenir", "3 MB" in S.esp_durum(), S.esp_durum())
ok = S.esp_kur(); d("üç kez dener, hazır olunca artıkları siler, paketleri bırakır", ok and S.esp_hazir() and len(G) == 3 and G[0][1] >= 3600 and not (dl / "tmpabc").exists() and (dl / "aa11").exists(), (ok, G)); n = len(G); d("bir daha inmez", S.esp_kur() and len(G) == n)
r = S.denetle(PR / "platformio.ini"); d("hazırken her zamanki gibi derler", r[0] is True, r)
print("HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
