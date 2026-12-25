"""Ekip 2.9.64: teknik cevap gitmeden önce denetlenir; yanlış yoksa aynen, varsa düzeltilmiş gider; günlük sohbet beklemez."""
import json, os, sys, tempfile
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_EKIP_KOK", tempfile.mkdtemp())
from bilgin_ekip import oz_denet as O
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:300])
S = "Asenkron motoru nasıl bağlayacağım, klemens kutusunda ne yapayım?"; C = "380/660 motoru 380 voltta yıldız bağlayın. Klemens köprülerini ortada birleştirin. Fazları U1, V1, W1 uçlarına girin, sonra kapağı kapatın ve motoru boşta deneyin; ses yaparsa durdurun, sigortayı kontrol edin."
class M:
    def __init__(self, *y): self.y, self.n, self.g = list(y), 0, []
    def sohbet(self, m, **k): self.n += 1; self.g.append(m); return type("C", (), {"icerik": self.y.pop(0)})
m = M('{"yanlis": []}'); d("yanlış yoksa aynen", O.denetle(m, S, C) == (C, []) and m.n == 1)
Y = C.replace("yıldız", "üçgen"); m = M(json.dumps({"yanlis": [{"cumle": "380/660 motoru 380 voltta yıldız bağlayın.", "dogrusu": "380 voltta üçgen bağlanır, sargı gerilimi 380'dir."}]}), Y, '{"yanlis": []}'); y, l = O.denetle(m, S, C); d("yanlış düzelir, bir kez daha okunur", y == Y and len(l) == 1 and m.n == 3, y)
Z = json.dumps({"yanlis": [{"cumle": "a", "dogrusu": "bu cümlenin doğrusu şudur işte."}]}); m = M(Z, C, Z, Y); y, l = O.denetle(m, S, C); d("en çok iki tur", y == Y and m.n == 4 and len(l) == 2)
m = M(json.dumps({"yanlis": [{"cumle": "x", "dogrusu": "380 voltta üçgen bağlanır, sargı gerilimi 380'dir."}]}), ""); y, _ = O.denetle(m, S, C); d("yeniden yazılamazsa düzeltme görünür", "Düzeltme: 380 voltta üçgen" in y, y)
m = M("bozuk"); d("denetçi saçmalarsa aynen", O.denetle(m, S, C) == (C, []))
for s, c in (("Nasılsın", "İyiyim, siz nasılsınız? Bugün size nasıl yardımcı olabilirim, söyleyin başlayalım, isterseniz dünkü işlerden de devam edebiliriz, siz hangisini uygun görürseniz ona göre ilerleriz hemen."), (S, "[[IS]] motor çiz")): m = M(); d("günlük söz / iş beklemez", O.denetle(m, s, c) == (c, []) and m.n == 0)
d("soru teknik değil, cevap teknik: denetlenir", O.gerek("Ne öğreneyim bugün?", "Asenkron motorun rotoru ile statoru arasında boşluk vardır; sargı ısınırsa sigorta atar, kontaktör bırakır, röle devreyi keser ve motor durur, kablo kesiti de önemlidir elbette bunu unutmayın."))
m = M('{"yanlis": []}'); O.denetle(m, S, C, "abc\nDOĞRULANMIŞ TEKNİK BİLGİ (uy):\n- Küçük gerilimde üçgen.\nson"); d("doğrulanmış kart denetçiye verilir", "Küçük gerilimde üçgen" in m.g[0][0]["content"] and "son" not in m.g[0][0]["content"][-10:])
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
