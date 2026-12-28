"""2.9.35 — Teyit: sohbette düzeltilen söz, temiz sohbette BAŞTAN sorulur; gerçekten öğrendi mi görülür.

İşletme sahibi 25.12.2026: «Tekrar sohbetten sor. Gerçekten öğrenip öğrenmediğini teyit et… Yoksa nereden bileceksin öğrendim öğrenmediğimi.»
  1. Aynı söz (yeni sohbet, eski konuşma yok) → 2. aynı istek BAŞKA sözlerle → iki cevap da doğrusuna uyuyorsa «öğrendi»; yalnız ilki uyuyorsa «ezberledi»; ilki uymuyorsa «öğrenemedi».
İş düzeltmelerinde iş yapılmaz, yalnız ne anladığı sorulur. Cevaba iki ayrı soruyla bakılır; ikisi aynı şeyi demezse uymuyor sayılır. Kendi «anladım» sözü sayılmaz."""
import logging
import re
import time

from .llm import json_cikar

log = logging.getLogger("ekip.teyit")
_S = {"bak": 0.0, "i": None}
BASKA = "Bir kişinin sözünü, aynı şeyi isteyen başka bir kişi söylüyormuş gibi yeniden yaz: günlük konuşma dili, farklı kelimeler, aynı istek; açıklama ekleme, cevabı söyleme. Yalnız JSON: {\"soz\": \"…\"}"
BAK = ("Kullanıcının sözüne verilen cevap, aslında istenene uyuyor mu? Sıkı bak: istenen şeyi gerçekten karşılıyor olmalı. Yalnız JSON: {\"uyuyor\": true ya da false}",
       "Yardımcı daha önce bu sözü yanlış anlamıştı. Yeni cevabında AYNI yanlış anlama ya da başka bir yanlış anlama var mı? Yalnız JSON: {\"yanlis\": true ya da false}")


def _j(model, s, u):
    return json_cikar(model.sohbet([{"role": "system", "content": s}, {"role": "user", "content": u}], dusunme="low", butce=512, en_cok=1500, sure=90, json_kip=True, dil_denetimi=False).icerik) or {}


def uyuyor(model, k, soz, cevap):
    if len(str(cevap or "").split()) < 2:
        return False
    u = "SÖZ: %s\n\nASLINDA İSTENEN: %s\n\nESKİ YANLIŞ ANLAMA: %s\n\nYENİ CEVAP: %s" % (soz[:900], k["dogrusu"][:500], k["anladigim"][:300], str(cevap)[:1500])
    return _j(model, BAK[0], u).get("uyuyor") is True and _j(model, BAK[1], u).get("yanlis") is False


def _bitir(isci, k, sonuc, cevap):
    isci.depo.istek("POST", "/api/ekip/isci/yanilgi", {"no": k["no"], "sonuc": sonuc, "cevap": cevap})
    log.info("teyit: «%s» → %s", k["soz"][:80], sonuc)
    _S["i"] = None
    return True


def _anlat(isci, soz):
    from . import niyet
    n = niyet.anla(soz, isci.model, niyet.ara(soz, isci.depo), False)
    return niyet.yazi(n) if n else ""


def adim(isci):
    """Boştayken, her turda bir adım. Döner: sürüyor mu."""
    s = time.time()
    i = _S["i"]
    try:
        if i is None:
            if s - _S["bak"] < 45:
                return False
            _S["bak"] = s
            k = next((x for x in isci.depo.istek("GET", "/api/ekip/isci/yanilgi").get("l") or [] if x.get("durum") == "yeni" and s - float(x.get("ts") or 0) > 90), None)
            if not k or not isci.model_ac():
                return False
            _S["i"] = {"k": k, "soz": k["soz"], "adim": 1, "oturum": "", "t": s}
            return True
        k = i["k"]
        if k.get("tur") == "is":
            cevap = _anlat(isci, i["soz"])
        elif not i["oturum"]:
            i["oturum"] = "deneme-77%d%d" % (int(s * 10) % 10 ** 9, i["adim"])
            if isci.depo.istek("POST", "/api/ekip/isci/konus", {"metin": i["soz"], "oturum": i["oturum"]}, sure=90).get("mesgul"):
                _S.update(i=None, bak=s + 120)
                return False
            i["t"] = s
            return True
        else:
            l = [y for y in isci.depo.istek("GET", "/api/ekip/isci/konus?oturum=" + i["oturum"]).get("mesajlar") or [] if y["rol"] == "jarvis"]
            if (not l or l[-1]["beyin"] == "bekliyor") and s - i["t"] < 300:
                return True
            cevap = l[-1]["metin"] if l and l[-1]["beyin"] != "bekliyor" else ""
            if not cevap:      # cevap gelmedi: sonuç yazılmaz, sonra yeniden sorulur
                _S.update(i=None, bak=s + 600)
                return False
        ok = uyuyor(isci.model, k, i["soz"], cevap)
        if i["adim"] == 1:
            if not ok:
                return _bitir(isci, k, "ogrenemedi", cevap)
            b = re.sub(r"\s+", " ", str(_j(isci.model, BASKA, k["soz"][:900]).get("soz") or "")).strip()
            if len(b.split()) < 2 or b.lower() == k["soz"].lower():
                _S.update(i=None, bak=s + 600)
                return False
            i.update(soz=b, adim=2, oturum="", t=s)
            return True
        return _bitir(isci, k, "ogrendi" if ok else "ezberledi", "Başka sözle: %s → %s" % (i["soz"][:200], cevap))
    except Exception as h:      # noqa: BLE001 — teyit olmazsa öteki işler sürer
        log.info("teyit: %s", h)
        _S.update(i=None, bak=s + 300)
        return False
