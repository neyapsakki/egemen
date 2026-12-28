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

from . import SURUM, ayar, iyilestir, onar, surec

log = logging.getLogger("ekip.gelisim")
BEKLE_SN, GUNLUK, SURE_SN, YAVAS_SN = 900, 3, 1200, 600
_D = {"suruyor": False, "b": None, "sira": None}
HEMEN_GUNLUK, TEKRAR_SN = 25, 900
UZUN_SN = 420      # 2.9.9: bundan uzun süren işin tekrarı, sıradaki işi bekletmez (iş 207, 209: 24 dakikalık iki tekrar geceyi yedi)
SIKAYET = re.compile(r"(?i)yanlış|hata|olma(?:dı|mış)|değil|bozuk|eksik|çalışmıyor|istemişti|beğenme|düzelt|kötü|saçma|böyle\s+iste|neden\s+böyle")
KENDINI = re.compile(r"(?i)kendi(?:ni|\s+(?:kod|hata|yanlış|kaynak)\w*).{0,60}?\b(?:düzelt|iyileştir|gider|onar|geliştir)\w*")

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


def birak(kesin=True):
    """Yeni iş ya da soru geldi. kesin=False: bekleyen işin kimin olduğu bilinmiyor (eski Depo); birkaç dakikalık hemen-onarım kesilmez, boş zaman çalışması kesilir."""
    if _D["b"] is not None and (kesin or not _D.get("hemen")):
        _D["b"].iptal, _D["birak"] = True, True


def kanit_birak():
    """Sıraya iş girdi: süren yalnız kanıt denemesiyse bırakılır, düzeltme yerinde durur."""
    if _D.get("kanit") and _D["b"] is not None and not _D["b"].iptal:
        _D["b"].iptal, _D["birak"] = True, True
        return True
    return False


def _defter():
    d = iyilestir._json(iyilestir.kl("gelisim.json"), {})
    return {"bakilan": list(d.get("bakilan") or [])[-300:], "gunler": dict(list((d.get("gunler") or {}).items())[-10:]), "kanit_bekleyen": list(d.get("kanit_bekleyen") or []), "sirada": [list(x) for x in d.get("sirada") or []]}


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


# ------------------------------------------------------------------ 2.7.7: yanlışını hemen düzelt, aynı işle kanıtla
def _kayit(no):
    try:
        k = json.loads((ayar.ISLER / str(no) / "kayit.json").read_text(encoding="utf-8"))
        return None if k.get("durum") == "suruyor" else k      # iş daha bitmemiş
    except (OSError, ValueError):
        return None


def not_al(is_):
    """İş bitti. Kontrolden geçemediyse, çok uzadıysa ya da kullanıcı «olmadı» deyip düzelttirdiyse onarım sırasına girer."""
    try:
        no, k = str(is_.get("id")), _kayit(is_.get("id"))
        if not k or is_.get("tur") in ("sohbet", "toplanti") or k.get("durum") == "iptal" or (k.get("motor") or {}).get("durma_nedeni") in ("iptal", "altyapi_hatasi") or not ayar.telefon("kendini_gelistir"):
            return
        tal = str(is_.get("talimat") or "")
        sik = tal[-1200:] if tal and SIKAYET.search(tal) else ""
        kaldi, sn = (k.get("kapi") or {}).get("gecti") is False, float(k.get("sure_sn") or 0)
        if kaldi and k.get("durum") in ("danisma", "teslim", "dogrulanamadi"):      # 2.9: geçene kadar listesi
            from . import hedef
            hedef.ekle(k, no)
        if (sik or kaldi or sn > YAVAS_SN) and len((k.get("motor") or {}).get("adimlar") or []) >= 3 and not (no in _defter()["bakilan"] and not sik) and not KENDINI.search(onar.metin_al(k)):
            _D["sira"] = (no, sik)
            d = _defter()      # program kapanırsa ya da o sırada Moonlight açıksa kaybolmasın (iş 180)
            d["sirada"] = [x for x in d["sirada"] if x[0] != no][-9:] + [[no, sik]]
            iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
    except Exception:      # noqa: BLE001
        log.warning("onarım sırası", exc_info=True)


