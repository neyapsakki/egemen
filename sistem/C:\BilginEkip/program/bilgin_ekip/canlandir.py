"""2.9.15 — «Bu fotoğrafı canlandır»: gönderilen ürün / yemek / mekân fotoğrafından 5–8 saniyelik gerçek hareketli, sesli video.

* Fotoğraf ilk karedir; nesne aynı kalır, buhar, ışık, kamera ve olay hareketlenir. Üretilen videonun dört karesine bakılır, bozuksa yeniden üretilir.
* İçinde gerçek insan (yüz ya da beden) olan fotoğraf canlandırılmaz: birinin görüntüsüne yapmadığı bir şeyi yaptırmak doğru değil. İki ayrı soruyla
  bakılır; emin olunamazsa yapılmaz. Yalnız el görünmesi sorun değildir. Çizim, maskot, heykel serbesttir."""
import json
import logging
import re
import time
from pathlib import Path

from . import ayar, film, guvenlik
from .llm import json_cikar
from .uzman import canli, resim

log = logging.getLogger("ekip.canlandir")
_YOL = re.compile(r"(?i)((?:[a-z]:\\|/)[^\"«»<>|\n]{3,200}?\.(?:jpe?g|png|webp|bmp))")
RESIM = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
_IST = re.compile(r"(?i)\bcanlandır\w*|\bhareketlendir\w*|\b(?:hareketli|canlı)\s+(?:hâle|hale|video\w*|yap\w*)|\bvideo(?:ya|su|suna)?\s+(?:çevir|dönüştür|yap|hazırla|üret)\w*")
_FOTO = re.compile(r"(?i)\b(?:bu|şu|ekteki|gönderdiğim|attığım)\b|\b(?:foto|resim|resm|görsel)\w*")
_BAK = """Bu fotoğraftan kısa, gerçekçi bir reklam videosu üretilecek; fotoğraf videonun ilk karesi olacak. Kullanıcının isteği: {istek}
Yalnız JSON: {{"insan":true/false (gerçek bir insanın yüzü ya da bedeni görünüyor mu; yalnız el varsa false),"ne":"fotoğrafta ne var, Türkçe, en çok 6 sözcük",
"hareket":"ENGLISH, 35-70 words, present tense: what starts to MOVE realistically in exactly this photo (steam rises, light shifts, crumbs fall, water ripples, leaves sway, the wish of the user), then ONE slow camera move, then the natural sounds heard. The objects keep their shape, colour, count and place. No people enter, no text appears, no cuts."}}"""
_INSAN = 'Bu fotoğrafta gerçek bir insan ya da insan yüzü (küçük, arkada, bulanık olsa bile) var mı? Yalnız elleri saymıyorum; çizim, heykel, oyuncak da sayılmaz. Yalnız JSON: {"var":true/false}'
INSAN_SOZ = "Bu fotoğrafta gerçek bir insan görünüyor. İnsanların görüntüsünü canlandırmıyorum: kişiye yapmadığı bir şeyi yaptırmış olurum. Ürünün, yemeğin, dükkânın ya da bir yerin fotoğrafını gönderirsen hemen canlandırırım; içinde usta olan bir film istersen «reklam videosu yap» demen yeterli, kişiyi kendim çizerim."


def fotolar(is_):
    l = [Path(p) for p in is_.get("ek_yollari") or [] if str(p).lower().endswith(RESIM) and Path(p).is_file()]
    if l:
        return l
    izinli = [Path(x).resolve() for x in [*(ayar.oku().get("izinli_klasorler") or []), ayar.ISLER]]      # bilgisayardaki dosya yolu yazıldıysa: yalnız izinli klasörlerden
    for y in _YOL.findall(str(is_.get("metin") or "")):
        try:
            p = Path(y).resolve()
            if p.is_file() and any(k in p.parents for k in izinli):
                l.append(p)
        except OSError:
            pass
    return l


def istendi(is_):
    m = str(is_.get("metin") or "")
    return bool(3 <= len(m) <= 1500 and fotolar(is_) and _IST.search(m) and (_FOTO.search(m) or len(m) < 60))


def boyut(p):
    from PIL import Image, ImageOps
    with Image.open(p) as im:
        g, y = ImageOps.exif_transpose(im).size
    return "yatay" if g > y * 1.2 else "dikey" if y > g * 1.2 else "kare"


def _sor(model, soz, p, tamam):
    """Cevap istenen biçimde değilse iki kez daha sorar; ne dediği günlüğe yazılır (iş 220: neden göremediği anlaşılamadı)."""
    from . import medya
    for n in range(3):
        c = model.sohbet([{"role": "user", "content": [{"type": "text", "text": soz + ("" if not n else "\nYalnız geçerli JSON yaz; bütün alanlar dolu olsun, true/false tırnaksız.")}, medya.resim_parcasi(p, 1024)]}], dusunme="off", en_cok=1800, sure=90, json_kip=True, dil_denetimi=False).icerik
        j = json_cikar(c)
        if isinstance(j, dict):
            for k in ("insan", "var"):
                if isinstance(j.get(k), str) and j[k].strip().lower() in ("true", "false", "evet", "hayır"):
                    j[k] = j[k].strip().lower() in ("true", "evet")
            if tamam(j):
                return j
        log.info("fotoğraf sorusu, %d. cevap okunamadı: %s", n + 1, str(c)[:500])
    return None


def _son(durum, soz, gecti=False, kanit="", dosya=()):
    return {"durum": durum, "sonuc": soz, "dogrulama": kanit, "dogrulama_gecti": gecti, "danisma": None, "dosyalar": [str(x) for x in dosya]}


