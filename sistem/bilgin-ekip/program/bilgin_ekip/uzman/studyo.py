"""2.4 — Üretim stüdyosu: her alanın araçları ayrı klasörde, ayrı ortamda (biri bozulursa ötekiler sürer). Kurulum sonunda paket GERÇEKTEN denenir; denemeden geçmeyen «hazır» sayılmaz.

  python -m bilgin_ekip.uzman.studyo liste | kur <paket|hepsi> | dene <paket> | calistir <paket> <dosya> [ek…] | denetle <dosya>

Kapılar (motor «bitti» derken aynılarını çağırır): devre .cir/.sp → ngspice · şema/kart .kicad_sch/.kicad_pcb → KiCad ERC/DRC · parça .step → katı geçerli mi ·
project.godot → Godot başsız içe aktarma + çalıştırma + oyunun kendi testleri · .csproj/.sln → dotnet build (uyarı = hata) + test · platformio.ini → pio run · gradlew'li Android projesi → assembleDebug · .c/.cpp → derleyici."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from .. import ayar, surec

KOK = Path(os.environ.get("BILGIN_STUDYO") or ayar.KOK / "studyo")
KIT = Path(__file__).resolve().parent / "kit"
WIN = os.name == "nt"
BAYRAK = 0x08000000 if WIN else 0
GODOT = "4.7.2-stable"
DOTNET = ("10.0.405", {"win": "0f6f74b00a3a610520f722ae54ef00fdd5039df797eae23f42ed705a0d7d156759ca4aedbf888f5039d60d75e9a547e330e03e3f73a567a06c519fb09237c282", "linux": "04194d97c08e371b9a91fa0617ad23dc6b228d3f7c776201c01af1433d569f95f3f30c88c6617c3bbc70f54eb8b4c4333a8b02bdb3ec80fb684dce54e2a37da5"})
PAKET = {
    "bilim": {"ad": "Bilim laboratuvarı", "ne": "kesin matematik, kimya (molekül), biyoloji (DNA/protein), birim, bilimsel makale arama", "gb": .7, "pip": ["sympy==1.14.0", "scipy==1.18.1", "rdkit==2026.9.3", "biopython==1.89", "pint==0.26.2", "matplotlib==3.11.2"]},
    "animasyon": {"ad": "Ders animasyonu", "ne": "konuyu hareketli videoyla anlatır (Manim)", "gb": .6, "pip": ["manim==0.22.1"]},
    "robotik": {"ad": "Robotik ve fizik benzetimi", "ne": "robot kolu, sarkaç, araç gibi düzenekleri gerçek fizikle dener (MuJoCo)", "gb": .3, "pip": ["mujoco==4.2.0", "matplotlib==3.11.2"]},
    "mekanik": {"ad": "Makine tasarımı", "ne": "ölçülü 3 boyutlu parça (STEP/STL) ve dayanım hesabı", "gb": 1.4, "pip": ["build123d==0.15.0", "gmsh==4.15.2", "scikit-fem==12.0.2"]},
    "elektronik": {"ad": "Elektronik", "ne": "devre benzetimi (ngspice), şema ve kart denetimi (KiCad)", "gb": 6.5, "pip": ["skidl==3.1.0", "py7zr==1.1.4"]},
    "gomulu": {"ad": "Gömülü yazılım", "ne": "Arduino / ESP32 / STM32 programı derler", "gb": .5, "pip": ["platformio==6.2.0"]},
    "oyun": {"ad": "Oyun stüdyosu", "ne": "Godot ile 2 ve 3 boyutlu oyun yapar, başsız dener", "gb": .2, "pip": []},
    "android": {"ad": "Android uygulaması", "ne": "telefona kurulan APK üretir (Kotlin)", "gb": 3.5, "pip": []},
    "masaustu": {"ad": "C / C++ derleyici", "ne": "Windows için küçük, hızlı program (.exe) derler", "gb": .6, "pip": []},
    "guvenlik": {"ad": "Kod güvenliği", "ne": "yazdığımız programlarda ve kullandıkları parçalarda açık arar (Semgrep, Bandit, pip-audit)", "gb": .5, "pip": ["semgrep==1.190.0", "bandit==1.9.4", "pip-audit==2.10.1"]},
    "csharp": {"ad": "Windows programı (C#)", "ne": "pencereli, düğmeli Windows programı (.exe) yapar ve dener", "gb": 1.0, "pip": []},
    "vikipedi": {"ad": "İnternetsiz Türkçe Vikipedi", "ne": "bütün Türkçe Vikipedi bu bilgisayarda; internet kesilse de aranır", "gb": 3.9, "pip": ["libzim==4.1.0"]},
}


class Hata(Exception):
    pass


def klasor(p):
    return KOK / p


def hazir(p):
    """Paketin parça listesi değiştiyse (yeni sürüm) yeniden kurulur; indirilmiş büyük dosyalar kalır."""
    try:
        return json.loads((klasor(p) / "hazir.json").read_text("utf-8")).get("pip", PAKET[p]["pip"] if p != "guvenlik" else None) == PAKET[p]["pip"]
    except (OSError, ValueError):
        return False


def py(p):
    return klasor(p) / "ortam" / ("Scripts/python.exe" if WIN else "bin/python")


def ortam_onar():
    """Bozulmuş (ezilmiş / silinmiş) paket python'u asıl ortamınkiyle yenilenir; hepsi aynı küçük başlatıcıdır. Döner: onarılan paketler."""
    l, asil = [], next((x for x in [Path(sys.prefix) / "Scripts/python.exe"] + [py(p) for p in PAKET] if x.is_file() and x.stat().st_size > 50000), None)
    if not WIN or not asil:
        return l
    for p in PAKET:
        h = py(p)
        if (h.parent.parent / "pyvenv.cfg").is_file() and (not h.is_file() or h.stat().st_size < 50000):
            shutil.copyfile(asil, h)
            l.append(p)
    return l


def kos(a, cwd=None, sure=600, env=None, girdi=None):
    """(kod, çıktı)"""
    if os.environ.get("BILGIN_DISSIZ") == "1":      # 2.8: kendini düzeltme denemesi (iyilestir.py) derleme beklemez
        return 0, "(denemede dış program çalıştırılmadı)"
    e = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", **(env or {}))
    e.pop("PYTHONPATH", None) if not (env or {}).get("PYTHONPATH") else None
    if "w64devkit" in str(a[0]):      # gcc, yanındaki as / ld'yi PATH'ten arıyor (Asıl, 23.12: «cannot execute 'as'»)
        e["PATH"] = str(Path(a[0]).parent) + os.pathsep + e.get("PATH", "")
    try:
        kod, o, h_ = surec.kos(a, cwd, sure, e, girdi, BAYRAK)
    except subprocess.TimeoutExpired:
        return 124, "%d saniyede bitmedi" % sure
    except OSError as h:
        return 127, str(h)
    return kod, (o.decode("utf-8", "replace") + "\n" + h_.decode("utf-8", "replace")).replace("\r\n", "\n").strip()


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


