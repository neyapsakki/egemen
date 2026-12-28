"""2.5.10 GERÇEK Windows + PlatformIO: .ino denetimi, main.cpp'den projeyi bulma, hatalı taslak."""
import os, subprocess, sys, tempfile, time
from pathlib import Path
S = Path(tempfile.mkdtemp(prefix="st")); os.environ["BILGIN_STUDYO"] = str(S); os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program")); from bilgin_ekip.uzman import studyo as ST
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, "" if k else str(e)[-1500:], flush=True)
p = ST.py("gomulu"); print("SNC", p); subprocess.run([sys.executable, "-m", "venv", str(p.parents[1])], check=True); subprocess.run([str(p), "-m", "pip", "install", "-q", "platformio"], check=True)
I = Path(tempfile.mkdtemp(prefix="is ş ")); f = I / "role_sicaklik.ino"
K = """// KART: uno
const int SENSOR = A0, ROLE = 7; const float ESIK = 30.0; unsigned long son = 0;
void setup() { pinMode(ROLE, OUTPUT); Serial.begin(9600); }
void loop() { if (millis() - son < 500) return; son = millis(); float t = analogRead(SENSOR) * 500.0 / 1024.0; digitalWrite(ROLE, t > ESIK ? HIGH : LOW); yaz(t); }
void yaz(float t) { Serial.println(t); }
"""
f.write_text(K, "utf-8"); t = time.time(); r = ST.denetle(f); print("SNC ilk %.0f sn" % (time.time() - t), r); d(".ino derlendi (sonradan tanımlı işlevle)", r[0] is True and "kart: uno" in r[1], r); t = time.time(); r = ST.denetle(f); d("ikinci derleme %.1f sn" % (time.time() - t), r[0] is True and time.time() - t < 25, r)
f.write_text(K.replace("ESIK ?", "ESK ?"), "utf-8"); r = ST.denetle(f); print("SNC", r); d("hatalı taslak yakalanır, dosyanın kendi adıyla", r[0] is False and "ESK" in r[1] and "role_sicaklik.ino" in r[1], r); f.write_text("void setup(){}", "utf-8"); r = ST.denetle(f); d("loop yoksa söyler", r[0] is False and "loop() yok" in r[1], r)
f.write_text("// KART: pikachu\nvoid setup(){}\nvoid loop(){}", "utf-8"); r = ST.denetle(f); d("bilinmeyen kart", r[0] is False and "pikachu" in r[1], r); d("iş klasörü temiz kaldı", [x.name for x in I.iterdir()] == ["role_sicaklik.ino"], list(I.iterdir()))
P = Path(tempfile.mkdtemp(prefix="pio")); (P / "src").mkdir(); (P / "platformio.ini").write_text("[env:uno]\nplatform = atmelavr\nboard = uno\nframework = arduino\n"); (P / "src/main.cpp").write_text("#include <Arduino.h>\nvoid setup(){}\nvoid loop(){}\n"); r = ST.denetle(P / "src/main.cpp"); d("main.cpp projesiyle derlenir (iş 122)", r[0] is True, r)
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
