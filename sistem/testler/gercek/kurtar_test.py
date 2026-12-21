import json, os, sys, tempfile, subprocess, time
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="kurtar_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
LS = "/tmp/lcpb/llama_cpp_python-0.3.16/vendor/llama.cpp/build/bin/llama-server"
(KOK / "ayar.json").write_text(json.dumps({"model": {"sunucu": LS, "dosya": "/home/claude/modeller/Qwen3-1.7B-Q4_K_M.gguf", "ad": "q",
    "adres": "http://127.0.0.1:8097", "baglam": 4096, "bayraklar": ["--jinja", "-np", "1", "-t", "2"], "baslatma_sn": 120}}), encoding="utf-8")
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import isci as IS
i = IS.Isci(depo=object(), model_yonet=True)
print("açıldı:", i.model_ac())
i.sunucu.surec.kill(); i.sunucu.surec.wait(); time.sleep(1)
print("öldürüldü, çalışıyor mu:", i.sunucu.calisiyor_mu())
t = time.time(); c = i.model.sohbet([{"role": "user", "content": "Sadece 'tamam' yaz."}], dusunme="off", en_cok=20)
print("kurtarıldı ve cevap verdi:", repr(c.icerik[:40]), "%.1f sn" % (time.time() - t))
i.sunucu.durdur()