def indir_buyuk(u, h, yaz=print):
    """Saatler sürebilecek dosya: bağlantı kopunca ve program kapanınca KALDIĞI YERDEN sürer."""
    h = Path(h)
    y, hata, son = h.with_suffix(h.suffix + ".yarim"), 0, 0
    while True:
        var = y.stat().st_size if y.is_file() else 0
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "BilginEkip/2.5", "Range": "bytes=%d-" % var}), timeout=60) as c:
                if var and c.status != 206:
                    var = 0
                top = var + int(c.headers.get("Content-Length") or 0)
                with open(y, "ab" if var else "wb") as f:
                    while b := c.read(1 << 20):
                        f.write(b)
                        var += len(b)
                        hata = 0
                        if time.time() - son > 60:
                            son = time.time()
                            yaz("  %.1f / %.1f GB" % (var / 1e9, top / 1e9))
            if var >= top:
                break
            raise OSError("bağlantı erken kapandı")
        except urllib.error.HTTPError as x:
            if x.code == 416:
                break
            raise Hata("İndirilemedi: %s (%s)" % (u.split("/")[2], x.code)) from None
        except OSError as x:
            hata += 1
            if hata > 20:
                raise Hata("İnternet kesildi; yeniden çalıştırınca kaldığı yerden sürer (%s)" % x) from None
            time.sleep(min(60, 3 * hata))
    os.replace(y, h)
    return h


def _zip(z, k):
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if os.path.isabs(n) or ".." in Path(n).parts:
                raise Hata("Beklenmeyen dosya yolu: %s" % n[:60])
        f.extractall(k)


def _godot_ev():
    return (Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") if WIN else Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"))


def godot_serab(yaz=print):
    """Godot'un .exe üretebilmesi için dışa aktarma şablonu GEREKİR. Yoksa yerel klasöre kurulur (büyük dosya: indir_buyuk kaldığı yerden sürer) ve kalıcıdır; Godot onu kullanıcı klasöründen okur."""
    h = _godot_ev() / "export_templates" / GODOT
    if list(h.glob("*")):
        return h
    g = klasor("oyun") / "godot"
    g.mkdir(parents=True, exist_ok=True)
    y = g / ("serab-%s.tpz" % GODOT)
    if not y.is_file():
        yaz("• Godot dışa aktarma şablonu indiriliyor (bir kez, büyük)…")
        indir_buyuk("https://github.com/godotengine/godot/releases/download/%s/Godot_v%s_export_templates.tpz" % (GODOT, GODOT), y, yaz)
    t = g / ("serab-%s-ac" % GODOT)
    shutil.rmtree(t, ignore_errors=True)
    t.mkdir(parents=True, exist_ok=True)
    _zip(y, t)
    s = next((x for x in t.rglob("templates") if x.is_dir()), t)
    h.mkdir(parents=True, exist_ok=True)
    shutil.copytree(s, h, dirs_exist_ok=True)
    shutil.rmtree(t, ignore_errors=True)
    y.unlink(missing_ok=True)
    yaz("• Godot dışa aktarma şablonu kuruldu: %s" % h)
    return h


GODOT_ONAY = "Windows Desktop"


def godot_preset(k, ad):
    """Projede dışa aktarma ayarı yoksa Windows preset'i yazılır; exe isteniyen oyun için tek adım."""
    p = k / "export_presets.cfg"
    if p.is_file() and GODOT_ONAY in p.read_text("utf-8", "replace"):
        return p
    p.write_text('[preset.0]\n\nname="%s"\nplatform="Windows Desktop"\nrunnable=true\ndedicated_server=false\ncustom_features=""\nexport_filter="all_resources"\ninclude_filter=""\nexclude_filter=""\nexport_path="cikti/%s.exe"\nencryption_include_filters=""\nencryption_exclude_filters=""\nencrypt_pck=false\nencrypt_directory=false\n\n[preset.0.options]\n\ncustom_template/debug=""\ncustom_template/release=""\ndebug/export_console_wrapper=1\nbinary_format/embed_pck=true\ntexture_format/s3tc_bptc=true\ntexture_format/etc2_astc=false\nbinary_format/architecture="x86_64"\napplication/icon=""\napplication/bundle_identifier="%s"\napplication/company_name="BilginEkip"\napplication/product_name="%s"\napplication/file_version="1.0"\napplication/product_version="1.0"\napplication/file_description="%s"\napplication/copyright=""\napplication/trademarks=""\n' % (GODOT_ONAY, ad, "com.bilgin." + re.sub(r"[^a-z0-9]", "", ad.lower()), ad, ad), "utf-8")
    return p


def _kayit_iste(k):
    """İş metni .exe istiyor mu? (iş klasöründeki veya üstündeki ilk kayit.json)"""
    for p in [k, *list(k.parents)[:3]]:
        r = p / "kayit.json"
        if r.is_file():
            return bool(re.search(r"(?i)\.exe\b|\bexe\b", r.read_text("utf-8", "replace")))
    return False


def _godot_exe(d, cikti=None, yaz=print):
    """Oyunun kendi .exe'sini üretir (çift tıklayınca açılır). Şablon yoksa kurulur; exe çıkmazsa artıklar silinir ve tam komut False ile döner."""
    k = d.parent
    if not godot():
        return None, "Godot kurulu değil"
    ser = _godot_ev() / "export_templates" / GODOT if os.environ.get("BILGIN_DISSIZ") == "1" else godot_serab(yaz)
    godot_preset(k, k.name)
    c = Path(cikti) if cikti else k / "cikti" / (k.name + ".exe")
    c.parent.mkdir(parents=True, exist_ok=True)
    a = [str(x) for x in (godot(), "--headless", "--path", str(k), "--export-release", GODOT_ONAY, str(c))]
    kd, o = kos([Path(x) if i == 0 else x for i, x in enumerate(a)], cwd=k, sure=1800)
    if c.is_file() and c.stat().st_size > 100000:
        return True, "✔ Oyun .exe olarak üretildi: %s (%.1f MB, Godot %s, şablon %s)%s" % (c, c.stat().st_size / 1e6, GODOT, ser, " " + _geri(k, [c]) if not str(c.resolve()).isascii() else "")
    for x in c.parent.glob("*"):
        if x.is_file() and x != c:
            x.unlink(missing_ok=True)
    c.unlink(missing_ok=True)
    shutil.rmtree(c.parent, ignore_errors=True)
    return False, "✘ .exe üretilemedi (çıkış %d). Tam komut: %s — %s" % (kd, " ".join('"%s"' % x if " " in x else x for x in a), "\n".join(re.findall(r"(?m)^.*(?:ERROR|error|Failed|Cannot).*$", o)[:10]) or o[-500:])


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


def dotnet():
    x = klasor("csharp") / "dotnet" / ("dotnet.exe" if WIN else "dotnet")
    return x if x.is_file() else None


