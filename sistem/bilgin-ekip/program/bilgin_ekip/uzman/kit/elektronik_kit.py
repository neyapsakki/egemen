"""Elektronik kolaylıkları: devreyi ngspice ile gerçekten benzetir, ölçülen değerleri sayı olarak verir."""
import os
import re
import subprocess
import tempfile


def benzet(devre, sure=120):
    """devre: ngspice netlist'i (ilk satır başlık). Döner: {ölçüm adı: değer}. Hata varsa ValueError."""
    e = os.environ.get("NGSPICE") or "ngspice"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        p = os.path.join(t, "d.cir")
        open(p, "w", encoding="utf-8").write(devre)
        r = subprocess.run([e, "-b", p], capture_output=True, timeout=sure, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == "nt" else 0)
    o = (r.stdout + b"\n" + r.stderr).decode("utf-8", "replace")
    h = [x for x in re.findall(r"(?im)^.*(?:error|failed|singular matrix).*$", o) if not re.search(r"(?i)no error", x)]
    if h:
        raise ValueError("ngspice: " + " | ".join(h[:4]))
    return {k.lower(): float(v) for k, v in re.findall(r"(?m)^\s*([A-Za-z_][\w()#.]*)\s*=\s*([-+]?\d[\d.]*(?:[eE][-+]?\d+)?)", o)}


def yakin(olculen, beklenen, yuzde=5):
    return abs(olculen - beklenen) <= abs(beklenen) * yuzde / 100
