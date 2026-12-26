"""2.1 — Kabul listesi ve hedef kilidi.

Kabul listesi: isteğin 3–12 maddelik, numaralı (M1, M2…) karşılığı. Kesin kısım programla çıkarılır (numaralı satırlar, sorular,
adı geçen dosyalar, «## Doğrulama» komutları); kalanı modele tek kısa çağrıyla çıkartılır. Her madde mümkünse çalıştırılabilir bir
kontrole bağlanır (dosya var mı / dosyada şu yazı var mı / komut 0 dönüyor mu) — böyle maddeler «kesin» karara bağlanır.
Hedef kilidi: asıl istek birebir + maddeler + yasaklar; iş boyunca değişmez (ajan dosyaya yazamaz; değişirse motor geri koyar).
Ayrıca sistem mesajının sonuna iş boyunca bayt bayt aynı kısa blok eklenir (uzun işlerde hedeften kaymaya karşı)."""
import hashlib
import json
import logging
import os
import re
import stat
from pathlib import Path

from . import ayar

log = logging.getLogger("ekip.kabul")

CIKAR = """Kullanıcının isteğini, yapılan işin denetlenebileceği 3–10 maddelik bir KABUL LİSTESİNE çevir. Türkçe yaz.
Kurallar: her madde tek, somut, doğrulanabilir bir şart olsun ve YALNIZ istekte gerçekten yazanlardan çıksın. Madde uydurma,
istekte olmayan sayı / biçim / dosya adı ekleme. Dosya adlarını istekte yazdığı gibi bırak (çevirme).
Mümkünse kontrol ekle (yalnız istekte birebir geçen dosya adı ve yazı için):
- {"tur":"dosya_var","deger":"<istekteki dosya adı>"}
- {"tur":"metin_var","dosya":"<istekteki dosya adı>","deger":"<istekte birebir geçen, çıktıda da geçmesi gereken kısa yazı>"}
Kontrol yazamıyorsan "kontrol": null bırak.
Yalnız JSON ver: {"maddeler":[{"metin":"…","kontrol":{…}|null}]}"""

_NUMARALI = re.compile(r"(?m)^\s*(?:\d{1,2}[.)]|[-*•])\s+(.{6,300})$")
_SORU = re.compile(r"[^.!?\n]{8,250}\?")


def _temiz(x):
    return re.sub(r"\s+", " ", str(x or "")).strip()


_LAF = re.compile(r"(?i)\b(?:anladın|anlıyor|tamam|biliyor|değil|oldu|görüyor)\s?(?:mı|mi|mu|mü|musun|mısın)\b[^\w]*$")      # «anladın mı?» soru değildir


def ilk_soz(metin):
    """Kullanıcının asıl isteği: Egemen'in başlamadan sorduğu soru ve verilen cevap madde olmaz (iş 275: «telefonunun modeli nedir» cevaplanacak soru sanıldı)."""
    return re.split(r"\n\nBaşlamadan önce bana sorduğun:", str(metin or ""))[0]


def kesin_maddeler(is_, beklenen):
    l = []
    metin = ilk_soz(is_.get("metin"))
    for m in _NUMARALI.finditer(metin):
        l.append({"metin": _temiz(m.group(1)), "kontrol": None, "kaynak": "istek"})
    for m in _SORU.finditer(metin):
        s = _temiz(m.group(0))
        if not _LAF.search(s) and not any(s in x["metin"] for x in l):
            l.append({"metin": "Soru cevaplanmış: «%s»" % s, "kontrol": None, "kaynak": "istek"})
    for ad in beklenen:
        l.append({"metin": "«%s» dosyası oluşturulmuş" % ad, "kontrol": {"tur": "dosya_var", "deger": ad}, "kaynak": "istek"})
    return l


def model_maddeleri(is_, model):
    from .llm import json_cikar
    istek = (is_.get("metin") or "") + (("\n\nEk talimat:\n" + is_["talimat"]) if is_.get("talimat") else "")
    try:
        c = model.sohbet([{"role": "system", "content": CIKAR}, {"role": "user", "content": istek[:12000]}], dusunme="low", butce=1024,
                         en_cok=2048, sure=300, json_kip=True)
        j = json_cikar(c.icerik) or {}
    except Exception as e:      # noqa: BLE001
        log.warning("kabul listesi çıkarılamadı: %s", e)
        return []
    l = []
    for x in (j.get("maddeler") or [])[:10]:
        if not isinstance(x, dict) or not _temiz(x.get("metin")):
            continue
        k = _kontrol_dogrula(x.get("kontrol"), istek)
        l.append({"metin": _temiz(x["metin"])[:300], "kontrol": k, "kaynak": "model"})
    return l


