"""2.9.44 — Anlama sınavı: Egemen, normal konuşan birinin sözünü İLK SEFERDE doğru anlıyor mu?

İşletme sahibi 25.12.2026: «Herkes uygulama yapıyor. Ama promptlarda sorun var; normal, doğal insan diliyle Türkçeyi anlamada. Bunu çözmemiz lazım. Düzelt, sonra AYNI promptu bir daha ver.»
Sözler kullanıcının GERÇEK sözleridir, düzeltilmeden verilir; programla gelmez, GitHub'a gitmez: <EgemenAI-kaynak>/ham-soz/anlama.json
  {"tur": "1", "l": [{"ad": "…", "sozler": ["ilk söz", "sonraki"], "beklenen": "ne istediği", "yanlis": "en olası yanlış anlama"}]}
Her söz temiz sohbette, telefondaki yoldan sorulur (iş, not, hatırlatma gerçekten yapılmaz). İş açılacak sözde ayrıca ne anladığı yazdırılır. «beklenen» Egemen'e gösterilmez; cevaba iki ayrı soruyla bakılır.
Tur adı değişince aynı sözler baştan sorulur: düzeltme işe yaradı mı, eskiden doğru olan bozuldu mu görülür. Sonuç: iyilestirme/ANLAMA-SINAVI.json"""
import base64
import logging
import re
import time
from pathlib import Path

from . import SURUM, ayar, iyilestir


def _ac(s):
    """«beklenen» dosyada açık durmaz: Egemen klasörü tararken cevabı görmesin (b64: ile başlarsa çözülür)."""
    return base64.b64decode(s[4:]).decode("utf-8") if str(s or "").startswith("b64:") else str(s or "")

log = logging.getLogger("ekip.anla")
_S = {"i": None, "dur": 0.0}


def _dosya():
    d = iyilestir._json(Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "anlama.json", None)
    return d if isinstance(d, dict) and isinstance(d.get("l"), list) else {"l": []}


def _bitir(isci, x, i, cevap, anladi=""):
    from .yanilgi_teyit import uyuyor
    y = iyilestir._json(iyilestir.kl("ANLAMA-SINAVI.json"), {"l": []})
    k = {"dogrusu": _ac(x["beklenen"]), "anladigim": _ac(x.get("yanlis")) or "yok"}
    ok = uyuyor(isci.model, k, " / ".join(x["sozler"]), (anladi or cevap)) if (anladi or cevap) else False
    # 2.9.56: tek hakem aynı cevaba bir turda «doğru», ötekinde «yanlış» dedi (A19). Başka aileden ikinci yapay zekâ da okur; anlaşamazlarsa «kararsız» yazılır, insan bakar.
    iki = None
    if anladi or cevap:
        try:
            from .gozcu import ikinci_goz
            g = ikinci_goz()
            iki = uyuyor(g, k, " / ".join(x["sozler"]), (anladi or cevap)) if g else None
        except Exception:      # noqa: BLE001
            log.info("ikinci hakem yok", exc_info=True)
    y["l"] = (y["l"] + [{"tur": i["tur"], "ad": x["ad"], "surum": SURUM, "dogru": ok, "ikinci": iki, "kararsiz": iki is not None and iki != ok, "cevap": cevap[:900], "anladi": anladi[:900], "sn": round(time.time() - i["bas"])}])[-900:]
    iyilestir._yaz(iyilestir.kl("ANLAMA-SINAVI.json"), y)
    _S["i"] = None
    return True


def adim(isci):
    """Boştayken, her turda bir adım. Döner: sürüyor mu."""
    s = time.time()
    if s < _S["dur"]:
        return False
    try:
        i = _S["i"]
        if i is None:
            d = _dosya()
            tur = str(d.get("tur") or SURUM)
            var = {x["ad"] for x in iyilestir._json(iyilestir.kl("ANLAMA-SINAVI.json"), {"l": []})["l"] if x["tur"] == tur}
            x = next((x for x in d["l"] if isinstance(x, dict) and x.get("ad") and x.get("sozler") and x.get("beklenen") and x["ad"] not in var), None)
            if not x or not isci.model_ac():
                return False
            _S["i"] = {"x": x, "tur": tur, "n": 0, "bekle": False, "oturum": "deneme-77%d" % (int(s * 1000) % 10 ** 10), "t": s, "bas": s}
            return True
        x = i["x"]
        if not i["bekle"]:
            if isci.depo.istek("POST", "/api/ekip/isci/konus", {"metin": x["sozler"][i["n"]], "oturum": i["oturum"]}, sure=90).get("mesgul"):
                _S.update(i=None, dur=s + 60)
                return False
            i.update(bekle=True, n=i["n"] + 1, t=s)
            return True
        l = [y for y in isci.depo.istek("GET", "/api/ekip/isci/konus?oturum=" + i["oturum"]).get("mesajlar") or [] if y["rol"] == "jarvis"]
        if (len(l) < i["n"] or l[-1]["beyin"] == "bekliyor") and s - i["t"] < 240:
            return True
        cevap = l[-1]["metin"] if l and l[-1]["beyin"] != "bekliyor" else ""
        if cevap and len(x["sozler"]) == 1 and len(l) > 1:      # 2.9.58: bir sözde iki istek → iki cevap; hakem ikisini de görsün
            cevap = "\n\n".join(y["metin"] for y in l)
        if i["n"] < len(x["sozler"]):
            i["bekle"] = False
            return True
        anladi = ""
        if re.search(r"\[deneme\] (?:Şu işi başlatırdım|Yapacağım: \{\"tur\": \"(?:is|pc_is)\")", cevap):      # iş olacaktı: işe başlamadan ne anladığı
            from . import niyet
            soz = x["sozler"][0] + "".join("\n\nSonradan söylediğim: " + z for z in x["sozler"][1:])
            n = niyet.anla(soz, isci.model, niyet.ara(soz, isci.depo), True)
            anladi = (niyet.yazi(n) + ("\nSoracağım: " + " / ".join(n["sorular"]) if n["sorular"] else "")) if n else "(ne anladığını yazamadı)"
        return _bitir(isci, x, i, cevap, anladi)
    except Exception as h:      # noqa: BLE001 — sınav olmazsa öteki işler sürer
        log.info("anlama sınavı: %s", h)
        _S.update(i=None, dur=s + 120)
        return False
