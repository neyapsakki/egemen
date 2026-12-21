"""olc.py duman testi: sahte OpenCode (yeni kol) + sahte model (eski kol), 2 görev × 2 tekrar; rapor ve kaldığı yerden devam."""
import json, os, sys, tempfile, threading
from pathlib import Path
T = Path(tempfile.mkdtemp(prefix="olc_")); os.environ["BILGIN_EKIP_KOK"] = str(T)
(T / "ayar.json").write_text(json.dumps({"model": {"ad": "sahte", "adres": "http://127.0.0.1:8099", "baglam": 16384}, "kod": {"opencode": "/home/claude/testler/motor/sahte_opencode.py"},
                                          "izinli_klasorler": [str(T)], "adim_siniri": 8}))
os.environ.update(SAHTE_SENARYO="basit", SAHTE_KAYIT=str(T / "k.jsonl"))
sys.path.insert(0, "/home/claude/ekip/program"); sys.path.insert(0, "/home/claude/testler/ekip")
import sahte_model
from http.server import ThreadingHTTPServer
srv = ThreadingHTTPServer(("127.0.0.1", 8099), sahte_model.H); threading.Thread(target=srv.serve_forever, daemon=True).start()
from bilgin_ekip import model as MD, olc, motor as M
class S:
    hangisi = "ana"; son_hata = ""
    def hazirla(self, h): return True
    def baslat(self, h): return True
MD.Sunucu = S
M.FREN.update(hizli_sn=30, dusun_sn=30, is_sn=120, duzeltme=1, dusunme_deneme=1)
r = olc.calistir(["dosya-duzenle", "json-gunluk"], 2)
s = json.loads((T / "olcum" / "sonuclar.json").read_text())
print("koşu sayısı:", len(s), "| kollar:", sorted({x["kol"] for x in s}))
rap = list((T / "olcum").glob("OLCUM-RAPORU_*.md"))
print("rapor:", bool(rap)); print(rap[0].read_text()[:1500] if rap else "")
r2 = olc.calistir(["dosya-duzenle", "json-gunluk"], 2)      # devam: yeni koşu yapılmamalı
print("devamda yeni koşu yok:", len(json.loads((T / "olcum" / "sonuclar.json").read_text())) == len(s))
srv.shutdown()
ok = len(s) == 8 and rap and sorted({x["kol"] for x in s}) == ["eski", "yeni"]
print("SONUÇ:", "HATASIZ" if ok else "HATA")
