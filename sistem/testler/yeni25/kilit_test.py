"""Depo 2.5.1: «bilgisayarın kilidini aç, PIN …» hemen dürüstçe cevaplanır; iş açılmaz, PIN hiçbir kayda geçmez; açık görünen bilgisayara uyandırma sinyali. Önce: arac/sunucu.sh basla"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from depo import jarvis as J
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:600])
for m, b in (("Bilgisayarımın ekranını aç, 1234 PIN kodu.", 1), ("bilgisayarın kilidini aç", 1), ("ekran kilidini kaldır", 1), ("bilgisayarı aç şifre: abc12", 1), ("BİLGİSAYARI AÇ PIN 4321", 1), ("bilgisayarımın ekranını göster", 0), ("bilgisayarı aç", 0), ("telefonun kilidini aç", 0),
             ("şifreli pdf dosyasını bilgisayarda aç", 0), ("bilgisayarda youtube aç", 0), ("bilgisayarın kilidi nasıl açılır", 0), ("bilgisayarda şifre üreten program yaz", 0), ("ekran kilitli mi", 0)): d(m, (J.niyet(m)["tur"] == "kilit") == bool(b), J.niyet(m))
yaz, defter = [], []; J.mesaj_yaz = lambda o, r, m, *a, **k: yaz.append(m) or 1; J.defter = lambda *a, **k: defter.append(a); J.gecmis_mesajlar = lambda *a, **k: []; J.konusma_kendiliginden = lambda *a: yaz.append(a[0])
f = next(getattr(J, n) for n in dir(J) if callable(getattr(J, n)) and (getattr(getattr(J, n), "__doc__", "") or "").startswith("Kullanıcının cümlesi → cevap"))
import inspect; p = inspect.signature(f).parameters; kw = {"kim": "deneme"} if "kim" in p else {}; r = f("Bilgisayarımın ekranını aç, 1234 PIN kodu.", "o1", **kw); d("hemen cevap, iş yok", "açamam" in r["cevap"] and not r.get("is_id"), r); d("PIN hiçbir kayda geçmez", "1234" not in str(yaz) + str(defter) + str(r), (yaz, defter))
yaz.clear(); defter.clear(); c, b = J.telefon_cevap({"id": 1, "ad": "T"}, [{"role": "user", "content": "bilgisayarın kilidini aç pin 1234"}], 5); d("telefondan da aynı", "açamam" in c and "1234" not in str(yaz) + str(defter), (c, b, yaz, defter))
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
