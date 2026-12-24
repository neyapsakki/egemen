"""2.9.7: APK derlenince uygulama gerçekten açılır, düğmelere basılır, resmi alınır. Gerekir: ANDROID_HOME, gradle, JDK 17+ (yoksa atlanır)."""
import os, sys, tempfile, shutil, time
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip.uzman import studyo as S
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:1500], flush=True)
g = shutil.which("gradle") or next(iter(map(str, Path("/opt/gradle/bin").glob("gradle"))), None)
if not g or not os.environ.get("ANDROID_HOME"): print("ATLANDI: Android araçları yok"); os._exit(0)
S.gradle = lambda: Path(g); S.android_ortam = lambda: {"ANDROID_HOME": os.environ["ANDROID_HOME"]}
P = Path(sys.argv[1]) if len(sys.argv) > 1 else K / "p"; S.android_iskelet(P, "Ekmek Sayacı", "com.bilgin.ekmek"); s = P / "settings.gradle"
if os.environ.get("MAVEN_AYNA"): s.write_text(s.read_text().replace("google(); mavenCentral() } }", "google(); maven { url '%s' }; mavenCentral() } }" % os.environ["MAVEN_AYNA"]))
t = time.time(); r = S.denetle(s); d("iskelet açılır, 4 resim (%.0f sn)" % (time.time() - t), r[0] and "sanal ortamda açıldı" in r[1] and len(list((P / "ekran").glob("*.png"))) == 4, r)
t = time.time(); r = S.denetle(s); d("değişmediyse yeniden denenmez (%.0f sn)" % (time.time() - t), r[0] and "sanal ortamda açıldı" in r[1], r)
m = next(P.rglob("MainActivity.kt")); y = m.read_text("utf-8"); a = 'kok.addView(TextView(this).apply { text = "Merhaba"; textSize = 24f })'
B = '''val e = android.widget.EditText(this); kok.addView(e); kok.addView(android.widget.Button(this).apply { text = "Ekle"; setOnClickListener { e.text.toString().toInt() } })'''
m.write_text(y.replace(a, a + "\n        " + B), "utf-8"); r = S.denetle(s); d("boş alanda kapanan düğme yakalanır", r[0] is False and "«Ekle»" in r[1] and "alanlar boşken" in r[1] and "MainActivity.kt:" in r[1], r)
m.write_text(y.replace(a, a + "\n        " + B.replace("toInt()", "toIntOrNull()")), "utf-8"); r = S.denetle(s); d("düzeltilince geçer", r[0] is True, r)
x = P / "app/src/main/AndroidManifest.xml"; x.write_text(x.read_text("utf-8").replace("@style/Tema", "@android:style/Theme.DeviceDefault.DayNight"), "utf-8"); m.write_text('package com.bilgin.ekmek\nclass MainActivity : android.app.Activity() {\n    override fun onCreate(b: android.os.Bundle?) { super.onCreate(b); setContentView(android.widget.TextView(this).apply { text = "Merhaba" }) }\n}\n', "utf-8"); r = S.denetle(s); d("başlığın altında kalan yazı yakalanır", r[0] is False and "«Merhaba»" in r[1] and "altında kalıyor" in r[1], r)
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
