"""2.4 — Toplantı özeti: ses / video kaydından ya da yazılı dökümden KARARLAR, SÖZLER (kim, ne, ne zaman), AÇIK KALANLAR — her biri kayıttaki dakikasıyla.

* Konuşanı sesinden ayıramaz. Kişi adı ancak kayıtta SÖYLENDİYSE yazılır; yoksa «kim olduğu söylenmedi».
* Model yalnız satır numarası gösterir; dakika, ad ve tarih o satırlarda gerçekten geçiyor mu Python bakar. Geçmeyen madde atılır ya da boş bırakılır.
* Tarih sözü («cumaya kadar») kayıt gününe göre Python'da hesaplanır. Bulunan sözler telefona ADAY olarak gider; kullanıcı «takip et» demeden hatırlatma kurulmaz."""
import logging
import os
import re
import time
from datetime import date
from pathlib import Path

from . import llm, medya, ozet as O, soztarih as T

log = logging.getLogger("ekip.toplanti")
PARCA = 16000
SISTEM = """Bir toplantı / konuşma dökümü okuyorsun. Satırlar numaralı: «[12] 4:12 söz». Yalnız dökümde AÇIKÇA söylenenleri çıkar; yorum ve tahmin ekleme.
- kararlar: kesinleşen kararlar. «no» = kararın söylendiği satır.
- sozler: birinin yapacağını söylediği işler. «kim» = dökümde adı geçiyorsa adı, geçmiyorsa "" ; «ne» = yapacağı iş; «ne_zaman» = dökümdeki tarih sözü (yoksa "").
- acik: konuşulup karara bağlanmayan konular.
- ozet: bu bölümün 1-2 cümlelik özeti.
Yoksa boş liste ver. Yalnız JSON yaz:
{"ozet": "…", "kararlar": [{"no": 12, "metin": "…"}], "sozler": [{"no": 15, "kim": "", "ne": "…", "ne_zaman": ""}], "acik": [{"no": 20, "metin": "…"}]}"""


def dokum(is_, b):
    """[(saniye, söz)] — ses / video dosyası, .srt / .txt eki ya da işin kendi metni."""
    for y in is_.get("ek_yollari") or []:
        u = os.path.splitext(y)[1].lower()
        if u in medya.SES_UZ or u in medya.VIDEO_UZ:
            b.olay("👂 Kayıt dinleniyor: %s (%s)…" % (os.path.basename(y), medya.zaman(medya.sure_sn(y))))
            d, _ = medya.dokum_al(Path(y), b)
            return [(float(a), t) for a, _, t in d], os.path.basename(y), True
    for y in is_.get("ek_yollari") or []:
        if os.path.splitext(y)[1].lower() in (".txt", ".md", ".srt", ".vtt"):
            return _yazidan(Path(y).read_text(encoding="utf-8", errors="replace")), os.path.basename(y), False
    return _yazidan(is_["metin"]), "yazdığınız metin", False


def _yazidan(m):
    l, an = [], 0.0
    for s in m.replace("\r", "").split("\n"):
        s = s.strip()
        k = re.match(r"(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,]\d+)?(?:\s*-->.*)?(?:\s+(.*))?$", s)
        if k:
            an = int(k[1] or 0) * 3600 + int(k[2]) * 60 + int(k[3])
            s = (k[4] or "").strip()
        if s and not s.isdigit() and s != "WEBVTT":
            l += [(an, c) for c in T.cumleler(s)]
    return l


def _yakin(D, i, n=2):
    return " ".join(t for _, t in D[max(0, i - n):i + n + 1])


def denetle(j, D, gun):
    """Model çıktısını döküme göre süzer. Döner: {"kararlar", "sozler", "acik"}, atılan sayısı."""
    cik, atilan = {"kararlar": [], "sozler": [], "acik": []}, 0
    butun = T.kucuk(" ".join(t for _, t in D))
    for tur in cik:
        for x in (j.get(tur) or [])[:15]:
            if not isinstance(x, dict):
                continue
            metin = str(x.get("ne" if tur == "sozler" else "metin") or "").strip()
            try:
                i = int(x.get("no")) - 1
            except (TypeError, ValueError):
                i = -1
            if not (0 <= i < len(D)) or len(metin) < 6:
                atilan += 1
                continue
            c = _yakin(D, i)
            ort, k = O.kokler(metin) & O.kokler(c), O.kokler(metin)
            if not k or len(ort) < max(1, round(len(k) * .34)) or not O.sayilar(metin) <= O.sayilar(c):      # söylenmeyen şey
                atilan += 1
                continue
            m = {"an": D[i][0], "metin": metin[:300]}
            if tur == "sozler":
                kim = str(x.get("kim") or "").strip()
                m["kim"] = kim if kim and all(re.search(r"\b" + re.escape(w), butun) for w in T.kucuk(kim).split()) else ""
                z = str(x.get("ne_zaman") or "").strip()
                d, ifade = T.tarih_bul(z, gun) if z else (None, "")
                if d is None or not re.search(re.escape(ifade), T.kucuk(c)):      # tarih sözü o anda gerçekten söylenmiş mi
                    d, ifade = T.tarih_bul(D[i][1], gun)
                m["tarih"], m["ifade"] = (d.isoformat(), ifade) if d and d >= gun else ("", "")
            if not any(O.kokler(y["metin"]) == O.kokler(metin) or (abs(y["an"] - m["an"]) < 20 and len(O.kokler(y["metin"]) & O.kokler(metin)) >= .7 * len(O.kokler(metin))) for y in cik[tur]):
                cik[tur].append(m)
    return cik, atilan


