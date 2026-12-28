"""2.9.2 nöbetçi: biten komutun arkada kalanı işi bekletmez; çalışan komuta dokunulmaz; rapor yazılır."""
import os, subprocess, sys, tempfile, threading, time
from pathlib import Path
os.environ["BILGIN_EKIP_KOK"] = tempfile.mkdtemp(); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import nobet, ayar, araclar, isnesnesi, motor
hata = 0
def d(ad, ok, ek=""):
    global hata; hata += not ok; print("SNC", "✔" if ok else "✘", ad, "" if ok else ek)
W = os.name == "nt"; PY = sys.executable
class V: acik, son, son_arac = 0, 0, ("bash", 600)
class B:
    def __init__(s): s.l = []
    def olay(s, m, t="adim"): s.l.append(m)
# sahte ajan: kabuk açar, kabuk arkada uyuyan bir program bırakıp biter; ajan borunun kapanmasını bekler
def ajan(kabuk_uyur, artik):
    ic = "import subprocess,sys,time;print('derlendi',flush=True);%stime.sleep(%s)" % ("subprocess.Popen([sys.executable,'-c','import time;time.sleep(90)']);" if artik else "", kabuk_uyur)
    p = Path(tempfile.mkdtemp()) / "k.py"; p.write_text(ic)
    kom = ["cmd", "/c", PY, str(p)] if W else ["sh", "-c", '"%s" "%s"; true' % (PY, p)]
    dis = "import subprocess;p=subprocess.Popen(%r,stdout=subprocess.PIPE);print(p.stdout.read().decode(),flush=True)" % kom
    return isnesnesi.baslat([PY, "-c", dis], stdout=subprocess.PIPE)
nobet.BEKLE = 2
v, b = V(), B(); v.son = time.time(); t = time.time(); p = ajan(1, True)
threading.Thread(target=nobet.boru_bekcisi, args=(b, p, v), daemon=True).start()
o = p.communicate(timeout=60)[0]; g = time.time() - t
d("artık kapatıldı, ajan %.0f sn'de sürdü (90 değil)" % g, b"derlendi" in o and g < 25, str(g)); d("işe yazıldı", any("çıktıyı tutuyordu" in x for x in b.l), str(b.l)); d("rapora yazıldı", "çıktıyı tutuyordu" in (ayar.GUNLUK / "nobet.md").read_text("utf-8"))
v, b = V(), B(); v.son = time.time(); t = time.time(); p = ajan(14, True)
threading.Thread(target=nobet.boru_bekcisi, args=(b, p, v), daemon=True).start()
p.communicate(timeout=80); g = time.time() - t
d("süren komut kesilmedi (%.0f sn)" % g, 13 <= g < 40, str(g))
v, b = V(), B(); v.acik = 1; v.son = 0; p = ajan(1, True); time.sleep(12); d("model konuşurken dokunulmaz", not b.l and p.poll() is None)
v.acik = 0; threading.Thread(target=nobet.boru_bekcisi, args=(b, p, v), daemon=True).start(); p.communicate(timeout=60); d("sonra çözüldü", bool(b.l))
class I: calisan, model_durum = 7, "hazır"
(ayar.ISLER / "7").mkdir(parents=True); (ayar.ISLER / "7/a.txt").write_text("x")
class T(threading.Event):
    def wait(s, n): return super().wait(.1)
