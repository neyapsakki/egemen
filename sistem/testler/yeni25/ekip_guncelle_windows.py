"""2.5.9 GERÇEK Windows'ta uçtan uca: telefondan gelen «güncelle» isteği → indirme, özet denetimi, ayrı görevde kurulum, eski sürüme dönüş. C:\\BilginEkip taklidi + sahte GitHub."""
import hashlib, http.server, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
R = Path(__file__).resolve().parents[2]; K = Path(r"C:\BilginEkip"); G = Path(r"C:\sahte\gh\sistem"); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, "" if k else str(e)[-2500:], flush=True)
ps = lambda k: subprocess.run(["powershell", "-NoProfile", "-Command", k], capture_output=True, text=True, encoding="utf-8", errors="replace")
SUR = lambda: re.search(r'(?m)^SURUM = "(.+)"', (K / "program/bilgin_ekip/__init__.py").read_text("utf-8"))[1]
yk = lambda *a: "__pycache__"
K.mkdir(); shutil.copytree(R / "bilgin-ekip", K, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")); subprocess.run([sys.executable, "-m", "venv", str(K / "venv")], check=True); PY = str(K / "venv/Scripts/python.exe")
t = time.time(); subprocess.run([PY, "-m", "pip", "install", "-q", "-r", str(R / "bilgin-ekip/program/gereksinimler.txt")]); print("SNC paketler %.0f sn" % (time.time() - t)); (K / "ayar.json").write_text("{}")
env = dict(os.environ, BILGIN_EKIP_KOK=str(K), PYTHONPATH=str(K / "program"), PYTHONUTF8="1"); r = subprocess.run([PY, "-m", "bilgin_ekip", "anayasa"], capture_output=True, text=True, encoding="utf-8", env=env); print("SNC anayasa:", r.returncode, r.stdout[-700:].replace("\n", " | "))
ANAYASA_VAR = r.returncode == 0
# sahte GitHub
for a in ("bilgin-ekip", "depo", "kurulum"): shutil.copytree(R / a, G / a, ignore=shutil.ignore_patterns("__pycache__"))
def surum(v):
    p = G / "bilgin-ekip/program/bilgin_ekip/__init__.py"; p.write_text(re.sub(r'(?m)^SURUM = ".+"', 'SURUM = "%s"' % v, p.read_text("utf-8")), "utf-8", newline="\n")
if not ANAYASA_VAR:      # bu makinede OpenCode, model vb. yok: denetimin kendisi değil, güncelleme yolu sınanıyor
    p = G / "bilgin-ekip/program/bilgin_ekip/__main__.py"; p.write_text("import sys\nif sys.argv[1:2] == ['anayasa']: print('ANAYASA 9/9'); sys.exit(0)\n" + p.read_text("utf-8").replace("from __future__", "# from __future__"), "utf-8", newline="\n")
p = G / "kurulum/egemen-kur.ps1"; b = p.read_bytes(); assert b.count(b"\r\n$hata = $false\r\n") == 1      # büyük indirmeler (resim, stüdyo, model) bu denemenin konusu değil
p.write_bytes(b.replace(b"\r\n$hata = $false\r\n", b"\r\nfunction EkipEksikler {}\r\nfunction EkipYardimcilar {}\r\nfunction ResimKur {}\r\nfunction StudyoKur {}\r\n$hata = $false\r\n"))
yay = lambda: subprocess.run([sys.executable, str(G / "kurulum/surum_yap.py"), "x"], check=True, capture_output=True)
SHA, IST = ["a" * 40], []
class B(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        IST.append(s.path)
        if s.path == "/commits/main": b = SHA[0].encode()
        else:
            p = Path(r"C:\sahte\gh") / s.path[42:]
            if not p.is_file(): s.send_response(404); s.end_headers(); return
            b = p.read_bytes()
        s.send_response(200); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 5899), B).serve_forever, daemon=True).start()