def tam_yol(dosya, istek):
    """Kullanıcı dosyayı tam yoluyla yazdıysa («E:\\…\\x.cmd») o yol; yoksa boş."""
    if not dosya:
        return ""
    m = re.search(r"(?i)(?:[a-z]:[\\/]|(?<![\w/])/)[^\"'«»<>|*?\n]*?" + re.escape(dosya) + r"(?!\w)", istek or "")
    return m.group(0) if m else ""


def _kontrol_dogrula(k, istek):
    """Modelin yazdığı kontrol ancak KULLANICININ SÖZÜNE dayanıyorsa «kesin» olur (gerçek denemede küçük model dosya adını çevirdi,
    istem örneğini kopyaladı, dosyaya YAZAN bir komutu «kontrol» diye verdi). Komut kontrolü modelden hiç alınmaz."""
    if not isinstance(k, dict):
        return None
    ist = re.sub(r"\s+", " ", (istek or "").lower())
    tur = k.get("tur")
    dosya = os.path.basename(str(k.get("deger") if tur == "dosya_var" else k.get("dosya") or "")).lower()
    tam = tam_yol(dosya, istek)
    if tur == "dosya_var":
        if tam and os.path.exists(tam):
            return None      # 2.5.9 (iş 109): zaten var olan dosya işin çıktısı değildir; «MERHABA.cmd yok» deyip çalıştırmayı 13 kez tekrarlatmıştı
        return dict({"tur": tur, "deger": os.path.basename(str(k["deger"]))}, **({"yol": tam} if tam else {})) if dosya and dosya in ist else None
    if tur == "metin_var":
        d = re.sub(r"\s+", " ", str(k.get("deger") or "")).strip()
        if dosya and dosya in ist and len(d) >= 3 and d.lower() in ist:
            return dict({"tur": tur, "dosya": os.path.basename(str(k["dosya"])), "deger": d}, **({"yol": tam} if tam else {}))
    return None


def atlanan_cumle(istek, maddeler):
    """2.9.33 (iş 272): «kapatıp açınca dosyalarım silinmesin» cümlesi listeye hiç girmemişti. Uzun istekte hiçbir maddede karşılığı olmayan cümle olduğu gibi madde olur."""
    from .beceri import kelimeler
    istek = re.split(r"\n\n\(", ilk_soz(istek))[0]
    if len(istek.split()) < 25:
        return []
    kok = lambda m: {k[:4] for k in kelimeler(m) if len(k) > 3}
    var = set().union(*[kok(x["metin"]) for x in maddeler]) if maddeler else set()
    l = []
    for c in re.split(r"(?<=[.!?;])\s+|\n+", istek):
        k = kok(c)
        if len(c.split()) >= 4 and len(k) >= 3 and not c.rstrip().endswith("?") and len(k & var) < 0.45 * len(k):
            l.append(_temiz(c))
    return l[:4]


def cikar(is_, model, beklenen):
    l = kesin_maddeler(is_, beklenen)
    if ayar.duzenek("kabul_listesi") and model is not None:
        for x in model_maddeleri(is_, model):
            if not any(_benzer(x["metin"], y["metin"]) or _ayni_dosya(x, y) for y in l):
                l.append(x)
    if l and any(x["kaynak"] == "model" for x in l):
        l += [{"metin": "Sözündeki şu istek de karşılanmış: «%s»" % c[:260], "kontrol": None, "kaynak": "istek"} for c in atlanan_cumle(is_.get("metin"), l)]
    if not l:
        l = [{"metin": "İsteğin tamamı karşılanmış: «%s»" % _temiz(is_.get("metin"))[:300], "kontrol": None, "kaynak": "istek"}]
    l = l[:14]
    for i, x in enumerate(l, 1):
        x["no"] = "M%d" % i
        x["durum"] = "kanitsiz"
        x["kanit"] = ""
    return l


def _ayni_dosya(x, y):
    kx, ky = x.get("kontrol") or {}, y.get("kontrol") or {}
    return kx.get("tur") == ky.get("tur") == "dosya_var" and os.path.basename(str(kx.get("deger"))).lower() == os.path.basename(str(ky.get("deger"))).lower()


