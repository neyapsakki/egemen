"""Ekip 2.9.59: teknik arıza sorusunda cevaptan önce internete bakar; günlük sözde ve işte bakmaz."""
import os, sys, tempfile, time
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, "../../bilgin-ekip/program")); os.environ.setdefault("BILGIN_EKIP_KOK", tempfile.mkdtemp())
from bilgin_ekip import once_bak as O
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("✔" if k else "✘", ad, "" if k else str(e)[:400])
for m in ("Kazanın dibi yanıyor hep, karıştırıcı var ama dibi sıyırmıyor. Ne yapsam?", "Pompa ses yapıyor, su da az geliyor, neden olur", "Servo motor titriyor kol hafif ama, neye bakayım?", "Çamaşır makinesi sıkarken yürüyor, ne yapayım?"): d("bakar: " + m[:40], O.gerek(m))
for m in ("Bana bir kazan tasarla, karıştırıcısı ayrı sökülsün", "Yarın 8'de pompayı hatırlat", "Nasılsın bugün?", "Dün neler konuştuk", "Şu işi hallet ama sakın dosyalarıma dokunma", "Canım sıkılıyor ne yapsam", "Bu model güvenilir mi, daha iyisi var mı araştır"): d("bakmaz: " + m[:40], not O.gerek(m))
class C: icerik = "kazan dibi tutması sıyırıcılı karıştırıcı\nscraped surface agitator PTFE scraper kettle burning"
class M:
    def sohbet(self, *a, **k): return C
ist = []
def ara(q, n): ist.append(q); return [("Scraper", "https://www.ornek.com/a%d" % len(ist), "PTFE scrapers keep the kettle wall clean and stop product burning on.", "x")], []
y, s = O.bak(M(), "Kazanın dibi yanıyor", ara); d("iki sorgu, sonuç isteme girer", len(ist) == 2 and "PTFE" in y and s == ["ornek.com"], (ist, y, s))
def yavas(q, n): time.sleep(30); return [], []
d("yalnız Vikipedi çıkarsa kullanılmaz", O.bak(M(), "x", lambda q, n: ([("Kazan", "https://tr.wikipedia.org/wiki/Kazan", "Kazan, buhar üretmeye yarayan kapalı kaptır; yakıtla ısıtılır.", "Vikipedi")], [])) == ("", []))
O.SURE = 3; t = time.time(); r = O.bak(M(), "x", yavas); d("takılırsa beklemez", time.time() - t < 5 and r == ("", []), time.time() - t)
d("bulunamazsa boş", O.bak(M(), "x", lambda q, n: ([], ["yok"])) == ("", []))
from bilgin_ekip import arama as A
A._yaz("DuckDuckGo", time.time() + 900); d("arama yeri yoksa boşuna sorulmaz", not A.guclu() and O.bak(None, "x") == ("", [])); A._yaz("DuckDuckGo", 0); d("arama yeri varsa", A.guclu())
print("SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata); os._exit(bool(hata))
