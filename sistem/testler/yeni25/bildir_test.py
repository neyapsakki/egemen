"""2.9.23: Egemen kendi programını değiştirmez; hatasını bildirir."""
import json, os, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as N
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bilgin-ekip/program"))
from bilgin_ekip import ayar, gelisim as G, guvenlik as GV, hedef as H, iyilestir as Y, onar as O, uyku
ayar.klasorleri_hazirla(); uyku.moonlight = lambda: False; hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:600], flush=True)
def kayit(no, **k):
    p = ayar.ISLER / str(no); p.mkdir(parents=True, exist_ok=True)
    (p / "kayit.json").write_text(json.dumps(dict({"id": no, "metin": "Kasa programı yap", "is": {"metin": "Kasa programı yap", "tur": "otomatik"}, "durum": "danisma", "cevap": "olmadı", "sure_sn": 300, "kapi": {"gecti": False, "eksikler": ["düğme çalışmıyor"]}, "motor": {"adimlar": [{"arac": "bash", "hedef": "x", "hata": False, "cikti": ""}] * 4}}, **k)), "utf-8")
d("varsayılan: kapalı; ayarla açılır", not ayar.kendi_kodu())
def patla(*a, **k): raise AssertionError("model çağrıldı")
O.onar = patla; i = N(model_ac=patla, model=None, bekleyen_say=0)
kayit(5); G.not_al({"id": 5, "tur": "otomatik"}); d("hata sıraya girer", [x[0] for x in G._defter()["sirada"]] == ["5"])
r = G.hemen(i); b = json.loads(Y.kl("bildirim.json").read_text("utf-8")); y = Y.kl("BILDIRIM.md").read_text("utf-8")
d("modele sormadan, beklemeden bildirir; sıra boşalır", r is False and not G._defter()["sirada"] and len(b) == 1 and b[0]["eksik"] == ["düğme çalışmıyor"] and "İş 5" in y and "Kasa programı" in y, (r, b, y))
G.not_al({"id": 5, "tur": "otomatik"}); d("aynı iş ikinci kez sıraya girmez", not G._defter()["sirada"])
ok, soz = G.duzelt(i, "5", "yanlış topladı"); b = json.loads(Y.kl("bildirim.json").read_text("utf-8")); d("«kendini düzelt» denince: dürüst söz, kayıt yenilenir", not ok and "kaydettim" in soz and len(b) == 1 and b[0]["sikayet"] == "yanlış topladı", (soz, b))
s = G.istendi(i, {"id": 9, "metin": "5 numaralı işte yanlış yaptın, kendini düzelt"}, N(olay=lambda *a: None, iptal=False)); d("telefondaki cevap «düzelttim» demez", s and "düzelttim" not in s["sonuc"].lower() and s["sonuc"].startswith("Kendi programımı"), s)
d("boşta kendi üstünde çalışmaz", G.calistir(i) is False)
p = Y.PROG / "uzman/excel.py"; once = p.read_bytes(); Y.birak("uzman/excel.py", once + b"\n# x\n", None, "deneme değişikliği", 5); l, ac = Y.uygula()
d("atölyedeki değişiklik kurulmaz, öneri olur", not l and not ac and p.read_bytes() == once and any(Y.kl("oneri").glob("*/yeni")) and not Y.bekleyen_var(), (l, ac))
Y.kl("dosya", "uzman").mkdir(parents=True, exist_ok=True); Y.kl("dosya", "uzman/excel.py").write_bytes(once + b"\n# eski\n"); Y._yaz(Y.kl("uygulanan.json"), {"uzman/excel.py": {"taban": Y.oz(p), "yeni": "farkli", "nedenler": ["x"]}}); Y.bekci()
d("güncellemeden sonra eski değişiklik geri konmaz", p.read_bytes() == once and Y._json(Y.kl("uygulanan.json"), {}) == {})
n = GV.arac_yasagi("edit", {"filePath": str(ayar.KOK / "program/bilgin_ekip/uzman/excel.py"), "newString": "x"}); d("ajana «bildir» denir, «atölyede düzelt» denmez", n == GV.KENDIM_KAPALI and "iyilestir al" not in n, n)
print("HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
