"""Ekip 2.5.8: bülten işi (24.12.2026, iş 87): asıl metin ayıklanır, liste bağlantısı kaynak sayılır, tek bakışın «hayır»ı kesinleşmez, yalnız görüş takılırsa sonuç verilir."""
import os, sys, tempfile, time
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import motor as M, denetci as D, zamanli as Z, ayar
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700])
B = "# SABAH BÜLTENİ\n\n" + "\n\n".join("%d. **Haber %d** — Bu haberin iki cümlelik özeti burada durur ve yeterince uzundur. [AA](https://a.com/%d)" % (i, i, i) for i in range(1, 11)) + "\n\n---\n\n**Fırını ilgilendirenler:**\n- Un fiyatı değişmedi, ayrıntısı bağlantıda yazıyor. [DW](https://d.com/1)"
s = "Her iki yeni bağlantı da doğrulandı. Bülten hazır:\n\n---\n\n" + B + "\n\n---\n\nBülten tamamlandı: üç kaynak okundu. Bağlantıları tek tek açarak doğruladım.\nİş tamamlandı, bundan sonra adım kalmadı."
d("yalnız bülten kalır", M.asil_metin(s) == B, M.asil_metin(s)[-300:]); d("temiz yazı aynen", M.asil_metin(B) == B); k = B + "\n\n---\n\nBBC okunamadı. İş tamamlandı, doğruladım."; d("okunamayan kaynak bilgisi atılmaz", "BBC okunamadı" in M.asil_metin(k)); k = "Fırında enerji için üç yol var ve en önemlisi ısı kaybıdır.\n\n# Ayrıntı\n" + "xy" * 900; d("başta gerçek bilgi varsa kalır", M.asil_metin(k) == k); d("kısa cevap aynen", M.asil_metin("# a\nİş tamamlandı") == "# a\nİş tamamlandı")
class Bg: calisma = T / "is"; kanitlar = []; degisiklik = []
Bg.calisma.mkdir(); Bg.olay = staticmethod(lambda *a, **k: None); say = []
def incele(istek, mad, c, der, mo, kapi="", tam=False, ornek=0):
    say.append((ornek, [x["no"] for x in mad])); k = {"M1": "karsilandi", "M2": "karsilanmadi" if ornek else "karsilandi", "M3": "karsilanmadi"}
    return {"maddeler": {x["no"]: {"karar": k[x["no"]], "alinti": "a", "oylar": []} for x in mad}, "ek_eksikler": [], "oy_veren": 1}
