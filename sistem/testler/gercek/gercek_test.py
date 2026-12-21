"""Gerçek llama-server (llama.cpp, CPU) + Qwen3-1.7B ile ekip akışı: araç çağırma biçimi, düşünme aç/kapa, sunucu yönetimi."""
import json, os, sys, time, tempfile
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="gercek_"))
os.environ["BILGIN_EKIP_KOK"] = str(KOK)
LS = "/tmp/lcpb/llama_cpp_python-0.3.16/vendor/llama.cpp/build/bin/llama-server"
(KOK / "ayar.json").write_text(json.dumps({"model": {"sunucu": LS, "dosya": "/home/claude/modeller/Qwen3-1.7B-Q4_K_M.gguf", "ad": "Qwen3-1.7B",
    "adres": "http://127.0.0.1:8095", "baglam": 16384, "bayraklar": ["--jinja", "-np", "1", "-t", "2"], "baslatma_sn": 300},
    "izinli_klasorler": [str(KOK / "isler")], "adim_siniri": 10, "denetim_turu": 1, "danisman": {"kip": "kapali"}, "dusunme": {"kod": "off", "yonetici": "off", "denetci": "off"}}), encoding="utf-8")
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ayar, model as M, llm, isci
from bilgin_ekip.ajan import Ekip
from bilgin_ekip.araclar import Baglam, tanimlar
isci.gunluk_kur()
s = M.Sunucu(); t0 = time.time()
print("sunucu açıldı:", s.baslat("ana"), "%.0f sn" % (time.time() - t0))
m = llm.Model()
# 1) düşünmesiz tek araç çağrısı biçimi
c = m.sohbet([{"role": "user", "content": "deneme.txt dosyasına 'selam' yaz."}], araclar=tanimlar(["dosya_yaz"]), dusunme="off", en_cok=400)
print("araç çağrısı:", c.araclar, "| düşünce uzunluğu:", len(c.dusunce), "| %.1f sn" % c.sure)
# 2) düşünmeli JSON
c = m.sohbet([{"role": "user", "content": 'Yalnız şu JSON\'u doldur: {"sonuc": <2+3>}'}], dusunme="high", en_cok=1500, json_kip=True)
print("json:", llm.json_cikar(c.icerik), "| düşünce var:", bool(c.dusunce), "| %.1f sn" % c.sure)
# 3) tam akış
b = Baglam("g1", KOK / "isler" / "g1", olay=lambda x, t="adim": print("  " + x[:150]) or False, onay_islevi=lambda s_, a="": None)
r = Ekip(m).calistir({"id": "g1", "metin": "Çalışma klasöründe topla.py dosyası yaz: 2 ile 3'ü toplayıp sonucu yazdırsın. Sonra python3 ile çalıştır.", "tur": "kod"}, b)
print("\nDURUM:", r["durum"]); print(r["sonuc"][:600])
print("dosya:", (KOK / "isler" / "g1" / "topla.py").read_text()[:200] if (KOK / "isler" / "g1" / "topla.py").exists() else "YOK")
s.durdur(); print("sunucu kapandı:", not s.calisiyor_mu())
