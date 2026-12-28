"""2.5.7 (24.12.2026, iş 86): kapanmayan programı (sunucu) tek komutla dener: arkada açar, istekleri atar, çıktıyı söyler, KAPATIR.
  python -m bilgin_ekip.dene sunucu server.py "GET /" "POST /api/siparis {\\"ad\\":\\"Ahmet\\",\\"adet\\":5}" "GET /api/siparisler"
Ajan sunucuyu komut satırında açıkta başlatınca komut hiç dönmüyordu; iş 13 dakika boş bekledi. Kapı numarası programa ilk argüman olarak verilir;
program onu kullanmıyorsa kendi açtığı kapı bulunur."""
import json
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

KAPANMAZ = re.compile(r"serve_forever\s*\(|\bapp\.run\s*\(|uvicorn\.run\s*\(|\brun_forever\s*\(|\.listen\s*\(|web\.run_app\s*\(|\bmainloop\s*\(|serve\s*\(\s*app")


def _bos_kapi():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _acik(k):
    with socket.socket() as s:
        s.settimeout(.4)
        return s.connect_ex(("127.0.0.1", k)) == 0


def sunucu(dosya, istekler, sn=12):
    """Döner: (oldu, yazı)."""
    p = Path(dosya)
    if not p.is_file():
        return False, "«%s» yok." % dosya
    kod = p.read_text(encoding="utf-8", errors="replace")
    kapi, once = _bos_kapi(), {int(x) for x in re.findall(r"\b([1-9]\d{3,4})\b", kod) if 1024 < int(x) < 65536}
    once = {k for k in once if not _acik(k)}
    komut = ([sys.executable, "-u"] if p.suffix == ".py" else ["node"] if p.suffix in (".js", ".mjs") else []) + [str(p), str(kapi)]
    c, l, oldu = tempfile.TemporaryFile(), [], True
    import os
    s = subprocess.Popen(komut, cwd=str(p.parent) or None, stdin=subprocess.DEVNULL, stdout=c, stderr=subprocess.STDOUT, env=dict(os.environ, PORT=str(kapi), PYTHONIOENCODING="utf-8"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def yazdi():
        c.seek(0)
        return c.read().decode("utf-8", "replace").strip()[-1200:]
    try:
        son, k = time.time() + sn, None
        while time.time() < son and s.poll() is None and k is None:
            k = next((x for x in [kapi] + sorted(once) if _acik(x)), None)
            time.sleep(.15)
        if k is None:
            return False, ("Program hemen kapandı (çıkış %s)." % s.returncode if s.poll() is not None else "%d saniyede kapı açmadı." % sn) + "\nProgramın yazdığı:\n" + (yazdi() or "(hiçbir şey)")
        l.append("Açıldı: http://127.0.0.1:%d%s" % (k, "" if k == kapi else " (programa verilen %d numarası kullanılmadı)" % kapi))
        for i in istekler or ["GET /"]:
            m = re.match(r"\s*(?:(GET|POST|PUT|PATCH|DELETE)\s+)?(\S+)\s*(.*)$", i, re.S | re.I)
            y, yol, g = (m[1] or "GET").upper(), m[2] if m[2].startswith("/") else "/" + m[2], m[3].strip()
            t = "application/json"
            if g:
                try:
                    json.loads(g)
                except ValueError:
                    t = "application/x-www-form-urlencoded"
            try:
                with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d%s" % (k, yol), data=g.encode() if g else b"" if y in ("POST", "PUT") else None, method=y, headers={"Content-Type": t} if g else {}), timeout=10) as r:
                    kd, v, tur = r.status, r.read(200_000), r.headers.get("Content-Type") or ""
            except urllib.error.HTTPError as h:
                kd, v, tur = h.code, h.read(20_000), h.headers.get("Content-Type") or ""
            except (OSError, urllib.error.URLError) as h:
                kd, v, tur, oldu = 0, str(h).encode(), "", False
            oldu = oldu and 0 < kd < 500
            l.append("%s %s → %s (%d bayt, %s)\n%s" % (y, yol, kd or "CEVAP YOK", len(v), tur, v.decode("utf-8", "replace").strip()[:700]))
        if yazdi():
            l.append("Programın yazdığı:\n" + yazdi()[-500:])
        return oldu, "\n".join(l) + "\nProgram kapatıldı."
    finally:
        s.kill()
        s.wait(10)
        c.close()


if __name__ == "__main__":
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) >= 3 and sys.argv[1] == "sunucu":
        o, m = sunucu(sys.argv[2], sys.argv[3:])
        print(m)
        sys.exit(0 if o else 1)
    print('python -m bilgin_ekip.dene sunucu server.py "GET /" "POST /api/x {\\"ad\\":\\"Ahmet\\"}"')
    sys.exit(2)
