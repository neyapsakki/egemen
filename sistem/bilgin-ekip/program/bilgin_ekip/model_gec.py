"""2.9.14 — yapay zekâ modelini değiştirme: tek cümle («yeni modeli dene», «eski modele dön»), hiçbir ayar kaybolmadan.

* Beceriler, dersler, hafıza, düzenekler modelden bağımsızdır; değişen yalnız model dosyası ve o modele özel açılış ayarıdır.
* Aday, `modeller` klasörüne konmuş .gguf dosyasıdır (ağdan hiçbir şey indirilmez, dosya adı dışında yol / adres kabul edilmez).
* Eski ve yeni model AYNI on soruluk sınavdan geçer (cevaplar yapay zekâyla değil programla denetlenir). Yeni model en az eskisi kadar doğru ve
  hızı kullanılabilir değilse eskisi kalır. Her modelin çalışan ayarı `ayar.json → modeller` altında saklanır; geri dönüş bir saniyelik iştir."""
import ast
import json
import logging
import re
import time
from pathlib import Path

from . import ayar
from . import govde as G

log = logging.getLogger("ekip.model_gec")
_GEC = re.compile(r"(?i)^\s*(?:lütfen\s+)?(?:yeni|başka|indirdiğim|koyduğum)\s+(?:yapay\s+zek[âa]\s+)?model(?:i|e)\s+(?:dene|geç|kur|kullan|sına)\w*(?:\s*[:,]\s*(?P<ad>[\w .\-]{3,120}))?\s*[.!]?\s*$")
_DON = re.compile(r"(?i)^\s*(?:lütfen\s+)?(?:eski|önceki)\s+(?:yapay\s+zek[âa]\s+)?model(?:e|i)\s+(?:dön|geri\s+(?:dön|al|getir)|geç|kullan)\w*\s*[.!]?\s*$")
_HANGI = re.compile(r"(?i)^\s*(?:şu\s+an(?:ki)?\s+)?hangi\s+(?:yapay\s+zek[âa]\s+)?model(?:i|ler)?\s+(?:var|kullanıyorsun|çalışıyor|kurulu)\w*\s*[?.!]?\s*$")
OZEL = ("dosya", "ad", "mmproj", "bayraklar", "ek_bayraklar", "baglam", "guvenli_surum", "pencere_surum", "onceki")      # modele özel alanlar; gerisi ortak
BOS_MB, EN_AZ_TPS = 600, 20


def istek(metin):
    """Döner: ("gec", ad) · ("don", "") · ("hangi", "") · None"""
    m = str(metin or "").strip()
    if len(m) > 160:
        return None
    x = _GEC.match(m)
    if x:
        return "gec", (x["ad"] or "").strip()
    return ("don", "") if _DON.match(m) else ("hangi", "") if _HANGI.match(m) else None


def adaylar():
    """modeller klasöründeki ana model olabilecek dosyalar (parçalıysa ilk parça; göz, denetçi, ses dosyaları değil), en yenisi önce."""
    kok, l = ayar.KOK / "modeller", []
    for p in kok.rglob("*.gguf") if kok.is_dir() else []:
        parca = re.search(r"-(\d{5})-of-(\d{5})\.gguf$", p.name)
        if "mmproj" in p.name.lower() or (parca and parca[1] != "00001") or "denetci" in p.relative_to(kok).parts[:-1]:
            continue
        if parca and len(list(p.parent.glob(p.name[:parca.start()] + "-*-of-%s.gguf" % parca[2]))) != int(parca[2]):
            continue      # parçaları eksik: inmesi bitmemiş
        l.append(p)
    return sorted(l, key=lambda p: -p.stat().st_mtime)


def _ad(p):
    return re.sub(r"(?i)(-\d{5}-of-\d{5})?\.gguf$", "", Path(p).name)


def _goz(p):
    l = sorted(Path(p).parent.glob("*mmproj*.gguf"))
    return str(l[0]) if l else ""


# ------------------------------------------------------------------ sınav: cevabı program denetler
def _json(s):
    m = re.search(r"\{.*\}", s, re.S)
    try:
        return json.loads(m[0]) if m else None
    except ValueError:
        return None


def _islev(s, ad, denemeler):
    """Yazdığı tek işlevi yalnız hesap yapan, içe aktarmasız kodsa ayrı süreçte çalıştırır."""
    from . import surec
    m = re.search(r"```(?:python)?\s*(.*?)```", s, re.S)
    k = m[1] if m else s
    try:
        a = ast.parse(k)
    except SyntaxError:
        return False
    if any(isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.Name) and n.id in ("open", "eval", "exec", "__import__", "compile", "input", "globals", "getattr", "breakpoint")) or (isinstance(n, ast.Attribute) and n.attr.startswith("__")) for n in ast.walk(a)):
        return False
    k = "\n".join(ast.unparse(n) for n in a.body if isinstance(n, ast.FunctionDef)) + "\n" + "\n".join("assert %s(*%r) == %r" % (ad, g, c) for g, c in denemeler) + "\nprint('TAMAM')"
    import sys
    try:
        return b"TAMAM" in (surec.kos([sys.executable, "-I", "-c", k], sure=20)[1] or b"")
    except Exception:      # noqa: BLE001
        return False


