"""2.9.17 — ekran kartının sağlığı: rastgele «CUDA illegal memory access», boş (siyah) video, yarıda kapanan motor neden oluyor? Yalnız OKUR, hiçbir ayar değiştirmez.

Üç kaynağa bakılır: nvidia-smi (saat hızları, sıcaklık, güç), Windows olay günlüğü (nvlddmkm: sürücü hatası kayıtları) ve hız aşırtma programı çalışıyor mu.
Sonuç `gunluk/kart.json`; «ekran kartım sağlıklı mı» sorusuna ve sabah raporuna buradan cevap verilir."""
import json
import logging
import re
import subprocess
import time

from . import ayar

log = logging.getLogger("ekip.kart")
ALAN = ["name", "driver_version", "temperature.gpu", "temperature.memory", "clocks.gr", "clocks.mem", "clocks.max.gr", "clocks.max.mem", "power.draw", "power.limit", "power.default_limit", "pstate"]
OLAGAN_BELLEK = {"4090": 10501, "4080": 11201, "4070": 10501, "3090": 9751, "3080": 9501, "5090": 14001}      # nvidia-smi'nin gösterdiği olağan bellek hızı (MHz)
ASIRTMA = ("MSIAfterburner", "PrecisionX_x64", "GPUTweakIII", "FireStorm", "iCX", "AORUS", "GCC", "TrixxPersistent", "ThunderMaster")
_PS = ("$o=@{}; $o.olay=@(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='nvlddmkm';StartTime=(Get-Date).AddDays(-7)} -MaxEvents 200 -ErrorAction SilentlyContinue | "
       "ForEach-Object { @{t=$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'); id=$_.Id; m=(($_.Properties | Select-Object -Skip 1 -First 2 | ForEach-Object { [string]$_.Value }) -join ' ')} }); "
       "$o.tdr=@(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Display';Id=4101;StartTime=(Get-Date).AddDays(-7)} -MaxEvents 50 -ErrorAction SilentlyContinue).Count; "
       "$o.program=@(Get-Process -ErrorAction SilentlyContinue | Where-Object { @(%s) -contains $_.ProcessName } | Select-Object -ExpandProperty ProcessName -Unique); $o | ConvertTo-Json -Depth 4 -Compress" % ",".join("'%s'" % x for x in ASIRTMA))


def _sayi(x):
    m = re.search(r"-?\d+(?:\.\d+)?", str(x or ""))
    return float(m[0]) if m else None


def oku():
    """nvidia-smi + Windows günlüğü. Döner: sözlük (ölçülemeyen alan None)."""
    import os
    import shutil
    exe = shutil.which("nvidia-smi") or (r"C:\Windows\System32\nvidia-smi.exe" if ayar.WINDOWS else None)
    pencere = 0x08000000 if ayar.WINDOWS else 0
    d = {"tarih": time.strftime("%Y-%m-%d %H:%M:%S"), "olay": [], "tdr": 0, "program": []}
    if exe and os.path.exists(exe):
        try:
            c = subprocess.run([exe, "--query-gpu=" + ",".join(ALAN), "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=15, creationflags=pencere)
            v = [x.strip() for x in c.stdout.strip().splitlines()[0].split(",")]
            d.update({a: (x if a in ("name", "driver_version", "pstate") else _sayi(x)) for a, x in zip(ALAN, v)})
        except Exception:      # noqa: BLE001
            log.warning("nvidia-smi", exc_info=True)
    if ayar.WINDOWS:
        try:
            c = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + _PS], capture_output=True, timeout=60, creationflags=pencere)
            j = json.loads(c.stdout.decode("utf-8", "replace").strip() or "{}")
            d.update({k: j[k] for k in ("olay", "tdr", "program") if j.get(k) is not None})
        except Exception:      # noqa: BLE001
            log.warning("olay günlüğü", exc_info=True)
    return d


def yorumla(d):
    """Ölçülenden sade söz. Yalnız kanıtı olan söylenir; döner: (sorun var mı, [cümle])."""
    l, sorun = [], False
    olagan = next((v for k, v in OLAGAN_BELLEK.items() if k in str(d.get("name"))), None)
    bellek = max([x for x in (d.get("clocks.max.mem"), d.get("clocks.mem")) if x] or [0])
    if olagan and bellek > olagan * 1.005:
        sorun = True
        l.append("Ekran kartının belleği hızlandırılmış: %.0f MHz (olağanı %d). Rastgele hesap hatalarının en sık nedeni budur; ayarı yalnız sen değiştirebilirsin, ben dokunmam." % (bellek, olagan))
    g, v = d.get("power.limit"), d.get("power.default_limit")
    if g and v and g > v * 1.01:
        l.append("Kartın güç sınırı yükseltilmiş: %.0f W (olağanı %.0f)." % (g, v))
    if d.get("program"):
        l.append("Hız aşırtma programı açık: %s." % ", ".join(map(str, d["program"] if isinstance(d["program"], list) else [d["program"]])))
    t = d.get("temperature.gpu")
    if t and t >= 84:
        sorun = True
        l.append("Kart çok sıcak: %.0f °C." % t)
    ol = [x for x in d.get("olay") or [] if isinstance(x, dict)]
    if ol:
        sorun = True
        l.append("Windows son 7 günde ekran kartı sürücüsünden %d hata kaydı tutmuş; sonuncusu %s." % (len(ol), max(str(x.get("t")) for x in ol)))
    if d.get("tdr"):
        sorun = True
        l.append("Ekran sürücüsü son 7 günde %d kez durup yeniden başlamış." % int(d["tdr"]))
    if d.get("driver_version"):
        l.append("Sürücü sürümü: %s." % d["driver_version"])
    if not sorun and d.get("name"):
        l.insert(0, "Ekran kartında hız aşırtma, aşırı ısınma ya da Windows'a yazılmış sürücü hatası görünmüyor.")
    return sorun, l


def bak():
    """Ölçer, yorumlar, gunluk/kart.json'a yazar."""
    d = oku()
    d["sorun"], d["soz"] = yorumla(d)
    try:
        ayar.GUNLUK.mkdir(parents=True, exist_ok=True)
        (ayar.GUNLUK / "kart.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass
    log.info("ekran kartı: %s", " ".join(d["soz"])[:600])
    return d


_SORU = re.compile(r"(?i)^\s*(?:ekran\s+kart(?:ım|ı|ımda|ında)?|gpu)\b.{0,60}?\b(?:sağlıklı|sorun\w*|nasıl|durumu?|hata\w*|bozuk|sağlam)\b[^\n]{0,40}$")


def soru_mu(m):
    return len(str(m or "")) <= 120 and bool(_SORU.match(str(m or "")))