def istek(metin):
    """«152 numaralı işte yanlış yaptın… kendini düzelt» → (iş no, şikâyet) ya da None. Numara yoksa son bitmiş iş."""
    if not KENDINI.search(metin) or len(metin) > 3000:
        return None
    m = re.search(r"(?i)\b(\d{1,6})\s*(?:numaralı|nolu|no'?lu|\.)\s*iş|\biş\s*(?:no\s*)?(\d{1,6})\b", metin)
    if m:
        no = m[1] or m[2]
    elif re.search(r"(?i)\b(son|az önceki|deminki|önceki|bu)\s+iş", metin):
        no = max((p.parent.name for p in ayar.ISLER.glob("*/kayit.json") if p.parent.name.isdigit()), key=int, default=None)
    else:
        return None
    return (no, metin) if no and _kayit(no) else None


def _tazele(rel):
    """Değişen araç, program kapanmadan yeni hâliyle kullanılır (iş süreçleri zaten her işte baştan açılır)."""
    import importlib
    import sys
    m = sys.modules.get("bilgin_ekip." + rel[:-3].replace("/", ".")) if rel.endswith(".py") else None
    if m is not None:
        importlib.reload(m)


def _tekrarlanir(k):
    """Aynı iş kimseye dokunmadan yeniden yapılabilir mi (masaüstü, toplantı, ek dosyalı iş değilse)."""
    i = k.get("is") if isinstance(k.get("is"), dict) else {}
    return i.get("tur") not in ("bilgisayar", "toplanti", "sohbet") and not i.get("ekler") and not i.get("ek_yollari") and len(onar.metin_al(k)) > 10


def _yeniden_yap(isci, no, k, b_ust, sure):
    """Aynı işi ayrı klasörde baştan yapar. Döner: (kayıt, klasör)"""
    import shutil
    from .araclar import Baglam
    ad = "tekrar-%s" % no
    kl_ = ayar.ISLER / ad
    for x in (kl_, ayar.ISLER / (ad + ".kilit")):
        shutil.rmtree(x, ignore_errors=True)
    b = Baglam(ad, kl_, olay=lambda m, t="adim": False)
    b.gece_denemesi = True
    if _D["suruyor"]:
        _D["b"] = b
    surec.ISLER.append(b)
    s = threading.Timer(sure, lambda: setattr(b, "iptal", True))
    s.daemon = True
    s.start()
    dur = threading.Event()

    def izle():      # asıl iş bırakılırsa tekrar da bırakılır
        while not dur.wait(1):
            if b_ust is not None and b_ust.iptal:
                b.iptal = True
    threading.Thread(target=izle, daemon=True).start()
    try:
        i = k.get("is") if isinstance(k.get("is"), dict) else {}
        isci._asil_is({"id": ad, "metin": onar.metin_al(k), "tur": i.get("tur") or "otomatik", "kim": "Kendini düzeltme denemesi", "secenek": i.get("secenek") or {}}, b)
    finally:
        s.cancel()
        dur.set()
        surec.ISLER.remove(b) if b in surec.ISLER else None
        if _D["suruyor"]:
            if b.iptal and _D.get("birak"):
                b_ust.iptal = True
            _D["b"] = b_ust
    return _kayit(ad) or {}, kl_, b.iptal