_UZUN = " ".join("%d. müşterinin defterinde %d ekmek yazıyor." % (i, 100 + i * 7 % 400) for i in range(1, 900))
SORU = [
    ("hesap", "Bir müşteri 37 ekmeği tanesi 12,50 liradan aldı, 400 lira verdi, geri kalan borcuna yazıldı. Borcu kaç lira? Yalnız sayıyı yaz.", lambda s: re.search(r"(?<![\d,.])62[,.]50?(?!\d)", s)),
    ("json", 'Şu cümleden bilgi çıkar, yalnız JSON yaz: {"ad":"","adet":0,"gun":""}. Cümle: «Ayşe Hanım cuma günü 48 simit istiyor.»', lambda s: (lambda j: isinstance(j, dict) and str(j.get("adet")) == "48" and "cuma" in str(j.get("gun")).lower() and "ayşe" in str(j.get("ad")).lower())(_json(s))),
    ("kod", "Python'da topla_cift(l) işlevini yaz: listedeki çift sayıların toplamını döndürsün. Yalnız kodu yaz, içe aktarma kullanma.", lambda s: _islev(s, "topla_cift", [(([1, 2, 3, 4],), 6), (([],), 0), (([-2, 5, 8],), 6)])),
    ("kod-düzelt", "Bu Python işlevi boş listede çöküyor, düzelt; boş listede 0 döndürsün. Yalnız düzeltilmiş kodu yaz:\ndef ortalama(l):\n    return sum(l) / len(l)", lambda s: _islev(s, "ortalama", [(([],), 0), (([2, 4],), 3)])),
    ("kod-zor", "Python'da para(n) işlevini yaz: tam sayı kuruşu Türkçe biçimde lira yazısına çevirsin. Örnek: 123456789 → '1.234.567,89 TL', 5 → '0,05 TL'. Yalnız kodu yaz, içe aktarma kullanma.", lambda s: _islev(s, "para", [((123456789,), "1.234.567,89 TL"), ((5,), "0,05 TL"), ((100000,), "1.000,00 TL")])),
    ("türkçe", "Fırından yeni çıkmış ekmeği müşteriye anlatan, tam üç cümlelik doğal Türkçe bir yazı yaz.", lambda s: 2 <= len(re.findall(r"[.!?…]+(?:\s|$)", s.strip())) <= 4 and "ekme" in s.lower() and re.search(r"[çğışöü]", s) and not G.yabanci_harf(s)),
    ("uyma", "Yalnız şu üç sözcüğü, alfabe sırasıyla, virgülle ayırarak yaz, başka hiçbir şey yazma: un, maya, tuz", lambda s: re.fullmatch(r"\s*maya\s*,\s*tuz\s*,\s*un\s*\.?\s*", s.lower())),
    ("uzun metin", _UZUN + "\n\nGizli not: teslimat şifresiz kapı numarası 7316.\n\n" + _UZUN[:9000] + "\n\nMetinde geçen kapı numarası kaç? Yalnız sayıyı yaz.", lambda s: "7316" in s),
    ("tarih", "Bugün 25 Aralık 2026 Cuma. Gelecek salı hangi tarih? Yalnız gün ve ayı yaz.", lambda s: re.search(r"\b29\s*(?:aralık|\.12)", s.lower())),
]
_ARAC = [{"type": "function", "function": {"name": "stok_yaz", "description": "Stoğa ürün ekler", "parameters": {"type": "object", "properties": {"urun": {"type": "string"}, "adet": {"type": "integer"}}, "required": ["urun", "adet"]}}}]


