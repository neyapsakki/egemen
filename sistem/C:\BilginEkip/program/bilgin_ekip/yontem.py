"""2.9.35 — Yöntem defteri: yaptığı işin MANTIĞI bir yere yazılır, sonraki işte oradan okunur.

İşletme sahibi 25.12.2026: «Yaptığı şeylerin yöntemi de bir yere kaydetsin, oraya okusun. Ama aynı şeyleri tekrarlamasın. Ezbere gitmesin. Farklı yerlerde sorunlar çıktığında da o yöntem gerekiyorsa orada da uygulayabilsin.»
Ders defteri (dersler.py) yalnız aynı işte ya da aynı hata yazısı görülünce ders verir; başka işe geçmez. Burada geçiş vardır, üç kilitle:
  * Karta çözüm değil MANTIK yazılır: belirti · ilke · nerede · nerede değil · kanıt. Dosya adı, sayı, hazır kod giren kart geri çevrilir.
  * İşten önce model kart başlıklarına bakar; en çok iki kart seçer ve bu işe NEDEN uyduğunu yazar. Neden yazamadığı ya da «nerede değil»e giren kart verilmez.
  * Sonuç KESİN kontrolle sayılır. Teyit edilmemiş (silinip baştan yapılmamış) kart yalnız kendi işinde denenir; üç kez yaramayan kaldırılır.
Kartlar `<BilginEkip>/yontemler.json`, okunur hâli `YONTEMLERIM.md`. Dışarıdan öğretilen kart: `<EgemenAI-kaynak>/ham-soz/yontemler.json`."""
import json
import logging
import re
import threading
import time
from pathlib import Path

from . import ayar, guvenlik
from .beceri import kelimeler
from .llm import json_cikar

log = logging.getLogger("ekip.yontem")
EN_COK, GOSTER = 60, 15
ALAN = ("ad", "belirti", "ilke", "nerede", "degil", "kanit")
_kilit = threading.Lock()
_OZEL = re.compile(r"(?i)[a-z]:\\|https?://|\b[\w-]+\.(?:py|js|html?|cmd|ps1|tsx?|json|apk|xlsx|docx|mp4)\b|```|\biş \d+\b")
CIKAR = """Bir iş önce kontrolden kaldı, sonra düzeltilince geçti. Buradan BAŞKA işlerde de kullanılabilecek yöntemi çıkar.
Ezber değil mantık yaz: dosya adı, klasör, sayı, kod, bu işin adı geçmesin. İşe özelse ya da herkesin bildiği öğütse («dikkat et», «dene») {"yok": true} yaz.
Yalnız JSON: {"ad": "üç beş kelimelik ad", "belirti": "ne görülünce akla gelsin", "ilke": "neden böyle oluyor ve ne yapılır; tek iki cümle", "nerede": "hangi tür işlerde kullanılır", "degil": "benzeyen ama kullanılmayacak durum", "kanit": "yöntemin işe yaradığı nasıl denenir"}"""
SEC = """Sana bir iş verildi. Aşağıda daha önce öğrendiğin yöntemler var. Bu işe GERÇEKTEN uyanı seç; benzer kelime geçmesi yetmez, işin zorluğu aynı mantıkta olmalı.
Çoğu işte hiçbiri uymaz; o zaman boş liste yaz. «Kullanılmaz» yazan durum bu işe uyuyorsa seçme. En çok iki.
Yalnız JSON: {"secilen": [{"no": 1, "neden": "bu işin hangi yerinde, neden gerekiyor", "uygula": "bu işte nasıl uygulayacağım"}]}"""


def _yer():
    return Path(str(ayar.KOK)) / "yontemler.json"


def _disari():
    return Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "yontemler.json"


def _json(p):
    try:
        l = json.loads(Path(p).read_text(encoding="utf-8-sig"))
        return [x for x in l if isinstance(x, dict)] if isinstance(l, list) else []
    except (OSError, ValueError):
        return []


