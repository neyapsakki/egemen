# -*- coding: utf-8 -*-
"""2.6.4 — Bu parçayı Egemen yazdı (iş 244–245, 25.12.2026); denetim ve uç düzeltmeleri Claude. Sınavı: testler/yeni25/not_anla_test.py
not_anla.py — «not al» demesini anla; not al lafını at; geriye kalan sözü HARFİ HARFİNE yaz.

Yapay zekâya / dış modele sormaz; yalnız Python kuralı (düzenli ifadeler) ile çalışır.
Girdi değişmedikçe aynı sonucu verir; model değişse de aynı çalışır.

coz(soz, onceki="") dönüşü:
    {"ne": "yaz" | "sor" | "baska", "metin": nota yazılacak söz, "soru": kısa soru}

Kısa kurallar:
- «Harfi harfine»: büyük/küçük harf, sayı, kesme işareti aynen kalır; yalnız not al
  lafı ve baştaki dolgu sözleri (ya, şey, bana, bir de, işte...) gider.
- Not al lafı cümlenin BAŞINDAYSA ya da SONDANAYSa gerisi notumdur; «bul, sil, dün,
  kur, mi, aldın» gibi sözler notun İÇİNDE geçerse karar değiştirmez.
  «oku, sil, bul, göster, düzelt» yalnız notun kendisine söylenince başka iştir.
- Sondaki lafın önceki kelimesi ancak «bunu / şunu / diye» ise atılır; değilse
  («mal geldi not et» → «mal geldi») sözü yutmuş olurlar.
- Lafın önünde kalan yalnız dolgu sözüyse («not al işte») ne yazılacağı belli değil: sor.
- «Bunu not et» / «not al» tek başına: onceki doluysa onceki yazılır, boşsa sorulur.
- «Hatırlat», «alarm kur», mesaj («Mehmet'e yaz gelsin»): "baska" — karışılmaz.
"""

import re

# ------------------------------------------------- karsilastirma (uzunluk 1:1 korunur)

_TR = str.maketrans({
    "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "I": "i", "İ": "i",
    "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u",
    "â": "a", "î": "i", "û": "u",
})


def _duz(s):
    """Karsılaştırma: küçük harf + Türkçe harfler ASCII. Eşleşen indeksler
    ORİJİNAL sözde de geçerlidir (uzunluk birebir korunur)."""
    return s.lower().translate(_TR)


# ------------------------------------------------- kısa laf listeleri (karsilastirilmis/ASCII)

# Açık ret — adı üstünde.
_YASAK = r"\bnot\s+alm"                       # not alma, not almanı ...

# NOT AL LAFI — sözün başında; sonrası nota yazılır.
_ONEK = [
    r"az\s+once\s+soyledi\w*\s+not\s+et\b",   # az önce söylediğimi not et
    r"not\s+al(?:sana|iver|ir\s+misin|abilir\s+misin)?\b",
    r"not\s+et\b",
    r"nota\s+(?:yaz|yaziver|ekl\w*|gec\w*|kaydet\w*)\b",   # nota yaz: / nota ekle
    r"not\s+defter\w*\s+(?:yaz|ekl\w*|gec\w*|kaydet\w*)\b",  # not defterine yaz/ekle
    r"(?:sunu|bunu)\s+(?:not\s+(?:al|et)|nota\s+(?:yaz|ekle)|kaydet|yaz)\b",      # şunu nota yaz: …
    r"kaydet(?:sene|iver|er\s+misin)?\b",      # «kaydettiğim videolar» değil
    r"akl\w*\s+tut\w*",                       # aklında tut / aklımda tut
    r"deftere\s+(?:gec|gecir|ekle|yaz|kaydet)\b",   # deftere geç / deftere ekle
    r"yaz\s+bakalim\b",
    r"\w+\s+(?:bir\s+)?yere\s+(?:yaz|ekl\w*|gec\w*)\b",    # şunu bir yere yaz
    r"\w+\s+ekl\w*\s+nota\b",                 # şunu ekle nota
]

# NOT AL LAFI — sözün sonunda; öncesi nota yazılır.
# Önceki kelime YALNIZ bunu/sunu/diye ise atılır; «mal geldi not et» → «mal geldi».
_SON = [
    r"\s+(?:bunu|sunu|diye)\s+(?:not\s+(?:al|et)|nota\s+(?:ekle|yaz)|kaydet)\W*$",
    r"\s+not\s+(?:et|al|alsana)\W*$",
    r"\s+kaydet\W*$",
    r"\s+(?:nota|notlara|notlarima)\s+(?:ekle|yaz)\W*$",
]