def sinav(sunucu, bildir=lambda m: None, iptal=lambda: False):
    """Açık olan modeli sınar. Döner: {"dogru", "toplam", "yanlis", "tps", "sn"}"""
    from .ilk_gun import _ic, _istek
    from .model import _olc
    t0, yanlis = time.time(), []
    for ad, soru, dogru in SORU + [("araç", "Stoğa 25 çuval un ekle.", None)]:
        if iptal():
            break
        g = {"messages": [{"role": "user", "content": soru}], "temperature": 0.0}
        if dogru is None:
            g["tools"] = _ARAC
        kod, j, _ = _istek(sunucu.adres(), G.hazirla(g, "low", 1024, 3000), 240)
        ok = False
        if kod == 200:
            if dogru is None:
                tc = (((j.get("choices") or [{}])[0].get("message") or {}).get("tool_calls") or [{}])[0].get("function") or {}
                a = _json(tc.get("arguments") or "") if isinstance(tc.get("arguments"), str) else tc.get("arguments")
                ok = tc.get("name") == "stok_yaz" and isinstance(a, dict) and str(a.get("adet")) == "25" and "un" in str(a.get("urun")).lower()
            else:
                try:
                    ok = bool(dogru(_ic(j)[0]))
                except Exception:      # noqa: BLE001
                    ok = False
        if not ok:
            yanlis.append(ad)
    try:
        tps = _olc(sunucu.adres(), 256, okuma=False).get("uretim_tps") or 0
    except Exception:      # noqa: BLE001
        tps = 0
    r = {"dogru": len(SORU) + 1 - len(yanlis), "toplam": len(SORU) + 1, "yanlis": yanlis, "tps": tps, "sn": round(time.time() - t0)}
    bildir("sınav: %d / %d doğru, saniyede %.0f sözcük parçası" % (r["dogru"], r["toplam"], tps))
    return r


# ------------------------------------------------------------------ açılış ayarı
def _bayrak_adaylari(bay):
    """Yeni modelde hızlandırıcı ya da özel katman olmayabilir: önce bugünkü ayar, açılmazsa sırayla sadeleşir."""
    from .model import _mtpsiz
    l = [list(bay), _mtpsiz(list(bay))]
    x = list(l[-1])
    if "-ot" in x:
        i = x.index("-ot")
        del x[i:i + 2]
    if "--lazy-mode" in x:
        i = x.index("--lazy-mode")
        del x[i:i + 2]
    l += [x, list(ayar.BAYRAK_IKINCI)]
    return [b for i, b in enumerate(l) if b not in l[:i]]


def _sakla(m):
    return {k: m.get(k) for k in OZEL if k in m}


def _yaz(m, yeni, ortak=None):
    """Modele özel alanlar TAM olarak yer değiştirir (birleştirme eskiyi sızdırmasın); öteki ayarlar olduğu gibi kalır."""
    ayar.yaz(dict({"model": dict({k: ([] if k == "ek_bayraklar" else None if k == "onceki" else "") for k in OZEL if k in m and k not in yeni}, **yeni)}, **(ortak or {})))


def _ac(s, bayraklar, baglam):
    from . import model as M
    if not s.baslat("ana", bayraklar=list(bayraklar) + ["-c", str(baglam)], bekle=300):
        return None
    bos = (M.nvidia() or {}).get("bos_mb")
    return bos if bos is None or bos >= BOS_MB else None


