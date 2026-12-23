"""Kabuk betiklerini ÇALIŞTIRMADAN sözdizimi denetler (.sh / .ps1 / .cmd / .json / .service).

  python -m bilgin_ekip.uzman.betik denetle dosya.sh"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PENCERESIZ = 0x08000000 if os.name == "nt" else 0


def bash():
    """Git ile gelen bash (Windows'taki System32\\bash.exe WSL'i açar; o olmaz)."""
    if os.name != "nt":
        return shutil.which("bash")
    g = shutil.which("git")
    for k in ([Path(g).resolve().parents[1], Path(g).resolve().parents[2]] if g else []) + [Path(r"C:\Program Files\Git")]:
        for y in ("bin/bash.exe", "usr/bin/bash.exe"):
            if (k / y).is_file():
                return str(k / y)
    return None


def _kos(k, **a):
    return subprocess.run(k, capture_output=True, timeout=40, creationflags=PENCERESIZ, **a)


def sh(p):
    v = Path(p).read_bytes()
    s = []
    if b"\r\n" in v:
        s.append("satır sonları Windows biçiminde (CRLF); Linux'ta «bad interpreter: ^M» hatası verir, LF ile kaydedilmeli")
    if v[:3] == b"\xef\xbb\xbf":
        s.append("dosyanın başında BOM var; ilk satır (#!) çalışmaz")
    ilk = v.lstrip(b"\xef\xbb\xbf").split(b"\n", 1)[0].strip()
    if not ilk.startswith(b"#!"):
        s.append("ilk satırda #! yok (ör. #!/usr/bin/env bash)")
    b = bash()
    if b and re.search(rb"(bash|/sh|\bsh|dash|ash)\b", ilk or b"sh"):
        r = _kos([b, "-n", "-s"], input=v.replace(b"\r\n", b"\n"))
        if r.returncode:
            s.append("sözdizimi: " + re.sub(r"(?m)^.*?bash(\.exe)?: ", "", r.stderr.decode("utf-8", "replace")).strip()[:400])
    return s


def ps1(p):
    ps = shutil.which("pwsh") or shutil.which("powershell")
    if not ps:
        return None      # denenemedi
    k = ("$h=$null;$t=$null;[void][System.Management.Automation.Language.Parser]::ParseFile($env:BILGIN_BETIK,[ref]$t,[ref]$h);"
         "$h|Select-Object -First 5|ForEach-Object{'satır '+$_.Extent.StartLineNumber+': '+$_.Message}")
    r = _kos([ps, "-NoProfile", "-NonInteractive", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8;" + k], env=dict(os.environ, BILGIN_BETIK=str(Path(p).resolve())))
    s = [x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip()]
    v = Path(p).read_bytes()
    if v[:3] != b"\xef\xbb\xbf" and any(c > 127 for c in v):
        s.append("Türkçe harf var ama BOM yok; Windows PowerShell 5.1 harfleri bozar (UTF-8 BOM ile kaydedilmeli)")
    return s


def cmd(p):
    v = Path(p).read_bytes()
    s = []
    if v[:3] == b"\xef\xbb\xbf":
        s.append("dosyanın başında BOM var; ilk komut «tanınmıyor» der")
    if b"\n" in v and v.count(b"\n") != v.count(b"\r\n") and re.search(rb"(?im)^\s*(goto|call\s+:|:\w)", v):
        s.append("satır sonları LF; cmd.exe goto / :etiket komutlarında satır atlar, CRLF ile kaydedilmeli")
    if any(c > 127 for c in v) and b"chcp 65001" not in v:
        s.append("Türkçe harf var ama «chcp 65001 >nul» yok; ekranda bozuk görünür")
    return s


def unite(p):
    y = Path(p).read_text(encoding="utf-8", errors="replace")
    s = []
    bolum = re.findall(r"(?m)^\[(\w+)\]", y)
    u = Path(p).suffix.lower()
    if u == ".service" and "Service" not in bolum:
        s.append("[Service] bölümü yok")
    if u == ".service" and not re.search(r"(?m)^Exec(Start|Stop)=", y):
        s.append("ExecStart yok")
    for m in re.finditer(r"(?m)^ExecStart=[-@:+!]*(\S+)", y):
        if not m.group(1).startswith("/"):
            s.append("ExecStart tam yol istemeli (/usr/bin/…): %s" % m.group(1))
    if u == ".timer" and not re.search(r"(?m)^On\w+=", y):
        s.append(".timer içinde OnCalendar / OnBootSec yok")
    return s


def js(p):
    if Path(p).name.lower().startswith(("tsconfig", "jsconfig", "settings", "launch")):      # yorum içerebilen türler
        return []
    try:
        json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except ValueError as e:
        return ["geçerli JSON değil: %s" % str(e)[:160]]
    return []


TUR = {".sh": sh, ".bash": sh, ".ps1": ps1, ".cmd": cmd, ".bat": cmd, ".service": unite, ".timer": unite, ".json": js}


def denetle(p):
    f = TUR.get(Path(p).suffix.lower())
    return f(p) if f else []


def main(a):
    if len(a) != 2 or a[0] != "denetle":
        print(__doc__)
        return 2
    s = denetle(a[1])
    if s is None:
        print("— DENENEMEDİ (PowerShell yok)")
        return 0
    print("\n".join("✘ " + x for x in s) or "✔ SORUN YOK")
    return 1 if s else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
