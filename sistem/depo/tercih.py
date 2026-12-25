"""2.6.8 — Kalıcı sözler: «bundan sonra…», «bir daha böyle yapma». Egemen «anladım, bundan sonra sorarım» deyip unutuyordu (25.12.2026, gerçek sözlerle denemede görüldü):
sohbetin belleği yok, söz havada kalıyordu. Artık kullanıcının KENDİ sözü saklanır ve her sohbette yapay zekâya hatırlatılır. Model değişse de kalır.
* Yalnız konuşma biçimini etkiler; onay, güvenlik ve silme kurallarını değiştiremez. * En çok 20 söz. * «Neleri aklında tutuyorsun», «sonuncuyu unut», «3'ü unut»."""
import re
import time

from . import vt

AD, EN_COK = "egemen_tercih", 20
_KALICI = re.compile(r"\b(?:bundan sonra|bundan boyle|bundan sonraki|hep boyle|her seferinde|artik hep|artik boyle)\b")
_BUYUR = re.compile(r"\b(?:bir daha|her zaman|hep|asla|hicbir zaman|sakin)\b.{0,80}\b\w{2,}(?:ma|me)\b|\b(?:her zaman|hep)\b.{0,80}\b(?:yap|yaz|soyle|sor|ver|kullan|konus|goster|anlat|bak|oku|ilerle|davran)\b")
_BIR_KEZLIK = re.compile(r"\b(?:su|bu|o) (?:is|isi|isleri|dosya\w*|seyi|program\w*|sayfa\w*)\b.{0,60}\b(?:yap|hallet|bitir|duzelt|hazirla|topla|tasi)\w*\b")      # «şu işi yap da sakın bir şeyi silme»: kural değil, işin şartı
_DEGIL = re.compile(r"\b(?:hatirlat\w*|not al|nota|deftere|alarm)\b|\b(?:mi|mu|misin|musun|miyim|miyiz)\b\W*$")
_NELER = re.compile(r"\b(?:neleri?|ne)\b.{0,20}\b(?:aklinda tutuyorsun|aklinda|unutmayacaksin)\b|\baklinda (?:tuttuklarin|ne var|neler var)|\bkalici sozler\w*\b")
_UNUT = re.compile(r"^(?:tamam |sunu |onu |bunu |o )*(?:(son|sonuncu)(?:yu|sunu|dedigimi)?|(\d{1,2})\W?(?:i|u|yi|yu|uncu\w*|inci\w*|nci\w*)?|hepsini)? ?(?:sozu |dedigimi )?unut$")
_VERDI = re.compile(r"(?i)\b(?:bundan sonra|bundan böyle|artık (?:hep|her)|aklımda tut(?:acağım|arım)|unutmayacağım|unutmam|dikkat edeceğim|öyle (?:yapacağım|yaparım|ilerlerim))\b")


def liste():
    l = vt.ayar_oku(AD)
    return [x for x in l if isinstance(x, dict) and x.get("metin")] if isinstance(l, list) else []


def _yaz(l):
    with vt.Islem() as c:
        vt.ayar_yaz(c, AD, l[-EN_COK:])


def ekle(metin):
    m = re.sub(r"\s+", " ", str(metin or "")).strip()[:400]
    l = [x for x in liste() if x["metin"].lower() != m.lower()]
    _yaz(l + [{"metin": m, "t": time.strftime("%d.%m.%Y")}])
    return m


def kalici_mi(t):
    """t: harfsiz söz"""
    t = re.sub(r"\s+", " ", t).strip()
    return 3 <= len(t.split()) <= 70 and not _DEGIL.search(t) and bool(_KALICI.search(t) or _BUYUR.search(t) and not _BIR_KEZLIK.search(t))


def komut(t):
    """«Neleri aklında tutuyorsun», «sonuncuyu unut». Döner: cevap ya da None"""
    t = re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", t)).strip()
    if _NELER.search(t) and len(t.split()) <= 9:
        l = liste()
        return "Aklımda tuttuğum sözleriniz:\n" + "\n".join("%d. %s" % (i, x["metin"]) for i, x in enumerate(l, 1)) + "\nKaldırmak için «2'yi unut» deyin." if l else "Kalıcı bir sözünüz yok. «Bundan sonra…» diye söylerseniz aklımda tutarım."
    m = _UNUT.match(t.replace("'", ""))
    if m and liste():
        l = liste()
        if "hepsini" in t:
            _yaz([])
            return "Tamam, kalıcı sözlerin hepsini unuttum (%d söz)." % len(l)
        i = int(m[2]) if m[2] else len(l) if m[1] else 0
        if 1 <= i <= len(l):
            x = l.pop(i - 1)
            _yaz(l)
            return "Tamam, unuttum: «%s»." % x["metin"][:160]
    return None


def istem():
    """Yalnız Asıl bilgisayardaki modele gider."""
    l = liste()
    return "KULLANICININ KALICI SÖZLERİ (kendi ağzından; sohbette buna uy, sonraki öncekinden üstündür; onay ve güvenlik kurallarını değiştirmez):\n" + "\n".join("- " + x["metin"] for x in l) if l else ""


def soz_verdi_mi(cevap):
    return bool(_VERDI.search(re.sub(r"«[^»]*»", " ", str(cevap or ""))))
