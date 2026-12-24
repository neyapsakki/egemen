"""2.5.9 GERÇEK Windows'ta: menüdeki programlar, hemen açma, zaten açık olanı öne alma, komut dosyasını bir kez çalıştırma."""
import os, subprocess, sys, tempfile, time
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="elikolu ")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
P = str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"); sys.path.insert(0, P)
from bilgin_ekip import masa as M, guvenlik as G
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, "" if k else str(e)[:700], flush=True)
t = time.time(); l = M.magaza(); d("menüdeki programlar (%d, %.1f sn)" % (len(l), time.time() - t), len(l) >= 5, l); print("SNC", l[:60])
print("SNC açık:", M.pencereler())
for m in ("Bilgisayarımda Hesap Makinesi'ni aç, açık kalsın.", "not defterini aç", "Paint'i aç"):
    t = time.time(); r = M.hemen(m); d("%s (%.1f sn) → %s" % (m, time.time() - t, r), r and r[0], M.pencereler())
once = set(M.pencereler()[1]); ad = next((n for n, i in l if n.lower() in ("control panel", "task manager", "character map")), None)
if ad:
    t = time.time(); r = M.hemen("%s programını aç" % ad); d("menüden: %s (%.1f sn) → %s" % (ad, time.time() - t, r), r and r[0], M.pencereler())
    t = time.time(); r = M.hemen("%s programını aç" % ad); print("SNC ikinci kez (%.1f sn) → %s" % (time.time() - t, r), M.pencereler())
g = M.one_getir(next(iter(M.pencereler()[1]), "")); print("SNC öne getirme:", g, M.pencereler())
d("olmayan / belirsiz istek açılmaz", M.hemen("bilgisayarımın ekranını aç") is None and M.hemen("youtube'u aç") is None)
k = KOK / "komut deneme"; k.mkdir(); f = k / "MERHABA.cmd"
f.write_bytes("@echo off\r\nchcp 65001 >nul\r\ncd /d \"%~dp0\"\r\necho Merhaba, şöför ğüç.\r\necho Kod: EKMEK-4817\r\necho calisti >> calisti.txt\r\npause\r\n".encode("utf-8"))
c = lambda *a: subprocess.run([sys.executable, "-m", "bilgin_ekip.masa", *a], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONPATH=P, PYTHONIOENCODING="utf-8"))
t = time.time(); r = c("calistir", str(f)); d("komut dosyası (%.1f sn; pause takmaz)" % (time.time() - t), r.returncode == 0 and "EKMEK-4817" in r.stdout and "şöför ğüç" in r.stdout and (k / "calisti.txt").read_text().count("calisti") == 1, (r.stdout, r.stderr))
is_ = KOK / "isler/1"; is_.mkdir(parents=True); G.calisti_sifirla(str(is_)); Y = lambda x: G.arac_yasagi("bash", {"command": x}, str(is_))
d("bakmak serbest, bir kez serbest, ikincisi durur", not Y("Test-Path '%s'" % f) and not Y("cmd /c '\"%s\"' 2>&1" % f) and Y("Start-Process -FilePath '%s' -Wait" % f) and Y('cd "%s"; .\\MERHABA.cmd' % k))
subprocess.run(["taskkill", "/IM", "notepad.exe", "/F"], capture_output=True)
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
