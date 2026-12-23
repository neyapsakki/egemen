"""2.4 — Karşı görüş: kararı övmek yerine zayıf yerini arar. Dayanağı olmayan itiraz GÖSTERİLMEZ; bir şey bulamazsa «risk bulamadım» der.

1. Malzeme toplanır: kullanıcının yazdığı, eklediği belgeler, Depo'daki ilgili notlar (yalnız okunur). Her parçaya numara verilir (K1, K2…).
2. Model, itirazlarını dar bir kalıba yazar: itiraz + dayanak (parça no ve oradan HARFİ HARFİNE alıntı) ya da «genel bilgi».
3. Python denetler: alıntı o parçada gerçekten var mı, itirazdaki sayılar malzemede geçiyor mu. Tutmayan atılır (kaç tane atıldığı yazılır)."""
import json
import logging
import re

from . import llm, ozet as O, soztarih as T

log = logging.getLogger("ekip.karsi")
SISTEM = """Kararı destekleyen değil, KARŞI ÇIKAN danışmansın. Görevin kararın gerçekten zarar verebilecek en önemli zayıf noktalarını bulmak. Övme, yumuşatma.
Kurallar:
- En çok 4 itiraz. Önemsiz, herkese uyan genel laflar (ör. «iyi planlayın», «riskleri değerlendirin») YASAK.
- Her itirazın dayanağı olsun: malzemedeki bir parçadan harfi harfine kısa alıntı («kaynak»: "K2", «alinti»: "…"). Malzemede yoksa «kaynak»: "genel", «alinti»: "" yaz.
- Malzemede olmayan rakam YAZMA.
- Gerçekten ciddi bir itiraz yoksa «itirazlar» boş liste olsun; zorla kusur çıkarma.
- «bilinmeyen»: karar vermeden önce kullanıcının öğrenmesi gereken en çok 3 bilgi (soru olarak).
Yalnız JSON yaz:
{"itirazlar": [{"baslik": "…", "neden": "bir iki cümle", "kaynak": "K1", "alinti": "…", "onlem": "ne yapılırsa azalır"}], "bilinmeyen": ["…?"]}"""


def _sade(m):
    return re.sub(r"[^\wçğıöşü]+", " ", T.kucuk(m)).strip()


def malzeme(is_, b):
    P = [("Sizin yazdığınız", is_["metin"])]
    from . import motor
    for y in is_.get("ek_yollari") or []:
        try:
            m = motor._belge_yazisi(y, 9000)
        except Exception:      # noqa: BLE001
            m = ""
        if m and m.strip():
            import os
            P.append((os.path.basename(y), m))
    if getattr(b, "depo", None):
        try:
            gor = set()
            for w in sorted(set(re.findall(r"[a-zçğıöşüA-ZÇĞİÖŞÜ]{4,}", is_["metin"])), key=len, reverse=True)[:6]:
                for n in b.depo.notlarda_ara(w)[:4]:
                    if n["id"] not in gor and len(gor) < 6:
                        gor.add(n["id"])
                        t = b.depo.not_oku(n["id"])
                        P.append(("Notunuz: %s" % t["baslik"], t["metin"][:5000]))
        except Exception as h:      # noqa: BLE001
            log.warning("notlar okunamadı: %s", h)
    return P


def denetle(j, P):
    """(geçen itirazlar, atılan sayısı). Alıntı parçada yoksa ya da itirazda malzemede olmayan sayı varsa atılır."""
    hepsi = O.sayilar("\n".join(m for _, m in P))
    iyi, atilan = [], 0
    for x in (j.get("itirazlar") or [])[:6]:
        if not isinstance(x, dict):
            continue
        baslik, neden, alinti = str(x.get("baslik") or "").strip(), str(x.get("neden") or "").strip(), str(x.get("alinti") or "").strip()
        m = re.fullmatch(r"K(\d+)", str(x.get("kaynak") or "").strip())
        if len(baslik) < 4 or len(neden) < 15 or not O.sayilar(baslik + " " + neden + " " + str(x.get("onlem") or "")) <= hepsi:
            atilan += 1
            continue
        if m:
            i = int(m[1]) - 1
            if not (0 <= i < len(P)) or len(_sade(alinti)) < 6 or _sade(alinti) not in _sade(P[i][1]):
                atilan += 1
                continue
            iyi.append(dict(baslik=baslik, neden=neden, kaynak=P[i][0], alinti=alinti[:300], onlem=str(x.get("onlem") or "").strip()))
        else:
            iyi.append(dict(baslik=baslik, neden=neden, kaynak="", alinti="", onlem=str(x.get("onlem") or "").strip()))
    iyi.sort(key=lambda x: not x["kaynak"])
    return iyi[:4], atilan


def yazi(iyi, atilan, bilinmeyen, P):
    l = []
    if not iyi:
        l.append("**Ciddi bir risk bulamadım.** Bu, karar kesin doğru demek değildir; elimdeki bilgide kararı bozacak bir şey görünmüyor.")
    for i, x in enumerate(iyi, 1):
        l.append("**%d. %s**\n\n%s\n\n%s%s" % (i, x["baslik"], x["neden"], ("Dayanak · %s: «%s»" % (x["kaynak"], x["alinti"])) if x["kaynak"] else "Dayanak · genel bilgi; sizin kayıtlarınızda karşılığı yok.",
                                                  ("\n\nAzaltmak için: " + x["onlem"]) if x["onlem"] else ""))
    if bilinmeyen:
        l.append("**Karar vermeden önce öğrenin**\n\n" + "\n".join("- " + str(s)[:200] for s in bilinmeyen[:3]))
    l.append("Bakılan: " + "; ".join(a for a, _ in P) + "." + (" Dayanağı tutmayan %d itiraz elendi." % atilan if atilan else "") + " Son karar sizin.")
    return "\n\n".join(l)


def calistir(is_, b, model):
    P = malzeme(is_, b)
    b.olay("⚖ Karşı görüş: %d kaynak okunuyor…" % len(P))
    ist = "\n\n".join("[K%d] %s\n%s" % (i + 1, a, m) for i, (a, m) in enumerate(P))[:60000]
    j = None
    for k in range(2):
        c = model.sohbet([{"role": "system", "content": SISTEM}, {"role": "user", "content": "KARAR: %s\n\nMALZEME:\n%s" % (is_["metin"][:3000], ist)}],
                         dusunme="high" if k == 0 else "off", en_cok=6000 if k == 0 else 1600, json_kip=k > 0, sure=900)
        j = llm.json_cikar(c.icerik)
        if isinstance(j, dict) and isinstance(j.get("itirazlar"), list):
            break
        j = None
    if j is None:
        return {"durum": "basarisiz", "sonuc": "Karşı görüş çıkarılamadı (model beklenen biçimde cevap vermedi). Yeniden deneyin.", "dogrulama": "", "dogrulama_gecti": False}
    iyi, atilan = denetle(j, P)
    b.olay("⚖ %d itiraz dayanağıyla tuttu, %d elendi." % (len(iyi), atilan))
    bil = [str(s) for s in j.get("bilinmeyen") or [] if isinstance(s, str) and len(s) > 5 and O.sayilar(s) <= O.sayilar(ist)]
    return {"durum": "cevap", "sonuc": yazi(iyi, atilan, bil, P), "dogrulama": "Alıntılar kaynaklarında harfi harfine arandı; tutmayan %d itiraz gösterilmedi.\n%s" % (atilan, json.dumps(iyi, ensure_ascii=False)[:3000]),
            "dogrulama_gecti": False}
