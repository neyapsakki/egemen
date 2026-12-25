"""2.9.25 — Ham söz sınavı: kullanıcının GERÇEK sözleri, telefondaki sohbetin geçtiği yoldan, normal bir kullanıcı gibi gönderilir; ekranda ne göreceği kaydedilir.

Sözler programla gelmez (kişiseldir): `<EgemenAI-kaynak>/ham-soz/sozler.json` → [{"ad": …, "sozler": ["ilk söz", "devamı"]}]. Sonuç: iyilestirme/HAM-SOZ.json. Not verilmez; cevabın doğru olup olmadığına
inceleyen bakar (beklenen cevap burada YAZMAZ, sistem kopya çekemez). Gerçek not / hatırlatma / mesaj oluşmaz (Depo deneme kipi). Döngüyü tutmaz: her turda bir adım."""
import logging
import re
import time
from pathlib import Path

from . import SURUM, anla_sinav, ayar, gozcu, iyilestir, kenara, yanilgi_teyit
from .uzman import linux_masa

log = logging.getLogger("ekip.ham")
YER = [Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "sozler.json"]
SINIR = 40 * 60
_S = {"bak": 0.0, "dur": 0.0}


def _yer():
    return iyilestir.kl("HAM-SOZ.json")


def sozler():
    for p in YER:
        l = iyilestir._json(p, None)
        if isinstance(l, list):
            return [x for x in l if isinstance(x, dict) and x.get("ad") and x.get("sozler")]
    return []


def bekleyen():
    """Sırada denenmemiş gerçek söz var mı (kullanıcının sözü, programın kendi denemesinden önce gelir)."""
    try:
        var = {(y["ad"], y["surum"]) for y in iyilestir._json(_yer(), {"sonuclar": []})["sonuclar"]}
        return any((z["ad"], z.get("surum") or SURUM) not in var for z in sozler())
    except Exception:      # noqa: BLE001
        return False


def gozle():
    """Kendi denemesi sürerken gerçek söz gelirse deneme bırakılır (25 dakika bekletmesin)."""
    import threading
    from . import gelisim

    def bak():
        while gelisim._D.get("b") is None and gelisim._D.get("suruyor") is not True and time.time() - t0 < 5:
            time.sleep(.2)
        while gelisim._D.get("suruyor"):
            if bekleyen():
                gelisim.birak()
                return
            time.sleep(15)
    t0 = time.time()
    threading.Thread(target=bak, name="ham-gozle", daemon=True).start()


def adim(isci):
    """Döner: deneme sürüyor mu (sürerken kendi başka çalışması başlamaz)."""
    s = time.time()
    if s - _S["bak"] < 4:
        return bool(_S.get("suren"))
    _S["bak"] = s
    d = iyilestir._json(_yer(), {"sonuclar": []})
    x = next((y for y in d["sonuclar"] if y.get("durum") == "suruyor"), None)
    _S["suren"] = bool(x)
    try:
        if x:
            return _surdur(isci, d, x, s)
        if s < _S["dur"] or not ayar.telefon("kendini_gelistir"):
            return False
        kenara.adim()      # 2.9.43: baştan sorulacak sözden önce eski denemenin izi kalkar
        var = {(y["ad"], y["surum"]) for y in d["sonuclar"]}
        y = next((z for z in sozler() if (z["ad"], z.get("surum") or SURUM) not in var), None)
        if not y:
            _S["suren"] = linux_masa.bir_kez() or gozcu.olc(isci) or yanilgi_teyit.adim(isci) or anla_sinav.adim(isci) or dil(isci) or anlama(isci)
            return _S["suren"]
        x = {"ad": y["ad"], "surum": y.get("surum") or SURUM, "sozler": list(y["sozler"]), "oturum": "deneme-%s" % (re.sub(r"\D", "", str(y.get("oturum") or "")) or "%d" % s), "sira": 0, "konusma": [], "basla": s, "durum": "suruyor"}
        if not _yolla(isci, x):
            _S["dur"] = s + 120
            return False
        d["sonuclar"].append(x)
        iyilestir._yaz(_yer(), d)
        _S["suren"] = True
        return True
    except Exception as h:      # noqa: BLE001
        log.warning("ham söz: %s", h)
        _S["dur"] = s + 300
        if x:
            x.update(durum="yarida", neden=str(h)[:200])
            iyilestir._yaz(_yer(), d)
        _S["suren"] = False
        return False


