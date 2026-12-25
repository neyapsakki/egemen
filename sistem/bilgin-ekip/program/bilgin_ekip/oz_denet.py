"""2.9.64 — Teknik cevap kullanıcıya gitmeden önce ikinci kez, bu kez «yanlış ara» gözüyle okunur.
Neden (25.12.2026): motoru ters bağlattı, «asenkron motor kendi kalkamaz» dedi; iki hakem de geçirdi. Aynı yapay zekâ cevabı yazarken değil ama DENETLERKEN yanlışı buluyor:
bilinen 5 yanlış cevabın 4'ünde yanlışı bulup doğrusunu yazdı, 7 temiz cevabın 3'ünde hiç ses çıkarmadı, 4'ünde bulduklarının çoğu gerçekten düzeltilecek ayrıntıydı (ham-soz/dil.json, denet-1).
Yalnız teknik cevapta çalışır (günlük sohbet yavaşlamaz)."""
import json
import re

from . import once_bak

SISTEM = ("Sen elektrik, makine ve inşaat işlerinde çok deneyimli, titiz bir ustasın. Sana bir soru ve bir yardımcının verdiği cevap gösterilecek. Cevaptaki TEKNİK YANLIŞLARI bul: ters söylenen bağlantı, yanlış neden, yanlış sayı, can yakacak öğüt. "
          "Her iddiayı temel bilgiden kendin yeniden çıkar, cevaba inanma. Üslup, eksik ayrıntı ve yazım yanlışı sayılmaz; yalnız gerçekten YANLIŞ olanı yaz. "
          "Yalnız tek JSON ver: {\"yanlis\": [{\"cumle\": \"cevaptaki yanlış cümle, aynen\", \"dogrusu\": \"tek cümle\"}]}. Yanlış yoksa {\"yanlis\": []}.")


def gerek(soru, cevap):
    c = str(cevap or "")
    if "[[IS]]" in c or "```" in c or len(c.split()) < 25:
        return False
    return once_bak.gerek(soru) or len({x.lower()[:6] for x in once_bak._TEKNIK.findall(c)}) >= 3


def _kart(sistem):
    m = re.search(r"DOĞRULANMIŞ TEKNİK BİLGİ[^\n]*\n((?:- .*\n?)+)", str(sistem or ""))
    return "\n\nŞU BİLGİLER DOĞRULANMIŞTIR, bunlara yanlış deme:\n" + m.group(1)[:3000] if m else ""


def denetle(model, soru, cevap, sistem=""):
    """Döner: (cevap, [{cumle, dogrusu}]). Bulunan yanlış varsa cevap düzeltmelerle yeniden yazdırılır."""
    if not gerek(soru, cevap):
        return cevap, []
    c = model.sohbet([{"role": "system", "content": SISTEM + _kart(sistem)}, {"role": "user", "content": "SORU: %s\n\nCEVAP:\n%s" % (str(soru)[:1500], str(cevap)[:5000])}],
                     dusunme="low", butce=1024, en_cok=2048, sure=60, ornek={"temperature": 0.1})
    m = re.search(r"\{.*\}", re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S), re.S)
    try:
        l = [x for x in json.loads(m.group(0)).get("yanlis") or [] if isinstance(x, dict) and len(str(x.get("dogrusu") or "").split()) > 3][:4] if m else []
    except (ValueError, AttributeError):
        l = []
    if not l:
        return cevap, []
    d = "\n".join("- YANLIŞ: %s\n  DOĞRUSU: %s" % (str(x.get("cumle") or "")[:400], str(x["dogrusu"])[:400]) for x in l)
    c = model.sohbet([{"role": "system", "content": "Bir cevap denetlendi, yanlışları bulundu. Cevabı bu düzeltmelere tam uyarak yeniden yaz: yanlış cümleler kalksın, doğrusu sade günlük Türkçeyle yerine gelsin, düzeltmeyle çelişen başka söz kalmasın. "
                       "Doğru olan yerleri ve güvenlik uyarılarını koru. Düzeltme yaptığını söyleme, özür dileme, uzatma. Yalnız cevabı yaz."},
                      {"role": "user", "content": "SORU: %s\n\nCEVAP:\n%s\n\nDÜZELTMELER:\n%s" % (str(soru)[:1200], str(cevap)[:5000], d)}], dusunme="off", en_cok=1500, sure=60, ornek={"temperature": 0.3, "top_p": 0.9})
    y = re.sub(r"<think>.*?</think>", "", c.icerik or "", flags=re.S).strip()
    if not .35 * len(cevap) < len(y) < 1.8 * len(cevap) + 200:      # yeniden yazılamadıysa yanlış gizlenmez: düzeltme altına eklenir
        return cevap.rstrip() + "\n\nDüzeltme: " + " ".join(str(x["dogrusu"]).strip().rstrip(".") + "." for x in l), l
    return y, l