def yazi(cik, ozetler, D, ad, sesli, atilan):
    an = (lambda x: " · %s" % medya.zaman(x["an"])) if sesli or any(a for a, _ in D) else (lambda x: "")
    tr = lambda d: "%s.%s.%s" % (d[8:10], d[5:7], d[:4])
    l = []
    if ozetler:
        l.append("## Özet\n\n" + " ".join(ozetler))
    l.append("## Kararlar\n\n" + ("\n".join("- %s%s" % (x["metin"], an(x)) for x in cik["kararlar"]) or "Açıkça söylenen bir karar yok."))
    l.append("## Sözler\n\n" + ("\n".join("- **%s**: %s%s%s" % (x["kim"] or "Adı söylenmedi", x["metin"], (" — %s (%s)" % (x["ifade"], tr(x["tarih"]))) if x["tarih"] else " — günü söylenmedi", an(x)) for x in cik["sozler"]) or "Verilen bir söz yok."))
    if cik["acik"]:
        l.append("## Açık kalanlar\n\n" + "\n".join("- %s%s" % (x["metin"], an(x)) for x in cik["acik"]))
    l.append("Kaynak: %s, %d söz.%s Konuşanlar sesinden ayırt edilmez; ad yalnız kayıtta söylendiyse yazılır." % (ad, len(D), " Kayıtta karşılığı bulunamayan %d madde atıldı." % atilan if atilan else ""))
    return "\n\n".join(l)


def calistir(is_, b, model, gun=None):
    gun = gun or date.today()
    D, ad, sesli = dokum(is_, b)
    if len(" ".join(t for _, t in D).split()) < 12:
        return {"durum": "basarisiz", "sonuc": "Kayıtta anlaşılır konuşma bulunamadı. Ses çok kısık ya da kayıt boş olabilir.", "dogrulama": "", "dogrulama_gecti": False}
    kl = Path(b.calisma)
    (kl / "toplanti-dokumu.txt").write_text("\n".join("%s  %s" % (medya.zaman(a), t) for a, t in D), encoding="utf-8")
    b.degisiklik.append("yazıldı: %s" % (kl / "toplanti-dokumu.txt"))
    parcalar, p, u = [], [], 0
    for i, (a, t) in enumerate(D):
        s = "[%d] %s %s" % (i + 1, medya.zaman(a), t)
        if u + len(s) > PARCA and p:
            parcalar.append(p)
            p, u = p[-6:], sum(len(x) for x in p[-6:])
        p.append(s)
        u += len(s)
    parcalar.append(p)
    top, ozetler, okunmayan = {"kararlar": [], "sozler": [], "acik": []}, [], 0
    for n, p in enumerate(parcalar):
        b.olay("📝 Toplantı okunuyor (%d/%d)…" % (n + 1, len(parcalar)))
        j = None
        for k in range(2):
            c = model.sohbet([{"role": "system", "content": SISTEM}, {"role": "user", "content": "\n".join(p)}], dusunme="off", en_cok=2500, json_kip=True, sure=600, tohum=k or None)
            j = llm.json_cikar(c.icerik)
            if isinstance(j, dict):
                break
        if not isinstance(j, dict):
            okunmayan += 1
            continue
        for t in top:
            top[t] += [x for x in j.get(t) or [] if isinstance(x, dict)]
        o = str(j.get("ozet") or "").strip()
        if o and O.sayilar(o) <= O.sayilar("\n".join(p)):
            ozetler.append(o[:400])
    if okunmayan == len(parcalar):
        return {"durum": "basarisiz", "sonuc": "Kayıt yazıya döküldü ama özet çıkarılamadı. Döküm dosyası ekte.", "dogrulama": "", "dogrulama_gecti": False, "dosyalar": [str(kl / "toplanti-dokumu.txt")]}
    cik, atilan = denetle({t: v for t, v in top.items()}, D, gun)
    for t in cik:
        cik[t].sort(key=lambda x: x["an"])
    s = yazi(cik, ozetler, D, ad, sesli, atilan) + ("\n\nDikkat: kaydın %d bölümü okunamadı." % okunmayan if okunmayan else "")
    (kl / "toplanti-ozeti.md").write_text("# Toplantı özeti\n\n%s\n\n%s\n" % (time.strftime("%d.%m.%Y"), s), encoding="utf-8")
    return {"durum": "cevap", "sonuc": s, "dogrulama": "Her madde dökümdeki satırıyla karşılaştırıldı: %d karar, %d söz, %d açık konu tuttu; %d madde atıldı." % (len(cik["kararlar"]), len(cik["sozler"]), len(cik["acik"]), atilan),
            "dogrulama_gecti": False, "dosyalar": [str(kl / "toplanti-ozeti.md"), str(kl / "toplanti-dokumu.txt")],
            "sozler": [{"kim": x["kim"], "metin": x["metin"], "tarih": x["tarih"], "an": medya.zaman(x["an"])} for x in cik["sozler"] if x["tarih"]]}
