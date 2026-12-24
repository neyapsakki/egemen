"""2.7 — Boş zamanda kendini geliştirme (işletme sahibi 24.12.2026: «Kendi kendine optimize etsin, iyileştirsin»).

Bilgisayar 15 dakikadır boşsa ve kimse kullanmıyorsa son günlerde kalan ya da çok uzayan bir işine döner, takıldığı yeri bulur, kendi aracını atölyede (iyilestir.py) düzeltir.
Sınırları: günde en çok 3 kez, her biri en çok 20 dakika; yeni iş ya da soru gelince hemen bırakır. İşin kendisini yeniden yapmaz, kimseye bir şey göndermez, telefona iş düşürmez.
Araç (.py) değişikliği yalnız denemesiyle konur; beceri yazıları bu sırada DEĞİŞMEZ, öneriye yazılır (insan bakar): bir kez, tek işten çıkan yanlış ders bütün işleri bozmuştu."""
import json
import logging
import os
import re
import threading
import time

from . import ayar, iyilestir

log = logging.getLogger("ekip.gelisim")
BEKLE_SN, GUNLUK, SURE_SN, YAVAS_SN = 900, 3, 1200, 600
_D = {"suruyor": False, "b": None}

ISTEM = """Bu, işletme sahibinden gelen bir iş DEĞİL; boş zamanda kendini geliştirme çalışması. Aşağıdaki işini zor yaptın. İşi yeniden yapma; NEDEN zorlandığını bul ve bir daha zorlanmayacak hâle gel.

ESKİ İŞ (no %(no)s, %(dk).1f dakika, %(sonuc)s):
%(metin)s

GEÇEMEYEN YERLER:
%(eksik)s

EN ÇOK YİNELENEN / HATA VEREN ADIMLAR:
%(adim)s

Kaydı: %(kayit)s

Yapılacak: 1) Nedeni kayıttan bul, küçük bir denemeyle kendin üret. 2) Neden kendi aracındaysa (uzman klasöründeki bir .py) atölyede TEK küçük düzeltme yap ve denemesiyle bırak: python -m bilgin_ekip.iyilestir al / dene. 3) Neden bilgi eksiğiyse ya da başka bir dosyadaysa düzeltme yapma, öneri yaz: python -m bilgin_ekip.iyilestir oneri "nerede, ne ters gitti, doğrusu ne (denenmiş komut ya da örnekle)". 4) Neden işin kendisindeyse (eksik bilgi, imkânsız istek) hiçbir şey değiştirme, bunu söyle.
Cevap: en çok dört cümle: neden zorlanmışım, ne yaptım, şimdi ne değişti."""


def suruyor():
    return _D["suruyor"]


def birak():
    """Yeni iş ya da soru geldi."""
    if _D["b"] is not None:
        _D["b"].iptal = True


def _defter():
    d = iyilestir._json(iyilestir.kl("gelisim.json"), {})
    return {"bakilan": list(d.get("bakilan") or [])[-300:], "gunler": dict(list((d.get("gunler") or {}).items())[-10:])}


def aday(simdi=None):
    """Son 7 günün en öğretici işi: önce kalanlar, sonra çok uzayanlar; her işe bir kez bakılır. (klasör, kayıt) ya da None"""
    simdi, bakilan, l = simdi or time.time(), set(_defter()["bakilan"]), []
    for p in ayar.ISLER.glob("*/kayit.json"):
        try:
            if not p.parent.name.isdigit() or p.parent.name in bakilan or simdi - p.stat().st_mtime > 7 * 86400 or p.stat().st_size > 8_000_000:
                continue
            k = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        kaldi = (k.get("kapi") or {}).get("gecti") is False
        sn = float(k.get("sure_sn") or 0)
        if k.get("durum") == "iptal" or (k.get("motor") or {}).get("durma_nedeni") in ("iptal", "altyapi_hatasi") or not (kaldi or sn > YAVAS_SN) or len((k.get("motor") or {}).get("adimlar") or []) < 5:
            continue
        l.append((kaldi, sn, p.parent, k))
    return max(l, key=lambda x: x[:2])[2:] if l else None


