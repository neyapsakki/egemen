"""2.4 — Üretim stüdyosu: her alanın araçları ayrı klasörde, ayrı ortamda (biri bozulursa ötekiler sürer). Kurulum sonunda paket GERÇEKTEN denenir; denemeden geçmeyen «hazır» sayılmaz.

  python -m bilgin_ekip.uzman.studyo liste | kur <paket|hepsi> | dene <paket> | calistir <paket> <dosya> [ek…] | denetle <dosya>

Kapılar (motor «bitti» derken aynılarını çağırır): devre .cir/.sp → ngspice · şema/kart .kicad_sch/.kicad_pcb → KiCad ERC/DRC · parça .step → katı geçerli mi ·
project.godot → Godot başsız içe aktarma + çalıştırma · platformio.ini → pio run · gradlew'li Android projesi → assembleDebug · .c/.cpp → derleyici."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path

from .. import ayar

KOK = Path(os.environ.get("BILGIN_STUDYO") or ayar.KOK / "studyo")
KIT = Path(__file__).resolve().parent / "kit"
WIN = os.name == "nt"
BAYRAK = 0x08000000 if WIN else 0
GODOT = "4.7.2-stable"
PAKET = {
    "bilim": {"ad": "Bilim laboratuvarı", "ne": "kesin matematik, kimya (molekül), biyoloji (DNA/protein), birim, bilimsel makale arama", "gb": .7, "pip": ["sympy==1.14.0", "scipy>=1.17,<2", "rdkit==2026.9.3", "biopython==1.89", "pint==0.26.2", "matplotlib==3.11.2"]},
    "animasyon": {"ad": "Ders animasyonu", "ne": "konuyu hareketli videoyla anlatır (Manim)", "gb": .6, "pip": ["manim==0.22.1"]},
    "robotik": {"ad": "Robotik ve fizik benzetimi", "ne": "robot kolu, sarkaç, araç gibi düzenekleri gerçek fizikle dener (MuJoCo)", "gb": .3, "pip": ["mujoco==4.2.0", "matplotlib==3.11.2"]},
    "mekanik": {"ad": "Makine tasarımı", "ne": "ölçülü 3 boyutlu parça (STEP/STL) ve dayanım hesabı", "gb": 1.4, "pip": ["build123d==0.15.0", "gmsh==4.15.2", "scikit-fem==12.0.2"]},
    "elektronik": {"ad": "Elektronik", "ne": "devre benzetimi (ngspice), şema ve kart denetimi (KiCad)", "gb": 6.5, "pip": ["skidl==3.1.0"]},
    "gomulu": {"ad": "Gömülü yazılım", "ne": "Arduino / ESP32 / STM32 programı derler", "gb": .5, "pip": ["platformio==6.2.0"]},
    "oyun": {"ad": "Oyun stüdyosu", "ne": "Godot ile 2 ve 3 boyutlu oyun yapar, başsız dener", "gb": .2, "pip": []},
    "android": {"ad": "Android uygulaması", "ne": "telefona kurulan APK üretir (Kotlin)", "gb": 3.5, "pip": []},
    "masaustu": {"ad": "C / C++ derleyici", "ne": "Windows için küçük, hızlı program (.exe) derler", "gb": .6, "pip": []},
    "guvenlik": {"ad": "Kod güvenliği", "ne": "yazdığımız programlarda açık arar (Semgrep, Bandit)", "gb": .5, "pip": ["semgrep==1.190.0", "bandit==1.9.4"]},
}


class Hata(Exception):
    pass


def klasor(p):
    return KOK / p


def hazir(p):
    return (klasor(p) / "hazir.json").is_file()


def py(p):
    return klasor(p) / "ortam" / ("Scripts/python.exe" if WIN else "bin/python")


def kos(a, cwd=None, sure=600, env=None, girdi=None):
    """(kod, çıktı)"""
    e = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", **(env or {}))
    e.pop("PYTHONPATH", None) if not (env or {}).get("PYTHONPATH") else None
    try:
        r = subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, timeout=sure, env=e, input=girdi, stdin=None if girdi is not None else subprocess.DEVNULL, creationflags=BAYRAK)
    except subprocess.TimeoutExpired:
        return 124, "%d saniyede bitmedi" % sure
    except OSError as h:
        return 127, str(h)
    return r.returncode, (r.stdout.decode("utf-8", "replace") + "\n" + r.stderr.decode("utf-8", "replace")).strip()


def indir(u, h, ozet=None, tur="sha256"):
    h = Path(h)
    h.parent.mkdir(parents=True, exist_ok=True)
    y = h.with_suffix(h.suffix + ".yarim")
    for dn in range(4):
        try:
            z = hashlib.new(tur)
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BilginEkip/2.4"}), timeout=120) as c, open(y, "wb") as f:
                while b := c.read(1 << 20):
                    z.update(b)
                    f.write(b)
            break
        except OSError as x:
            if dn == 3:
                raise Hata("İndirilemedi: %s (%s)" % (u.split("/")[2], x)) from None
            time.sleep(4)
    if ozet and z.hexdigest() != ozet:
        y.unlink()
        raise Hata("İnen dosyanın özeti tutmadı: %s" % h.name)
    os.replace(y, h)
    return h


def _zip(z, k):
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if os.path.isabs(n) or ".." in Path(n).parts:
                raise Hata("Beklenmeyen dosya yolu: %s" % n[:60])
        f.extractall(k)


# ------------------------------------------------------------------ araç yerleri
def godot():
    k = klasor("oyun") / "godot"
    for a in ("Godot_v%s_win64_console.exe" % GODOT, "Godot_v%s_linux.x86_64" % GODOT):
        if (k / a).is_file():
            return k / a


def ngspice():
    k = klasor("elektronik") / "ngspice"
    return next((x for a in ("ngspice_con.exe", "ngspice.exe") for x in k.rglob(a)), None) or (shutil.which("ngspice") and Path(shutil.which("ngspice")))


def kicad():
    if WIN:
        l = sorted(Path(r"C:\Program Files\KiCad").glob("*/bin/kicad-cli.exe"), key=lambda p: [int(x) for x in re.findall(r"\d+", p.parts[-3])], reverse=True)
        return l[0] if l else None
    return shutil.which("kicad-cli") and Path(shutil.which("kicad-cli"))


def gcc(ad="gcc"):
    x = klasor("masaustu") / "w64devkit" / "bin" / (ad + ".exe")
    return x if x.is_file() else (None if WIN else shutil.which(ad))


def android_ortam():
    k = klasor("android")
    j = next((p.parents[1] for p in k.glob("jdk/*/bin/java*")), None)
    return {"JAVA_HOME": str(j or ""), "ANDROID_HOME": str(k / "sdk"), "ANDROID_SDK_ROOT": str(k / "sdk"), "GRADLE_USER_HOME": str(k / "gradle-ev")}


def gradle():
    return next(iter((klasor("android") / "gradle").glob("*/bin/gradle" + (".bat" if WIN else ""))), None)


# ------------------------------------------------------------------ kurulum
def _pip(p):
    k = klasor(p)
    if not py(p).is_file():
        kd, o = kos([sys.executable, "-m", "venv", k / "ortam"], sure=300)
        if kd:
            raise Hata("Ortam açılamadı: " + o[-200:])
    kd, o = kos([py(p), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", *PAKET[p]["pip"]], sure=3600)
    if kd:
        raise Hata("Python parçaları kurulamadı: " + o[-400:])


def kur(p, yaz=print):
    if p not in PAKET:
        raise Hata("Bilinmeyen paket: %s (%s)" % (p, ", ".join(PAKET)))
    k = klasor(p)
    k.mkdir(parents=True, exist_ok=True)
    bos = shutil.disk_usage(k).free / 1e9
    if bos < PAKET[p]["gb"] * 1.6 + 5:
        raise Hata("Diskte yer az (%.0f GB boş)." % bos)
    yaz("• %s kuruluyor (yaklaşık %.1f GB)…" % (PAKET[p]["ad"], PAKET[p]["gb"]))
    if PAKET[p]["pip"]:
        _pip(p)
    with tempfile.TemporaryDirectory(dir=k, ignore_cleanup_errors=True) as t:
        t = Path(t)
        if p == "oyun" and not godot():
            a = "Godot_v%s_%s.zip" % (GODOT, "win64.exe" if WIN else "linux.x86_64")
            oz = {"win64": "83decd58fdf67b9d657958a1ae6bf1929c20785315a81effe245874cdc57acb709bf868e00778a96984338c1b29dafdb453c6847747694621c6ecf5da2259993", "linux": "9aa00f7a605200940bce3027a567b782f49bd8e940dd06ae9e987bd65aee1b1467edd56ed84fcdcbdd44354bf613bdbb4e5d2913e925850368e150c59ed54c65"}["win64" if WIN else "linux"]
            _zip(indir("https://github.com/godotengine/godot/releases/download/%s/%s" % (GODOT, a), t / "g.zip", oz, "sha512"), k / "godot")
            if not WIN:
                os.chmod(godot(), 0o755)
        if p == "masaustu" and WIN and not gcc():
            e = indir("https://github.com/skeeto/w64devkit/releases/download/v2.8.0/w64devkit-x64-2.8.0.7z.exe", t / "w.exe", W64)
            kd, o = kos([e, "-y", "-o" + str(k)], sure=600)
            if not gcc():
                raise Hata("Derleyici açılamadı: " + o[-200:])
        if p == "elektronik":
            if WIN and not ngspice():
                z = indir("https://sourceforge.net/projects/ngspice/files/ng-spice-rework/47/ngspice-47_64.7z/download", t / "n.7z")
                (k / "ngspice").mkdir(exist_ok=True)
                kd, o = kos([Path(os.environ["SystemRoot"]) / "System32/tar.exe", "-xf", z, "-C", k / "ngspice"])
                if not ngspice():
                    raise Hata("ngspice açılamadı: " + o[-200:])
            if WIN and not kicad():
                kos(["winget", "install", "-e", "--id", "KiCad.KiCad", "--scope", "machine", "--silent", "--accept-package-agreements", "--accept-source-agreements", "--disable-interactivity"], sure=3600)
                if not kicad():
                    yaz("– KiCad kurulamadı (devre benzetimi çalışır, kart denetimi çalışmaz).")
        if p == "android":
            if not list(k.glob("jdk/*/bin/java*")):
                a = indir("https://api.adoptium.net/v3/binary/latest/17/ga/%s/x64/jdk/hotspot/normal/eclipse" % ("windows" if WIN else "linux"), t / ("j.zip" if WIN else "j.tgz"))
                (k / "jdk").mkdir(exist_ok=True)
                _zip(a, k / "jdk") if WIN else shutil.unpack_archive(a, k / "jdk", "gztar", filter="data")
            s = k / "sdk"
            if not (s / "cmdline-tools/latest").is_dir():
                _zip(indir("https://dl.google.com/android/repository/commandlinetools-%s-13114758_latest.zip" % ("win" if WIN else "linux"), t / "c.zip"), t / "c")
                (s / "cmdline-tools").mkdir(parents=True, exist_ok=True)
                shutil.move(str(t / "c/cmdline-tools"), str(s / "cmdline-tools/latest"))
            sm = s / "cmdline-tools/latest/bin" / ("sdkmanager.bat" if WIN else "sdkmanager")
            if not WIN:
                for x in sm.parent.iterdir():
                    x.chmod(0o755)
            if not (s / "platforms/android-36").is_dir() or not (s / "build-tools/36.0.0").is_dir():
                kd, o = kos([sm, "--sdk_root=%s" % s, "platforms;android-36", "build-tools;36.0.0", "platform-tools"], sure=3600, env=android_ortam(), girdi=b"y\n" * 60)
                if not (s / "platforms/android-36").is_dir():
                    raise Hata("Android SDK inemedi: " + re.sub(r"\[=* *\].*?\r", "", o)[-300:])
            if not gradle():
                _zip(indir("https://services.gradle.org/distributions/gradle-8.14.3-bin.zip", t / "g.zip", "bd71102213493060956ec229d946beee57158dbd89d0e62b91bca0fa2c5f3531"), k / "gradle")
                if not WIN:
                    gradle().chmod(0o755)
    yaz("• Deneniyor…")
    o = dene(p)
    (k / "hazir.json").write_text(json.dumps({"tarih": time.strftime("%Y-%m-%d %H:%M"), "deneme": o}, ensure_ascii=False), "utf-8")
    yaz("✔ %s hazır: %s" % (PAKET[p]["ad"], o))
    return o


W64 = "6252bf34fe2231a55ac7f03d482b36d2c7c58697990551bba508102cfb3f342e"


# ------------------------------------------------------------------ çalıştırma
def calistir(p, dosya, ek=(), sure=900, cwd=None):
    """Paketin kendi ortamında bir Python dosyası çalıştırır; kit/ modülleri hazır gelir (mekanik_kit, bilim_kit, elektronik_kit…)."""
    if not py(p).is_file():
        raise Hata("«%s» paketi kurulu değil. Asıl bilgisayarda STUDYO-KUR.cmd ile kurulur." % p)
    d = Path(dosya).resolve()
    env = {"PYTHONPATH": str(KIT), "BILGIN_STUDYO": str(KOK), "NGSPICE": str(ngspice() or ""), "KICAD_CLI": str(kicad() or ""), "MPLBACKEND": "Agg", "PLATFORMIO_CORE_DIR": str(klasor("gomulu") / "pio")}
    return kos([py(p), "-W", "ignore", d, *ek], cwd=cwd or d.parent, sure=sure, env=env)


def _ornek(p, ad, metin, t):
    d = Path(t) / ad
    d.write_text(metin, "utf-8")
    return calistir(p, d, cwd=t)


ORNEK = {
    "bilim": "from bilim_kit import *\nassert kesin_ayni('integrate(sin(x)**2,x)', 'x/2-sin(2*x)/4')\nm = molekul('CC(=O)Oc1ccccc1C(=O)O'); assert m['formul'] == 'C9H8O4' and abs(m['kutle'] - 180.16) < .01, m\nassert protein('ATGGCC') == 'MA'\ntry:\n    molekul('C1CC'); raise SystemExit('bozuk molekül yakalanmadı')\nexcept ValueError: pass\nassert birim('72 km/hour', 'm/s') == 20\nprint('KAPI TAMAM')\n",
    "animasyon": "from manim import *\nclass Deneme(Scene):\n    def construct(self):\n        e = Axes(x_range=[-3,3], y_range=[-1,9]); g = e.plot(lambda x: x*x, color=BLUE); self.play(Create(e), run_time=.4); self.play(Create(g), run_time=.4)\n",
    "robotik": "import mujoco, math\nm = mujoco.MjModel.from_xml_string(\"<mujoco><option timestep='0.0005' integrator='RK4'/><worldbody><body pos='0 0 2'><joint type='hinge' axis='0 1 0' damping='0'/><geom type='sphere' size='.01' mass='1' pos='0 0 -1'/></body></worldbody></mujoco>\")\nd = mujoco.MjData(m); d.qpos[0] = .05; o = d.qpos[0]; g = []\nwhile d.time < 12:\n    mujoco.mj_step(m, d)\n    if o > 0 >= d.qpos[0]: g.append(d.time)\n    o = d.qpos[0]\nT = (g[-1] - g[0]) / (len(g) - 1); B = 2*math.pi*math.sqrt(1/9.81)\nassert abs(T - B) / B < .005, (T, B)\nprint('KAPI TAMAM sarkaç periyodu %.4f s (formül %.4f)' % (T, B))\n",
    "mekanik": "from build123d import *\nfrom mekanik_kit import kontrol, kaydet, kiris\np = Box(60, 40, 10) - [Pos(x, 0, 0) * Cylinder(4, 10) for x in (-20, 20)]\nk = kontrol(p, kutu=(60, 40, 10), hacim=60*40*10 - 2*3.14159265*16*10); assert k['gecti'], k\nassert not kontrol(p, kutu=(60, 41, 10))['gecti']\nkaydet(p, 'deneme'); import os; assert os.path.getsize('deneme.step') > 1000 and os.path.getsize('deneme.stl') > 1000\nr = kiris(L=1000, b=40, h=60, E=210000, F=1000); assert r['gecti'], r\nprint('KAPI TAMAM kiriş sehimi %.4f mm (formül %.4f)' % (r['hesap_mm'], r['formul_mm']))\n",
    "elektronik": "from elektronik_kit import benzet\nr = benzet('bolucu\\nV1 g 0 10\\nR1 g c 1k\\nR2 c 0 3k\\n.op\\n.control\\nop\\nprint v(c)\\n.endc\\n.end\\n'); assert abs(r['v(c)'] - 7.5) < 1e-6, r\nr = benzet('rc\\nV1 g 0 PULSE(0 1 0 1n 1n 1 2)\\nR1 g c 1k\\nC1 c 0 1u\\n.tran 1u 5m\\n.meas tran tau WHEN v(c)=0.632\\n.end\\n'); assert abs(r['tau'] - 1e-3) < 2e-5, r\nprint('KAPI TAMAM zaman sabiti %.4g s' % r['tau'])\n",
}


def dene(p):
    """Paketi gerçek bir küçük işle sınar; geçmezse Hata."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        T = Path(t)
        if p in ("bilim", "robotik", "mekanik", "elektronik"):
            kd, o = _ornek(p, "deneme.py", ORNEK[p], t)
            if kd or "KAPI TAMAM" not in o:
                raise Hata(o[-600:])
            s = o[o.index("KAPI TAMAM"):].splitlines()[0]
            if p == "elektronik" and kicad():
                kd, o = kos([kicad(), "version"])
                s += " · KiCad " + o.strip()[:12]
            return s
        if p == "animasyon":
            (T / "d.py").write_text(ORNEK[p], "utf-8")
            kd, o = kos([py(p), "-m", "manim", "render", "-ql", "--disable_caching", "--media_dir", T / "m", T / "d.py", "Deneme"], cwd=t, sure=600)
            v = list(T.rglob("Deneme.mp4"))
            if kd or not v or v[0].stat().st_size < 3000:
                raise Hata(o[-600:])
            return "KAPI TAMAM video üretildi (%d KB)" % (v[0].stat().st_size // 1024)
        if p == "gomulu":
            (T / "src").mkdir()
            (T / "platformio.ini").write_text("[env:uno]\nplatform = atmelavr\nboard = uno\nframework = arduino\n")
            (T / "src/main.cpp").write_text("#include <Arduino.h>\nvoid setup(){pinMode(13,OUTPUT);}\nvoid loop(){digitalWrite(13,!digitalRead(13));delay(500);}\n")
            return _gerek(denetle(T / "platformio.ini"))
        if p == "oyun":
            (T / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Deneme"\nrun/main_scene="res://a.tscn"\nconfig/features=PackedStringArray("4.7")\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
            (T / "a.gd").write_text("extends Node2D\nvar n := 0\nfunc _process(_d: float) -> void:\n\tn += 1\n")
            (T / "a.tscn").write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://a.gd" id="1"]\n[node name="A" type="Node2D"]\nscript = ExtResource("1")\n')
            o = _gerek(denetle(T / "project.godot"))
            (T / "a.gd").write_text("extends Node2D\nfunc _ready() -> void:\n\tvar x = null\n\tx.yok()\n")
            if denetle(T / "project.godot")[0] is not False:
                raise Hata("hatalı oyun betiği yakalanamadı")
            return o
        if p == "android":
            android_iskelet(T / "u", "Deneme", "com.bilgin.deneme")
            return _gerek(denetle(T / "u/settings.gradle"))
        if p == "masaustu":
            (T / "a.c").write_text('#include <stdio.h>\nint main(void){printf("KAPI TAMAM %d\\n", 6*7);return 0;}\n')
            kd, o = kos([gcc(), "-O2", "-static", "-o", T / "a.exe", T / "a.c"])
            kd2, o2 = kos([T / "a.exe"]) if not kd else (1, o)
            if kd2 or "KAPI TAMAM 42" not in o2:
                raise Hata(o2[-400:])
            return o2.strip()
        if p == "guvenlik":
            (T / "kotu.py").write_text("import subprocess, hashlib\ndef f(a):\n    subprocess.call('ls ' + a, shell=True)\n    return eval(a)\n")
            (T / "iyi.py").write_text("def topla(a, b):\n    return a + b\n")
            k, i = guvenlik(T / "kotu.py"), guvenlik(T / "iyi.py")
            if k[0] is not False or i[0] is not True:
                raise Hata("açık yakalanamadı: %s | %s" % (k, i))
            return "KAPI TAMAM örnek açık yakalandı, temiz kod geçti"
    raise Hata("denemesi yok")


def _gerek(s):
    if s[0] is not True:
        raise Hata(s[1][-700:])
    return "KAPI TAMAM " + s[1].splitlines()[0][:120]


def android_iskelet(k, ad, paket):
    """Derlenen en küçük Kotlin uygulaması; ajan bunun üstüne yazar."""
    k = Path(k)
    j = k / "app/src/main/java" / Path(*paket.split("."))
    j.mkdir(parents=True, exist_ok=True)
    (k / "settings.gradle").write_text("pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }\ndependencyResolutionManagement { repositories { google(); mavenCentral() } }\nrootProject.name = '%s'\ninclude ':app'\n" % re.sub(r"[^A-Za-z0-9]", "", ad))
    (k / "build.gradle").write_text("plugins { id 'com.android.application' version '8.13.0' apply false; id 'org.jetbrains.kotlin.android' version '2.2.0' apply false }\n")
    (k / "gradle.properties").write_text("android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2g\n")
    (k / "app/build.gradle").write_text("plugins { id 'com.android.application'; id 'org.jetbrains.kotlin.android' }\nandroid {\n    namespace '%s'; compileSdk 36\n    defaultConfig { applicationId '%s'; minSdk 26; targetSdk 36; versionCode 1; versionName '1.0' }\n    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }\n    kotlinOptions { jvmTarget = '17' }\n}\n" % (paket, paket))
    (k / "app/src/main/AndroidManifest.xml").write_text('<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n  <application android:label="%s" android:theme="@android:style/Theme.DeviceDefault.DayNight">\n    <activity android:name=".MainActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity>\n  </application>\n</manifest>\n' % ad.replace("&", "").replace("<", "").replace('"', ""), "utf-8")
    (j / "MainActivity.kt").write_text("package %s\n\nimport android.app.Activity\nimport android.os.Bundle\nimport android.widget.TextView\n\nclass MainActivity : Activity() {\n    override fun onCreate(b: Bundle?) { super.onCreate(b); setContentView(TextView(this).apply { text = \"Merhaba\"; textSize = 24f }) }\n}\n" % paket, "utf-8")


# ------------------------------------------------------------------ kapılar
def guvenlik(d):
    """Bandit (Python) + Semgrep (yerel kurallar; internete kod gitmez). Orta ve üstü bulgu → kaldı."""
    d, p, l = Path(d), "guvenlik", []
    if not py(p).is_file():
        return None, "«guvenlik» paketi kurulu değil"
    if d.is_dir() or d.suffix == ".py":
        kd, o = kos([py(p), "-m", "bandit", "-q", "-r", "-f", "json", "-ll", d], sure=300)
        try:
            for r in json.loads(o[o.index("{"):o.rindex("}") + 1])["results"]:
                l.append("%s:%d %s (%s)" % (Path(r["filename"]).name, r["line_number"], r["issue_text"][:140], r["issue_severity"]))
        except (ValueError, KeyError):
            return None, "Bandit çıktısı okunamadı: " + o[-200:]
    sg = py(p).parent / ("semgrep.exe" if WIN else "semgrep")
    kd, o = kos([sg, "scan", "--config", KIT / "guvenlik-kurallari.yml", "--metrics", "off", "--disable-version-check", "--json", "--quiet", d], sure=300)
    try:
        for r in json.loads(o[o.index("{"):o.rindex("}") + 1])["results"]:
            l.append("%s:%d %s" % (Path(r["path"]).name, r["start"]["line"], r["extra"]["message"][:160]))
    except (ValueError, KeyError):
        if not l:
            return None, "Semgrep çalışmadı: " + o[-200:]
    return (False, "✘ %d güvenlik bulgusu:\n" % len(l) + "\n".join(l[:20])) if l else (True, "✔ Güvenlik taraması temiz")


def denetle(d):
    """(geçti | None denenemedi, yazı)"""
    d = Path(d)
    u, ad = d.suffix.lower(), d.name.lower()
    if u in (".cir", ".sp", ".spice"):
        if not ngspice():
            return None, "ngspice kurulu değil"
        kd, o = kos([ngspice(), "-b", d], cwd=d.parent, sure=180)
        k = re.findall(r"(?im)^.*(?:error|failed|singular matrix|no such|unknown).*$", o)
        k = [x for x in k if not re.search(r"(?i)no error|error\s*=|abserr|relerr", x)]
        m = re.findall(r"(?m)^\s*([a-z_]\w*)\s*=\s*([-+\d.e]+)", o)
        return (False, "✘ Devre benzetimi hatalı:\n" + "\n".join(k[:8] or [o[-300:]])) if kd not in (0, 1) or k else (True, "✔ Devre benzetimi çalıştı" + (": " + ", ".join("%s=%s" % x for x in m[:6]) if m else ""))
    if u in (".kicad_sch", ".kicad_pcb"):
        if not kicad():
            return None, "KiCad kurulu değil"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            r = Path(t) / "r.json"
            kd, o = kos([kicad(), *(("sch", "erc") if u == ".kicad_sch" else ("pcb", "drc")), "--format", "json", "--severity-error", "--exit-code-violations", "-o", r, d], cwd=d.parent, sure=300)
            if "failed to fetch schematic netlist" in o.lower() or not r.is_file():
                return None, "KiCad denetimi yapılamadı: " + o[-200:]
            j = json.loads(r.read_text("utf-8"))
        v = [x.get("description", "") for s in (j.get("sheets") or [j]) for x in s.get("violations", [])] + [x.get("description", "") for x in j.get("unconnected_items", [])]
        return (True, "✔ KiCad kural denetimi temiz") if kd == 0 and not v else (False, "✘ KiCad %d kural ihlali buldu:\n" % len(v) + "\n".join(v[:15]))
    if u in (".step", ".stp"):
        if not py("mekanik").is_file():
            return None, "«mekanik» paketi kurulu değil"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            f = Path(t) / "k.py"
            f.write_text("import sys\nfrom mekanik_kit import adim_denetle\nprint(adim_denetle(sys.argv[1]))\n")
            kd, o = calistir("mekanik", f, [str(d.resolve())])
        return (True, o.strip().splitlines()[-1]) if kd == 0 and "✔" in o else (False, o[-400:])
    if ad == "project.godot":
        if not godot():
            return None, "Godot kurulu değil"
        kd, o = kos([godot(), "--headless", "--path", d.parent, "--import"], sure=600)
        kd2, o2 = kos([godot(), "--headless", "--path", d.parent, "--quit-after", "180", "--fixed-fps", "60"], sure=180)
        k = re.findall(r"(?m)^.*(?:SCRIPT ERROR|Parse Error|Failed to load|Cannot open|ERROR: .*(?:script|scene|resource)).*$", o + "\n" + o2)
        return (True, "✔ Oyun açıldı, 180 kare hatasız çalıştı (Godot %s)" % GODOT) if not kd2 and not k else (False, "✘ Oyun hatalı:\n" + "\n".join(dict.fromkeys(k[:12])) + ("" if k else (o2 or o)[-400:]))
    if ad == "platformio.ini":
        if not py("gomulu").is_file():
            return None, "«gomulu» paketi kurulu değil"
        kd, o = kos([py("gomulu"), "-m", "platformio", "run", "-d", d.parent], sure=2400, env={"PLATFORMIO_CORE_DIR": str(klasor("gomulu") / "pio"), "PLATFORMIO_SETTING_ENABLE_TELEMETRY": "no"})
        m = re.findall(r"(?m)^(?:RAM|Flash):.*$", o)
        return (True, "✔ Derlendi. " + " ".join(re.sub(r"\s+", " ", x) for x in m)) if kd == 0 else (False, "✘ Derlenmedi:\n" + "\n".join(re.findall(r"(?m)^.*error.*$", o, re.I)[:12] or [o[-500:]]))
    if ad in ("settings.gradle", "settings.gradle.kts"):
        if not gradle():
            return None, "«android» paketi kurulu değil"
        gw = d.parent / ("gradlew.bat" if WIN else "gradlew")
        kd, o = kos([gradle() if not gw.is_file() else gw, "assembleDebug", "--no-daemon", "-q"], cwd=d.parent, sure=2400, env=android_ortam())
        a = sorted(d.parent.glob("**/outputs/apk/debug/*.apk"), key=lambda x: x.stat().st_mtime)
        return (True, "✔ Android uygulaması derlendi: %s (%.1f MB)" % (a[-1].name, a[-1].stat().st_size / 1e6)) if kd == 0 and a else (False, "✘ Android derlemesi olmadı:\n" + "\n".join(re.findall(r"(?m)^(?:e: |.*error:|.*FAILED|\* What went wrong).*$", o)[:12] or [o[-600:]]))
    if u in (".c", ".cpp", ".cc"):
        g = gcc("g++" if u != ".c" else "gcc")
        if not g:
            return None, "«masaustu» paketi kurulu değil"
        kd, o = kos([g, "-fsyntax-only", "-Wall", "-Wextra", d], cwd=d.parent, sure=120)
        return (True, "✔ Derleyici hatası yok" + (" (%d uyarı)" % o.count("warning:") if "warning:" in o else "")) if kd == 0 else (False, "✘ Derlenmiyor:\n" + "\n".join(re.findall(r"(?m)^.*error:.*$", o)[:12]))
    return None, "bu tür için kapı yok"


def liste():
    return [{"paket": p, "ad": x["ad"], "ne": x["ne"], "gb": x["gb"], "hazir": hazir(p)} for p, x in PAKET.items()]


def arac(b, islem, paket="", dosya="", ek=None):
    """MCP: studyo(islem, paket, dosya). islem: liste · calistir · denetle · android_iskelet · guvenlik"""
    yol = lambda s: Path(s) if os.path.isabs(str(s)) else b.calisma / str(s)      # noqa: E731
    try:
        if islem == "liste":
            return "\n".join("%s %s — %s: %s" % ("✔" if x["hazir"] else "–", x["paket"], x["ad"], x["ne"]) for x in liste()) + "\n– olanlar kurulu değil; kullanıcı Asıl bilgisayarda STUDYO-KUR.cmd ile kurar."
        if islem == "calistir":
            kd, o = calistir(paket, yol(dosya), [str(x) for x in (ek or [])][:20])
            if kd == 0:
                b.kanitlar.append({"studyo": paket, "dosya": str(dosya), "kod": 0})
            return "%s (çıkış kodu %d)\n%s" % ("Çalıştı" if kd == 0 else "HATA", kd, o[-6000:])
        if islem == "denetle":
            g, o = denetle(yol(dosya))
            return o if g is not None else "DENENEMEDİ: " + o
        if islem == "guvenlik":
            g, o = guvenlik(yol(dosya))
            return o if g is not None else "DENENEMEDİ: " + o
        if islem == "android_iskelet":
            ad = re.sub(r"[^\w çğıöşüÇĞİÖŞÜ-]", "", str((ek or ["Uygulamam"])[0]))[:40] or "Uygulamam"
            pk = "com.bilgin." + (re.sub(r"[^a-z0-9]", "", ad.lower().translate(str.maketrans("çğıöşü", "cgiosu"))) or "uygulama")
            android_iskelet(yol(dosya or "uygulama"), ad, pk)
            b.degisiklik.append("yazıldı: %s" % yol(dosya or "uygulama"))
            return "Derlenen boş Android projesi hazır: %s (paket %s). MainActivity.kt üstüne yazın, sonra studyo(islem=denetle, dosya=%s/settings.gradle)." % (dosya or "uygulama", pk, dosya or "uygulama")
        return "Bilinmeyen işlem. liste · calistir · denetle · guvenlik · android_iskelet"
    except Hata as h:
        return "Olmadı: %s" % h


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a_ = sys.argv[1:] or ["liste"]
    try:
        if a_[0] == "liste":
            for x_ in liste():
                print("%s %-11s %-28s %4.1f GB  %s" % ("✔" if x_["hazir"] else "–", x_["paket"], x_["ad"], x_["gb"], x_["ne"]))
        elif a_[0] == "kur":
            ayar.pencere_donmasin()
            kotu = 0
            for p_ in (list(PAKET) if a_[1:] in ([], ["hepsi"]) else a_[1:]):
                try:
                    if hazir(p_):
                        print("✔ %s zaten hazır" % PAKET[p_]["ad"], flush=True)
                    else:
                        kur(p_, lambda m: print(m, flush=True))
                except (Hata, OSError) as h_:
                    kotu += 1
                    print("– %s kurulamadı: %s" % (PAKET.get(p_, {}).get("ad", p_), str(h_)[-500:]), flush=True)
            sys.exit(1 if kotu else 0)
        elif a_[0] == "dene":
            print("✔", dene(a_[1]))
        elif a_[0] == "calistir":
            k_, o_ = calistir(a_[1], a_[2], a_[3:])
            print(o_)
            sys.exit(k_)
        elif a_[0] == "denetle":
            g_, o_ = denetle(a_[1])
            print(o_ if g_ is not None else "DENENEMEDİ: " + o_)
            sys.exit(0 if g_ else 1)
    except Hata as h_:
        print("✘", h_)
        sys.exit(1)
