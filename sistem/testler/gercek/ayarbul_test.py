import json, os, sys, tempfile
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="ayarbul_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
LS = "/tmp/lcpb/llama_cpp_python-0.3.16/vendor/llama.cpp/build/bin/llama-server"
(KOK / "ayar.json").write_text(json.dumps({"model": {"sunucu": LS, "dosya": "/home/claude/modeller/Qwen3-1.7B-Q4_K_M.gguf", "ad": "q",
    "adres": "http://127.0.0.1:8096", "baglam": 16384, "bayraklar": ["--jinja", "-np", "1", "-t", "2"], "baslatma_sn": 120}}), encoding="utf-8")
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import model as M, ayar
M.OLCUM_ISTEMI = "Merhaba de."; M.OKUMA_TEKRAR = 60
r = M.ayar_bul()
print(json.dumps({"ok": r["ok"], "secilen": r.get("secilen", {}).get("ad")}, ensure_ascii=False))
print("ayar.json olcum:", json.dumps(ayar.oku().get("olcum", {}).get("secilen"), ensure_ascii=False), ayar.oku()["model"]["ek_bayraklar"])
