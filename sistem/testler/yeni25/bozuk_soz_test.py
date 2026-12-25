"""Ekip 2.9.61: bozuk söz bulunur, yalnız o söz değişir; doğru cümleye dokunulmaz."""
import json, os, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_EKIP_KOK", tempfile.mkdtemp())
from bilgin_ekip import bozuk_soz as K
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:400])
T = "Sıcaksa o sigreyi değiştir, klemensleri sık; servo hırültır. Kontaktörün rölesini ölçtürün, uca elafbende tutma."
d("bozuklar bulunur", K.bul(T) == ["sigreyi", "hırültır", "elafbende"], K.bul(T))
d("temiz cümlede yok", not K.bul("Yarın sabah dokuzda dişçiye gideceğinizi hatırlatacağım, isterseniz bir saat önce de haber vereyim. Motorun yıldız bağlanması gerekiyor."), K.bul("Yarın sabah dokuzda dişçiye gideceğinizi hatırlatacağım, isterseniz bir saat önce de haber vereyim. Motorun yıldız bağlanması gerekiyor."))
d("kod ve tırnak sayılmaz", not K.bul("«sigreyi» yazmışım") and not K.bul("```\nsigreyi\n```"))
d("kullanıcının sözü sayılmaz", K.bul("Jelleşip durmuş, zımbırtıcık orada", "zımbırtıcık nerede") == [x for x in K.bul("Jelleşip durmuş orada")])
class M:
    def __init__(self, y): self.y = y
    def sohbet(self, *a, **k): return type("C", (), {"icerik": self.y})
m, y = K.duzelt(M(json.dumps({"sigreyi": "sigortayı", "hırültır": "hırıldar", "elafbende": "elafbende", "değiştir": "BOZ"}, ensure_ascii=False)), T)
d("yalnız bozuklar değişir", "o sigortayı değiştir" in m and "servo hırıldar." in m and "elafbende" in m and "BOZ" not in m, m)
d("cevap bozuksa metin aynen", K.duzelt(M("olmadı"), T) == (T, {})); d("uzun açıklama kabul edilmez", K.duzelt(M('{"sigreyi": "burada sigorta denmek istenmiş olmalı"}'), T)[0] == T)
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