def duzelt(isci, no, sikayet="", b=None, soyle=lambda m: None):
    """Nedenini bul → kopyada düzelt, dene → yerine koy → aynı işi yeniden yap → işe yaramadıysa geri al, bir kez daha dene. Döner: (oldu mu, söz)"""
    k = _kayit(no)
    if not k:
        return False, "%s numaralı işin kaydı yok." % no
    if not ayar.kendi_kodu():
        bildir(no, sikayet)
        return False, "Kendi programımı değiştirmiyorum. Hatayı ne istendiği ve nerede kaldığıyla birlikte kaydettim; düzeltmesi incelenip yeni sürümle gelecek."
    d = _defter()
    d["bakilan"].append(str(no))
    iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
    birakildi = lambda: b is not None and b.iptal      # noqa: E731
    eski_sn, eski_gecti, onceki, t0, soz = float(k.get("sure_sn") or 0), (k.get("kapi") or {}).get("gecti"), "", time.time(), ""
    kl_ = ayar.ISLER / str(no)
    for tur in (1, 2):
        r = onar.onar(isci.model, no, kl_, k, sikayet, onceki, birakildi, soyle)
        if not r["ok"]:
            iyilestir.gunluk("ONARIM iş %s (%.0f sn): %s" % (no, time.time() - t0, r["soz"]))
            return False, (soz + " " + r["soz"]).strip()
        l, _ = iyilestir.uygula()
        if not any(x == r["rel"] for x, _n in l):
            return False, "Düzeltmem hazırdı ama yerine konurken son denemeden geçmedi; eski hâlim duruyor."
        isci._program = iyilestir.anlik()
        _tazele(r["rel"])
        kac = time.time() - t0
        soyle("✅ Kendimi düzelttim (%.0f sn): %s. Şimdi aynı işi yeniden yapıp deniyorum…" % (kac, r["neden"][:160]))
        ne = "Neden: %s Ne değişti: %s (%s)." % (r["neden"], r.get("degisiklik") or r["soz"], r["rel"])
        if not _tekrarlanir(k):
            iyilestir.gunluk("ONARILDI iş %s (%.0f sn), tekrarı yapılamaz tür: %s" % (no, kac, r["rel"]))
            return True, ne + " Bu işi kendi başıma yeniden yapamayacağım için yalnız küçük denemesiyle doğruladım."
        if eski_sn > UZUN_SN and not sikayet:
            if eski_gecti is not False:      # iş zaten doğru çıkmıştı; yalnız yavaş diye baştan yapılmaz
                iyilestir.gunluk("ONARILDI iş %s (%.0f sn), uzun ve doğru iş baştan yapılmadı: %s" % (no, kac, r["rel"]))
                return True, ne + " İş zaten doğru çıkmıştı; %.0f dakikalık işi baştan yapmadım, düzeltmeyi küçük denemesiyle doğruladım." % (eski_sn / 60)
            if int(getattr(isci, "bekleyen_say", 0) or 0) > 0:
                iyilestir.gunluk("ONARILDI iş %s (%.0f sn), tekrarı sıra boşalınca: %s" % (no, kac, r["rel"]))
                d = _defter()
                d["kanit_bekleyen"] = [x for x in d["kanit_bekleyen"] if x["no"] != str(no)][-9:] + [{"no": str(no), "rel": r["rel"], "kontrol": r["kontrol"], "sikayet": ""}]
                iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
                return True, ne + " Aynı işle denemesi, sıradaki işler bitince yapılacak."
        y, yk, kesildi = _yeniden_yap(isci, no, k, b, min(TEKRAR_SN, max(600, eski_sn * 2)))
        kotu = onar.kontrol_et(r["kontrol"], yk)
        if sikayet and not kotu and y and not kesildi:
            tamam, yer = onar.giderildi_mi(isci.model, sikayet, yk, y.get("cevap"))
            if tamam is False:
                kotu.append("aynı yanlış yine var: %s" % yer)
        gecti, sn = (y.get("kapi") or {}).get("gecti") is not False and bool(y), float(y.get("sure_sn") or 0)
        iyi = gecti and not kotu and not kesildi and (bool(sikayet) or eski_gecti is False or sn < eski_sn * .8)
        if birakildi() or kesildi or _ortam_sorunu(y):      # süre yetmediyse düzeltmenin suçu değil: geri alınmaz (iş 165'te doğru kural bu yüzden geri alınmıştı)
            iyilestir.gunluk("ONARILDI iş %s, tekrar denemesi yarıda kaldı: %s" % (no, r["rel"]))
            d = _defter()
            d["kanit_bekleyen"] = [x for x in d["kanit_bekleyen"] if x["no"] != str(no)][-9:] + [{"no": str(no), "rel": r["rel"], "kontrol": r["kontrol"], "sikayet": sikayet[:1500]}]
            iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
            return True, ne + " Aynı işle deneme yarıda kaldı."
        if iyi:
            iyilestir.saglam()
            iyilestir.gunluk("KANITLANDI iş %s: %s · aynı iş %.0f → %.0f sn, kontrol %s · toplam %.0f sn" % (no, r["rel"], eski_sn, sn, r["kontrol"] or "-", time.time() - t0))
            return True, ne + " Aynı işi yeniden yaptım: bu kez doğru çıktı (%.1f dakika, önceki %.1f). Düzeltme %.0f saniye sürdü." % (sn / 60, eski_sn / 60, kac)
        neden = "; ".join(kotu) or ("yine kontrolden geçmedi" if not gecti else "hızlanmadı (%.0f → %.0f sn)" % (eski_sn, sn))
        kn = [x for x in iyilestir._json(iyilestir.kl("konan.json"), []) if x.get("rel") == r["rel"]]
        if kn:
            iyilestir.geri_al(kn[-1], "aynı iş yeniden yapılınca işe yaramadı: " + neden)
            isci._program = iyilestir.anlik()
            _tazele(r["rel"])
        onceki = "%s · %s → sonuç: %s" % (r["rel"], r.get("degisiklik"), neden)
        soz = "İlk düzeltmem işe yaramadı (%s), geri aldım." % neden if tur == 1 else "İki ayrı düzeltme denedim, ikisi de işe yaramadı (%s); eski hâlime döndüm ve ne denediğimi yazdım." % neden
    iyilestir.oneri("iş %s kendim düzeltemedim. %s" % (no, onceki))
    return False, soz


