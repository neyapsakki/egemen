#!/usr/bin/env python3
"""Sahte OpenCode: `opencode run --format json ... [--session S] -- mesaj` gibi davranır; senaryoyu SAHTE_SENARYO belirler."""
import json, os, sys, time, pathlib
a = sys.argv[1:]
msg = a[a.index("--") + 1] if "--" in a else ""
d = pathlib.Path(a[a.index("--dir") + 1]) if "--dir" in a else pathlib.Path.cwd()
ses = a[a.index("--session") + 1] if "--session" in a else "ses_%d" % int(time.time() * 1000 % 1e9)
sen = os.environ.get("SAHTE_SENARYO", "basit")
kayit = pathlib.Path(os.environ["SAHTE_KAYIT"])
with kayit.open("a") as f:
    f.write(json.dumps({"session": ses, "yeni": "--session" not in a, "dir": str(d), "msg": msg[:200], "devir": "ÖNEMLİ: Bu işi daha önce hızlı kipte denedin" in msg,
                        "mcp": "bilgin" in (json.loads(os.environ.get("OPENCODE_CONFIG_CONTENT", "{}")).get("mcp") or {}),
                        "disari": json.loads(os.environ.get("OPENCODE_CONFIG_CONTENT", "{}")).get("permission", {}).get("external_directory")}) + "\n")
n = [0]
def ev(o):
    o.setdefault("sessionID", ses); print(json.dumps(o), flush=True)
def arac(tool, inp, out="ok", status="completed"):
    n[0] += 1
    ev({"type": "tool_use", "part": {"type": "tool", "id": "p%d_%s" % (n[0], time.time()), "tool": tool, "state": {"status": status, "input": inp, "output": out}}})
def yaz(ad, icerik):
    (d / ad).write_text(icerik); arac("write", {"filePath": str(d / ad)})
def metin(t):
    ev({"type": "text", "part": {"type": "text", "text": t}})
kontrol = msg.startswith("Şimdi bitirmeden önce ZORUNLU kontrol")
duzelt = msg.startswith("Kontrol şu sorunları buldu")
devir = "ÖNEMLİ: Bu işi daha önce hızlı kipte denedin" in msg
aday2 = "-aday2" in str(d)
ev({"type": "step_start"})
if sen == "altyapi" and not (d / ".alt").exists():
    (d / ".alt").write_text("1"); ev({"type": "error", "error": "fetch failed: ECONNREFUSED 127.0.0.1"}); sys.exit(1)
if sen == "sure":
    time.sleep(30)
if kontrol:
    metin("1) dosya var 2) çalıştı\nKONTROL: TAMAM"); sys.exit(0)
if sen in ("basit", "altyapi"):
    yaz("topla.py", "def topla(a, b):\n    return a + b\nprint(topla(2, 3))\n"); arac("bash", {"command": "python3 topla.py"}, "5")
    metin("topla.py yazıldı ve çalıştı: 5")
elif sen == "duzeltme":
    if duzelt:
        yaz("hesap.py", "def kdv(x):\n    return round(x * 1.20, 2)\n"); metin("düzeltildi")
    else:
        yaz("hesap.py", "def kdv(x):\n    return x * 1.18\n")
        yaz("test_hesap.py", "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 120.0\n"); metin("bitti")
elif sen == "dongu":
    if devir:
        yaz("sonuc.txt", "tamam\n"); metin("düşünerek çözdüm")
    else:
        for _ in range(6):
            arac("bash", {"command": "dir"}, "aynı çıktı")
        metin("bitmedi")
elif sen == "dusunme":
    if devir:
        yaz("hesap.py", "def kdv(x):\n    return round(x * 1.20, 2)\n"); metin("derin düşünce ile düzeltildi")
    else:
        if not (d / "test_hesap.py").exists():
            yaz("test_hesap.py", "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 120.0\n")
        yaz("hesap.py", "def kdv(x):\n    return x * 1.18\n"); metin("bitti (yanlış)")
elif sen == "ayni_hata":
    for i in range(4):
        arac("bash", {"command": "python3 x%d.py" % i}, "Traceback (most recent call last):\nNameError: name 'y' is not defined", "error")
    metin("olmadı")
elif sen == "kritik":
    if aday2:
        yaz("hesap.py", "def kdv(x):\n    return round(x * 1.20, 2)\n"); metin("ikinci aday")
    else:
        yaz("hesap.py", "def kdv(x):\n    return x * 1.18\n"); metin("birinci aday")
elif sen == "bozuk":
    if duzelt:
        yaz("topla.py", "def topla(a, b):\n    return a + b\nprint(topla(2, 3))\n"); metin("parantez düzeltildi")
    else:
        yaz("topla.py", "def topla(a, b):\n    return a + b\nprint(topla(2, 3)\n"); metin("çalıştırdım, çıktı 5 (yalan)")
elif sen == "eksik_dosya":
    yaz("baska.txt", "x"); metin("bitti")