# NOT AL LAFI — sözün TAMAMI; onceki yazılır ya da sorulur.
_TAM = [
    r"not\s+al\s+dedim\s+sana\b",             # not al dedim sana
    r"not\s+al\s+dedim\b",
    r"dedim\s+sana\s+not\s+al\b",
    r"not\s+al\b",
    r"not\s+alsana\b",
    r"not\s+alver\b",
    r"not\s+et\b",
    r"bunu\s+not\s+et\b",
    r"nota\s+(?:yaz|ekl\w*)\b",
    r"not\s+defter\w*\s+(?:yaz|ekl\w*)\b",
    r"kaydet\b",
    r"kayded\w*",
    r"yaz\b",
    r"(?:sunu|bunu)\s+yaz\b",
    r"(?:sunu|bunu)\s+yaz\s+dedim\b",
]

# Notun kendisine söylenince başka iş: oku / sil / bul / göster / düzelt / hatırlat /
# alarm / «not aldın mı». Yalnız sözün TAMAMI bu işse "baska" sayılır.
_BASKA = [
    r"\bokum?\w*", r"\bobasi\w*",             # oku, oku... / obası? (yok) — oku ailesi
    r"\bsil\w*",
    r"\bbul\w*",
    r"\bgoster\w*",
    r"\bdzelt\w*",
    r"\bhatrlat\w*",
    r"\balarm\w*",
    r"\bald[n1]n?\b\s+mi\b",                  # not aldın mı
    r"\bnotlar\w*\b",                         # notlarımı oku / yazdığın notu ...
    r"\bkapat\w*",                            # not defterini kapat
    r"\byaz\s+gelsin\b",                      # mesaj: «Mehmet'e yaz gelsin»
]

# Dolgu sözleri — YALNIZ not lafından ÖNCE, yalnız baştan atılır.
_DOLGU = [
    r"ya\b", r"ey\b", r"ee\b", r"oo\b", r"aa\b", r"oh\b", r"hmm\b", r"hm\b",
    r"ah\b", r"vay\b", r"yaaa\b", r"eyva\w*",
    r"yani\b", r"sey\b", r"baksana\b", r"bak\b",
    r"bir\s+de\b", r"birde\b", r"bana\b",
    r"abi\b", r"abim\b", r"kardim\b", r"reis\b", r"patron\b", r"efendim\b",
    r"hocam\b", r"ustam\b", r"kanka\b",
    r"iste\b", r"isten\b",                    # «not al işte» — içerik değil
]


def _dolgu_at(duz):
    """Baştaki dolgu sözlerini teker teker at (not lafı gelene kadar).
    Dönüş: (kalan-duz, bastan tuketilen karakter sayisi — orijinal sözde de geçerli)."""
    p = 0
    degisti = True
    while degisti:
        degisti = False
        while p < len(duz) and duz[p] in " ,:;.":
            p += 1
        for d in _DOLGU:
            m = re.match(d, duz[p:])
            if m and duz[p + m.end():p + m.end() + 1] in ("", " ", ",", ":", ";", "."):
                p += m.end()
                degisti = True
                break
    return duz[p:], p


def _duzelt(metin):
    """Nota yazılacak sözü hazırla: yalnız baştaki/sondaki boşluk ve ayraç kalıntısı gider.
    Harf, sayı, kesme işareti, büyük/küçük ASLA değişmez."""
    metin = metin.strip()
    metin = re.sub(r"^[,:;.\-–—\s]+", "", metin)
    metin = re.sub(r"[,:;.\-–—\s]+$", "", metin)
    return metin


def _sonuc(soz, bas, son, onceki):
    """Laf atıldıktan sonra kalan parçayı ORİJİNAL sözden al; boşsa onceki, o da yoksa sor."""
    kalan = _duzelt(soz[bas:son])
    if kalan:
        return {"ne": "yaz", "metin": kalan, "soru": ""}
    if onceki and onceki.strip():
        return {"ne": "yaz", "metin": _duzelt(onceki), "soru": ""}
    return {"ne": "sor", "metin": "", "soru": "Ne yazayım?"}


def _tam_mi(duz):
    """Sözün TAMAMI bir not lafı mı? («not al», «bunu not et», «şunu yaz»...)"""
    for p in _TAM:
        if re.match(p, duz) and not duz[re.match(p, duz).end():].strip(" \t\r\n,:;.-"):
            return True
    return False


