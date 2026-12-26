"""2.9.64 — Teknik cevap kullanıcıya gitmeden önce ikinci kez, bu kez «yanlış ara» gözüyle okunur.
Neden (25.12.2026): motoru ters bağlattı, «asenkron motor kendi kalkamaz» dedi; iki hakem de geçirdi. Aynı yapay zekâ cevabı yazarken değil ama DENETLERKEN yanlışı buluyor:
bilinen 5 yanlış cevabın 4'ünde yanlışı bulup doğrusunu yazdı, 7 temiz cevabın 3'ünde hiç ses çıkarmadı, 4'ünde bulduklarının çoğu gerçekten düzeltilecek ayrıntıydı (ham-soz/dil.json, denet-1).
denet-2: «her kabloyu tek tek izle» sözüyle bilinen 8 yanlışın 6'sı. Düzeltilmiş cevap da bir kez daha okunur (düzeltirken yeni yanlış girebiliyordu).
Yalnız teknik cevapta çalışır (günlük sohbet yavaşlamaz)."""
import json
import re
import time

from . import once_bak

SISTEM = ("Sen elektrik, makine ve inşaat işlerinde çok deneyimli, titiz bir ustasın. Sana bir soru ve bir yardımcının verdiği cevap gösterilecek. Cevaptaki TEKNİK YANLIŞLARI bul: ters ya da eksik tarif edilen bağlantı (her kablonun nereden nereye gittiğini tek tek izle), yanlış neden, yanlış sayı, can yakacak öğüt, sorulandan başka bir şeyi (sorulan motorken araba tekerleği gibi) anlatan bölüm. "
          "Her iddiayı temel bilgiden kendin yeniden çıkar, cevaba inanma. «Daha iyisi şöyle olurdu» türünden öneri, üslup, eksik ayrıntı ve yazım yanlışı sayılmaz; yalnız gerçekten YANLIŞ olanı yaz. "
          "Yalnız tek JSON ver: {\"yanlis\": [{\"cumle\": \"cevaptaki yanlış cümle, aynen\", \"dogrusu\": \"tek cümle\"}]}. Yanlış yoksa {\"yanlis\": []}.")


SURE = 18


def gerek(soru, cevap):
    c = str(cevap or "")
    if "[[IS]]" in c or "```" in c or len(c.split()) < 25:
        return False
    return once_bak.gerek(soru) or len({x.lower()[:6] for x in once_bak._TEKNIK.findall(c)}) >= 3


def _kart(sistem):
    m = re.search(r"DOĞRULANMIŞ TEKNİK BİLGİ[^\n]*\n((?:- .*\n?)+)", str(sistem or ""))
    return "\n\nŞU BİLGİLER DOĞRULANMIŞTIR, bunlara yanlış deme:\n" + m.group(1)[:3000] if m else ""


def _bul(model, soru, cevap, kart):
    c = model.sohbet([{"role": "system", "content": SISTEM + kart}, {"role": "user", "content": "SORU: %s\n\nCEVAP:\n%s" % (str(soru)[:1500], str(cevap)[:5000])}],
                     dusunme="low", butce=1024, en_cok=2048, sure=60, ornek={"temperature": 0.1})
    m = re.search(r"\{.*\}", re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S), re.S)
    try:
        return [x for x in json.loads(m.group(0)).get("yanlis") or [] if isinstance(x, dict) and len(str(x.get("dogrusu") or "").split()) > 3][:4] if m else []
    except (ValueError, AttributeError):
        return []


def _yaz(model, soru, cevap, l):
    d = "\n".join("- YANLIŞ: %s\n  DOĞRUSU: %s" % (str(x.get("cumle") or "")[:400], str(x["dogrusu"])[:400]) for x in l)
    c = model.sohbet([{"role": "system", "content": "Bir cevap denetlendi, yanlışları bulundu. Cevabı bu düzeltmelere tam uyarak yeniden yaz: yanlış cümleler kalksın, doğrusu sade günlük Türkçeyle yerine gelsin, düzeltmeyle çelişen başka söz kalmasın. "
                       "Doğru olan yerleri ve güvenlik uyarılarını koru. Yeni bilgi ekleme, uzatma, düzeltme yaptığını söyleme, özür dileme. Yalnız cevabı yaz."},
                      {"role": "user", "content": "SORU: %s\n\nCEVAP:\n%s\n\nDÜZELTMELER:\n%s" % (str(soru)[:1200], str(cevap)[:5000], d)}], dusunme="off", en_cok=1500, sure=60, ornek={"temperature": 0.3, "top_p": 0.9})
    y = re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S).strip()
    return y if .35 * len(cevap) < len(y) < 1.8 * len(cevap) + 200 else ""


def denetle(model, soru, cevap, sistem="", tur=2):
    """Döner: (cevap, [{cumle, dogrusu}]). Bulunan yanlış varsa cevap düzeltmelerle yeniden yazdırılır, yazılan da bir kez daha okunur."""
    if not gerek(soru, cevap):
        return cevap, []
    kart, hepsi = _kart(sistem), []
    t0 = time.time()
    for i in range(tur):
        if i and time.time() - t0 > SURE:      # kullanıcı bekliyor: ikinci okuma uzarsa yapılmaz (P04: 56 sn)
            break
        l = _bul(model, soru, cevap, kart)
        if not l:
            break
        hepsi += l
        y = _yaz(model, soru, cevap, l)
        if not y:      # yeniden yazılamadıysa yanlış gizlenmez: düzeltme altına eklenir
            return cevap.rstrip() + "\n\nDüzeltme: " + " ".join(str(x["dogrusu"]).strip().rstrip(".") + "." for x in l), hepsi
        cevap = y
    return cevap, hepsi
