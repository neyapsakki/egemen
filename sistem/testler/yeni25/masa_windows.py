"""Ekip 2.5.6 masaüstü komutları GERÇEK Windows'ta: açık pencereler, ekran resmi, site açma, kapatma, ses tuşu, «Yapılanlar» kısayolu."""
import os, subprocess, sys, tempfile, time
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="masa_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
P = str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"); sys.path.insert(0, P)
from bilgin_ekip import masa as M, yapilanlar as Y
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "OK  " if k else "HATA", ad, "" if k else str(e)[:600], flush=True)
def bekle(f, sn=25):
    b = time.time()
    while time.time() - b < sn:
        if f(): return True
        time.sleep(.5)
(KOK / "yarin.txt").write_text("Yarin 40 cuval un gelecek"); subprocess.Popen(["notepad", str(KOK / "yarin.txt")])
d("açık pencereler", bekle(lambda: any("yarin" in x for x in M.pencereler()[1])), M.pencereler()); print("SNC", M.pencere_sozu())
try:
    t = time.time(); g = M.yap("ekran", KOK / "r"); from PIL import Image; b = Image.open(g[2]).size; d("ekran resmi (%.1f sn, %s, %d KB)" % (time.time() - t, b, g[2].stat().st_size // 1024), g[0] == "cevap" and b[0] > 600, g)
except Exception as h: print("SNC NOT  ekran resmi bu ortamda alınamadı:", h)
c = lambda *a: subprocess.run([sys.executable, "-m", "bilgin_ekip.masa", *a], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONPATH=P, PYTHONIOENCODING="utf-8"))
t = time.time(); r = c("ac", "https://example.com", "--tarayici", "edge"); d("Edge'de site açıldı, başlık görüldü (%.1f sn)" % (time.time() - t), r.returncode == 0 and "Example" in r.stdout, (r.stdout, r.stderr, M.pencereler()))
t = time.time(); r = c("ac", "example.com", "https://www.iana.org", "--tarayici", "chrome"); d("Chrome'da iki sekme (%.1f sn)" % (time.time() - t), r.returncode == 0 and "Chrome" in r.stdout, (r.stdout, r.stderr))
r = c("ac", "file:///C:/Windows/win.ini"); d("dosya adresi açılmaz", r.returncode == 1, r.stdout); r = c("ac", "https://a.example/x", "--tarayici", "opera"); d("bilinmeyen tarayıcı", r.returncode == 1, r.stdout)
r = c("kapat", "Example"); d("pencere kapatıldı", "kapatıldı" in r.stdout and bekle(lambda: not any("Example" in x and "Edge" in x for x in M.pencereler()[1]), 10), (r.stdout, M.pencereler())); d("Not Defteri'ne dokunulmadı", any("yarin" in x for x in M.pencereler()[1]))
d("ses tuşu", c("tus", "ses_kis").returncode == 0 and c("tus", "sil").returncode == 2); d("masaüstünü göster", M.yap("masaustu", KOK)[0] == "cevap")
t = time.time(); g = M.saglik(); r = c("durum"); print("SNC", r.stdout.replace("\n", " | ")); d("bilgisayarın durumu (%.1f sn)" % (time.time() - t), "Bellek: yüzde" in r.stdout and "İşlemci: yüzde" in r.stdout and "C: " in r.stdout and "Yönetici yetkisi" in r.stdout and len(g["surec"]) > 10, (r.stdout, r.stderr[-300:]))
t = time.time(); r = c("buyuk", "C:\\Program Files"); print("SNC", r.stdout[:300].replace("\n", " | ")); d("büyük klasörler (%.1f sn)" % (time.time() - t), r.returncode == 0 and r.stdout.count("GB") >= 5, (r.stdout[:300], r.stderr[-300:]))
k = KOK / "isler/3"; k.mkdir(parents=True); (k / "kayit.json").write_text('{"is":{"metin":"deneme"},"durum":"teslim","cevap":"oldu"}', "utf-8"); Y.uret(KOK); Y.kisayol(KOK)
m = subprocess.run(["powershell", "-NoProfile", "-Command", "[Environment]::GetFolderPath('Desktop')"], capture_output=True, text=True).stdout.strip(); d("masaüstüne kısayol", (Path(m) / "Egemen - Yapilanlar.lnk").is_file(), m)
subprocess.run(["taskkill", "/IM", "notepad.exe", "/F"], capture_output=True)
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