def anlama(isci):
    """2.9.32: kullanıcının «öyle demedim» dediği gerçek sözler yalnız ANLATTIRILIR, iş yapılmaz. Düzeltmesi verilmeden ne anladığı yazılır; doğru mu diye insan bakar.
    Başka modele geçilince aynı sözler yeniden sorulur (sonuç model adıyla tutulur). Döner: sürüyor mu."""
    if time.time() - _S.get("anlama_t", 0) < 600:
        return False
    from . import dersler, niyet
    y = iyilestir._json(iyilestir.kl("ANLAMA.json"), {"l": []})
    mo = dersler.model_adi()
    var = {(x["model"], x["surum"].rsplit(".", 1)[0], x["soz"]) for x in y["l"]}
    k = next((x for x in isci.depo.istek("GET", "/api/ekip/isci/sozler").get("sozler") or [] if (mo, SURUM.rsplit(".", 1)[0], x["soz"]) not in var), None)
    if not k or not isci.model_ac():
        _S["anlama_t"] = time.time()
        return False
    n = niyet.anla(k["soz"], isci.model)
    y["l"] = (y["l"] + [{"model": mo, "surum": SURUM, "soz": k["soz"], "duzeltme": k["duzeltme"], "gizli": k.get("gizli"), "anladigi": niyet.yazi(n) if n else "", "sorular": (n or {}).get("sorular", [])}])[-600:]
    iyilestir._yaz(iyilestir.kl("ANLAMA.json"), y)
    return True


def dil(isci):
    """Türkçe ölçümü: aynı sorular ayrı örnekleme değerleriyle sorulur, cevaplar iyilestirme/DIL.json'a yazılır (not verilmez). Her turda bir soru. Döner: sürüyor mu."""
    d = next((x for x in (iyilestir._json(p.with_name("dil.json"), None) for p in YER) if isinstance(x, dict)), None)
    if not d or not d.get("sorular"):
        return False
    y = iyilestir._json(iyilestir.kl("DIL.json"), {"ad": "", "l": []})
    if y.get("ad") != d.get("ad"):
        y = {"ad": d.get("ad"), "l": []}
    var = {(x["o"], x["s"]) for x in y["l"]}
    k = next(((o, s) for s in range(len(d["sorular"])) for o in range(len(d["ornekler"])) if (o, s) not in var), None)
    if not k or not isci.model_ac():
        return False
    from . import llm
    c = (isci.model or llm.Model()).sohbet([{"role": "system", "content": d.get("sistem") or "Türkçe, kısa ve net cevap ver."}, {"role": "user", "content": d["sorular"][k[1]]}], dusunme="low", butce=1024, en_cok=2048, sure=90, ornek=d["ornekler"][k[0]])
    y["l"].append({"o": k[0], "s": k[1], "cevap": c.icerik})
    iyilestir._yaz(iyilestir.kl("DIL.json"), y)
    return True


def _yolla(isci, x):
    m = x["sozler"][x["sira"]]
    c = isci.depo.istek("POST", "/api/ekip/isci/konus", {"metin": m, "oturum": x["oturum"]}, sure=90)
    if c.get("mesgul"):      # kullanıcı az önce konuştu: deneme onun sözüne karışmaz
        return False
    x["konusma"].append({"ben": m, "t": time.strftime("%H:%M:%S")})
    x["sira"] += 1
    return True


def suruyor():
    """2.9.48: kullanıcının gerçek sözüyle yapılan bir iş sürüyor mu (kendi süre sınırı içinde)?"""
    d = iyilestir._json(_yer(), {"sonuclar": []})
    return any(y.get("durum") == "suruyor" and time.time() - (y.get("basla") or 0) < 5 * 3600 for y in d["sonuclar"])