s = T(); i = I(); nobet.SESSIZ = .3; threading.Thread(target=nobet.dongu, args=(i, s), daemon=True).start(); nobet.adim(7, "⌨ bash derle"); time.sleep(1.5); i.calisan = None; time.sleep(.5); s.set()
m = (ayar.GUNLUK / "nobet.md").read_text("utf-8")
for x in ("▶ iş 7 başladı", "ilerleme yok", "■ iş 7 bitti"): d("raporda: " + x, x in m, m[-500:])
d("uyarı bir kez", m.count("ilerleme yok") == 1, m); d("adım günlüğü", "bash derle" in (ayar.ISLER / "7.kilit/adimlar.txt").read_text("utf-8")); d("anlık durum", (ayar.GUNLUK / "nobet.json").is_file())
v, b = V(), B(); p = ajan(0, True); time.sleep(3); v.son = time.time() - 60      # kabuk nöbetçi bakamadan bitmiş
threading.Thread(target=nobet.boru_bekcisi, args=(b, p, v), daemon=True).start(); t = time.time(); p.communicate(timeout=60); d("sonradan bakınca da bulunur (%.0f sn)" % (time.time() - t), time.time() - t < 20)
# 2.9.47 (iş 286): arkada indiren / açan program «artık» değildir; bitene kadar dokunulmaz, bitince ajan sürer
_c = Path(tempfile.mkdtemp()); (_c / "i.py").write_text("import time\nt=time.time()\nf=open(%r,'wb')\nwhile time.time()-t<22:\n f.write(b'0'*300000);f.flush();time.sleep(.3)\nopen(%r,'w').write('bitti')" % (str(_c / "inen"), str(_c / "tamam")))
(_c / "k.py").write_text("import subprocess,sys;subprocess.Popen([sys.executable,%r]);print('basladi',flush=True)" % str(_c / "i.py"))
_km = ["cmd", "/c", PY, str(_c / "k.py")] if W else ["sh", "-c", '"%s" "%s"; true' % (PY, _c / "k.py")]
v, b = V(), B(); v.son = t = time.time(); p = isnesnesi.baslat([PY, "-c", "import subprocess;p=subprocess.Popen(%r,stdout=subprocess.PIPE);print(p.stdout.read().decode(),flush=True)" % _km], stdout=subprocess.PIPE)
threading.Thread(target=nobet.boru_bekcisi, args=(b, p, v), daemon=True).start(); p.communicate(timeout=90); g = time.time() - t
d("arkada indiren program yarıda kesilmedi (%.0f sn)" % g, (_c / "tamam").is_file() and 20 <= g < 40 and not any("kapatıldı" in x for x in b.l), str(b.l)); d("beklendiği bir kez yazıldı", sum("hâlâ çalışıyor" in x for x in b.l) == 1, str(b.l))
nobet.DURGUN = 6      # soru sorup bekleyen komut
def soran(cal):
    p_ = Path(tempfile.mkdtemp()) / "s.py"; p_.write_text("import time\nprint('basladi',flush=True)\nt=time.time()\nwhile time.time()-t<%d: %s" % ((25, "sum(range(90000))") if cal else (60, "time.sleep(1)")))
    return isnesnesi.baslat([PY, "-c", "import subprocess;p=subprocess.Popen(%r,stdout=subprocess.PIPE);print(p.stdout.read().decode(),flush=True)" % (["cmd", "/c", PY, str(p_)] if W else ["sh", "-c", '"%s" "%s"; true' % (PY, p_)])], stdout=subprocess.PIPE)
for cal in (False, True):
    v, b = V(), B(); v.son = t = time.time(); p = soran(cal); threading.Thread(target=nobet.boru_bekcisi, args=(b, p, v), daemon=True).start(); p.communicate(timeout=90); g = time.time() - t
    d("hesap yapan sessiz komut kesilmedi (%.0f sn)" % g if cal else "uyuyan komut kapatıldı (%.0f sn)" % g, (g > 23 and not b.l) if cal else (g < 25 and any("hiçbir şey yapmadan" in x for x in b.l)), str(b.l))
for x, y in (("is/egemen-yaz/build/reports/problems/problems-report.html", True), ("is/app/build/outputs/apk/debug/app-debug.apk", False), ("is/site/build/index.html", False), ("is/.gradle/x.txt", True)): d("derleme artığı: " + x, motor._atla(Path(x)) == y)
z = threading.Event(); nobet.basla(i, z); time.sleep(6); q = nobet.durum(); z.set(); d('teftiş açık', q['acik'] and q['cozulen'] >= 4 and 'Teftiş açık' in (ayar.GUNLUK / 'nobet.md').read_text('utf-8'), str(q))
kl_ = ayar.KOK / "studyo/gomulu/pio/.cache/downloads"; kl_.mkdir(parents=True); (kl_ / "t1").write_bytes(b"0" * 2_000_000); _d = {"bas": time.time() - 400, "son": time.time() - 400, "ne": "write main.cpp"}; _k = {}; nobet._bak("91", _k, _d); _i1 = _k["sessiz_sn"]
(kl_ / "t1").write_bytes(b"0" * 5_000_000); nobet._bak("91", _k, _d); d("büyüyen indirme ilerlemedir", _i1 >= 399 and _k["sessiz_sn"] < 40 and "iniyor: 5 MB" in _k["ne"], (_i1, _k)); _d["son"] -= 300; nobet._bak("91", _k, _d); d("duran indirme ilerleme sayılmaz", _k["sessiz_sn"] > 300, _k)
e = araclar.komut_ortami(); d("derleme hizmetleri kapalı", e["MSBUILDDISABLENODEREUSE"] == "1" and e["UseSharedCompilation"] == "false")
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