def _ortam_sorunu(y):
    """Kontrol yalnız bilgisayardaki bir aksaklık yüzünden mi kaldı? (bozuk .exe, kurulu olmayan paket, dolu disk). Düzeltmenin suçu değildir; geri alınmaz."""
    l = [str(x) for x in (y.get("kapi") or {}).get("eksikler") or []]
    return "; ".join(l)[:200] if l and all(re.search(r"(?i)WinError|kurulu değil|No space left|Errno 28|MemoryError", x) for x in l) else ""


def bildir(no, sikayet="", neden=""):
    """2.9.23: hatasını düzeltmeye kalkmaz; ne istendi, ne kaldı, nasıl yapıldı diye yazar. Aynı iş bir kez durur (yenisi eskisinin yerine)."""
    k = _kayit(no)
    if not k:
        return False
    eksik = [str(x)[:300] for x in (k.get("kapi") or {}).get("eksikler") or []]
    try:
        adim = onar.adim_ozeti(k)
    except Exception:      # noqa: BLE001
        adim = ""
    l = [x for x in iyilestir._json(iyilestir.kl("bildirim.json"), []) if str(x.get("is")) != str(no)][-59:]
    l.append({"is": str(no), "t": time.strftime("%d.%m.%Y %H:%M"), "surum": SURUM, "istek": onar.metin_al(k)[:900], "sonuc": k.get("durum"), "sn": k.get("sure_sn"), "eksik": eksik[:8], "sikayet": str(sikayet)[:900],
              "neden": str(neden)[:600], "adimlar": str(adim)[-1800:]})
    iyilestir._yaz(iyilestir.kl("bildirim.json"), l)
    s = ["# Egemen'in bildirdiği hatalar", "", "Egemen bunları kendisi düzeltmez; incelenip yeni sürümle düzeltilir.", ""]
    for x in reversed(l):
        s += ["## İş %s · %s · %s" % (x["is"], x["t"], x["surum"]), "", "**İstek:** " + re.sub(r"\s+", " ", x["istek"])[:400], ""]
        s += ["**Kalanlar:**", ""] + ["- " + re.sub(r"\s+", " ", e) for e in x["eksik"]] + [""] if x["eksik"] else []
        s += ["**Söylenen:** " + re.sub(r"\s+", " ", x["sikayet"])[:400], ""] if x["sikayet"] else []
        s += ["**Neden:** " + x["neden"], ""] if x["neden"] else []
        s += ["Süre: %s sn" % x["sn"], ""]
    iyilestir.kl("BILDIRIM.md").write_text("\n".join(s), encoding="utf-8")
    iyilestir.gunluk("BİLDİRİLDİ iş %s: %s" % (no, ("; ".join(eksik) or sikayet or "çok uzun sürdü")[:300]))
    return True


