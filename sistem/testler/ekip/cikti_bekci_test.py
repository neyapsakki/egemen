"""Denetçi «doğruladı» dese de istenen dosya yoksa iş doğrulanmış sayılmaz (21.12 sınav bulgusu)."""
import os, sys, tempfile
from pathlib import Path
K = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(K)
sys.path.insert(0, "/home/claude/ekip/program")
from bilgin_ekip import ajan, araclar as A, ayar
ayar.klasorleri_hazirla()
ayar.yaz({"danisman": {"kip": "kapali"}, "denetim_turu": 2})
class M:
    toplam = {}
    def sohbet(self, *a, **k): raise AssertionError("model çağrılmamalı")
hata = []
def ok(c, ad, e=""): print(("✔ " if c else "✘ ") + ad, "" if c else e); c or hata.append(ad)
def kos(yazsin):
    e = ajan.Ekip(M(), None, mcp_ac=False)
    e.planla = lambda *a, **k: {"tur": "belge", "ozet": "sunum", "adimlar": [], "basari_olcutleri": [], "riskli": False, "degisiklik_yapar": True}
    tur = {"n": 0}
    def dongu(b, *a, **k):
        tur["n"] += 1
        if yazsin == "hep" or (yazsin == "ikinci" and tur["n"] == 2):
            (b.calisma / "sunum.pptx").write_bytes(b"PK")
        return {"ozet": "Sunum hazır."}
    e._dongu = dongu
    e.denetle = lambda *a, **k: {"gecti": True, "kanit": "baktım", "eksikler": []}
    kl = K / "isler" / ("j%s" % yazsin); kl.mkdir(parents=True)
    b = A.Baglam("j", kl, olay=lambda m, t="adim": print("   ", m[:120]) or False)
    return e.calistir({"id": "j", "metin": "Çalışma klasöründe sunum.pptx adlı bir sunum hazırla.", "tur": "belge"}, b), tur["n"]
r, n = kos("hic"); ok(r["durum"] != "dogrulandi", "dosya hiç oluşmadı → doğrulandı DEĞİL (%s, %d tur)" % (r["durum"], n), r["sonuc"][:200])
r, n = kos("ikinci"); ok(r["durum"] == "dogrulandi" and n == 2, "ilk turda yok, düzeltmede oluştu → doğrulandı (%d tur)" % n, (r["durum"], n))
r, n = kos("hep"); ok(r["durum"] == "dogrulandi" and n == 1, "dosya var → ilk turda doğrulandı", (r["durum"], n))
print("SONUÇ:", "HATASIZ" if not hata else hata)
