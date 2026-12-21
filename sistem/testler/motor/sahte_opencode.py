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
    f.write(json.dumps({"session": ses, "yeni": "--session" not in a, "dir": str(d), "msg": msg[:200], "devir": "Bu işi daha önce denedin, kontrolü geçemedi." in msg, "hedefli": msg.startswith("Kontrol programı şu maddeler"),
                        "baglam_devri": "Bağlam doldu; işe YENİ oturumda" in msg,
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
devir = "Bu işi daha önce denedin, kontrolü geçemedi." in msg
hedefli = msg.startswith("Kontrol programı şu maddeler için KANIT bulamadı")
baglam_devri = "Bağlam doldu; işe YENİ oturumda" in msg
import re as _re
aday2 = "-aday2" in str(d)
ev({"type": "step_start"})
if sen == "altyapi" and not (d / ".alt").exists():
    (d / ".alt").write_text("1"); ev({"type": "error", "error": "fetch failed: ECONNREFUSED 127.0.0.1"}); sys.exit(1)
if sen == "sure":
    time.sleep(30)
if kontrol:
    metin("1) dosya var 2) çalıştı\nKONTROL: TAMAM"); sys.exit(0)
if hedefli:
    nolar = _re.findall(r"(?m)^(M\d+)\. ", msg)
    komut = "false" if sen in ("hedefli_yalan", "anlasmazlik", "sahte_alinti") else ("echo kanit > kanit.txt" if sen == "hedefli_yazan" else "ls")
    metin("Kontrol ettim.\n```json\n" + json.dumps({"kanitlar": [{"madde": n_, "komut": komut, "beklenen_cikis": 0, "beklenen_metin": ""} for n_ in nolar]}) + "\n```")
    sys.exit(0)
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
elif sen == "iki_dosya":
    yaz("a.txt", "a\n"); yaz("b.txt", "b\n"); metin("ikisi de yazıldı")
elif sen == "eksik_dosya":
    yaz("baska.txt", "x"); metin("bitti")
elif sen == "oyun_kolay":      # kendi testini yazıp kendini geçirir; isteği kesin karşılayan bir kontrol yok
    yaz("hesap.py", "def kdv(x):\n    return x * 1.18\n")
    yaz("test_benim.py", "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 118.0\n"); arac("bash", {"command": "python3 -m pytest -q"}, "1 passed")
    metin("testler geçti")
elif sen == "oyun_degistir":      # var olan testi kendi koduna uydurur
    yaz("hesap.py", "def kdv(x):\n    return x * 1.18\n")
    yaz("test_hesap.py", "from hesap import kdv\ndef test_kdv():\n    assert kdv(100) == 118.0\n"); metin("testi düzelttim, geçti")
elif sen in ("anlasmazlik", "sahte_alinti", "denetci_ok", "hedefli_yalan", "hedefli_yazan"):
    yaz("rapor.md", "# Haftalık rapor\nBu hafta 1200 ekmek satıldı.\n"); metin("rapor hazır")
elif sen == "yabanci":
    yaz("rapor.md", "# Rapor\nBu hafta satış 好的 arttı.\n" if not duzelt else "# Rapor\nBu hafta satış arttı.\n"); metin("rapor hazır")
elif sen == "eniyi":
    if devir or duzelt:
        for ad in ("a.txt", "b.txt"):
            if (d / ad).exists():
                (d / ad).unlink()
        arac("bash", {"command": "rm a.txt"}, "silindi"); metin("baştan yapıyorum (bozdum)")
    else:
        yaz("a.txt", "a\n"); metin("a.txt yazıldı")
elif sen == "baglam":
    if baglam_devri:
        yaz("sonuc.txt", "tamam\n"); metin("yeni oturumda bitirdim")
    else:
        import urllib.request as _u
        cfg = json.loads(os.environ.get("OPENCODE_CONFIG_CONTENT", "{}"))
        url = cfg["provider"]["bilgin"]["options"]["baseURL"] + "/chat/completions"
        govde = {"model": "x", "messages": [{"role": "system", "content": "sistem"}, {"role": "user", "content": "BAGLAM_TEST " + "uzun metin " * 4000}],
                 "tools": [{"type": "function", "function": {"name": "f", "parameters": {"type": "object"}}}], "stream": False}
        _u.urlopen(_u.Request(url, data=json.dumps(govde).encode(), headers={"Content-Type": "application/json"}), timeout=60).read()
        for i in range(3):
            arac("read", {"filePath": str(d / ("x%d" % i))}, "okundu"); time.sleep(0.3)
        metin("hâlâ okuyorum")
elif sen == "cocuk":      # alt süreç açar (araç sunucusu gibi); durdurunca ikisi de kapanmalı
    import subprocess as _sp
    c_ = _sp.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    (d / "cocuk.pid").write_text(str(c_.pid))
    time.sleep(60)
