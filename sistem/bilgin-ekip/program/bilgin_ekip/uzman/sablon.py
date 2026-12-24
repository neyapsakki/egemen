"""2.8.6 — Godot'un «.exe» yapabilmesi için gereken dışa aktarma şablonu (1,3 GB). 24.12.2026 iş 179: ajan iş sırasında tek koldan indirmeye çalıştı, süresi yetmedi.
Arkadan, sekiz koldan, resmî SHA-512 özetiyle iner; Windows ve Linux şablonu Godot'un baktığı yere konur, gerisi silinir."""
import os
import shutil
import sys
import zipfile
from pathlib import Path

from . import canli, studyo

SURUM = studyo.GODOT
AD = "sablon/godot-%s.tpz" % SURUM
KUNYE = ("https://github.com/godotengine/godot/releases/download/%s/Godot_v%s_export_templates.tpz" % (SURUM, SURUM),
         "ca4d71c4d7b81dfc15d1a98baa07534aa95b03fdda78a0075b06672e1648d2e5f40980c9adc28d23e1b92e732ee7bf3461997aa804af74ec2fcd7a93ccb84079", 1281349702)
canli.DIGER[AD] = KUNYE
ISTENEN = ("windows_debug_x86_64.exe", "windows_release_x86_64.exe", "windows_debug_x86_64_console.exe", "windows_release_x86_64_console.exe", "linux_debug.x86_64", "linux_release.x86_64", "version.txt")


def yer():
    """Godot'un baktığı klasör: …/export_templates/4.7.2.stable (sürümde tire değil NOKTA)."""
    k = Path(os.environ.get("APPDATA") or Path.home() / "AppData/Roaming") / "Godot" if os.name == "nt" else Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "godot"
    return k / "export_templates" / SURUM.replace("-", ".")


def hazir():
    return all((yer() / x).is_file() for x in ISTENEN[:2])


def kur(yaz=print, dur=lambda: False):
    if hazir():
        yaz("✔ Godot dışa aktarma şablonu zaten kurulu: %s" % yer())
        return
    p = canli.KLASOR / AD
    if not canli._tamam(AD):
        canli.indir(AD, yaz, dur=dur)
    h = yer()
    h.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(p) as z:
        for n in z.namelist():
            ad = n.rsplit("/", 1)[-1]
            if ad in ISTENEN:
                with z.open(n) as a, open(h / (ad + ".yeni"), "wb") as b:
                    shutil.copyfileobj(a, b, 1 << 20)
                os.replace(h / (ad + ".yeni"), h / ad)
    if not hazir():
        raise studyo.Hata("Godot şablon paketinde Windows dosyaları bulunamadı")
    p.unlink(missing_ok=True)
    yaz("✔ Godot dışa aktarma şablonu kuruldu: %s" % h)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    kur()
