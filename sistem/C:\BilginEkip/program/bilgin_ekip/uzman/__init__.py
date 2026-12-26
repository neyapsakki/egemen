"""2.2 — Uzman araçları: becerilerin kullandığı hazır, denenmiş kod parçaları ve KESİN denetçiler.

Ajan bunları komutla çağırır (python -m bilgin_ekip.uzman.<ad> …) ya da «denetle» aracıyla; motor da «bitti» kararında AYNI denetçileri
kullanır. Her denetim ayrı süreçte koşar: denetçi takılırsa / çökerse iş bozulmaz."""
import os
import re
import subprocess
import sys
from pathlib import Path

from .. import ayar, surec

MODUL = {**{u: "excel" for u in (".xlsx", ".xlsm")}, **{u: "html" for u in (".html", ".htm")},
         **{u: "ucboyut" for u in (".stl", ".3mf", ".glb", ".gltf", ".obj", ".ply", ".off")},
         **{u: "betik" for u in (".sh", ".bash", ".ps1", ".cmd", ".bat", ".service", ".timer", ".json")}}
MODUL[".pdf"] = "pdfd"      # 2.7: ajan sorunca denetler; teslimde kontrol.py zaten bakar
MODUL.update({u: "studyo" for u in (".ino", ".cir", ".sp", ".kicad_sch", ".kicad_pcb", ".step", ".stp", ".c", ".cpp", ".cc", ".sln", ".slnx")})      # 2.4: üretim stüdyosu kapıları
OZEL_AD = {"kanit.json": "alinti", "project.godot": "studyo", "platformio.ini": "studyo", "settings.gradle": "studyo", "settings.gradle.kts": "studyo"}
AD = {"pdfd": "PDF denetimi", "studyo": "Stüdyo denetimi", "sinema": "Sahne denetimi", "excel": "Excel derin denetim", "html": "Tarayıcıda deneme", "ucboyut": "3 boyut denetimi", "betik": "Betik denetimi", "alinti": "Kaynak alıntısı denetimi"}
BAYRAK = {"excel": "derin_excel", "html": "html_denemesi"}


def _modul(p):
    if Path(p).suffix.lower() in (".html", ".htm"):      # 2.7: sinema sahnesinin kendi denetçisi var (hareket, kadraj, yinelenebilirlik)
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                if "/* sinema:cekirdek */" in f.read(900):
                    return "sinema"
        except OSError:
            pass
    return OZEL_AD.get(Path(p).name.lower()) or MODUL.get(Path(p).suffix.lower())


def denetle(p, sure=300, ek=()):
    """(geçti | None (denenemedi), modül adı, çıktı). Denetçisi olmayan tür: (None, "", "")."""
    m = _modul(p)
    if not m:
        return None, "", ""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    env["PYTHONPATH"] = os.pathsep.join([str(Path(__file__).resolve().parents[2])] + [x for x in env.get("PYTHONPATH", "").split(os.pathsep) if x])
    try:
        # 2.9.21 (iş 234): subprocess.run «iş bırakıldı»yı görmüyordu; iş bırakıldıktan sonra denetim 41 dakika daha sürdü, güncelleme ve sıra bekledi
        _, o_, h_ = surec.kos([sys.executable, "-W", "ignore", "-m", "bilgin_ekip.uzman." + m, "denetle", str(p), *ek], sure=2500 if m == "studyo" else sure,
                              env=env, bayrak=0x08000000 if os.name == "nt" else 0)
    except subprocess.TimeoutExpired:
        return None, m, "iş bırakıldı" if surec.birakildi() else "denetim %d saniyede bitmedi" % (2500 if m == "studyo" else sure)
    y = o_.decode("utf-8", "replace").strip()
    if y.startswith("✔"):
        return True, m, y
    if y.startswith("✘"):
        return False, m, y
    return None, m, y or h_.decode("utf-8", "replace").strip()[-300:]


PROJE = {".kt": ("settings.gradle", "settings.gradle.kts"), ".java": ("settings.gradle", "settings.gradle.kts"), ".gradle": ("settings.gradle", "settings.gradle.kts"), ".xml": ("settings.gradle", "settings.gradle.kts"),
         ".cpp": ("platformio.ini",), ".h": ("platformio.ini",)}


def projeli(dosyalar):
    """2.9.28 (iş 236, 238: başka işten kopyalanan Android projesinde iki deneme kalmışken «hazır» denildi): içinde bir dosya değişen projenin KENDİSİ de denetlenir.
    Kopyalanan proje dosyası değişmediği için listede yoktu; derleme ve denemeler hiç koşmuyordu."""
    l, var = list(dosyalar), {str(p) for p in dosyalar}
    for p in dosyalar:
        for ad in PROJE.get(Path(p).suffix.lower(), ()):
            k = next((u / ad for u in list(Path(p).parents)[:12] if (u / ad).is_file()), None)
            if k and str(k) not in var:
                var.add(str(k))
                l.insert(0, str(k))
    return l


def kontroller(dosyalar, en_cok=12):
    """motor.kapi için: [(ad, geçti, kanıt)] — denenemeyen «kaldı» sayılmaz, kanıtta açıkça yazar."""
    l, html_n = [], 0
    for p in projeli(dosyalar):
        if len(l) >= en_cok:
            break
        m = _modul(p)
        if not m or not Path(p).is_file() or (m in BAYRAK and not ayar.duzenek(BAYRAK[m])):
            continue
        if re.search(r"[\\/](node_modules|\.git|\.venv|venv|__pycache__|dist-packages|site-packages|coverage|htmlcov|\.gradle|\.kotlin)[\\/]|[\\/]build[\\/](reports|intermediates|tmp|kotlin|generated|test-results|outputs[\\/]logs)[\\/]", str(p)):
            continue
        if m == "pdfd":
            continue      # kontrol.py aynı denetimi yapıyor
        if m == "html":
            from . import html
            html_n += 1
            if html_n > 4 or not html.program_mu(p):
                continue
        if m == "betik" and Path(p).stat().st_size > 2_000_000:
            continue
        ok, m, y = denetle(p)
        satir = [x.lstrip("-·✘ ").strip() for x in y.splitlines()[1:] if x.strip()] if ok is not None else [y]
        if ok is False and not satir:      # 2.8.6 (iş 180): tek satırlık ret yazısı kayboluyor, ajana «✘ … sorun yok» deniyordu
            satir = [y.lstrip("-·✘ ").strip()]
        if ok is None:
            if y:
                l.append(("%s «%s»" % (AD[m], Path(p).name), True, "denenemedi: " + " ".join(y.split())[:300]))
            continue
        if ok and m == "betik":
            continue      # sorunsuz küçük dosyalar raporu şişirmesin
        l.append(("%s «%s»" % (AD[m], Path(p).name), ok, "; ".join(satir)[:1500] or "sorun yok"))
    return l
