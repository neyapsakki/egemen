"""2.5.6 — «Yapılanlar»: ekibin yaptığı her şey tek sayfada (24.12.2026: «yaptığı şeyleri silme; bilgisayarıma girince ben de açıp bakayım, bunu yapmış, şunu yapmış»).

BilginEkip\\YAPILANLAR.html her iş bitince yenilenir; masaüstüne bir kez kısayol konur. Dosyalara dokunmaz, yalnız bağlantı verir."""
import html
import json
import os
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

DURUM = {"dogrulandi": ("Yapıldı, denendi", "iyi"), "teslim": ("Yapıldı", "iyi"), "cevap": ("Cevaplandı", "iyi"), "kabul": ("Yapıldı", "iyi"), "dogrulanamadi": ("Yapıldı, bir bakın", "bak"),
         "danisma": ("Tam olmadı", "kotu"), "basarisiz": ("Olmadı", "kotu"), "iptal": ("Durduruldu", "sus")}
GIZLE = re.compile(r"(?i)^(kayit\.json|kabul.*\.json|HEDEF_KILIDI\.json|bekleyen-sonuc.*|DANISMA\.md|.*\.(pyc|lock|tmp|log))$")
KLASOR_GIZLE = re.compile(r"(?i)(^|[\\/])(node_modules|__pycache__|\.git|obj|\.gradle|\.vs|build[\\/]intermediates|ekler)([\\/]|$)")
RESIM = (".png", ".jpg", ".jpeg", ".webp", ".gif")
ONCE = {".exe": 0, ".html": 1, ".htm": 1, ".cmd": 1, ".apk": 1, ".xlsx": 2, ".xlsm": 2, ".docx": 2, ".pdf": 2, ".pptx": 2, ".mp4": 2, ".wav": 2, ".mp3": 2, ".stl": 3, ".kicad_sch": 3}
CSS = """*{box-sizing:border-box}body{margin:0;background:#f5f6f8;color:#1b2430;font:16px/1.5 "Segoe UI",system-ui,sans-serif}main{max-width:900px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:24px;font-weight:600;margin:0}.alt{color:#5b6777;margin:2px 0 18px}#ara{width:100%;font:inherit;padding:10px 12px;border:1px solid #cdd4dd;border-radius:8px;background:#fff;margin-bottom:16px}
.is{background:#fff;border:1px solid #dde2e9;border-radius:10px;padding:16px;margin-bottom:12px}.is h2{font-size:17px;font-weight:600;margin:0 0 4px}.bil{font-size:14px;color:#5b6777}.iyi{color:#1c7a45}.bak{color:#9a6400}.kotu{color:#b3261e}.sus{color:#5b6777}
.is p{margin:8px 0;white-space:pre-line}.res{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.res img{max-height:190px;max-width:100%;border:1px solid #dde2e9;border-radius:6px}
.dos{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}.dos a{display:inline-block;padding:8px 12px;border:1px solid #b9c4d2;border-radius:8px;color:#0b4f9e;text-decoration:none;background:#fbfcfe}.dos a.ana{background:#0b4f9e;color:#fff;border-color:#0b4f9e}.not{font-size:14px;color:#5b6777;margin-top:6px}"""


def dosyalar(kl):
    l = []
    for p in kl.rglob("*"):
        g = str(p.relative_to(kl))
        if p.is_file() and not GIZLE.match(p.name) and not KLASOR_GIZLE.search(g):
            l.append(p)
        if len(l) > 400:
            break
    return sorted(l, key=lambda p: (ONCE.get(p.suffix.lower(), 9), len(p.parts), p.name))