def gec(s, ad="", bildir=lambda m: None, iptal=lambda: False):
    """Döner: (oldu mu, kullanıcıya söylenecek söz). Olmazsa eski model aynen geri açılır."""
    a = ayar.oku()
    m = a["model"]
    su_an = Path(m["dosya"]).name if m.get("dosya") else ""
    l = [p for p in adaylar() if p.name != su_an]
    if ad:
        kucuk = lambda x: re.sub(r"[^a-z0-9ğüşıöç]+", "", x.lower())      # noqa: E731
        l = [p for p in l if kucuk(ad) in kucuk(p.name)]
    if not l:
        return False, "Denenecek yeni bir model dosyası bulamadım. Model dosyasını (.gguf) Asıl bilgisayarda BilginEkip\\modeller klasörüne koyup yeniden «yeni modeli dene» demen yeterli. Şu an çalışan: %s." % (m.get("ad") or "bilinmiyor")
    p, eski, yeni_ad = l[0], _sakla(m), _ad(l[0])
    kayit = dict((a.get("modeller") or {}))
    es = (kayit.get(su_an) or {}).get("sinav")
    try:
        if not es:
            bildir("Önce şu anki model sınanıyor (%s)…" % m.get("ad"))
            if s.hazirla("ana"):
                es = sinav(s, bildir, iptal)
        if iptal():
            return False, "Model denemesi yarıda bırakıldı; eski model çalışıyor."
        once = kayit.get(p.name) or {}
        kur = None
        bay_l = ([once["ayar"]["bayraklar"]] if (once.get("ayar") or {}).get("bayraklar") else []) + _bayrak_adaylari(m.get("bayraklar") or [])
        pen_l = list(dict.fromkeys([int(m.get("baglam") or 49152), 49152, 32768]))
        ayar.yaz({"model": {"dosya": str(p), "ad": yeni_ad, "mmproj": _goz(p)}})      # komut() dosyayı ayardan okur; olmazsa finally eskiyi geri yazar
        for b in bay_l:
            for c in pen_l:
                if iptal():
                    break
                bildir("%s açılıyor (pencere %d)…" % (yeni_ad, c))
                if _ac(s, b, c) is not None or (s.surec and s.calisiyor_mu() and _bos_yeter()):
                    kur = {"dosya": str(p), "ad": yeni_ad, "mmproj": _goz(p), "bayraklar": b, "baglam": c, "ek_bayraklar": []}
                    break
            if kur or iptal():
                break
        if not kur:
            neden = (s.son_hata or "").strip().splitlines()[-1:] or [""]
            return False, _geri(s, m, eski, "%s bu ekran kartında açılmadı ya da sığmadı%s. Eski model (%s) aynen çalışıyor, hiçbir ayar değişmedi." % (yeni_ad, " (%s)" % neden[0][:120] if neden[0] else "", eski.get("ad")))
        ys = sinav(s, bildir, iptal)
        kayit.update({su_an: {"ayar": eski, "sinav": es}, p.name: {"ayar": kur, "sinav": ys}})
        if iptal():
            return False, _geri(s, m, eski, "Model denemesi yarıda bırakıldı; eski model çalışıyor.")
        es = es or {"dogru": 0, "toplam": ys["toplam"], "tps": 0}
        olcu = "Aynı %d soruda eski %d, yeni %d doğru yaptı; hızları %.0f ve %.0f." % (ys["toplam"], es["dogru"], ys["dogru"], es["tps"], ys["tps"])
        if ys["dogru"] < es["dogru"] or ys["tps"] < EN_AZ_TPS:
            soz = _geri(s, m, eski, "%s denendi ama %s; eski modelde kaldım (%s). %s" % (yeni_ad, "daha çok yanlış yaptı" if ys["dogru"] < es["dogru"] else "çok yavaş", eski.get("ad"), olcu))
            ayar.yaz({"modeller": kayit})
            return False, soz
        _yaz(m, kur, {"modeller": kayit, "model_onceki": su_an})
        s.durdur()
        if not s.hazirla("ana"):
            return False, _geri(s, dict(m, **kur), eski, "%s ikinci açılışta açılmadı; eski modele döndüm." % yeni_ad)
        return True, "Yeni model çalışıyor: %s. %s Becerilerin, dersler, hafıza ve bütün ayarlar olduğu gibi duruyor. Beğenmezsen «eski modele dön» demen yeterli." % (yeni_ad, olcu)
    except Exception as h:      # noqa: BLE001 — ne olursa olsun çalışan modele dönülür
        log.warning("model değiştirme", exc_info=True)
        return False, _geri(s, m, eski, "Yeni model denenirken sorun çıktı (%s); eski model çalışıyor, ayarlar değişmedi." % str(h)[:120])


def _bos_yeter():
    from . import model as M
    return (M.nvidia() or {}).get("bos_mb") is None


def _geri(s, m, eski, soz):
    _yaz(ayar.oku()["model"], eski)
    s.durdur()
    if not s.hazirla("ana"):
        return soz + " Eski model açılırken sorun oldu: %s" % (s.son_hata or "")[-150:]
    return soz


def don(s, bildir=lambda m: None):
    a = ayar.oku()
    m, kayit, ad = a["model"], dict(a.get("modeller") or {}), a.get("model_onceki") or ""
    x = (kayit.get(ad) or {}).get("ayar")
    if not x or not Path(x.get("dosya") or "").is_file():
        return False, "Dönülecek eski bir model yok. Şu an çalışan: %s." % m.get("ad")
    simdiki, eski_ad = _sakla(m), Path(m["dosya"]).name
    bildir("%s açılıyor…" % x.get("ad"))
    kayit[eski_ad] = dict(kayit.get(eski_ad) or {}, ayar=simdiki)
    _yaz(m, x, {"modeller": kayit, "model_onceki": eski_ad})
    s.durdur()
    if not s.hazirla("ana"):
        return False, _geri(s, x, simdiki, "%s açılmadı; %s ile devam ediyorum." % (x.get("ad"), simdiki.get("ad")))
    return True, "%s modeline döndüm; o modelle çalışan ayarların tamamı geri geldi." % x.get("ad")


def hangi():
    a = ayar.oku()
    k, l = a.get("modeller") or {}, [_ad(p) for p in adaylar() if p.name != Path(a["model"].get("dosya") or "x").name]
    s = (k.get(Path(a["model"].get("dosya") or "x").name) or {}).get("sinav")
    return True, "Şu an çalışan model: %s%s.%s" % (a["model"].get("ad"), " (sınavda %d / %d doğru)" % (s["dogru"], s["toplam"]) if s else "", " Klasörde duran öteki model: %s. Denemek için «yeni modeli dene» yaz." % ", ".join(l) if l else " Klasörde başka model yok.")


def yap(ne, s, bildir=lambda m: None, iptal=lambda: False):
    return gec(s, ne[1], bildir, iptal) if ne[0] == "gec" else don(s, bildir) if ne[0] == "don" else hangi()
