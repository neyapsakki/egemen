"""Motor + GERÇEK OpenCode + gerçek yerel model (Qwen3-1.7B, CPU). Ayrıca Bilgin MCP araçlarının OpenCode'a göründüğü sınanır."""
import json, os, sys, tempfile, time, subprocess
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="motorg_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
LS = "/tmp/lcpb/llama_cpp_python-0.3.16/vendor/llama.cpp/build/bin/llama-server"
(T / "ayar.json").write_text(json.dumps({"model": {"sunucu": LS, "dosya": "/home/claude/modeller/Qwen3-1.7B-Q4_K_M.gguf", "ad": "qwen3",
    "adres": "http://127.0.0.1:8097", "baglam": 16384, "bayraklar": ["--jinja", "-np", "1", "-t", "2"], "baslatma_sn": 120}}))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, kodcu, platform_kur as P, araclar as A, model as MD, motor as M, dis_akil
from bilgin_ekip.llm import Model
ayar.klasorleri_hazirla()
dis_akil.otomatik_danis = lambda *a, **k: None
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad)
    else: hata += 1; print("✘", ad, str(ek)[:1200])
P.opencode_kur()
d("OpenCode kurulu", bool(kodcu.yol()))
s = MD.Sunucu(); print("model:", s.baslat("ana"))
M.FREN.update(hizli_sn=600, dusun_sn=600, is_sn=1500, duzeltme=1, dusunme_deneme=1)
ol = []
b = A.Baglam("g1", T / "isler" / "g1", olay=lambda m, t="adim": print("  " + m[:160]) or ol.append(m) or False)
t = time.time()
r = M.Motor(s, Model()).calistir({"id": "g1", "metin": "Create a file named topla.py in the working folder with a Python function topla(a, b) "
                                                       "that returns a + b, and at the bottom print(topla(2, 3)). Then run it.", "tur": "kod"}, b)
print("SÜRE %.0f sn" % (time.time() - t)); print(r["sonuc"][:1500]); print(r["motor"])
f = b.calisma / "topla.py"
d("gerçek: dosya yazıldı", f.is_file(), r["sonuc"])
if f.is_file():
    c = subprocess.run([sys.executable, str(f)], capture_output=True, text=True)
    calisiyor = c.stdout.strip().endswith("5")
    print("kod çalışıyor mu:", calisiyor, (c.stdout + c.stderr)[-300:])
    d("gerçek: yalan 'bitti' yok (kod çalışmıyorsa doğrulandı denmez)", calisiyor or r["durum"] != "dogrulandi", (r["durum"], c.stderr))
d("gerçek: kontrol turu yapıldı", any("Zorunlu kontrol" in x for x in ol), ol)
d("gerçek: kapı/inceleme sonucu bildirildi", any("inceleme" in x.lower() or "Test kapısı" in x for x in ol), ol)
d("gerçek: motor kaydı", r["motor"]["kademe"] >= 1 and r["motor"]["deneme"] >= 2, r["motor"])
lg = (T / "gunluk").glob("*.log")
# MCP: OpenCode, bilgin sunucusunu başlatıp araçları listeleyebiliyor mu?
cfg = kodcu.yapilandirma(mcp=M.mcp_tarifi("g1", b.calisma))
e = kodcu.ortam(mcp=M.mcp_tarifi("g1", b.calisma))
x = subprocess.run([kodcu.yol(), "mcp", "list"], cwd=str(b.calisma), env=e, capture_output=True, text=True, timeout=120)
print(x.stdout[-1500:], x.stderr[-800:])
d("MCP: bilgin sunucusu bağlandı", "bilgin" in x.stdout and ("connected" in x.stdout.lower() or "✓" in x.stdout), x.stdout + x.stderr)
s.durdur()
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
