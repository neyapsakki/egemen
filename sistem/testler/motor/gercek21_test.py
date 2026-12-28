"""2.1 — GERÇEK OpenCode 1.19.3 + gerçek yerel model (Qwen3-1.7B, CPU) + gerçek araç sunucusu (MCP, profil) uçtan uca."""
import json, os, sys, tempfile, time
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="g21_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
LS = "/tmp/lcpb/llama_cpp_python-0.3.16/vendor/llama.cpp/build/bin/llama-server"
(T / "ayar.json").write_text(json.dumps({"model": {"sunucu": LS, "dosya": "/home/claude/modeller/Qwen3-1.7B-Q4_K_M.gguf", "ad": "qwen3",
    "adres": "http://127.0.0.1:8097", "baglam": 16384, "bayraklar": ["--jinja", "-np", "1", "-t", "2"], "bayrak_surum": "2.1", "baslatma_sn": 180}}))
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, kodcu, platform_kur as P, araclar as A, model as MD, motor as M, dis_akil
from bilgin_ekip import denetci as D
from bilgin_ekip.llm import Model
ayar.klasorleri_hazirla()
dis_akil.otomatik_danis = lambda *a, **k: None
ok = hata = 0
def d(ad, k, ek=""):
    global ok, hata
    if k: ok += 1; print("✔", ad, flush=True)
    else: hata += 1; print("✘", ad, str(ek)[:1500], flush=True)
exe = P.opencode_kur()
d("OpenCode 1.19.3 kuruldu (imza doğrulandı) ve çalışıyor", "1.19.3" in exe and kodcu.yol() == exe, exe)
s = MD.Sunucu(); d("model açıldı", s.baslat("ana"), s.son_hata)
m = Model()
for sv in ("off", "low"):
    c = m.sohbet([{"role": "user", "content": "2+2 kaçtır? Yalnız sayı."}], dusunme=sv, en_cok=600, sure=600)
    d("gerçek sunucu: «%s» gövdesi hatasız" % sv, "4" in (c.icerik + c.dusunce), (c.icerik, c.notlar))
M.FREN.update(hizli_sn=900, duzeltme_sn=900, temiz_sn=900, is_sn=2400, duzeltme=1, dusunme_deneme=1)
ol = []
b = A.Baglam("g1", T / "isler" / "g1", olay=lambda x, t="adim": print("  " + x[:170], flush=True) or ol.append(x) or False)
t = time.time()
r = M.Motor(s, m).calistir({"id": "g1", "metin": "Create a file named topla.py in the working folder with a Python function topla(a, b) "
                                                "that returns a + b, and at the bottom print(topla(2, 3)). Then run it.", "tur": "kod"}, b)
print("SÜRE %.0f sn · durum %s" % (time.time() - t, r["durum"]), flush=True)
print(json.dumps({k: r["motor"].get(k) for k in ("kademe", "kanit", "maddeler", "vekil", "profil", "durma_nedeni")}, ensure_ascii=False, indent=1)[:3000])
f = b.calisma / "topla.py"
d("gerçek: dosya yazıldı", f.is_file(), r["sonuc"][-800:])
d("gerçek: vekil üzerinden istek gitti, ayar (#33743) hatası yok", r["motor"]["vekil"]["istek"] > 0 and r["motor"]["vekil"]["ayar_hatasi"] == 0, r["motor"]["vekil"])
d("gerçek: sonuç sınıfı geçerli ve kanıt alanı dolu", r["durum"] in ("dogrulandi", "teslim", "dogrulanamadi", "danisma") and r["motor"]["kanit"] in ("kesin", "destek", "yok"), r["durum"])
d("gerçek: kabul listesi çıkarıldı", len(r["motor"]["maddeler"]) >= 1, r["motor"]["maddeler"])
if f.is_file():
    import subprocess
    o = subprocess.run([sys.executable, str(f)], capture_output=True, text=True, timeout=30)
    d("gerçek: program 5 yazdırıyor", "5" in o.stdout, (o.stdout, o.stderr[-300:]))
# gerçek model ile denetçi (JSON + alıntı denetimi)
mad = [{"no": "M1", "metin": "Raporda toplam 1250 TL yazıyor"}]
cikti = "### rapor.md (yeni)\n```\n# Haftalık rapor\nToplam: 1250 TL\n```"
t = time.time()
x = D.incele("Haftalık rapor yaz; toplam 1250 TL olsun.", mad, cikti, cikti, m)
print("denetçi %.0f sn: %s" % (time.time() - t, json.dumps(x, ensure_ascii=False)[:600]))
d("gerçek denetçi: 2 örnek oy verdi, karar üretildi", x["oy_veren"] == 2 and x["maddeler"]["M1"]["karar"] in ("karsilandi", "karsilanmadi", "belirsiz"), x)
s.durdur()
print("\nSONUÇ:", "HATASIZ" if not hata else "HATA %d" % hata, "(%d ✔)" % ok)
