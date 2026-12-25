"""Ekip 2.9.54: «uzatma, kısa öz» denince cevap iki kısa cümleye iner; bozuk (yinelenen) cevap gösterilmez."""
import json, os, sys, tempfile, types
os.environ["BILGIN_EKIP_KOK"] = os.path.join(tempfile.mkdtemp(), "BilginEkip")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import isci as I, llm
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:500])
UZUN = " ".join(["Stator sargısından geçen akım dönen bir alan oluşturur."] * 9)
class M:
    def __init__(s, *l): s.l, s.g = list(l), []
    def sohbet(s, m, **k): s.g.append(m); return types.SimpleNamespace(icerik=s.l.pop(0))
def sor(soru, *c):
    x = I.Isci.__new__(I.Isci); x.model, x.model_durum, b = M(*c), "hazır", []; x._sohbet_modeli = lambda: True; x._ekran_resimleri = lambda i: []
    x.depo = types.SimpleNamespace(bitir=lambda *a: b.append(a)); x.sohbet_yap({"id": 5, "metin": json.dumps({"soru": soru, "gecmis": [], "sistem": "s"})}); return b[0][2], x.model
c, m = sor("Uzatma, kısa öz söyle: motor nasıl döner", UZUN, "Elektrik, motorun içinde dönen bir mıknatıs etkisi yapar. Ortadaki mil de onun peşinden döner."); d("uzun cevap kısalır", len(c.split()) < 20 and len(m.g) == 2, c)
c, m = sor("Motor nasıl döner, anlat", UZUN); d("istenmediyse dokunulmaz", c == UZUN and len(m.g) == 1)
c, m = sor("Uzatma, kısaca söyle", UZUN, UZUN + " daha uzun", ""); d("kısaltamazsa ilk cevap kalır", c == UZUN, c)
d("iş isteği kısaltılmaz", sor("Kısaca araştır", "[[IS]] " + UZUN)[0].startswith("[[IS]]")); d("özetleme işi karışmaz", not I.kisa_istendi("Şu metni özetle") and not I.kisa_istendi("Kısa film nasıl çekilir"))
d("yinelenen işaret bozuktur", llm.bozuk_yazi("/" * 300) and llm.bozuk_yazi("ama ama " * 40) and not llm.bozuk_yazi("- a\n" + "-" * 80 + "\nDüzgün bir cevap işte böyle sürer gider ve biter.") and not llm.bozuk_yazi("| a | b |\n|---|---|\n" + "| 1 | 2 |\n" * 8))
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); sys.exit(bool(h))