def durdur_istendi():
    """Listede «dur» denen deneme şu an sürüyor mu? İş sürerken adim() çalışmaz; gözcü 10 saniyede bir sorar (iş 279'da «dur» beklemede kalmıştı)."""
    x = next((y for y in iyilestir._json(_yer(), {"sonuclar": []})["sonuclar"] if y.get("durum") == "suruyor"), None)
    return bool(x) and any(z.get("dur") and z["ad"] == x["ad"] and (z.get("surum") or SURUM) == x["surum"] for z in sozler())


def kaldi(isci, l):
    """Bu konuşmada açılan son iş kontrolden kaldı mı?"""
    i = next((y["is_id"] for y in reversed(l) if y.get("is_id") and y["beyin"] == "pc"), None)
    return bool(i) and (isci.depo.is_durumu(i) or {}).get("durum") in ("danisma", "basarisiz")


def _surdur(isci, d, x, s):
    c = isci.depo.istek("GET", "/api/ekip/isci/konus?oturum=" + x["oturum"])
    l = [y for y in c.get("mesajlar") or [] if y["rol"] == "jarvis"]
    x["cevaplar"] = [{"cevap": y["metin"][:1500], "beyin": y["beyin"], "is": y.get("is_id"), "t": str(y["zaman"])[-8:]} for y in l]
    z = next((q for q in sozler() if q["ad"] == x["ad"] and (q.get("surum") or SURUM) == x["surum"]), {})
    sinir = min(8 * 3600, max(SINIR, int(z.get("sinir_dk") or 0) * 60))      # 2.9.32: büyük görevler saatler sürebilir
    if z.get("dur") and not x.get("durduruldu"):      # 2.9.37: boşa giden deneme listeden durdurulabilir
        isci.depo.istek("POST", "/api/ekip/isci/konus", {"iptal": True, "oturum": x["oturum"]})
        x.update(durduruldu=True, sozler=x["sozler"][:x["sira"]])
    if any(y["beyin"] == "bekliyor" for y in l) and s - x["basla"] < sinir:
        iyilestir._yaz(_yer(), d)
        return True
    if l and l[-1]["beyin"] == "niyet" and s - x["basla"] < sinir:      # 2.9.32: Egemen soru sorduysa sıradaki söz CEVAP yerine geçmez; cevap yazılana kadar beklenir
        cv = list(z.get("cevaplar") or [])
        x["soru"] = l[-1]["metin"][-700:]
        if x.get("cev", 0) < len(cv):
            m = cv[x.get("cev", 0)]
            if not isci.depo.istek("POST", "/api/ekip/isci/konus", {"metin": m, "oturum": x["oturum"]}, sure=90).get("mesgul"):
                x["konusma"].append({"ben": m, "t": time.strftime("%H:%M:%S")})
                x["cev"] = x.get("cev", 0) + 1
                x.pop("soru", None)
        iyilestir._yaz(_yer(), d)
        return True
    if x["sira"] < len(x["sozler"]) and kaldi(isci, l):      # 2.9.37 (iş 276): ilk iş kaldıysa «şunu da ekle» sözü yanlış işin üstüne gitmez; 25 dakika boşa çalışılmıştı
        x.update(kesildi="ilk iş kontrolden geçmedi; sonraki söz gönderilmedi")
        x["sozler"] = x["sozler"][:x["sira"]]
    if x["sira"] < len(x["sozler"]) and s - x["basla"] < sinir:
        _yolla(isci, x)
        iyilestir._yaz(_yer(), d)
        return True
    x.update(durum="bitti", sn=round(s - x["basla"]))
    iyilestir._yaz(_yer(), d)
    log.info("ham söz «%s» bitti (%d sn)", x["ad"], x["sn"])
    var = {(y["ad"], y["surum"]) for y in d["sonuclar"]}      # 2.9.27: sırada söz varken araya 25 dakikalık deneme girmesin (25.12: H1'den sonra 12 dakika boşa beklendi)
    _S["suren"] = any((z["ad"], z.get("surum") or SURUM) not in var for z in sozler())
    return _S["suren"]