def _yaz(l):
    p = _yer()
    g = p.with_suffix(".yeni")
    g.write_text(json.dumps(l, ensure_ascii=False, indent=1), encoding="utf-8")
    g.replace(p)
    try:
        (p.parent / "YONTEMLERIM.md").write_text("# Öğrendiğim yöntemler\n" + "".join(
            "\n## %d. %s\n\nDurum: %s · işe yaradı %d · yaramadı %d\n\n- Ne görünce: %s\n- Mantığı: %s\n- Nerede: %s\n- Nerede değil: %s\n- Nasıl kanıtlanır: %s\n" % (
                x["no"], x["ad"], DE[x["durum"]], x.get("yaradi", 0), x.get("yaramadi", 0), x["belirti"], x["ilke"], x["nerede"], x["degil"], x["kanit"]) for x in l if x["durum"] != "kalkti"), encoding="utf-8")
    except OSError:
        pass


DE = {"yeni": "daha teyit edilmedi", "ogrendi": "teyit edildi: silindi, baştan kendisi yaptı", "kalkti": "yaramadı, kaldırıldı"}


def temiz(d):
    """Kart kurallara uyuyor mu? Döner: kart ya da None."""
    if not isinstance(d, dict) or d.get("yok"):
        return None
    k = {a: re.sub(r"\s+", " ", guvenlik.gizli_temizle(str(d.get(a) or ""))).strip()[:80 if a == "ad" else 420] for a in ALAN}
    if any(len(k[a].split()) < (2 if a == "ad" else 3) for a in ALAN) or any(_OZEL.search(k[a]) for a in ALAN) or len(k["ilke"].split()) < 6:
        return None
    return k


def _benzer(a, b):
    a, b = set(kelimeler(a)), set(kelimeler(b))
    return bool(a and b) and len(a & b) / len(a | b) >= .5


def liste():
    """Defter + dışarıdan öğretilen kartlar (yeni geldiyse deftere alınır)."""
    with _kilit:
        l = _json(_yer())
        say = len(l)
        for d in _json(_disari()):
            k = temiz(d)
            e = next((x for x in l if x["ad"].lower() == (k or {}).get("ad", "").lower()), None)
            if k and e is None:
                l.append(dict(k, no=max([x["no"] for x in l] or [0]) + 1, durum="yeni", kaynak="ogretildi", soz=str(d.get("soz") or "")[:1500], yaradi=0, yaramadi=0, t=time.strftime("%d.%m.%Y %H:%M")))
        if len(l) != say:
            _yaz(l)
        return l


def ekle(d, soz=""):
    k = temiz(d)
    if not k:
        return None
    l = liste()
    with _kilit:
        if any(_benzer(x["ilke"] + " " + x["belirti"], k["ilke"] + " " + k["belirti"]) for x in l):      # aynı şey ikinci kez yazılmaz
            return None
        no = max([x["no"] for x in l] or [0]) + 1
        l.append(dict(k, no=no, durum="yeni", kaynak="kendi", soz=str(soz)[:1500], yaradi=0, yaramadi=0, t=time.strftime("%d.%m.%Y %H:%M")))
        if len(l) > EN_COK:
            l.sort(key=lambda x: (x["durum"] == "kalkti", x["durum"] == "yeni", -(x["yaradi"] - x["yaramadi"])))
            l = sorted(l[:EN_COK], key=lambda x: x["no"])
        _yaz(l)
        return no


def _ayni_is(a, b):
    a, b = {w[:5] for w in kelimeler(a)}, {w[:5] for w in kelimeler(b)}
    return bool(a and b) and len(a & b) / min(len(a), len(b)) >= .6


def adaylar(metin):
    """Teyitli kartlar her işte aday; teyitsiz kart yalnız kendi işi baştan yapılırken."""
    l = [x for x in liste() if x["durum"] == "ogrendi" or x["durum"] == "yeni" and x.get("soz") and _ayni_is(metin, x["soz"])]
    l.sort(key=lambda x: (x["durum"] == "ogrendi", -(x["yaradi"] - x["yaramadi"])))
    return l[:GOSTER]


