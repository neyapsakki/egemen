import os, sys, tempfile, json
from pathlib import Path
KOK = Path(tempfile.mkdtemp(prefix="tar_")); os.environ["BILGIN_EKIP_KOK"] = str(KOK)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import tarayici as T
from bilgin_ekip.araclar import Baglam, cagir, tanimlar
hata = []
def ok(k, ad):
    print(("✔ " if k else "✘ ") + ad); (not k) and hata.append(ad)
onaylar = []
b = Baglam("t1", KOK / "isler" / "t1", onay_islevi=lambda s, a="": (onaylar.append(s), None)[1])
t = tanimlar(["tarayici"])[0]
r = cagir(b, t, {"eylem": "ac", "adres": "http://127.0.0.1:8123/index.html"})
ok("Sipariş formu" in r and "Müşteri adı" in r, "sayfa açıldı ve yapısı okundu")
r = cagir(b, t, {"eylem": "yaz", "alan": "Müşteri adı", "metin": "ÖRNEK Market"})
ok(r.startswith("Yazıldı"), "kutuya yazıldı: " + r[:60])
r = cagir(b, t, {"eylem": "tikla", "hedef": "Ara"})
ok("Arandı: ÖRNEK Market" in r, "düğmeye tıklandı, sonuç göründü")
r = cagir(b, t, {"eylem": "yaz", "alan": "Parola", "metin": "x"})
ok("YAPILMADI" in r and "Parola" in r, "parola kutusuna yazmadı")
r = cagir(b, t, {"eylem": "tikla", "hedef": "Gönder"})
ok("YAPILMADI" in r and onaylar and "Gönder" in onaylar[-1], "«Gönder» onay istedi, reddedilince basılmadı")
ok("GÖNDERİLDİ" not in cagir(b, t, {"eylem": "oku"}), "sayfada gönderim olmadı")
r = cagir(b, t, {"eylem": "tikla", "hedef": "İkinci sayfa"})
ok("ikinci sayfa içeriği" in r, "bağlantıyla ikinci sayfaya geçildi")
r = cagir(b, t, {"eylem": "ekran"})
ok("kaydedildi" in r and list((KOK / "isler" / "t1").glob("ekran-*.png")), "ekran görüntüsü kaydedildi")
r = cagir(b, t, {"eylem": "geri"}); ok("Sipariş formu" in r, "geri")
T.kapat(); ok(T._D["sayfa"] is None, "tarayıcı kapandı")
print("\nSONUÇ:", "HATASIZ" if not hata else hata)