def kanitla(isci, b):
    """Güncelleme ya da yeni iş yüzünden denemesi yarıda kalan düzeltme: aynı iş yeniden yapılır; yanlış sürüyorsa geri alınır. Döner: çalıştı mı."""
    d = _defter()
    if not d["kanit_bekleyen"]:
        return False
    x = d["kanit_bekleyen"].pop(0)
    x["kez"] = int(x.get("kez") or 0) + 1
    if x["kez"] < 3:      # bitmeden program kapanırsa sıranın sonunda bekler; bitince silinir
        d["kanit_bekleyen"].append(x)
    iyilestir._yaz(iyilestir.kl("gelisim.json"), d)

    def bitti():
        z = _defter()
        z["kanit_bekleyen"] = [q for q in z["kanit_bekleyen"] if q["no"] != x["no"]]
        iyilestir._yaz(iyilestir.kl("gelisim.json"), z)
    k = _kayit(x["no"])
    if not k or x["rel"] not in iyilestir._json(iyilestir.kl("uygulanan.json"), {}) or not _tekrarlanir(k):
        bitti()
        return False
    y, yk, kesildi = _yeniden_yap(isci, x["no"], k, b, 2 * TEKRAR_SN)
    if y and not kesildi and _ortam_sorunu(y):
        iyilestir.gunluk("BEKLİYOR iş %s: bilgisayarda bir parça bozuk, düzeltme sayılmadı: %s" % (x["no"], _ortam_sorunu(y)))
        return True
    if _D.get("kanit") and b.iptal:      # sıraya iş girdiği için bırakıldı: bu kez sayılmaz
        z = _defter()
        for q in z["kanit_bekleyen"]:
            if q["no"] == x["no"]:
                q["kez"] = max(0, int(q.get("kez") or 1) - 1)
        iyilestir._yaz(iyilestir.kl("gelisim.json"), z)
        return True
    if kesildi or not y:
        return True      # yine yarıda kaldı: en çok üç kez denenir, sonra düzeltme küçük denemesiyle kalır
    bitti()
    kotu = onar.kontrol_et(x["kontrol"], yk)
    if not kotu and x["sikayet"]:
        tamam, yer = onar.giderildi_mi(isci.model, x["sikayet"], yk, y.get("cevap"))
        kotu = ["aynı yanlış yine var: %s" % yer] if tamam is False else []
    if kotu or (y.get("kapi") or {}).get("gecti") is False:
        kn = [z for z in iyilestir._json(iyilestir.kl("konan.json"), []) if z.get("rel") == x["rel"]]
        if kn:
            iyilestir.geri_al(kn[-1], "sonradan denenince işe yaramadı: " + ("; ".join(kotu) or "iş kontrolden geçmedi"))
            isci._program = iyilestir.anlik()
            _tazele(x["rel"])
    else:
        iyilestir.gunluk("KANITLANDI (sonradan) iş %s: %s" % (x["no"], x["rel"]))
    return True