def calistir(isci, is_, b):
    """Döner: iş sonucu ya da None (gören model yoksa ajan yapsın). Yapılmayan işin nedeni de kayda geçer."""
    r = _yap(isci, is_, b)
    k = Path(b.calisma) / "kayit.json"
    if r and not k.is_file():
        k.parent.mkdir(parents=True, exist_ok=True)
        m = guvenlik.sir_ort(str(is_["metin"]).strip())
        k.write_text(json.dumps({"id": is_.get("id"), "is": {"metin": m, "tur": is_.get("tur")}, "metin": m, "durum": r["durum"], "cevap": r["sonuc"], "motor": {"profil": "canlandir", "denemeler": [], "adimlar": []},
                                 "kapi": {"gecti": r["dogrulama_gecti"], "eksikler": [] if r["dogrulama_gecti"] else [r["sonuc"][:200]]}}, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


def _yap(isci, is_, b):
    from . import medya
    t0, istek, p = time.time(), guvenlik.sir_ort(str(is_["metin"]).strip()), fotolar(is_)[0]
    if resim.uygun_mu(istek):
        return _son("basarisiz", resim.uygun_mu(istek))
    if not canli.kurulu():
        return _son("basarisiz", "Hareketli video modeli daha iniyor (%% %d). Bitince fotoğrafı yeniden gönder." % canli.yuzde())
    if not medya.goz_var():
        return None
    b.olay("👁 Fotoğrafa bakılıyor…")
    if not isci.goz_ac():
        return None
    j = _sor(isci.model, _BAK.format(istek=re.sub(r"\s+", " ", _YOL.sub("", istek)).strip()[:400]), p, lambda x: isinstance(x.get("insan"), bool) and (x["insan"] or len(str(x.get("hareket") or "")) >= 40))
    k = _sor(isci.model, _INSAN, p, lambda x: isinstance(x.get("var"), bool)) if j else None
    if not j or not k:
        return _son("basarisiz", "Fotoğrafta ne olduğunu emin olacak kadar göremedim. Daha net ya da daha yakın bir fotoğraf gönderir misin?")
    if j["insan"] or k["var"]:
        return _son("cevap", INSAN_SOZ, True)
    d = Path(b.calisma) / "canlandir"
    d.mkdir(parents=True, exist_ok=True)
    sn = min(8, max(4, film.istenen_sure(istek) if re.search(r"(?i)\d+\s*(?:saniye|sn)", istek) else 5))
    y, bo, c = {"no": 1, "hareket": str(j["hareket"]), "sure": sn}, boyut(p), Path(b.calisma) / "canli-foto.mp4"
    plan = {"karakterler": [], "stil": "photorealistic, same light, colours and lens as the first frame"}
    b.olay("🎥 Fotoğrafta %s var; %d saniyelik video üretiliyor (3-6 dakika)…" % (str(j.get("ne") or "ürün")[:60], sn))
    s, v = isci.sunucu if isci.model_yonet else None, None
    hangi = (s.hangisi or "ana") if s else "ana"
    try:
        for tur in range(3):
            if s:
                s.birakildi = True
                s.durdur()
                film._kart_bosalsin()
            v = canli.yap(film.hareket_istemi(plan, y) + " No people enter the frame.", c, p, sure=sn, boyut=bo, tohum=1 + sum(map(ord, istek)) % 100000 + tur * 15485863, soyle=b.olay, iptal=lambda: b.iptal)
            if s:
                s.birakildi = False
            if b.iptal or not isci.goz_ac():
                break
            u, eksik, duz = film.klibe_bak(isci.model, c, y, d / "bakis.jpg")
            y["klip_eksik"] = "" if u else eksik
            if u:
                break
            y["hareket_duzelt"] = duz
            b.olay("👁 Olmamış: %s%s" % (eksik.rstrip(".") + ".", " Yeniden üretiliyor." if tur < 2 else ""))
    finally:
        if s:
            s.birakildi = False
            s.hazirla(hangi.rstrip("*"))
    if b.iptal:
        return _son("iptal", "Yarıda bırakıldı.")
    iyi = bool(v and v.get("hareket") and not v["hareket"]["donuk"] and not y.get("klip_eksik"))
    tel = film.telefona(c, sn)
    soz = "Fotoğrafı canlandırdım: %.0f saniye, sesli. Dosya: %s" % (v["sure"], tel.name)
    if y.get("klip_eksik"):
        soz += "\n\nDikkat: üç denemede de tam istediğim gibi olmadı: %s" % y["klip_eksik"]
    soz += "\n\nFarklı bir hareket istersen (örneğin «kamera sağdan sola geçsin», «buhar daha çok olsun») fotoğrafı yeniden gönderip yaz."
    (Path(b.calisma) / "kayit.json").write_text(json.dumps({"id": is_.get("id"), "is": {"metin": istek, "tur": is_.get("tur")}, "metin": istek, "durum": "teslim" if iyi else "danisma", "cevap": soz, "sure_sn": round(time.time() - t0, 1),
                                                          "motor": {"profil": "canlandir", "denemeler": [], "adimlar": []}, "hareket": v.get("hareket"), "kapi": {"gecti": iyi, "eksikler": [] if iyi else [y.get("klip_eksik") or "durgun"]}}, ensure_ascii=False, indent=1), encoding="utf-8")
    return _son("teslim" if iyi else "danisma", soz, iyi, "Kamera hareketi çıkarılınca karenin ortanca %%%.1f'i değişiyor · %.0f dakikada üretildi" % ((v.get("hareket") or {}).get("alan") or 0, (time.time() - t0) / 60), [tel])