def sec(metin, model, anladigi=""):
    """Döner: [(kart, neden, uygula)] en çok iki."""
    l = adaylar(metin)
    if not l or model is None:
        return []
    try:
        j = json_cikar(model.sohbet([{"role": "system", "content": SEC}, {"role": "user", "content": "İŞ:\n%s\n%s\n\nYÖNTEMLERİN:\n%s" % (metin[:3000], ("\nNE ANLADIN: " + anladigi[:600]) if anladigi else "", "\n".join(
            "%d. %s — ne görünce: %s · mantığı: %s · nerede: %s · KULLANILMAZ: %s" % (x["no"], x["ad"], x["belirti"], x["ilke"], x["nerede"], x["degil"]) for x in l))}],
            dusunme="low", butce=768, en_cok=2000, sure=120, json_kip=True, dil_denetimi=False).icerik) or {}
    except Exception as h:      # noqa: BLE001 — defter okunamazsa iş yine yapılır
        log.info("yöntem seçilemedi: %s", h)
        return []
    s = []
    for y in j.get("secilen") or [] if isinstance(j, dict) else []:
        try:
            x = next((x for x in l if x["no"] == int(y.get("no"))), None)
        except (TypeError, ValueError, AttributeError):
            continue
        neden = re.sub(r"\s+", " ", str(y.get("neden") or "")).strip()
        if x and len(neden.split()) >= 4 and all(x is not z[0] for z in s):
            s.append((x, neden[:300], re.sub(r"\s+", " ", str(y.get("uygula") or "")).strip()[:300]))
    return s[:2]


def istem(s):
    return "" if not s else "\n\nDAHA ÖNCE ÖĞRENDİĞİN YÖNTEM (hazır çözüm değil, mantık; bu işin kendi durumuna göre uygula, işe uymadığını görürsen bırak ve nedenini yaz):\n" + "\n".join(
        "- %s: %s Kullanılmaz: %s Kanıtı: %s\n  Bu işte neden: %s\n  Nasıl: %s" % (x["ad"], x["ilke"], x["degil"], x["kanit"], n, u or "işe göre karar ver") for x, n, u in s)


def sonuc(nolar, gecti, bastan=True):
    """Kesin kontrol sonucu. Teyitsiz kart, işi BAŞTAN yaptırıp geçirdiyse teyitlidir; yarım işin üstüne düzeltme (bastan=False) teyit sayılmaz."""
    if not nolar:
        return
    l = liste()
    with _kilit:
        for x in l:
            if x["no"] in nolar:
                x["yaradi" if gecti else "yaramadi"] += 1
                if gecti and bastan and x["durum"] == "yeni":
                    x.update(durum="ogrendi", teyit=time.strftime("%d.%m.%Y %H:%M"))
                elif x["yaramadi"] >= 3 and x["yaramadi"] > x["yaradi"]:
                    x["durum"] = "kalkti"
        _yaz(l)


def cikar(is_, model, ilk, son):
    """Kalıp sonra geçen işten yöntem. Döner: kart adı ya da None."""
    if model is None or not ilk or ilk.get("gecti") or not (son or {}).get("gecti"):
        return None
    try:
        d = json_cikar(model.sohbet([{"role": "system", "content": CIKAR}, {"role": "user", "content": "İŞ: %s\n\nÖNCE KALANLAR:\n%s\n\nSONRA GEÇEN KANIT:\n%s" % (
            str(is_.get("metin") or "")[:900], "\n".join("- " + str(e)[:400] for e in ilk.get("eksikler", [])[:6]), "\n".join(str(e)[:300] for e in son.get("kanit", [])[-6:]))}],
            dusunme="low", butce=768, en_cok=1500, sure=120, json_kip=True, dil_denetimi=False).icerik)
    except Exception as h:      # noqa: BLE001
        log.info("yöntem çıkarılamadı: %s", h)
        return None
    return d["ad"] if ekle(d, is_.get("metin") or "") else None
