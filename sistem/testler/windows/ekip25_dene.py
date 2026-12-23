"""Gerçek Windows'ta 2.5'in yenilikleri. BILGIN_EKIP_KOK ve PYTHONPATH verilmiş olmalı."""
import os, subprocess, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); H = 0
def d(ad, k, ek=""):
    global H; H += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(ek)[-700:].replace("\n", " | "), flush=True)
from bilgin_ekip import model
from bilgin_ekip.uzman import studyo as S
p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
v = model.paylasilan_mb(p.pid); d("ekran kartı sayacı çökmüyor (ekran kartı olmayan süreç → yok)", v is None or v == 0, v); p.kill()
import ctypes; from ctypes import wintypes as W      # sayacın kendisi bu Windows'ta bulunuyor mu (adı doğru mu)
P = ctypes.windll.pdh; q, c = ctypes.c_void_p(), ctypes.c_void_p(); P.PdhOpenQueryW(None, 0, ctypes.byref(q))
print("SNC   PdhAddEnglishCounterW → 0x%08x" % (P.PdhAddEnglishCounterW(q, "\\GPU Process Memory(*)\\Shared Usage", 0, ctypes.byref(c)) & 0xffffffff))
for a in ("bilim", "guvenlik", "csharp", "oyun", "gomulu"):
    t = time.time()
    try: S.kur(a, lambda m: None)
    except Exception as e: d(a + " kuruldu", False, e); continue
    d("%s kuruldu (%d sn)" % (a, time.time() - t), S.hazir(a))
k = Path(os.environ["BILGIN_EKIP_KOK"]) / "iş klasörü"; k.mkdir(exist_ok=True)
ad = S.csharp_iskelet(k / "sayac", "Fırın Sayacı"); r = S.denetle(k / "sayac" / (ad + ".csproj")); d("C# programı derlendi", r[0], r)
t = time.time(); x = S.csharp_yayinla(k / "sayac" / (ad + ".csproj"), k / "cikti"); d("tek dosya .exe çıktı (%d sn)" % (time.time() - t), x.is_file(), x)
if x:
    g = subprocess.Popen([str(x)]); time.sleep(8); o = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Process -Id %d).MainWindowTitle" % g.pid], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip(); d("pencere açıldı ve açık kaldı (%.0f MB, başlık «%s»)" % (x.stat().st_size / 1e6, o), g.poll() is None, g.returncode); g.kill()
S.kur("android", lambda m: None); a = k / "telefon"; S.android_iskelet(a, "Fırın Sayacı", "com.bilgin.sayac"); r = S.denetle(a / "settings.gradle"); d("Android: Türkçe klasörde derlendi, birim denemesi koştu", r[0] and "1 birim denemesi" in r[1] and any((a / "derlenen").glob("*.apk")), r)
h = next(a.rglob("Hesap.kt")); h.write_text(h.read_text("utf-8").replace("a + b", "a - b"), "utf-8"); r = S.denetle(a / "settings.gradle"); d("Android: kural bozulunca kapıdan geçmedi", r[0] is False and "FAILED" in r[1], r)
sys.path.insert(0, str(Path.cwd() / "sistem")); os.environ["DEPO_KOK"] = r"C:\dk"; Path(r"C:\dk").mkdir(exist_ok=True)
kay = (Path.cwd() / "sistem/depo/olcer.py").read_text(encoding="utf-8"); al = {}; exec(kay[kay.index("def arduino("):], al)
m = k / "olcer"; (m / "src").mkdir(parents=True); (m / "src/main.cpp").write_text("#include <Arduino.h>\n" + al["arduino"]("https://ornek.com", "olc_deneme"), encoding="utf-8")
(m / "platformio.ini").write_text("[env:kart]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\nlib_deps =\n  paulstoffregen/OneWire\n  milesburton/DallasTemperature\n", encoding="utf-8")
t = time.time(); r = S.denetle(m / "platformio.ini"); d("Depo'nun verdiği ESP32 sıcaklık programı gerçekten derlendi (%d sn)" % (time.time() - t), r[0], r); print("SNC  ", str(r[1])[-300:].replace("\n", " | "), [x.name for x in m.glob("derlenen/*")])
S.kur("masaustu", lambda m: None); (k / "ölçü.c").write_text('#include <stdio.h>\nint main(void) { puts("şükür"); return 0; }\n', encoding="utf-8"); r = S.denetle(k / "ölçü.c"); d("Türkçe adlı C dosyası derlendi", r[0], r)
(k / "requirements.txt").write_text("jinja2==2.4.1\n"); r = S.guvenlik(k / "requirements.txt"); d("pip-audit Türkçe klasörde", r[0] is False and "jinja2" in r[1].lower(), r)
for b in ("ekip25_test.py", "studyo25_test.py"):
    r = subprocess.run([sys.executable, "sistem/testler/yeni25/" + b, "--ag"], capture_output=True, text=True, encoding="utf-8", errors="replace"); o = [x for x in (r.stdout + r.stderr).splitlines() if x.startswith(("✘", "SONUÇ", "Traceback")) or "Error" in x]; d(b, r.returncode == 0, "\n".join(o)); print("SNC  ", (o or [""])[-1])
print("SNC WINDOWS:", "HATASIZ" if not H else "HATA %d" % H); sys.exit(bool(H))