def istendi(isci, is_, b):
    """Kullanıcı «N numaralı işte yanlış yaptın, kendini düzelt» dedi. Uymuyorsa None; iş her zamanki yoldan yürür."""
    i = istek(is_["metin"]) if not is_.get("talimat") and not is_.get("ekler") else None
    if not i:
        return None
    t = time.time()
    ok, soz = duzelt(isci, *i, b=b, soyle=b.olay)
    k = ayar.ISLER / str(is_["id"])
    k.mkdir(parents=True, exist_ok=True)
    iyilestir._yaz(k / "kayit.json", {"id": is_["id"], "is": {"metin": is_["metin"]}, "durum": "teslim" if ok else "danisma", "cevap": soz, "sure_sn": round(time.time() - t, 1), "kapi": {"gecti": ok}, "motor": {"profil": "onarım", "denemeler": [], "adimlar": []}})
    return {"durum": "teslim" if ok else "danisma", "sonuc": ("Kendimi düzelttim. " if ok else "Kendimi düzeltemedim. " if ayar.kendi_kodu() else "") + soz, "dogrulama": "Aynı iş yeniden yapılıp bakıldı" if ok else "", "dogrulama_gecti": ok, "danisma": None, "dosyalar": []}


def hemen(isci):
    """İş döngüsünde, bir sonraki iş alınmadan: sırada yanlış varsa düzeltir. Döner: çalıştı mı."""
    d = _defter()
    if not ayar.kendi_kodu():
        if d["sirada"]:
            for x in d["sirada"]:
                bildir(*x)
            d["bakilan"] = (d["bakilan"] + [x[0] for x in d["sirada"]])[-400:]
            d["sirada"] = []
            iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
        _D["sira"] = None
        return False
    s, _D["sira"] = d["sirada"][-1] if d["sirada"] else None, None
    if not s and (not d["kanit_bekleyen"] or int(getattr(isci, "bekleyen_say", 0) or 0) > 0):      # kanıt denemesi sıradaki işi bekletmez
        return False
    g = time.strftime("%Y-%m-%d") + " hemen"
    from . import uyku
    if int(d["gunler"].get(g) or 0) >= HEMEN_GUNLUK or uyku.moonlight():
        return False
    d["gunler"][g] = int(d["gunler"].get(g) or 0) + 1
    d["sirada"] = d["sirada"][:-1] if s else d["sirada"]
    iyilestir._yaz(iyilestir.kl("gelisim.json"), d)
    from types import SimpleNamespace
    b = SimpleNamespace(iptal=False)
    _D.update(suruyor=True, b=b, birak=False, hemen=True)
    eski = os.environ.get("BILGIN_GECE")
    os.environ["BILGIN_GECE"] = "1"
    try:
        if not isci.model_ac():
            return False
        if not s:
            _D["kanit"] = True      # 2.9.15: yalnız kanıt denemesi; bu sırada iş gelirse bırakılır (nabız), sonra yeniden denenir
            return kanitla(isci, b)
        log.info("yanlışımı düzeltiyorum: iş %s", s[0])
        ok, soz = duzelt(isci, *s, b=b)
        log.info("iş %s: %s %s", s[0], "düzeltildi ·" if ok else "düzeltilemedi ·", soz[:400])
    except Exception:      # noqa: BLE001
        log.warning("hemen onarım", exc_info=True)
    finally:
        _D.update(suruyor=False, b=None, hemen=False, kanit=False)
        os.environ.pop("BILGIN_GECE", None) if eski is None else os.environ.__setitem__("BILGIN_GECE", eski)
    return True


def calistir(isci):
    """İş döngüsünde, kuyruk boşken çağrılır. Döner: çalıştı mı."""
    a = aday() if ayar.kendi_kodu() else None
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
