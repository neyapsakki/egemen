"""2.4 — Uzun sonucun üç cümlelik SESLİ özeti ve karşı görüş ile toplantıda kullanılan ortak kanıt denetimleri.

Özetteki her sayı asıl metinde geçmek zorundadır; geçmiyorsa özet atılır, yerine sonucun kendi ilk cümleleri kullanılır (uydurma olmasın)."""
import logging
import re

from . import celiski as C, soztarih as T

log = logging.getLogger("ekip.ozet")
UZUN = 420
_S = re.compile(r"\d+(?:[.,:/]\d+)*")


def sayilar(m):
    """Karşılaştırma için sade sayılar: 1.250,00 = 1250 = 1.250"""
    l = set()
    for x in _S.findall(str(m or "")):
        x = x.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", x) else x
        x = x.replace(",", ".")
        l.add(re.sub(r"\.0+$", "", x) if re.fullmatch(r"\d+\.\d+", x) else x)
    return l


def kokler(m):
    return {C.kok(w) for w in re.findall(r"[a-zçğıöşü]{3,}", T.kucuk(m)) if w not in C.DUR}


def _duz(m):
    m = re.sub(r"```.*?```", " ", str(m or ""), flags=re.S)
    m = re.sub(r"(?m)^\s*\|.*\|\s*$", "", m)
    m = re.sub(r"(?m)^\s*#+.*$", "", m)
    m = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m)
    return re.sub(r"[*_`>]", "", m).strip()


def ilk_cumleler(m, n=3, sinir=360):
    l, u = [], 0
    for c in T.cumleler(_duz(m)):
        if u + len(c) > sinir and l:
            break
        l.append(c if c[-1:] in ".!?:" else c + ".")
        u += len(c)
        if len(l) == n:
            break
    return " ".join(l)[:sinir + 200]


def sesli(sonuc, model=None):
    """Telefonun okuyacağı kısa özet."""
    s = str(sonuc or "").strip()
    if len(_duz(s)) <= UZUN and "|" not in s:
        return _duz(s)[:600]
    if model is not None:
        try:
            c = model.sohbet([{"role": "system", "content": "Verilen iş sonucunu EN ÇOK ÜÇ kısa Türkçe cümleyle, sesli okunacak biçimde özetle. Önce sonucu söyle. Yalnız metinde yazan bilgileri kullan; "
                               "metinde olmayan sayı, ad ya da yorum ekleme. Madde işareti, başlık, tablo kullanma. Yalnız özeti yaz."},
                              {"role": "user", "content": s[:12000]}], dusunme="off", en_cok=260, sure=90)
            o = " ".join(_duz(c.icerik).split())
            o = " ".join(T.cumleler(o)[:3])
            if 15 < len(o) < 700 and sayilar(o) <= sayilar(s):
                return o
            log.info("özet elendi (metinde olmayan sayı ya da biçim): %s", o[:120])
        except Exception as h:      # noqa: BLE001 — özet olmasa da iş biter
            log.warning("sesli özet çıkarılamadı: %s", h)
    return ilk_cumleler(s)