def is_yaz(kl_, k):
    """Kayıttan geliştirme işinin metni."""
    is_ = k.get("is") if isinstance(k.get("is"), dict) else {"metin": str(k.get("is") or "")}
    say = {}
    for x in (k.get("motor") or {}).get("adimlar") or []:
        a = (str(x.get("arac")), re.sub(r"\s+", " ", str(x.get("hedef") or ""))[:110])
        n, h, c = say.get(a, (0, 0, ""))
        say[a] = (n + 1, h + bool(x.get("hata")), re.sub(r"\s+", " ", str(x.get("cikti") or ""))[:160] if x.get("hata") or not c else c)
    l = sorted(say.items(), key=lambda x: (-x[1][1], -x[1][0]))[:8]
    kaldi = (k.get("kapi") or {}).get("gecti") is False
    from .guvenlik import gizli_temizle
    return gizli_temizle(ISTEM % {"no": kl_.name, "dk": float(k.get("sure_sn") or 0) / 60, "sonuc": "kontrolden geçemedi" if kaldi else "geçti ama çok uzun sürdü", "metin": is_.get("metin", "")[:1500],
                                  "eksik": "\n".join("- " + str(x)[:400] for x in (k.get("kapi") or {}).get("eksikler") or [])[:2500] or "- yok (yalnız süre uzadı)",
                                  "adim": "\n".join("- %s ×%d%s: %s → %s" % (a, n, ", %d hata" % h if h else "", t, c) for (a, t), (n, h, c) in l) or "- yok", "kayit": kl_ / "kayit.json"})


def uygun(son_is, simdi=None):
    """Şimdi başlanır mı? son_is: son işin bittiği an."""
    simdi = simdi or time.time()
    if _D["suruyor"] or simdi - son_is < BEKLE_SN or not ayar.telefon("kendini_gelistir") or iyilestir.bekleyen_var():
        return False
    if int(_defter()["gunler"].get(time.strftime("%Y-%m-%d", time.localtime(simdi))) or 0) >= GUNLUK:
        return False
    from . import masa, uyku
    try:
        return not uyku.moonlight() and (not ayar.WINDOWS or masa.bosta_sn() > 600)
    except Exception:      # noqa: BLE001 — oturum kapalı: başında kimse yok
        return True


def calistir(isci):
    """İş döngüsünde, kuyruk boşken çağrılır. Döner: çalıştı mı."""
    a = aday()
    if not a:
        return False
    kl_, k = a
    d = _defter()
    g = time.strftime("%Y-%m-%d")
    d["bakilan"].append(kl_.name)
    d["gunler"][g] = int(d["gunler"].get(g) or 0) + 1
    iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
    from .araclar import Baglam
    no = "gelisim-%s" % kl_.name
    b = Baglam(no, ayar.ISLER / no, olay=lambda m, t="adim": False)
    b.gece_denemesi = True      # kimse yok: onay isteyen adım yapılmaz
    eski = {x: os.environ.get(x) for x in ("BILGIN_GECE", "BILGIN_GELISIM")}
    os.environ.update(BILGIN_GECE="1", BILGIN_GELISIM="1")
    s = threading.Timer(SURE_SN, birak)
    s.daemon = True
    _D.update(suruyor=True, b=b)
    t = time.time()
    try:
        s.start()
        log.info("boşta: kendini geliştirme, iş %s", kl_.name)
        if not isci.model_ac():
            return False
        r = isci._asil_is({"id": no, "metin": is_yaz(kl_, k), "tur": "kod", "kim": "Kendini geliştirme", "_sinav": True}, b)
        iyilestir.gunluk("ÇALIŞMA iş %s (%.0f sn): %s" % (kl_.name, time.time() - t, "yarıda bırakıldı" if b.iptal else str(r.get("sonuc"))[:500]))
        return True
    except Exception:      # noqa: BLE001
        log.warning("kendini geliştirme", exc_info=True)
        return True
    finally:
        s.cancel()
        _D.update(suruyor=False, b=None)
        for x, v in eski.items():
            os.environ.pop(x, None) if v is None else os.environ.__setitem__(x, v)
