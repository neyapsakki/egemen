"""Ekip 2.5.8: denetçi dosyanın ilgili yerini görüyor mu? Dosyalar 24.12.2026'daki gerçek işlerden (95, 96): düğme de fark hesabı da vardı, denetçi «yok» dedi."""
import os, sys, tempfile, types, shutil
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); B0 = Path(__file__).resolve().parent; sys.path.insert(0, str(B0 / "../../bilgin-ekip/program"))
from bilgin_ekip import denetci as D, motor as M, araclar as A
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:900])
K = T / "isler" / "1"; b = A.Baglam("1", K, olay=lambda *a, **k: False); mo = M.Motor(None, None); once = {"_kok": str(b.calisma), "_ozet": {}, "_icerik": {}}
def gor(dosyalar, soz, istek):
    shutil.rmtree(K, ignore_errors=True); K.mkdir(parents=True); [(K / a).write_bytes(v if isinstance(v, bytes) else v.encode()) for a, v in dosyalar.items()]
    return mo._denetci_girdisi(b, once, "tamam", soz, istek)[0]
HT = (B0 / "fikstur_kasa.html").read_bytes(); SC = (B0 / "fikstur_devre.kicad_sch").read_bytes()
d("eski hâl: ilk 6000 harfte ikisi de yoktu", b"const fark" not in HT[:6000] and SC[:6000].count(b"lib_id \"Bilgin:DUGME") == 0)
m = gor({"kasa.html": HT, "deneme.py": "print(1)\n" * 900}, "Girilen değerler arasında fark hesaplanır ve fark varsa sayfadaki bu tutar kırmızı renkle gösterilir.", "gün sonu sayfası yap, kasa.html")
d("kasa: fark hesabı ve kırmızı işareti görünüyor", "const fark" in m and "classList.add('kirmizi')" in m and "biçim:" in m and m.index("kasa.html") < m.index("deneme.py"), (len(m), m[:300]))
m = gor({"benzet.py": "x = 1\n" * 1500, "devre.kicad_sch": SC, "devre.svg": "<svg>" + "a" * 26000, "erc.json": "{}" * 4000, "kontrol2.py": "y\n" * 3000}, "Devrede tek bir düğme (anahtar) bulunmaktadır.", "KiCad'de düğmeli LED devresi çiz, şema dosyası devre.kicad_sch olsun")
d("devre: düğmenin yerleşimi görünüyor, şema önde", 'lib_id "Bilgin:DUGME' in m and m.index("devre.kicad_sch") < m.index("benzet.py"), m[:400]); d("toplam sınırın altında, gizlenen dosya söyleniyor", len(m) < 30000 and ("gösterilmeyen dosyalar" in m or m.count("### ") == 5), len(m))
uz = "\n".join("satir %d bos" % i for i in range(4000)); uz = uz.replace("satir 3100 bos", "TOPLAM CİRO hesabı burada"); k = D.kesit(uz, 5000, "Toplam ciro gösterilir"); d("çok uzun dosyada ilgili yer bulunur, atlanan yazılır", "TOPLAM CİRO" in k and "satır atlandı" in k and len(k) < 5600, len(k)); d("kısa dosyaya dokunulmaz", D.kesit("abc", 100) == "abc")
(K / "x.bin").write_bytes(b"\x00\x01PNG"); d("gerçek ikili dosya yazı sanılmaz", not M._yazi_dosyasi(K / "x.bin") and M._yazi_dosyasi(K / "devre.kicad_sch"))
class Mo:
    def sohbet(self, ms, **k): self.ms = ms; return types.SimpleNamespace(icerik='{"maddeler":[{"no":"M1","karsilandi":false,"alinti":"","neden":"Kaydet düğmesi yok"}]}')
mo._model = lambda: Mo(); mad = [{"no": "M1", "metin": "Kaydet düğmesi olmalı", "durum": "kanitsiz"}]; D._ek_kurulu = lambda: False; b.kanitlar.clear(); mo.denetle({"metin": "x.html yap"}, b, mad, once, "", {"kanit": []}); d("olumsuz kararın nedeni düzeltmeye taşınır", "neden: Kaydet düğmesi yok" in mad[0]["kanit"], mad)
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