def _is(kl, on):
    try:
        k = json.loads((kl / "kayit.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if k.get("durum") == "suruyor":
        return None
    bag = lambda p: on + urllib.parse.quote(str(p.relative_to(kl.parent.parent)).replace("\\", "/"))      # noqa: E731
    e, m = html.escape, re.sub(r"\s+", " ", str((k.get("is") or {}).get("metin") or "")).strip()
    ad, sinif = DURUM.get(k.get("durum"), (str(k.get("durum")), "sus"))
    d = dosyalar(kl)
    res = [p for p in d if p.suffix.lower() in RESIM and p.stat().st_size > 1500]
    cev = re.split(r"\n\n(\*\*Kayıtlı işlemler|— ⏱|🔎 Lütfen)", k.get("cevap") or "")[0].strip()
    if len(re.findall(r"(?m)^#{1,4} ", cev)) > 3:
        cev = ""
    tar = time.strftime("%d.%m.%Y %H:%M", time.localtime((kl / "kayit.json").stat().st_mtime))
    sunucu = next((p for p in d if p.name.lower() == "baslat.cmd"), None)
    oteki = [p for p in d if p not in res and p.suffix.lower() in ONCE][:8]
    s = ['<section class="is"><h2>%s</h2><div class="bil"><span class="%s">%s</span> · %s · iş %s · %d dk</div>' % (e(m[:160] + ("…" if len(m) > 160 else "")), sinif, e(ad), tar, e(kl.name), round((k.get("sure_sn") or 0) / 60))]
    if cev:
        s.append("<p>%s</p>" % e(cev[:500] + ("…" if len(cev) > 500 else "")))
    if res:
        s.append('<div class="res">%s</div>' % "".join('<a href="%s" target="_blank"><img loading="lazy" src="%s" alt="%s"></a>' % (bag(p), bag(p), e(p.name)) for p in res[:3]))
    s.append('<div class="dos">%s<a href="%s" target="_blank">Klasörü aç</a></div>' % ("".join('<a%s href="%s" target="_blank">%s</a>' % (' class="ana"' if not i and not sunucu else "", bag(p), e(p.name)) for i, p in enumerate(oteki) if p.suffix.lower() not in (".cmd", ".exe")), bag(kl) + "/"))
    calis = [p.name for p in oteki if p.suffix.lower() in (".cmd", ".exe")]
    if calis:
        s.append('<div class="not">Çalıştırmak için «Klasörü aç»a basın, sonra <b>%s</b> dosyasına çift tıklayın.</div>' % e((sunucu.name if sunucu else calis[0])))
    return "".join(s) + "</section>"


def uret(kok, hedef=None, on="", en_cok=300):
    """kok: BilginEkip klasörü. on: bağlantıların başı (sayfa başka yerdeyse «file:///E:/BilginEkip/»). Döner: yazılan iş sayısı."""
    kok = Path(kok)
    l = sorted((p for p in (kok / "isler").glob("*") if p.is_dir() and p.name.isdigit()), key=lambda p: -int(p.name))[:en_cok]
    g = [x for x in (_is(p, on) for p in l) if x]
    y = ('<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Yapılanlar</title><style>%s</style></head><body><main><h1>Yapılanlar</h1>'
         '<div class="alt">Egemen\'in bitirdiği %d iş, yeniden eskiye. Son yenilenme: %s</div><input id="ara" placeholder="Ara: linux, excel, devre…" aria-label="Ara">%s</main>'
         '<script>document.getElementById("ara").oninput=function(){var a=this.value.toLocaleLowerCase("tr");document.querySelectorAll(".is").forEach(function(e){e.hidden=e.textContent.toLocaleLowerCase("tr").indexOf(a)<0})}</script></body></html>') % (
        CSS, len(g), time.strftime("%d.%m.%Y %H:%M"), "".join(g) or "<p>Henüz biten iş yok.</p>")
    h = Path(hedef or kok / "YAPILANLAR.html")
    h.with_name(h.name + ".yeni").write_text(y, encoding="utf-8")
    os.replace(h.with_name(h.name + ".yeni"), h)
    return len(g)


def kisayol(kok):
    """Masaüstüne «Egemen - Yapılanlar» kısayolu (bir kez; kullanıcı silerse yeniden konmaz)."""
    isaret = Path(kok) / "gunluk" / "yapilanlar-kisayol.txt"
    if os.name != "nt" or isaret.exists():
        return
    k = ("$d=[Environment]::GetFolderPath('Desktop');$s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'Egemen - Yapilanlar.lnk'));"
         "$s.TargetPath='%s';$s.Description='Egemen in yaptigi isler';$s.Save()") % str(Path(kok) / "YAPILANLAR.html").replace("'", "''")
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", k], capture_output=True, timeout=60, creationflags=0x08000000)
    if r.returncode == 0:
        isaret.parent.mkdir(parents=True, exist_ok=True)
        isaret.write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    print(uret(a[0], *(a[1:3] if len(a) > 1 else [])), "iş yazıldı")