# Dolgunun tek başına kalan hâli — nota içerigi degildir («not al işte» → sor).
_DOLGU_SET = {
    "ya", "ey", "ee", "oo", "aa", "oh", "hmm", "hm", "ah", "vay", "yaaa",
    "eyva", "eyvallah", "yani", "sey", "baksana", "bak", "birde", "bana",
    "abi", "abim", "kardim", "reis", "patron", "efendim", "hocam", "ustam",
    "kanka", "iste", "isten", "sunu", "bunu", "ona",
}


def _yalniz_dolgu(metin):
    """metin yalniz dolgu sozleriyse True (nota yazilacak icerik yok)."""
    if not metin.strip():
        return True
    t = re.sub(r"[,:;.\-\u2013\u2014\s]+", " ", _duz(metin)).strip()
    return all(k in _DOLGU_SET for k in t.split())


_GECMIS = re.compile(r"not\s+ald\w*\b")   # «not aldın mı» — geçmişe soru, not isteği değil


# ------------------------------------------------- ana işlev

def coz(soz, onceki=""):
    """«not al» demesini anla.

    Dönüş: {"ne": "yaz"|"sor"|"baska", "metin": nota yazılacak söz, "soru": kısa soru}
      "yaz"  — nota yazılacak söz hazır (metin dolu)
      "sor"  — ne yazılacağı belli değil (soru dolu)
      "baska"— not isteği değil; karışılmamalı
    """
    bos = {"ne": "baska", "metin": "", "soru": ""}
    if soz is None:
        return bos
    soz = str(soz)
    if not soz.strip():
        return bos

    duz0 = _duz(soz)

    # 1) Açık ret: «not alma» — adı üstünde.
    if re.search(_YASAK, duz0):
        return bos

    # 2) Dolgu sözlerini at (yalnız baştan); ofset orijinal sözde de geçerli.
    duz, ofset = _dolgu_at(duz0)

    # 2b) Geçmişe soru: «not aldın mı», «not aldığın şeyleri göster» → baska.
    if _GECMIS.match(duz):
        return bos
    # 2c) Sözün TAMAMI bir not talebi iffadesiyse ("not al", "bunu not et", ...) → onceki ya da sor.
    #    Bu kontrol _ONEK'ten ÖNCE olmalı; yoksa "not al dedim sana" → "dedim sana" yazılır.
    if _tam_mi(duz):
        return _sonuc(soz, ofset, ofset, onceki)
    # 3) ÖNEKLI laf: «not al un siparişi 20 çuval» → sonrası HARFİ HARFİNE yazılır.
    #    Notun içine bakılmaz: «not al bul karası boya alınacak» → «bul karası ...».
    for p in _ONEK:
        m = re.match(p, duz)
        if m:
            kalan = _duzelt(soz[ofset + m.end():len(soz)])
            if kalan and not _yalniz_dolgu(kalan):
                return {"ne": "yaz", "metin": kalan, "soru": ""}
            # Kalan yok ya da yalnız dolgu sözü («not al işte») → onceki ya da sor.
            if onceki and onceki.strip():
                return {"ne": "yaz", "metin": _duzelt(onceki), "soru": ""}
            return {"ne": "sor", "metin": "", "soru": "Ne yazayım?"}

    # 4) SONLU laf: «Kerim dün 5 kasa domates getirdi not et» → öncesi yazılır.
    #    «mal geldi not et» → «mal geldi» (son kelime ancak bunu/şunu/diye ise atılır).
    for p in _SON:
        m = re.search(p, duz)
        if m and m.start() > 0:
            onci = duz[:m.start()].strip(" \t\r\n,:;.-")
            if not onci or onci in ("bunu", "sunu", "ona", "buna", "suna"):
                # «şunu not et» gibi lafın önü yalnız gösterme sözüyse → TAMAMI sayılır.
                return _sonuc(soz, ofset, ofset, onceki)
            return _sonuc(soz, ofset, ofset + m.start(), onceki)

    # 5) TAM laf: «not al», «kaydet», «şunu yaz» → onceki ya da soru.
    if _tam_mi(duz):
        return _sonuc(soz, ofset, ofset, onceki)

    # 6) Sözün TAMAMI notla ilgili başka işse (oku/sil/bul/göster/düzelt/hatırlat/
    #    alarm/not aldın mı/not defterini kapat) → "baska". İçinde geçerse değil.
    for p in _BASKA:
        if re.search(p, duz):
            return bos

    # 7) Not isteği değil.
    return bos