D.incele = incele; mo = M.Motor.__new__(M.Motor); mo._adimlar = [{"arac": "bilgin_web_oku", "hedef": "", "cikti": "h" * 9000 + "SON-HABER"}]; mo._model = lambda: None; mo._uretilenler = lambda b, o: []
md = [{"no": "M%d" % i, "metin": "madde %d" % i, "durum": "kanitsiz", "kanit": ""} for i in (1, 2, 3)]; mo.denetle({"metin": "x"}, Bg, md, {}, "cevap", {"kanit": []})
d("yalnız olumsuzlar ikinci kez bakılır", say == [(1, ["M1", "M2", "M3"]), (0, ["M2", "M3"])], say); d("ikinci bakış geçerli", [x["durum"] for x in md] == ["denetci_gecti", "denetci_gecti", "denetci_kaldi"], md); d("denetçi okunan sayfayı görür", "SON-HABER" in mo._denetci_girdisi(Bg, {}, "c")[0])
k_ = {"gecti": False, "test_var": True, "gecen": 1, "toplam": 1, "maddeler": md, "eksikler": ["M3 madde 3"], "kanit": [], "belirsiz": [], "kanitsiz": []}
mo._degisenler = lambda o: []; mo._dogrulama_metni = lambda *a: "d"; mo._ilgili = lambda o: []; r = mo._son(Bg, {"metin": "x", "id": 1}, k_, "Bülten metni", time.time(), {"kademe": 1, "denemeler": [], "durma_nedeni": "", "tikanma": []}, {})
d("sonuç verilir, takıldığı yer sade söylenir", r["durum"] == "dogrulanamadi" and "takıldı: «madde 3»" in r["sonuc"] and "Danışma" not in r["sonuc"] and r["danisma"] is None, r["sonuc"]); k_["maddeler"] = md + [{"no": "M4", "metin": "z", "durum": "kesin_kaldi"}]; k_["gecen"] = 0; r = mo._son(Bg, {"metin": "x", "id": 1}, k_, "Bülten", time.time(), {"kademe": 1, "denemeler": [], "durma_nedeni": "", "tikanma": []}, {}); d("kesin hata varsa eskisi gibi «olmadı»", r["durum"] == "danisma")
ayar.yaz({"zamanli": [dict(Z.SABAH_BULTENI, metin="SABAH BÜLTENİ: oku . metin_isle ile en önemli 10 haberi yaz")]}); d("eski bülten sözü düzelir", "metin_isle" not in Z.gorevler()[0]["metin"] and "metin_isle" not in Z.SABAH_BULTENI["metin"])
# iş 88-90
from bilgin_ekip import beceri as BC, masa as MS
Q = lambda m: M.profil_sec({"metin": m}); d("bilgisayar işi video sanılmaz", [Q(x) for x in ("Bilgisayarda tarayıcıyı aç, YouTube'a gir, Furkan yaz ve ara", "Az önce açtığın YouTube sayfasını kapat, başka pencereye dokunma", "YouTube videosunu özetle", "Dükkân için resim yap", "un.py programı yaz")] == ["genis", "genis", "medya", "medya", "kod"], [Q(x) for x in ("Bilgisayarda tarayıcıyı aç, YouTube'a gir, Furkan yaz ve ara", "Az önce açtığın YouTube sayfasını kapat, başka pencereye dokunma", "YouTube videosunu özetle")])
ad = lambda m: [str(x) for x in BC.sec(m)]; d("«sayfasını kapat» becerisi bulunur", "bilgisayar-kullanma" in " ".join(ad("Az önce açtığın YouTube sayfasını kapat, başka pencereye dokunma.")), ad("Az önce açtığın YouTube sayfasını kapat")); d("site yapma işi bilgisayar kullanma sanılmaz", "bilgisayar-kullanma" not in " ".join(ad("Fırın için tanıtım sitesi yap, telefonda düzgün açılsın")), ad("Fırın için tanıtım sitesi yap, telefonda düzgün açılsın"))
s = "The results match hand calculations (10 bags = 500 kg). Now the final audit:\n**Bitti.** Çuval sayısını yazınca toplam unu, hamuru ve ekmek adedini söyler. Harf yazılırsa uyarır."; d("İngilizce ara söz atılır", M.asil_metin(s).startswith("**Bitti.**"), M.asil_metin(s)); k = "The Beatles hakkında kısa bilgi: grup Liverpool'da kuruldu, şarkıları hâlâ dinleniyor ve çok seviliyor."; d("Türkçe cümle atılmaz", M.asil_metin(k) == k)
d("madde listesi kullanıcıya gitmez", M._DENETCIYE.search("M1 dosya var ✓, M3 argüman ✓")); MS.pencereler = lambda: ("furkan - YouTube", ["furkan - YouTube", "Edge"]); mo._adimlar = [{"arac": "bash", "hedef": 'python -m bilgin_ekip.masa ac "https://y.com"', "cikti": "✔ Açıldı, ekranda: furkan - YouTube"}]; l = mo._masa_kaniti(); d("bilgisayara bakılarak kanıt", len(l) == 2 and "açık pencereler" in l[1] and "furkan" in l[0], l); mo._adimlar = [{"arac": "bash", "hedef": "dir", "cikti": "✔"}]; d("başka işte kanıt uydurulmaz", mo._masa_kaniti() == [])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
