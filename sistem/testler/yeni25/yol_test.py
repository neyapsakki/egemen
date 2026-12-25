"""Ekip 2.9.45 — yol arama: işe başlamadan bakar, kaynağı olmayan ve özü karşılamayan yolu eler, olmayan yolu yinelemez."""
import os, sys, tempfile, json, types
K = tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"] = K
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from pathlib import Path
from bilgin_ekip import yol as Y, arama, araclar, bilgin_mcp, motor, gozcu  # noqa: F401
h = 0
def d(ad, k, e=""):
    global h; h += not k; print("✔" if k else "✘", ad, "" if k else repr(e)[:600])
class M:
    def __init__(s, *l): s.l, s.g = list(l), []
    def sohbet(s, m, **k): s.g.append(m[-1]["content"]); return types.SimpleNamespace(icerik=json.dumps(s.l.pop(0) if s.l else {}, ensure_ascii=False))
arama.ara = lambda q, n=8: ([("Resmî belge", "https://a.org/belge", "nasıl kurulur", "g"), ("Proje", "https://github.com/x/y", "hazır", "g")], []); Y.kaynakta_ara = lambda q, a, n=5: [("k/" + z, "https://k.org/" + z, "ö", z) for z in a]
B = [{"soz": "a", "gorecek": "kol nesneyi tutar", "sayilmaz": "resim", "oz": True}, {"soz": "b", "gorecek": "ölçülü çizim", "sayilmaz": "", "oz": False}]
S = {"zor_yer": "tutma kuvveti", "sorgular": ["open source robot arm", "gripper design"], "alanlar": ["elektronik", "uydurma"]}
def yo(ad, ka, kz=(), u="https://a.org/belge"): return {"ad": ad, "nasil": "parçaları şöyle birleştirir ve böyle çalıştırır", "gorunen": "g", "karsilar": list(ka), "karsilamaz": list(kz), "gerekli": "", "kaynak": [u]}
ol = []; m = M(S, {"no": [1]}, {"yollar": [yo("resim yolu", [2], [1]), yo("gerçek yol", [1, 2]), yo("uydurma", [1, 2], u="https://yok.org/")], "secilen": 1, "neden": "kolay", "ilk_deneme": "bir parmak tutsun"})
r = Y.bul("robot kol tasarla", m, B, ("eski yol",), ol.append, lambda u: "Tutma kuvveti şöyle hesaplanır. " * 9, Path(K) / "yol.md")
d("özü karşılamayan seçilse de uyan yola geçer", r and r["yollar"][r["secilen"]]["ad"] == "gerçek yol", r); d("kaynağı görülmemiş yol elenir", [y["ad"] for y in r["yollar"]] == ["resim yolu", "gerçek yol"]); d("olmayan yol modele yazılır", "eski yol" in m.g[0] and "eski yol" in m.g[2]); d("okunan sayfa ve resmî kaynak kullanılır", "Tutma kuvveti" in m.g[2] and "k.org/elektronik" in m.g[1] and "k.org/acik_kaynak" in m.g[1], m.g[1])
d("ne aradığı ve seçtiği telefona yazılır", len(ol) == 2 and "robot arm" in ol[0] and "gerçek yol" in ol[1], ol); d("dosyası durur", "SEÇTİM" in (Path(K) / "yol.md").read_text(encoding="utf-8")); t = Y.istem(r); d("işe: önce özü dene, taklide kayma", "bir parmak tutsun" in t and "taklidine kayma" in t and "https://a.org/belge" in t, t)
d("hiçbiri özü karşılamıyorsa seçilmez", Y.bul("x y", M(S, {"no": []}, {"yollar": [yo("a", [2], [1])], "secilen": 1}), B) is None); d("model boş dönerse iş sürer", Y.bul("x y", M(), B) is None); d("boşsa istem boş", Y.istem(None) == "")
arama.ara = lambda q, n=8: (_ for _ in ()).throw(OSError("ağ yok")); Y.kaynakta_ara = lambda *a: []; d("internet yoksa iş sürer", Y.bul("x y", M(S), B) is None)
arama.ara = lambda q, n=8: ([], ["yok"]); Y.kaynakta_ara = lambda q, a, n=5: [("Cevap", "https://stackoverflow.com/q/1", "3 cevap", "yazilim_soru")]; d("hata internette aranır, klasör adı gitmez", "stackoverflow" in Y.hata_ara(["ModuleNotFoundError: No module named cv2 in E:\\gizli\\a.py"])); q = []; Y.kaynakta_ara = lambda q_, a, n=5: q.append(q_) or []; Y.hata_ara(["TypeError bad operand E:\\Kisisel\\not.txt token 1234567890abcdef"]); d("kişisel yol ve anahtar aranmaz", q and "Kisisel" not in q[0] and "1234567890abcdef" not in q[0], q)
Y.kaynakta_ara = lambda q, a, n=5: [("Belge", "https://learn.microsoft.com/x", "ö", a[0])]; c = araclar.web_ara(types.SimpleNamespace(kanitlar=[]), "powershell", 5, "windows"); d("ajan resmî kaynakta kendisi de arar", "learn.microsoft.com" in c, c); d("kod işinde arama aracı hep görünür", "web_ara" in bilgin_mcp.TEMEL["kod"])
mt = motor.Motor.__new__(motor.Motor); mt.sunucu, mt._an, mt._adimlar, mt._degisiklik_kaydet, mt._model = None, lambda: 0, [], lambda *a: None, lambda: None; ms = []
b = types.SimpleNamespace(iptal=False, yon_dur={"yol": "taklit", "neden": "n", "istenen": "i"}, calisma=K, olay=lambda m: None, bek=B); b.gozcu = types.SimpleNamespace(al=lambda: (b.yon_dur, False), dosya=Path(K) / "a")
def oc(b_, mesaj, *a, **k): ms.append(mesaj); x = types.SimpleNamespace(durma="yanlis_yol" if len(ms) == 1 else "", oturum="o", sure=1, araclar=[], cikis=0, vekil={}, tikanma=[], gezilen=set(), metin=[], hatalar=[], son_hatalar=[], stderr=""); b.yon_dur = b.yon_dur if len(ms) == 1 else None; return x
motor.opencode = oc; es = []; Y.bul = lambda me, mo, be, eski, *a, **k: es.append(eski) or r; mt._calistir_guvenli(b, "yap", None, "ajan", 5000, {"kademe": 1, "denemeler": [], "vekil": {}, "tikanma": [], "dis_etki": []}, {"metin": "robot kol"}); d("gözcü durdurunca YENİDEN arar, yanlış yolu söylemez kendine", es == [["taklit"]] and "gerçek yol" in ms[1], (es, ms))
B2 = [dict(B[0]), dict(B[1], oz=True)]; arama.ara = lambda q, n=8: ([("Resmî belge", "https://a.org/belge", "n", "g")], []); r = Y.duzenle({"yollar": [yo("yarım", [2], [1]), yo("boş", [], [1, 2])], "secilen": 2}, B2, {"https://a.org/belge"}); d("tam yol yoksa en yakını, eksiği yazılı", r and r["yollar"][r["secilen"]]["ad"] == "yarım" and r["eksik"] == ["kol nesneyi tutar"] and "kol nesneyi tutar" in Y.istem(r), r)
print("SONUÇ", "HATASIZ" if not h else "HATA %d" % h); os._exit(bool(h))