r = ps(r"""$e=New-ScheduledTaskAction -Execute 'cmd.exe' -Argument '/c "C:\BilginEkip\program\calis.cmd"' -WorkingDirectory 'C:\BilginEkip\program';$k=New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType S4U -RunLevel Highest;Register-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\' -Action $e -Principal $k -Force|Out-Null;Start-ScheduledTask -TaskName 'BilginEkip' -TaskPath '\Bilgin\';'tamam'""")
d("Ekip görevi kuruldu", "tamam" in r.stdout, r.stderr); ESK = SUR()
env.update(BILGIN_DENEME="1", BILGIN_GUNCELLE_API="http://127.0.0.1:5899")
def iste(v, sn=900, mesgul="False"):
    """Ekip'in içindeki gibi: istek gelir, süreç beklerken kurulum ayrı görevde koşar."""
    k = "import json,time,sys\nfrom bilgin_ekip import guncelle as G\nn=[0]\ndef m(): n[0]+=1; return %s\nprint('basladi',G.iste({'surum':%r},m))\nwhile G.suruyor(): time.sleep(1)\nprint(json.dumps(G.durum(),ensure_ascii=False))" % (mesgul, v)
    t = time.time(); r = subprocess.run([PY, "-c", k], capture_output=True, text=True, encoding="utf-8", env=env, timeout=sn, cwd=str(K)); return r.stdout, r.stderr[-1500:], time.time() - t
gunluk = lambda: (K / "gunluk/kurulum-2.2.txt").read_text("utf-8", "replace")[-2500:] if (K / "gunluk/kurulum-2.2.txt").is_file() else "günlük yok"
yay(); o = iste(ESK); d("aynı sürüm kurulmaz", "basladi False" in o[0] and "zaten güncel" in o[0], o); o = iste("1.0"); d("eski sürüm kurulmaz", "basladi False" in o[0], o); o = iste("9.0.1; calc"); d("sürüm gibi olmayan istek reddedilir", "basladi False" in o[0], o)
surum("9.0.1"); yay(); o = iste("9.0.3"); d("yayımlanandan başkası kurulmaz", "başka bir sürüm" in o[0] and SUR() == ESK, o)
(G / "bilgin-ekip/program/bilgin_ekip/__init__.py").open("ab").write(b"\n# bozuldu\n"); o = iste("9.0.1"); d("özeti tutmayan dosya: hiçbir şey değişmedi", "aynı değil" in o[0] and SUR() == ESK and not (K / "guncelle/is.json").exists(), o); yay()
IST.clear(); o = iste("9.0.1", mesgul="n[0] < 4"); print("SNC", o[0][-600:].replace("\n", " | "), o[1][-300:]); d("telefondan güncellendi: %s → 9.0.1 (%.0f sn)" % (ESK, o[2]), SUR() == "9.0.1", (o, gunluk())); d("yalnız değişen dosyalar indi (%d)" % len(IST), 0 < len(IST) < 12, IST[:30])
s = json.loads((K / "guncelle/SONUC.json").read_text("utf-8-sig")) if (K / "guncelle/SONUC.json").is_file() else {}; d("sonuç yazıldı", s.get("tamam") is True and s.get("hedef") == "9.0.1", s)
r = subprocess.run([PY, "-c", "import json;from bilgin_ekip import guncelle as G;print(json.dumps(G.durum()))"], capture_output=True, text=True, env=env, cwd=str(K)); d("yeni sürüm açılınca telefona «kuruldu» der", '"tamam": true' in r.stdout, (r.stdout, r.stderr[-500:]))
for _ in range(60):
    g = ps(r"(Get-ScheduledTask -TaskPath '\Bilgin\' | % { $_.TaskName + '=' + $_.State }) -join ','").stdout.strip()
    if "BilginEkipGuncelle" not in g: break
    time.sleep(5)
d("Ekip yeniden çalışıyor, güncelleme görevi kendini sildi: " + g, "BilginEkip=Running" in g and "Guncelle" not in g, (g, gunluk())); d("eski sürüm yedekte", any(K.glob("program-yedek-*")))
SHA[0] = "b" * 40; surum("9.0.2"); (G / "bilgin-ekip/program/bilgin_ekip/motor.py").write_text("raise SystemExit('bozuk')\n"); yay(); o = iste("9.0.2"); print("SNC", o[0][-600:].replace("\n", " | ")); d("bozuk sürüm kurulmaz, eskisi çalışır, nedeni söylenir (%.0f sn)" % o[2], SUR() == "9.0.1" and '"tamam": false' in o[0] and "denemeden geçmedi" in o[0], (o, gunluk()))
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