def _benzer(a, b):
    a, b = set(re.findall(r"\w{4,}", a.lower())), set(re.findall(r"\w{4,}", b.lower()))
    return bool(a and b) and len(a & b) / max(1, min(len(a), len(b))) >= 0.7


def liste_metni(maddeler):
    return "\n".join("%s. %s%s" % (x["no"], x["metin"], "" if not x.get("kontrol") else "  [kontrol: %s]" % _kontrol_yazi(x["kontrol"]))
                     for x in maddeler)


def _kontrol_yazi(k):
    if k["tur"] == "dosya_var":
        return "dosya var: %s" % k.get("deger")
    if k["tur"] == "metin_var":
        return "%s içinde «%s»" % (k.get("dosya"), str(k.get("deger"))[:40])
    return "komut: %s" % str(k.get("deger"))[:60]


def duzeltmeyi_uygula(maddeler, metin):
    """Kullanıcı listeyi telefondan düzelttiyse (satır satır), yeni listeyi kurar; kontrolü olan eski maddeler korunur."""
    satirlar = [re.sub(r"^\s*(M?\d+[.)]?\s*)", "", s).strip() for s in (metin or "").splitlines() if s.strip()]
    if not satirlar:
        return maddeler
    eski = {x["metin"]: x for x in maddeler}
    l = []
    for i, s in enumerate(satirlar[:12], 1):
        s2 = re.sub(r"\s*\[kontrol:.*\]$", "", s)
        x = dict(eski.get(s2) or {"metin": s2, "kontrol": None, "kaynak": "kullanici"})
        x.update(no="M%d" % i, durum="kanitsiz", kanit="")
        l.append(x)
    return l


# ------------------------------------------------------------------ hedef kilidi
def kilit_klasoru(b):
    return Path(str(b.calisma) + ".kilit")


def kilit_yaz(b, is_, maddeler, yasaklar):
    kl = kilit_klasoru(b)
    kl.mkdir(parents=True, exist_ok=True)
    p = kl / "HEDEF_KILIDI.json"
    v = {"istek": is_.get("metin") or "", "talimat": is_.get("talimat") or "", "maddeler": [{k: x.get(k) for k in ("no", "metin", "kontrol")}
                                                                                          for x in maddeler],
         "yasaklar": yasaklar, "dogrulama": _dogrulama(is_)}
    veri = json.dumps(v, ensure_ascii=False, indent=1)
    if p.exists():
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
        except OSError:
            pass
    p.write_bytes(veri.encode("utf-8"))      # 2.9.19: write_text Windows'ta satır sonunu değiştiriyor, özet hiç tutmuyor, her işte «kilit değiştirilmiş» deniyordu
    try:
        os.chmod(p, stat.S_IREAD)      # salt okunur
    except OSError:
        pass
    return p, hashlib.sha256(veri.encode("utf-8")).hexdigest()


def kilit_denetle(b, ozet, yedek):
    """Değişmişse geri yazar. Döner: True = değişmişti."""
    p = kilit_klasoru(b) / "HEDEF_KILIDI.json"
    try:
        v = p.read_bytes()
    except OSError:
        v = b""
    if hashlib.sha256(v).hexdigest() == ozet:
        return False
    try:
        os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
    except OSError:
        pass
    p.write_bytes(yedek.encode("utf-8"))
    try:
        os.chmod(p, stat.S_IREAD)
    except OSError:
        pass
    return True


def _dogrulama(is_):
    t = is_.get("talimat") or ""
    i = t.lower().find("## doğrulama")
    if i < 0:
        return []
    return [x.strip() for x in re.findall(r"```(?:\w+)?\n(.*?)```", t[i:i + 4000], re.S) for x in x.strip().splitlines() if x.strip()][:6]


def sistem_blogu(is_):
    """50–100 kelime-parçası; iş boyunca aynı."""
    amac = _temiz(is_.get("metin"))[:240]
    return ("HEDEF KİLİDİ (iş boyunca değişmez): Asıl amaç: «%s». Yasaklar: var olan testleri değiştirme, silme ya da atlatma; isteğin "
            "dışına çıkma; kanıtsız «bitti» deme. «Bitti» kararını dış kontrol verir; senin yazdığın test tek başına kanıt sayılmaz." % amac)
