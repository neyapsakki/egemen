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
for m, b in (("Claude'u aç", "pc_is"), ("cloud'u aç", "pc_is"), ("klodu aç", "pc_is"), ("Bilgisayarımda Steam'i aç", "pc_is"), ("bilgisayarda claude programını aç, açık kalsın", "pc_is"), ("bilgisayarı aç", "uyandir"), ("excel nasıl açılır", None), ("claude nedir", None), ("word dosyasını aç", None), ("chrome'da haberleri aç", None)): n = J.niyet(m)["tur"]; d("%s → %s" % (m, b), n == b if b else not J._PROG_AC.search(J.kucuk(m)), n)
from depo import ekip as EP; gon = []; J._surum_en_az = lambda *a: True; EP.durum = lambda *a: {"isciler": [{"cevrimici": True, "surum": "2.5.9"}]}; J._is_ver = lambda *a, **k: (77, "iş açıldı")
EP.hizli = lambda y, kim, sn=20: gon.append(y) or {"durum": "cevap", "sonuc": "Claude açıldı."}; r = J.pc_isi("cloud'u aç", "o1", "deneme"); d("program hızlı yoldan", r["cevap"] == "Claude açıldı." and gon[-1]["hizli"] == "program" and not r.get("is_id"), (r, gon))
EP.hizli = lambda y, kim, sn=20: {"durum": "basarisiz", "sonuc": "Bunu tanımıyorum."}; r = J.pc_isi("bilgisayarda şu dosyayı aç", "o1", "deneme"); d("tanınmazsa iş açılır", "77" in str(r) or "iş açıldı" in str(r), r)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
