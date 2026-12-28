"""2.9.6: OpenCode kendi özetlemesi kapalı, özet isteği kesilmez; geniş pencere denenerek seçilir, olmazsa eskisi kalır."""
import json, os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, kodcu as KD, model as M, motor as MO
ayar.klasorleri_hazirla(); hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900], flush=True)
y = KD.yapilandirma(); d("OpenCode kendi özetlemesi kapalı", y["compaction"] == {"auto": False, "prune": False} and KD.ortam()["OPENCODE_DISABLE_AUTOCOMPACT"] == "1"); d("pencerenin %82'sinde motor devreder; cevap payı kalır", MO.FREN["baglam_orani"] == .82)
(K / "m.gguf").write_text("x"); BAY = ["-fa", "off", "--spec-type", "draft-mtp", "--spec-draft-n-max", "1", "-np", "1", "-ctk", "f16", "-ctv", "f16"]
def kur(**k): ayar.yaz({"model": dict({"dosya": str(K / "m.gguf"), "bayraklar": BAY, "baglam": 49152, "guvenli_surum": M.GUVENLI_SURUM, "pencere_surum": ""}, **k), "olcum": {"guvenli": [{"baglam": 49152, "uretim_tps": 188}]}})
BOS, HIZ, AC = {}, {}, []
class S(M.Sunucu):
    def baslat(s, h="ana", ek=None, bekle=None, bayraklar=None): s.c = (int(bayraklar[bayraklar.index("-c") + 1]), "draft-mtp" in bayraklar); AC.append((s.c, bayraklar[bayraklar.index("-ctk") + 1])); return BOS.get(s.c, 0) >= 0
    def durdur(s): pass
s = S(); M.nvidia = lambda: {"bos_mb": BOS.get(getattr(s, "c", 0), 0), "toplam_mb": 24564}; M._olc = lambda *a, **k: {"uretim_tps": HIZ.get(s.c, 185), "okuma_tps": 4000}
kur(); BOS.update({(65536, True): 548, (81920, False): 500, (65536, False): 1100, (57344, True): 700}); r = s.pencere_kur(lambda m: None); a = ayar.oku()["model"]; d("sığan en geniş seçilir, eskisi saklanır", r and a["baglam"] == 65536 and "draft-mtp" not in a["bayraklar"] and a["bayraklar"][a["bayraklar"].index("-ctk") + 1] == "q8_0" and a["bayraklar"][-1] == "f16" and a["onceki"]["baglam"] == 49152, a); n = len(AC); d("bir kez yapılır", s.pencere_kur() is None and len(AC) == n)
kur(); HIZ.update({(65536, False): 110}); s.pencere_kur(lambda m: None); a = ayar.oku()["model"]; d("MTP'siz yavaşsa MTP'li daha dar pencere", a["baglam"] == 57344 and "draft-mtp" in a["bayraklar"], a); kur(); HIZ.update({(57344, True): 80}); s.pencere_kur(lambda m: None); a = ayar.oku()["model"]; d("yavaşsa eski ayar kalır", a["baglam"] == 49152 and a["bayraklar"] == BAY and a["pencere_surum"] == M.PENCERE_SURUM, a)
kur(); BOS.update({k: -1 for k in list(BOS)}); s.son_hata = "olmadı"; s.pencere_kur(lambda m: None); d("açılmazsa eski ayar kalır", ayar.oku()["model"]["baglam"] == 49152)
import inspect, re
ad = next(n for n, x in inspect.getmembers(M.Sunucu, inspect.isfunction) if "eski pencereye" in inspect.getsource(x)); BOS.clear(); s2 = S(); s2.baslat = lambda *a, **k: True
kur(baglam=73728, bayraklar=["-ctk", "q8_0"], pencere_surum=M.PENCERE_SURUM, onceki={"bayraklar": BAY, "baglam": 49152})
class P: returncode = 3; poll = lambda s: 3; pid = 1
s2.surec = P(); s2.hangisi = "ana"; s2._son_satirlar = lambda n=25: "CUDA error: illegal memory access"
getattr(s2, ad)(*([s2.surec] if len(inspect.signature(getattr(M.Sunucu, ad)).parameters) > 1 else [])); a = ayar.oku()["model"]; d("kart hatasında eski pencereye döner", a["baglam"] == 49152 and a["bayraklar"] == BAY and not a.get("onceki"), a)
kur(baglam=65536); n = len(AC); d("zaten geniş olana dokunulmaz", s.pencere_kur() is None and len(AC) == n)
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
