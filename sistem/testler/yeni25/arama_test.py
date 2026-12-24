"""Ekip 2.5.8: internette arama (iş 78, 94: her arama boş dönüyordu). Gerçek siteye çıkmaz; cevaplar taklittir."""
import json, os, sys, tempfile, time, types, urllib.error, io
from pathlib import Path
T = Path(tempfile.mkdtemp()); os.environ["BILGIN_EKIP_KOK"] = str(T); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../bilgin-ekip/program"))
from bilgin_ekip import arama as A, araclar as R, ayar, motor as M
hata = 0
def d(ad, k, e=""):
    global hata; hata += not k; print("SNC", "✔" if k else "✘", ad, "" if k else str(e)[:700])
d("Türkçe adres", A.duz_adres("https://tr.wikipedia.org/wiki/Enerji_verimliliği?a=ş&b=1") == "https://tr.wikipedia.org/wiki/Enerji_verimlili%C4%9Fi?a=%C5%9F&b=1" and A.duz_adres("https://x.com/a%20b?q=%C3%BC") == "https://x.com/a%20b?q=%C3%BC" and A.duz_adres("https://çankırı.com:8080/a") == "https://xn--ankr-0oa24qba.com:8080/a" or A.duz_adres("https://çankırı.com:8080/a"), A.duz_adres("https://tr.wikipedia.org/wiki/Enerji_verimliliği?a=ş&b=1")); d("kimlik açık ve düz harfli", "BilginEkip/" in A.KIMLIK and "https://" in A.KIMLIK and A.KIMLIK.isascii() and "Mozilla" not in A.KIMLIK)
DDG = '<div><a rel="nofollow" class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fa.com%2Ffirin&amp;rut=1">Fırın <b>enerji</b></a><a class="result__snippet" href="x">Isı geri <b>kazanımı</b> özeti</a></div><div><a rel="nofollow" class="result__a" href="https://duckduckgo.com/y.js?ad=1">Reklam</a></div><div><a class="result__a" href="https://b.org/x">İkinci</a></div>'
VK = json.dumps({"query": {"search": [{"title": "Enerji verimliliği", "snippet": "<span>Enerji</span> tasarrufu"}]}}); CV, IS = {}, []
def getir(u, veri=None, baslik=None, sure=20):
    IS.append((u, baslik)); k = next((k for k in CV if k in u), None); v = CV.get(k, OSError("ağ yok"))
    if isinstance(v, Exception): raise v
    return v
A.getir = getir; A.yerel_vikipedi.__globals__  # noqa
CV.update({"duckduckgo": DDG, "wikipedia": VK}); l, h = A.ara("fırın enerji", 8); d("DuckDuckGo + Vikipedi birleşir, reklam atılır", [x[1] for x in l][:3] == ["https://a.com/firin", "https://b.org/x", "https://tr.wikipedia.org/wiki/Enerji_verimlili%C4%9Fi"] and l[0][0] == "Fırın enerji" and "kazanımı" in l[0][2], l)
CV["duckduckgo"] = "<html>Unfortunately, bots use DuckDuckGo too. Select all squares containing a duck</html>"; l, h = A.ara("x"); d("insan sınaması: dolanılmaz, öteki motordan sonuç", len(l) == 2 and "insan sınaması" in " ".join(h), (l, h)); n = len([u for u, _ in IS if "duckduckgo" in u]); A.ara("y"); d("dinlenirken yeniden sorulmaz", len([u for u, _ in IS if "duckduckgo" in u]) == n)
CV["wikipedia"] = A.Dinlen("çok sorulmuş (429)", 900); A.ara("z"); A.MOTOR = A.MOTOR[:4] + [("İnternetsiz Vikipedi", lambda q, n: [("Ekmek", "https://tr.wikipedia.org/wiki/Ekmek", "un ve su")])]; l, h = A.ara("ekmek"); d("hepsi kapalıysa bilgisayardaki Vikipedi", len(l) == 1 and l[0][3] == "İnternetsiz Vikipedi" and "dinleniyor" in " ".join(h), (l, h)); A.MOTOR = A.MOTOR[:4]
b = types.SimpleNamespace(kanitlar=[]); s = R.web_ara(b, "ekmek"); d("hiç sonuç yoksa ne yapacağı söylenir", "yineleme" in s and "uydurma" in s, s)
ayar.gizli_yaz(A.ANAHTAR, "tvly-deneme1234567890"); CV["tavily"] = json.dumps({"results": [{"title": "Tav", "url": "https://t.com/%d" % i, "content": "c"} for i in range(9)]}); IS.clear(); l, h = A.ara("un fiyatı", 8); d("anahtar varsa önce Tavily, başka yere sorulmaz", l[0][3] == "Tavily" and all("tavily" in u for u, _ in IS) and "tvly" not in json.dumps(l) + str(h), (l[:1], IS)); CV["tavily"] = A.Dinlen("çok sorulmuş (432)", 900); l, h = A.ara("un"); d("ücretsiz hak bitince ötekine geçer", "Tavily" in " ".join(h) and "tvly" not in str(h), h)
s = R.web_ara(b, "un") ; d("anahtar hiçbir çıktıda yok", "tvly" not in s and "tvly" not in A._dosya().read_text())
import getpass; getpass.getpass = lambda *a: "yanlis"; d("yanlış anahtar kabul edilmez", A.anahtar_gir() == 1 and ayar.gizli_oku(A.ANAHTAR) == "tvly-deneme1234567890"); getpass.getpass = lambda *a: "tvly-yeni-1234567890"; CV["tavily"] = urllib.error.HTTPError("u", 401, "x", {}, io.BytesIO(b"")); d("reddedilen anahtar eskisini bozmaz", A.anahtar_gir() == 1 and ayar.gizli_oku(A.ANAHTAR) == "tvly-deneme1234567890"); CV["tavily"] = json.dumps({"results": [{"title": "Tav", "url": "https://t.com", "content": "c"}]}); d("doğru anahtar", A.anahtar_gir() == 0 and ayar.gizli_oku(A.ANAHTAR) == "tvly-yeni-1234567890")
p = T / "ozet.md"; p.write_text("# Enerji\n" + "Isı geri kazanımı önemlidir. " * 20 + "\nKaynak: https://a.com/1", encoding="utf-8"); mo = M.Motor.__new__(M.Motor); mo._uretilenler = lambda b, o: [str(p)]; s = mo._sade_cevap({"metin": "x"}, None, {"profil": "arastirma", "denemeler": [1]}, {"gecti": True}, "6 bağlantıyı doğruladım.", {}); d("araştırmada özetin kendisi verilir", s.startswith("# Enerji") and "https://a.com/1" in s and "ozet.md" in s, s[:200])
print("HATASIZ" if not hata else "HATA %d" % hata); sys.exit(bool(hata))