def dotnet_ortam():
    k = klasor("csharp")
    return {"DOTNET_ROOT": str(k / "dotnet"), "DOTNET_CLI_HOME": str(k / "ev"), "NUGET_PACKAGES": str(k / "nuget"), "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "DOTNET_MULTILEVEL_LOOKUP": "0", "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1", "DOTNET_CLI_UI_LANGUAGE": "en", "MSBUILDDISABLENODEREUSE": "1"}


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
                kd, o = kos([py(p), "-m", "py7zr", "x", z, k / "ngspice"])      # Windows 10'un tar.exe'si bu sıkıştırmayı (LZMA) açamıyor (Asıl, 23.12)
                if not ngspice():
                    raise Hata("ngspice açılamadı: " + o[-200:])
            if WIN and not kicad():
                kos(["winget", "install", "-e", "--id", "KiCad.KiCad", "--scope", "machine", "--silent", "--accept-package-agreements", "--accept-source-agreements", "--disable-interactivity"], sure=3600)
                if not kicad():
                    yaz("– KiCad kurulamadı (devre benzetimi çalışır, kart denetimi çalışmaz).")
        if p == "csharp" and not dotnet():
            s, oz = DOTNET
            a = indir("https://builds.dotnet.microsoft.com/dotnet/Sdk/%s/dotnet-sdk-%s-%s" % (s, s, "win-x64.zip" if WIN else "linux-x64.tar.gz"), t / ("d.zip" if WIN else "d.tgz"), oz["win" if WIN else "linux"], "sha512")
            _zip(a, k / "dotnet") if WIN else shutil.unpack_archive(a, k / "dotnet", "gztar", filter="data")
        if p == "vikipedi":
            from . import vikipedi
            z = k / vikipedi.DOSYA
            if not z.is_file():
                for i, kok in enumerate(vikipedi.KOKLER):
                    try:
                        indir_buyuk(kok + z.name, z, yaz)
                        break
                    except Hata:
                        if i:
                            raise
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
    (k / "hazir.json").write_text(json.dumps({"tarih": time.strftime("%Y-%m-%d %H:%M"), "deneme": o, "pip": PAKET[p]["pip"]}, ensure_ascii=False), "utf-8")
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
    "mekanik": """from build123d import *
from mekanik_kit import kontrol, kaydet, kiris, dayanim
import os
p = Box(60, 40, 10) - [Pos(x, 0, 0) * Cylinder(4, 10) for x in (-20, 20)]
k = kontrol(p, kutu=(60, 40, 10), hacim=60*40*10 - 2*3.14159265*16*10); assert k['gecti'], k
assert not kontrol(p, kutu=(60, 41, 10))['gecti']
kaydet(p, 'deneme'); assert os.path.getsize('deneme.step') > 1000 and os.path.getsize('deneme.stl') > 1000
r = kiris(200, 20, 10, 210000, 100); assert r['gecti'], r
kd = (400, 1600, 6400)
d = dayanim(Box(100, 10, 20), kuvvet=(0, 0, -500), kademe=kd); y = 500 * 100 ** 3 / (3 * 210000 * 10 * 20 ** 3 / 12); assert d['durum'] == 'oturdu' and abs(d['sehim_mm'] / y - 1) < .06, d
A = (Align.MIN, Align.CENTER, Align.MIN); L = Box(60, 20, 10, align=A) + Box(10, 20, 60, align=A)
d2 = dayanim(L, sabit='+z', yuk='+x', kuvvet=(0, 0, -200), kademe=kd); assert d2['durum'] == 'tekillik' and not d2['gecti'], d2
print('KAPI TAMAM kiriş %.4f mm (formül %.4f), keskin köşe tuzağı yakalandı' % (d['sehim_mm'], y))
""",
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
        if p == "csharp":
            csharp_iskelet(T / "u", "Deneme")
            o = _gerek(denetle(T / "u/Deneme.sln"))
            (T / "u/Hesap.cs").write_text((T / "u/Hesap.cs").read_text("utf-8").replace("a + b", "a - b"), "utf-8")
            if denetle(T / "u/Deneme.sln")[0] is not False:
                raise Hata("yanlış hesap testte yakalanamadı")
            return o
        if p == "vikipedi":
            from . import vikipedi
            d = vikipedi._kos("denetle", zim=vikipedi._zim())
            if not d["saglam"]:
                vikipedi._zim().unlink()
                raise Hata("İnen Vikipedi dosyası bozuk çıktı, silindi; yeniden çalıştırın.")
            a = vikipedi.ara("ekmek mayası", 3, zim=vikipedi._zim())
            if len(a) < 2 or len(vikipedi.oku("Ekmek", zim=vikipedi._zim())["metin"]) < 500:
                raise Hata("Vikipedi'de arama çalışmadı: %s" % a)
            return "KAPI TAMAM %d madde, arama çalışıyor" % d["madde"]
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
    (k / "app/build.gradle").write_text("plugins { id 'com.android.application'; id 'org.jetbrains.kotlin.android' }\nandroid {\n    namespace '%s'; compileSdk 36\n    defaultConfig { applicationId '%s'; minSdk 26; targetSdk 36; versionCode 1; versionName '1.0' }\n    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }\n    kotlinOptions { jvmTarget = '17' }\n}\ndependencies { testImplementation 'junit:junit:4.13.2' }\n" % (paket, paket))
    (k / "app/src/main/AndroidManifest.xml").write_text('<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n  <application android:label="%s" android:theme="@style/Tema">\n    <activity android:name=".MainActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity>\n  </application>\n</manifest>\n' % ad.replace("&", "").replace("<", "").replace('"', ""), "utf-8")
    (k / "app/src/main/res/values").mkdir(parents=True, exist_ok=True)
    (k / "app/src/main/res/values/tema.xml").write_text('<resources><style name="Tema" parent="@android:style/Theme.DeviceDefault.DayNight"><item name="android:windowActionBar">false</item><item name="android:windowNoTitle">true</item></style></resources>\n', "utf-8")
    (j / "MainActivity.kt").write_text("package %s\n\nimport android.app.Activity\nimport android.os.Bundle\nimport android.widget.LinearLayout\nimport android.widget.ScrollView\nimport android.widget.TextView\n\nclass MainActivity : Activity() {\n    override fun onCreate(b: Bundle?) {\n        super.onCreate(b)\n        val bosluk = (16 * resources.displayMetrics.density).toInt()\n        val kok = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }\n        // Android 15'ten beri ekran, saat ve gezinme çubuğunun altına uzanır; içerik altında kalmasın\n        kok.setOnApplyWindowInsetsListener { v, i ->\n            @Suppress(\"DEPRECATION\")\n            v.setPadding(bosluk + i.systemWindowInsetLeft, bosluk + i.systemWindowInsetTop, bosluk + i.systemWindowInsetRight, bosluk + i.systemWindowInsetBottom); i\n        }\n        kok.setPadding(bosluk, bosluk, bosluk, bosluk)\n        kok.addView(TextView(this).apply { text = \"Merhaba\"; textSize = 24f })\n        setContentView(ScrollView(this).apply { isFillViewport = true; addView(kok) })\n    }\n}\n" % paket, "utf-8")
    (j / "Hesap.kt").write_text("package %s\n\n/** Ekranı ilgilendirmeyen hesap burada durur ki birim denemesi yapılabilsin. */\nobject Hesap {\n    fun topla(a: Double, b: Double): Double = a + b\n}\n" % paket, "utf-8")
    t = k / "app/src/test/java" / Path(*paket.split("."))
    t.mkdir(parents=True, exist_ok=True)
    (t / "HesapTest.kt").write_text("package %s\n\nimport org.junit.Assert.assertEquals\nimport org.junit.Test\n\nclass HesapTest {\n    @Test fun toplama() = assertEquals(5.5, Hesap.topla(2.5, 3.0), 1e-9)\n}\n" % paket, "utf-8")


def csharp_iskelet(k, ad):
    """Derlenen, testli en küçük pencereli Windows programı (WinForms) + ayrı test projesi. Hesap ayrı dosyada durur ki test edilebilsin."""
    k = Path(k)
    baslik = re.sub(r'["\\\r\n{}]', "", ad).strip()[:60] or "Program"
    ad = re.sub(r"[^A-Za-z0-9]", "", ad.translate(str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU"))) or "Program"
    ad = "P" + ad if ad[0].isdigit() else ad
    (k / "Testler").mkdir(parents=True, exist_ok=True)
    ort = "<Nullable>enable</Nullable><ImplicitUsings>enable</ImplicitUsings><TreatWarningsAsErrors>true</TreatWarningsAsErrors><InvariantGlobalization>false</InvariantGlobalization>"
    (k / "global.json").write_text('{"sdk":{"version":"%s","rollForward":"latestPatch"}}\n' % DOTNET[0], "utf-8")
    (k / (ad + ".csproj")).write_text('<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup><OutputType>WinExe</OutputType><TargetFramework>net10.0-windows</TargetFramework><UseWindowsForms>true</UseWindowsForms><EnableWindowsTargeting>true</EnableWindowsTargeting><ApplicationHighDpiMode>PerMonitorV2</ApplicationHighDpiMode>%s</PropertyGroup>\n  <ItemGroup><Compile Remove="Testler/**" /></ItemGroup>\n</Project>\n' % ort, "utf-8")
    (k / "Hesap.cs").write_text("namespace %s;\n\npublic static class Hesap\n{\n    public static decimal Topla(decimal a, decimal b) => a + b;\n}\n" % ad, "utf-8")
    (k / "Program.cs").write_text('namespace %s;\n\ninternal static class Program\n{\n    [STAThread]\n    private static void Main()\n    {\n        ApplicationConfiguration.Initialize();\n        var f = new Form { Text = "%s", ClientSize = new Size(420, 160), StartPosition = FormStartPosition.CenterScreen, Font = new Font("Segoe UI", 12) };\n        var y = new Label { Text = "2 + 3 = " + Hesap.Topla(2, 3), AutoSize = true, Location = new Point(24, 24) };\n        f.Controls.Add(y);\n        Application.Run(f);\n    }\n}\n' % (ad, baslik), "utf-8")
    (k / "Testler/Testler.csproj").write_text('<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup><OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework><RootNamespace>Testler</RootNamespace>%s</PropertyGroup>\n  <ItemGroup><Compile Include="../Hesap.cs" /></ItemGroup>\n</Project>\n' % ort, "utf-8")
    (k / "Testler/Test.cs").write_text('using %s;\n\nint hata = 0;\nvoid Dene(string ad, bool ok) { Console.WriteLine((ok ? "GECTI " : "KALDI ") + ad); if (!ok) hata++; }\n\nDene("toplama", Hesap.Topla(2.5m, 3) == 5.5m);\n\nreturn hata;\n' % ad, "utf-8")
    g = ("11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222")
    (k / (ad + ".sln")).write_text("Microsoft Visual Studio Solution File, Format Version 12.00\n" + "".join('Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "%s", "%s", "{%s}"\nEndProject\n' % (a, b, c) for a, b, c in ((ad, ad + ".csproj", g[0]), ("Testler", "Testler\\Testler.csproj", g[1]))) + "Global\n\tGlobalSection(SolutionConfigurationPlatforms) = preSolution\n\t\tDebug|Any CPU = Debug|Any CPU\n\tEndGlobalSection\n\tGlobalSection(ProjectConfigurationPlatforms) = postSolution\n" + "".join("\t\t{%s}.Debug|Any CPU.%s = Debug|Any CPU\n" % (c, a) for c in g for a in ("ActiveCfg", "Build.0")) + "\tEndGlobalSection\nEndGlobal\n", "utf-8")
    return ad


def csharp_yayinla(p, cikti):
    """Başka bilgisayarda da açılan tek .exe (içinde .NET var, ~60-150 MB)."""
    kd, o = kos([dotnet(), "publish", p, "-c", "Release", "-r", "win-x64", "--self-contained", "true", "-p:PublishSingleFile=true", "-p:IncludeNativeLibrariesForSelfExtract=true", "-p:EnableCompressionInSingleFile=true", "-o", cikti], cwd=Path(p).parent, sure=1500, env=dotnet_ortam())
    e = sorted(Path(cikti).glob("*.exe"))
    if kd or not e:
        raise Hata("Yayınlanamadı:\n" + "\n".join(dict.fromkeys(re.findall(r"(?m)^.*error.*$", o)[:8])) or o[-400:])
    return e[0]


def smiles_denetle(l):
    """Yazıda «SMILES: …» diye geçen moleküller gerçekten kurulabiliyor mu? Bilim paketi yoksa None."""
    if not l or not hazir("bilim"):
        return None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        kd, o = _ornek("bilim", "s.py", "import json\nfrom bilim_kit import molekul\nfor s in json.loads(%r):\n    try: molekul(s)\n    except ValueError: print('BOZUK', s)\nprint('BITTI')\n" % json.dumps(l), t)
    return re.findall(r"(?m)^BOZUK (.+)$", o) if "BITTI" in o else None


# ------------------------------------------------------------------ kapılar
def _parca_acigi(d, l):
    """pip-audit: requirements dosyasındaki parçalarda bilinen açık (internet ister; ulaşamazsa söyler, «temiz» demez)."""
    n = []
    for r in ([d] if d.is_file() and d.name.startswith("requirements") else sorted(d.glob("requirements*.txt")) if d.is_dir() else []):
        a = [x.strip() for x in r.read_text("utf-8", "replace").splitlines() if x.strip() and not x.strip().startswith("#")]
        sabit = all(re.match(r"^[\w.\-\[\]]+==[\w.]+", x) for x in a)
        kd, o = kos([py("guvenlik"), "-m", "pip_audit", "-r", r, "-f", "json", "--progress-spinner", "off", *(["--no-deps", "--disable-pip"] if sabit else [])], sure=400)
        try:
            for x in json.loads(o[o.index("{"):o.rindex("}") + 1])["dependencies"]:
                for v in x.get("vulns") or []:
                    l.append("%s: %s %s açığı var (%s)%s" % (r.name, x["name"], x["version"], v["id"], " — düzelten sürüm: " + ", ".join(v["fix_versions"][:2]) if v.get("fix_versions") else ""))
        except (ValueError, KeyError):
            n.append("%s denetlenemedi" % r.name)
    return n


def guvenlik(d):
    """Bandit (Python) + Semgrep (yerel kurallar; internete kod gitmez). Orta ve üstü bulgu → kaldı."""
    d, p, l = Path(d), "guvenlik", []
    if not py(p).is_file():
        return None, "«guvenlik» paketi kurulu değil"
    ek_not = _parca_acigi(d, l)
    if d.suffix == ".txt":
        return (False, "✘ %d güvenlik bulgusu:\n" % len(l) + "\n".join(l[:20])) if l else (None, ek_not[0]) if ek_not else (True, "✔ Kullanılan parçalarda bilinen açık yok")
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
    return (False, "✘ %d güvenlik bulgusu:\n" % len(l) + "\n".join(l[:20])) if l else (True, "✔ Güvenlik taraması temiz" + (" (%s)" % "; ".join(ek_not) if ek_not else ""))


def _oyun_testleri(k):
    """Oyunun kendi testleri: GUT eklentisi varsa onunla (JUnit raporu sayılır: okunamayan test dosyasını GUT sessizce atlayabiliyor), ayrıca testler/ klasöründeki SceneTree betikleri."""
    n = []
    if (k / "addons/gut/gut_cmdln.gd").is_file():
        td = [x for a in ("tests", "test", "testler") for x in (k / a).rglob("test_*.gd")]
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            r = Path(t) / "r.xml"
            kd, o = kos([godot(), "--headless", "--path", k, "-s", "addons/gut/gut_cmdln.gd", *("-gdir=res://%s" % a for a in ("tests", "test", "testler") if (k / a).is_dir()), "-ginclude_subdirs", "-gjunit_xml_file=%s" % r, "-gexit"], sure=600)
            x = r.read_text("utf-8", "replace") if r.is_file() else ""
        s, b = len(re.findall(r"<testsuite ", x)), sum(map(int, re.findall(r'<testsuite [^>]*\btests="(\d+)"', x)))
        if kd or not b or s < len(td):
            return False, "GUT: %d dosyadan %d'i okundu, %d test; çıkış %d\n%s" % (len(td), s, b, kd, "\n".join(re.findall(r"(?m)^.*(?:\[Failed\]|SCRIPT ERROR|Parse Error).*$", o)[:10]))
        n.append("%d GUT testi" % b)
    for f in [x for a in ("testler", "tests", "test") for x in sorted((k / a).glob("*.gd"))] + ([k / "deneme.gd"] if (k / "deneme.gd").is_file() else []):
        if not re.search(r"(?m)^extends\s+(SceneTree|MainLoop)", f.read_text("utf-8", "replace")):
            continue
        kd, o = kos([godot(), "--headless", "--path", k, "--quit-after", "3600", "-s", "res://" + f.relative_to(k).as_posix()], sure=180)
        h = re.findall(r"(?m)^.*(?:SCRIPT ERROR|Parse Error|ERROR: .*script|Assertion failed).*$", o)
        if kd or h:
            return False, "%s (çıkış %d): %s" % (f.name, kd, "\n".join(dict.fromkeys(h[:8])) or o[-300:])
        n.append(f.name)
    return True, " · testler geçti: " + ", ".join(n) if n else ""


def _sade(k, paket, *haric):
    """Kart ve Android derleyicileri Türkçe harfli klasörde dosya bulamayabiliyor: öyleyse sade yola kopyalanır (derleme önbelleği kalır, silinmiş dosya kalmaz)."""
    if str(k.resolve()).isascii():
        return k
    y = klasor(paket) / "is" / hashlib.sha1(str(k.resolve()).encode("utf-8")).hexdigest()[:12]
    for kok, dl, dosyalar in os.walk(y) if y.is_dir() else ():
        dl[:] = [x for x in dl if x not in haric]
        for x in dosyalar:
            os.unlink(os.path.join(kok, x))
    shutil.copytree(k, y, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*haric, ".git", "derlenen"))
    return y


ACILIS_ADI = {"acilis": "açılış", "koyu": "koyu görünüm", "yan": "yan çevrilmiş", "kullanim": "kullanırken"}


def android_acilis(k):
    """2.9.7: APK derlenmesi açılacağı anlamına gelmiyordu. Uygulama gerçek Android koduyla (Robolectric 4.18.1, Apache/MIT, Android 15) bilgisayarda açılır: açık / koyu / yan görünümün resmi alınır,
    alanlar boşken ve doluyken her düğmeye basılır, ekran yeniden kurulur. Resimler projenin «ekran» klasörüne konur. Döner: (True | False | None yapılamadı, yazı)."""
    k = Path(k)
    m = next((x for x in sorted(k.glob("*/build.gradle*")) if "com.android.application" in x.read_text("utf-8", "replace") and (x.parent / "src/main/AndroidManifest.xml").is_file()), None)
    if m is None or not gradle():
        return None, ""
    kaynak = [x for x in sorted(k.rglob("*")) if x.is_file() and not {"build", ".gradle", ".kotlin", "ekran", "derlenen", ".git"} & set(x.relative_to(k).parts[:-1]) and "test" not in x.relative_to(k).parts and x.suffix not in (".apk", ".md")]
    deneme = Path(__file__).with_name("kit") / "EgemenAcilisDenemesi.java"
    oz = hashlib.sha1(b"".join(x.relative_to(k).as_posix().encode() + x.read_bytes() for x in kaynak) + deneme.read_bytes()).hexdigest()
    y = klasor("android") / "acilis" / hashlib.sha1(str(k.resolve()).encode("utf-8")).hexdigest()[:12]
    son = y / "egemen-son.json"
    try:
        j = json.loads(son.read_text("utf-8"))
        if j["oz"] == oz and (k / "ekran/acilis.png").is_file():
            return j["ok"], j["yazi"]
    except (OSError, ValueError, KeyError):
        pass
    for kok, dl, dosyalar in os.walk(y) if y.is_dir() else ():
        dl[:] = [x for x in dl if x not in ("build", ".gradle", ".kotlin")]
        for x in dosyalar:
            os.unlink(os.path.join(kok, x))
    for x in kaynak:
        h = y / x.relative_to(k)
        h.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(x, h)
    r = y / "egemen-resim"
    r.mkdir(parents=True, exist_ok=True)
    t = y / m.parent.name / "src/test/java/egemen/acilis"
    t.mkdir(parents=True, exist_ok=True)
    shutil.copy2(deneme, t / deneme.name)
    kts = m.name.endswith(".kts")
    ek = ('\nandroid { testOptions { unitTests { isIncludeAndroidResources = true; all { it.systemProperty("egemen.resim", "%s"); it.maxHeapSize = "2g" } } } }\n' if kts else
          "\nandroid { testOptions { unitTests { includeAndroidResources = true; all { t -> t.systemProperty('egemen.resim', '%s'); t.maxHeapSize = '2g' } } } }\n") % r.as_posix()
    with open(y / m.parent.name / m.name, "a", encoding="utf-8") as f:
        f.write(ek + 'dependencies { add("testImplementation", "junit:junit:4.13.2"); add("testImplementation", "org.robolectric:robolectric:4.18.1") }\n')
    kd, o = kos([gradle(), "testDebugUnitTest", "--tests", "egemen.acilis.*", "--no-daemon", "-q", "-Pandroid.overridePathCheck=true"], cwd=y, sure=1500, env=android_ortam())
    try:
        s = [x.split("\t", 1) for x in (r / "sonuc.txt").read_text("utf-8").splitlines() if "\t" in x]
    except OSError:
        return None, " · açılış denemesi yapılamadı (%s)" % (re.findall(r"(?m)^(?:e: |\s*> |.*error:).*$", o)[-1:] or [o.strip()[-160:]])[0].strip()[:200]
    (k / "ekran").mkdir(exist_ok=True)
    res = [x for x in ACILIS_ADI if (r / (x + ".png")).is_file()]
    for x in res:
        shutil.copy2(r / (x + ".png"), k / "ekran" / (x + ".png"))
    kotu, tam = [b for a, b in s if a == "HATA"], next((b for a, b in s if a == "TAMAM"), None)
    ok = False if kotu else True if tam is not None else None
    yazi = ("✘ Uygulama derlendi ama açılıp denenince sorun çıktı (resimler «ekran» klasöründe):\n" + "\n".join("- " + x for x in kotu[:10])) if kotu else \
        " · uygulama sanal ortamda açıldı, düğmelere %s kez basıldı, kapanma yok; resimler «ekran» klasöründe (%s)" % (tam, ", ".join(ACILIS_ADI[x] for x in res)) if tam is not None else \
        " · açılış denemesi tamamlanamadı (%s)" % "; ".join(b for _, b in s[:2])[:200]
    son.write_text(json.dumps({"oz": oz, "ok": ok, "yazi": yazi}, ensure_ascii=False), "utf-8")
    return ok, yazi


def _geri(k, l):
    (k / "derlenen").mkdir(exist_ok=True)
    for x in l:
        shutil.copy2(x, k / "derlenen" / x.name)
    return "(Klasör adında Türkçe harf olduğundan sade adlı kopyada derlendi; sonuç «derlenen» klasöründe.)"


KARTLAR = {"uno": ("atmelavr", "uno"), "nano": ("atmelavr", "nanoatmega328"), "mega": ("atmelavr", "megaatmega2560"), "leonardo": ("atmelavr", "leonardo"), "esp32": ("espressif32", "esp32dev"), "esp8266": ("espressif8266", "nodemcuv2")}


def _ino_baglanti(y):
    """Yorumlardaki bağlantı yazısı ile pinMode modu karşılaştırılır: INPUT_PULLUP ucu GND'ye bağlanır, 5V'a değil (derleyici yalnız derler, bağlantı yazısını denetleyemez)."""
    def k(x):      # «D2» ile «2» aynı uçtur
        m = re.fullmatch(r"([DdAa])?(\d{1,2})", x)
        return ("A" if m[1] and m[1].upper() == "A" else "") + m[2]
    bag = {}
    for c in re.findall(r"(?s)//[^\n]*|/\*.*?\*/", y):
        p = tuple(dict.fromkeys(k(x) for x in re.findall(r"(?<![A-Za-z0-9])([DdAa]?\d{1,2})(?![A-Za-z0-9])", c)))
        if not p:
            continue
        if re.search(r"(?i)(?:\b5\s*v\b|\bvcc\b|\+5\b)", c):
            bag.setdefault(p, set()).add("5V")
        if re.search(r"(?i)\b(?:gnd|toprak|eksi)\b", c):
            bag.setdefault(p, set()).add("GND")
    h = []
    for m in re.finditer(r"pinMode\s*\(\s*([DdAa]?\d{1,2})\s*,\s*(\w+)\s*\)", y):
        p, mod = k(m[1]), m[2].upper()
        b = bag.get((p,))
        if not b or mod != "INPUT_PULLUP":
            continue
        if "5V" in b:
            h.append("✘ %s ucu yorumda 5V'a bağlanıyor ama kod pinMode(%s, INPUT_PULLUP) diyor; iç çekim direnç açıkken uç GND'ye basınca LOW olur. Doğru bağlama: %s — GND (düğmenin diğer ayağı da GND), 5V'a değil." % (p, p, p))
        elif "GND" not in b:
            h.append("✘ %s ucu INPUT_PULLUP: düğme GND'ye bağlanır ama yorumda bağlantı söylenmemiş; yorumu «%s — GND» diye yazın." % (p, p))
    return h


def _ino(d):
    """Arduino taslağı (.ino): kalıcı bir ara projede derlenir (çekirdek bir kez derlenir, sonrası birkaç saniye). Kart dosyanın başındaki «KART: uno» satırından; yoksa Uno."""
    y = d.read_text("utf-8", "replace")
    b = _ino_baglanti(y)
    if b:
        return False, "✘ Bağlantı yazısı koda uymuyor:\n" + "\n".join(dict.fromkeys(b))
    if not py("gomulu").is_file():
        return None, "«gomulu» paketi kurulu değil"
    m = re.search(r"(?im)^\W*kart\s*:\s*(?:arduino\s+)?(\w+)", y[:1500])
    k = (m[1].lower() if m else "esp32" if re.search(r"#include\s*<(?:WiFi|esp_\w+)\.h>", y) else "uno")
    if k not in KARTLAR:
        return False, "✘ Kart anlaşılmadı: «%s». Dosyanın başına «// KART: uno» yazın (%s)." % (k, ", ".join(KARTLAR))
    eksik = [f for f in ("setup", "loop") if not re.search(r"\bvoid\s+%s\s*\(" % f, y)]
    if eksik:
        return False, "✘ %s() yok." % "() ve ".join(eksik)
    pr = klasor("gomulu") / "ino" / k
    shutil.rmtree(pr / "src", ignore_errors=True)
    (pr / "src").mkdir(parents=True, exist_ok=True)
    kt = sorted(set(re.findall(r"(?im)^\W*kitaplık\s*:\s*(\S.*?)\s*$", y[:3000])))
    (pr / "platformio.ini").write_text("[env:%s]\nplatform = %s\nboard = %s\nframework = arduino\n%s" % ((k,) + KARTLAR[k] + ("lib_deps =\n" + "".join("  %s\n" % x for x in kt) if kt else "",)), "utf-8")
    for x in d.parent.iterdir():
        if x == d or x.suffix.lower() in (".h", ".hpp") or x.suffix.lower() in (".cpp", ".c") and "setup(" not in x.read_text("utf-8", "replace"):
            shutil.copy2(x, pr / "src" / (x.name if x != d else "taslak.ino"))
    g, o = denetle(pr / "platformio.ini")
    return g, o.replace(str(pr / "src"), "").replace("taslak.ino", d.name) + (" (kart: %s)" % k if g else "")


def _platformio_istendi(d):
    """İş metni PlatformIO / geçirgen proje istiyor mu? (iş klasöründeki veya üstündeki ilk kayit.json)"""
    for p in [d, *list(d.parents)[:3]]:
        r = p / "kayit.json"
        if r.is_file():
            return bool(re.search(r"(?i)\bplatformio\b|\bplatform\s+io\b|geçirgen", r.read_text("utf-8", "replace")))
    return False


# ------------------------------------------------------------------ ESP32 derleyicisi (2.9.20, iş 234)
# Araçlar ~1,4 GB ve ilk derlemede iniyordu; iş süresi dolunca indirme kesiliyor, her seferinde baştan başlıyordu (üç kez 100-280 MB boşa indi). pio_surdur.py: indirme kaldığı yerden sürer.
ESP_BEKLE = 1500
_ESP_KILIT = threading.Lock()


def _pio():
    return klasor("gomulu") / "pio"


def esp_hazir():
    return (_pio() / "esp32-hazir.json").is_file()


def esp_durum():
    try:
        l = max((x.path[:-6] + ".parca" for x in os.scandir(_pio() / ".cache" / "downloads") if x.name.endswith(".yarim")), key=os.path.getmtime)
        k = json.loads(Path(l).read_text(encoding="utf-8"))
        return "%.0f / %.0f MB" % (min(k["boy"], len(k["bitti"]) * (8 << 20)) / 1e6, k["boy"] / 1e6)
    except (OSError, ValueError, KeyError):
        return "başlıyor"


def esp_kur(sure=3 * 3600):
    """Küçük bir ESP32 programını gerçekten derler; gereken her şey iner ve sınanmış olur. İşlerden bağımsız arka kolda çalışır. Döner: hazır mı"""
    if esp_hazir():
        return True
    if not py("gomulu").is_file() or not _ESP_KILIT.acquire(blocking=False):
        return False
    try:
        t = klasor("gomulu") / "esp-deneme"
        (t / "src").mkdir(parents=True, exist_ok=True)
        (t / "platformio.ini").write_text("[env:esp32dev]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\n", encoding="utf-8")
        (t / "src" / "main.cpp").write_text("#include <Arduino.h>\n#include <WiFi.h>\nvoid setup() { Serial.begin(115200); WiFi.mode(WIFI_STA); }\nvoid loop() { delay(1000); }\n", encoding="utf-8")
        for _ in range(3):
            kd, o = kos([py("gomulu"), KIT / "pio_surdur.py", "run", "-d", t], sure=sure, env={"PLATFORMIO_CORE_DIR": str(_pio()), "PLATFORMIO_SETTING_ENABLE_TELEMETRY": "no"})
            if kd == 0:
                (_pio() / "esp32-hazir.json").write_text(json.dumps({"tarih": time.strftime("%Y-%m-%d %H:%M")}), encoding="utf-8")
                shutil.rmtree(t / ".pio", ignore_errors=True)
                for x in (_pio() / ".cache" / "downloads").glob("tmp*"):      # kesilmiş indirmelerin artığı
                    try:
                        x.unlink()
                    except OSError:
                        pass
                return True
        (klasor("gomulu") / "esp-olmadi.txt").write_text(o[-3000:], encoding="utf-8")
        return False
    finally:
        _ESP_KILIT.release()


def denetle(d):
    """(geçti | None denenemedi, yazı)"""
    d = Path(d)
    u, ad = d.suffix.lower(), d.name.lower()
    if u in (".cpp", ".c", ".cc", ".h"):      # 2.5.10 (iş 122): PlatformIO projesindeki main.cpp düz g++ ile denenip «Arduino.h yok» deniyor, ajan 4,5 dakika bunun peşinden gidiyordu
        pio = next((x / "platformio.ini" for x in list(d.parents)[:4] if (x / "platformio.ini").is_file()), None)
        if pio:
            return denetle(pio)
    if u == ".ino":
        return _ino(d)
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
        if not kd2 and not k:
            ok, tn = _oyun_testleri(d.parent)
            if not ok:
                return False, "✘ Oyun açılıyor ama testleri kaldı:\n" + tn
            if _kayit_iste(d.parent):
                return _godot_exe(d)
            return True, "✔ Oyun açıldı, 180 kare hatasız çalıştı (Godot %s)%s" % (GODOT, tn)
        return (False, "✘ Oyun hatalı:\n" + "\n".join(dict.fromkeys(k[:12])) + ("" if k else (o2 or o)[-400:]))
    if u in (".csproj", ".sln", ".slnx"):
        if not dotnet():
            return None, "«csharp» paketi kurulu değil"
        kd, o = kos([dotnet(), "build", d, "-warnaserror", "-v", "q", "--nologo"], cwd=d.parent, sure=900, env=dotnet_ortam())
        if kd:
            return False, "✘ Derlenmedi:\n" + "\n".join(list(dict.fromkeys(re.sub(r"\s*\[[^\]]*proj\]", "", x) for x in re.findall(r"(?m)^.*(?:error|warning) \w+.*$", o)))[:12] or [o[-400:]])
        t = [x for x in d.parent.rglob("*.csproj") if re.search(r"(?i)test", x.stem)][:3]
        for x in t:
            tam = "Microsoft.NET.Test.Sdk" in x.read_text("utf-8", "replace")
            kd, o = kos([dotnet(), "test", x, "--nologo", "-v", "q"] if tam else [dotnet(), "run", "--project", x, "--no-build" if u != ".csproj" else "--nologo"], cwd=x.parent, sure=600, env=dotnet_ortam())
            if kd:
                return False, "✘ Test kaldı (%s):\n%s" % (x.stem, "\n".join(re.findall(r"(?m)^.*(?:KALDI|Failed|error).*$", o)[:10]) or o[-400:])
        return True, "✔ Derlendi, uyarı yok" + (", %d test projesi geçti" % len(t) if t else " (test projesi yok)")
    if ad == "platformio.ini":
        if not py("gomulu").is_file():
            return None, "«gomulu» paketi kurulu değil"
        p_ini = d.read_text("utf-8", "replace")      # Uno/Nano/Mega tesliminde kod TEK .ino olmalı; src/main.cpp derlenir ama kurala uymaz
        if _platformio_istendi(d.parent):      # iş PlatformIO projesi istedi: .ino zorunluluğu yok, proje biçimi denetlenir
            if not re.search(r"(?mi)^\s*framework\s*=\s*arduino\s*$", p_ini):
                return False, "✘ PlatformIO projesi için [env] bölümünde «framework = arduino» yazmalı."
            if not (d.parent / "src" / "main.cpp").is_file():
                return False, "✘ PlatformIO projesi eksik: src/main.cpp yok."
            if re.search(r"(?mi)^\s*board\s*=\s*(?:[\w-]+:)?(?:uno|nano|mega)\b", p_ini) and not re.search(r"(?mi)^\s*platform\s*=\s*atmelavr\s*$", p_ini):
                return False, "✘ Uno/Nano/Mega için [env] bölümünde «platform = atmelavr» yazmalı."
        elif re.search(r"(?mi)^\s*platform\s*=\s*atmelavr\s*$", p_ini) and re.search(r"(?mi)^\s*board\s*=\s*(?:[\w-]+:)?(?:uno|nano|mega)\b", p_ini) and not list(d.parent.rglob("*.ino")):
            return False, "✘ Arduino kartı için tek .ino ver; platformio.ini ve src/main.cpp yazma"
        if re.search(r"(?mi)^\s*platform\s*=.*espressif32", p_ini) and not esp_hazir():
            t0 = time.time()
            while time.time() - t0 < ESP_BEKLE and not esp_hazir():      # indirme işçinin arka kolunda sürer; bu iş bitse de yarım kalmaz
                time.sleep(3)
            if not esp_hazir():
                return None, "⏳ ESP32 derleyicisi bu bilgisayara ilk kez iniyor (%s). Kodu tamamla; derlemenin inme bitince yapılacağını söyle, derlendi deme." % esp_durum()
        y = _sade(d.parent, "gomulu", ".pio")
        kd, o = kos([py("gomulu"), KIT / "pio_surdur.py", "run", "-d", y], sure=400 if "atmelavr" in d.read_text("utf-8", "replace") else 2400, env={"PLATFORMIO_CORE_DIR": str(klasor("gomulu") / "pio"), "PLATFORMIO_SETTING_ENABLE_TELEMETRY": "no"})
        m = re.findall(r"(?m)^(?:RAM|Flash):.*$", o)
        if kd == 0 and y != d.parent:
            m.append(_geri(d.parent, [x for x in y.glob(".pio/build/*/firmware.*") if x.suffix in (".bin", ".hex", ".elf")]))
        return (True, "✔ Derlendi. " + " ".join(re.sub(r"\s+", " ", x) for x in m)) if kd == 0 else (False, "✘ Derlenmedi:\n" + "\n".join(re.findall(r"(?mi)^.*(?:error|undefined reference|cannot (?:open|find)|no such file).*$", o)[:12] or [o[-500:]]))
    if u == ".py" and re.search(r"(?:^test_.+|.+_test)\.py$", ad):      # 2.9: teste verilmiş dosyada hiç «test_» işlevi yoksa denetim boş geçiyordu — pytest'le yalnız topla, toplanan sıfırsa «hiç test koşmadı»
        kd, o = kos([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(d)], cwd=d.parent, sure=180)
        if "dış program çalıştırılmadı" in o or re.search(r"No module named pytest", o):      # pytest yok ya da dış program koşmuyor: toplayan yoksa AST sayar
            import ast
            try:
                n_ = sum(1 for x in ast.walk(ast.parse(d.read_text("utf-8", "replace"))) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name.startswith("test"))
            except SyntaxError as s_:
                return False, "✘ Hiç test koşmadı: %s sözdizimi hatası (%d. satır), pytest hiçbir şey toplayamaz." % (d.name, s_.lineno)
            return (True, "✔ %d test toplandı (%s; pytest saymadı, dosyadan sayıldı)" % (n_, d.name)) if n_ else (False, "✘ Hiç test koşmadı: %s içinde «test_» ile başlayan işlev yok; pytest 0 test topladı, denetim boş geçti. Testi yaz (adları test_… olsun), yoksa bu dosyayı teste verme." % d.name)
        n_ = len(re.findall(r"(?m)^\S+::\S+$", o))      # toplanan testlerin listesi: dosya.py::test_ad
        if kd not in (0, 5) or not n_:      # 4 = toplama hatası (import), 5 = hiç test toplanmadı
            return False, "✘ Hiç test koşmadı: pytest %d test topladı (%s); %s\n%s" % (n_, kd, d.name, "\n".join(re.findall(r"(?mi)^.*(?:error|ERROR|No tests ran|not found).*$", o)[:8]) or o[-300:])
        return True, "✔ %d test toplandı (%s)" % (n_, d.name)
    if ad in ("settings.gradle", "settings.gradle.kts"):
        if not gradle():
            return None, "«android» paketi kurulu değil"
        gw = d.parent / ("gradlew.bat" if WIN else "gradlew")
        y = _sade(d.parent, "android", ".gradle", "build")
        dn = any(y.glob("*/src/test/**/*Test.kt")) or any(y.glob("*/src/test/**/*Test.java"))      # uygulamanın kendi birim denemeleri
        for x in list(y.glob("*/src/test/**/*Test.kt")) + list(y.glob("*/src/test/**/*Test.java")):      # 2.9.3 (iş 201): «OturumTest» Oturum sınıfını hiç çalıştırmıyordu; sekiz deneme geçti, sınıf yanlış çalışıyordu
            sn_ = x.stem[:-4]
            if any(y.glob("*/src/main/**/%s.*" % sn_)) and not re.search(r"\b%s\s*[.(]" % re.escape(sn_), re.sub(r"(?s)/\*.*?\*/|//[^\n]*", "", x.read_text("utf-8", "replace"))):
                return False, "✘ %s, %s sınıfını hiç çalıştırmıyor (yalnız adı geçiyor). Denemede %s nesnesi kurulup baştan sona yürütülmeli; dış bağlantıları sahte arayüzle ver." % (x.name, sn_, sn_)
        for x in y.glob("*/build/test-results/**/*.xml"):
            x.unlink()
        kd, o = kos([gradle() if not gw.is_file() else gw] + (["testDebugUnitTest"] if dn else []) + ["assembleDebug", "--no-daemon", "-q", "-Pandroid.overridePathCheck=true"], cwd=y, sure=2400, env=android_ortam())
        a = sorted(y.glob("**/outputs/apk/debug/*.apk"), key=lambda x: x.stat().st_mtime)
        n = sum(int(m) for x in y.glob("*/build/test-results/**/*.xml") for m in re.findall(r'<testsuite [^>]*?tests="(\d+)"', x.read_text("utf-8", "replace")))
        if kd == 0 and dn and not n:
            return False, "✘ Birim denemesi dosyası var ama hiçbir deneme koşmadı (@Test eksik olabilir)."
        ac, ay = android_acilis(d.parent) if kd == 0 and a and ayar.duzenek("android_acilis") else (None, "")
        if ac is False:
            return False, ay
        return (True, "✔ Android uygulaması derlendi: %s (%.1f MB)%s%s" % (a[-1].name, a[-1].stat().st_size / 1e6, (" · %d birim denemesi geçti" % n if n else " (birim denemesi yok)") + ay, " " + _geri(d.parent, a[-1:]) if y != d.parent else "")) if kd == 0 and a else (False, "✘ Android derlemesi olmadı:\n" + "\n".join(re.findall(r"(?m)^(?:e: |.*error:|.*FAILED|\* What went wrong).*$", o)[:12] or [o[-600:]]))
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
    """MCP: studyo(islem, paket, dosya). islem: liste · calistir · denetle · android_iskelet · csharp_iskelet · csharp_yayinla · guvenlik"""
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
        if islem in ("csharp_iskelet", "csharp_yayinla"):
            if not dotnet():
                return "«csharp» paketi kurulu değil; kullanıcı Asıl bilgisayarda STUDYO-KUR.cmd ile kurar."
            if islem == "csharp_iskelet":
                k = yol(dosya or "program")
                ad = csharp_iskelet(k, str((ek or ["Program"])[0])[:40])
                b.degisiklik.append("yazıldı: %s" % k)
                return "Derlenen, testli pencereli Windows programı hazır: %s/%s.sln. Hesapları Hesap.cs'e, ekranı Program.cs'e yaz; her hesap için Testler/Test.cs'e Dene(…) ekle. Sonra studyo(islem=denetle, dosya=%s/%s.sln)." % (dosya or "program", ad, dosya or "program", ad)
            e = csharp_yayinla(yol(dosya), b.calisma / "yayin")
            b.degisiklik.append("yazıldı: %s" % e)
            return "Hazır: %s (%.0f MB). Başka Windows bilgisayarda da kurulumsuz açılır." % (e, e.stat().st_size / 1e6)
        if islem == "android_iskelet":
            ad = re.sub(r"[^\w çğıöşüÇĞİÖŞÜ-]", "", str((ek or ["Uygulamam"])[0]))[:40] or "Uygulamam"
            pk = "com.bilgin." + (re.sub(r"[^a-z0-9]", "", ad.lower().translate(str.maketrans("çğıöşü", "cgiosu"))) or "uygulama")
            android_iskelet(yol(dosya or "uygulama"), ad, pk)
            b.degisiklik.append("yazıldı: %s" % yol(dosya or "uygulama"))
            return "Derlenen boş Android projesi hazır: %s (paket %s). MainActivity.kt üstüne yazın, sonra studyo(islem=denetle, dosya=%s/settings.gradle)." % (dosya or "uygulama", pk, dosya or "uygulama")
        return "Bilinmeyen işlem. liste · calistir · denetle · guvenlik · android_iskelet · csharp_iskelet · csharp_yayinla"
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
            im = {True: "✔", False: "✘"}.get(g_)      # 2.8.4: karar yazının başındaki imden okunuyor; imsiz «False» teslimi durdurmuyordu
            print("DENENEMEDİ: " + o_ if im is None else o_ if o_.startswith(im) else im + " " + o_)
            sys.exit(0 if g_ else 1)
    except Hata as h_:
        print("✘", h_)
        sys.exit(1)
