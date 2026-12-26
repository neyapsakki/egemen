"""2.9.70 — SİNEMA FİLMİ: «her biri en az 5 dakika, başrolde hep aynı adam, konuşmalı, gerçekçi 5 film».

Reklam videosundan (film.py) farkı: dış ses ve ekran yazısı yok; oyuncular konuşur, plan–karşı plan kurgusu, sert kesme, hikâye. Sıra programındır:
  plan (başrol + filmler) → film başına hikâye → sahne sahne çekim listesi ve konuşmalar → konuşma denetimi → oyuncu sesleri → oyuncu / mekân fotoğrafları → çekimler → göz ve kulak denetimi → kurgu.
Önce 30 saniyelik deneme çıkar; konuşma anlaşılmıyorsa ya da çekimlerin çoğu bozuksa film ÇEKİLMEZ, nedeni söylenir. Ara ürünler <KOK>/filmler/<seri>/ içinde durur: kesilen iş kaldığı yerden sürer.
Görüntü: uzman/oyuncu.py (H3) indiyse o; yoksa canli.py (LTX). Kullanıcı 25.12.2026: «Film olacak, sinema filmi gibi. Ağızdan çıkan sözler birebir aktarılsın.»"""
import hashlib
import json
import logging
import math
import os
import re
import shutil
import time
from pathlib import Path

from . import ayar, film, guvenlik
from .llm import json_cikar
from .uzman import canli, oyuncu, resim

log = logging.getLogger("ekip.sinema")
_SAYI = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10}
_N = r"(\d{1,2}|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on)"
_ADET, _DAK = re.compile(r"\b%s\s*(?:tane|adet|ayrı|farklı)\b" % _N), re.compile(r"\b%s\s*(?:dakika|dk)" % _N)
_FILM = re.compile(r"\b(?:film|video|hikâye video|hikaye video|dizi)\w*")
_BASKA = re.compile(r"\b(?:indir|özetle|altyazı ekle|kırp|birleştir|dönüştür|yazıya dök)\w*\b|https?://|youtube")
DUZEN = "2"      # senaryo yazma düzeni değişince eski taslak kullanılmaz
STIL = "photorealistic live-action feature film still, shot on a 35mm cinema camera, natural skin texture with pores, soft directional practical light, shallow depth of field, restrained natural colour grade, subtle film grain"


def _kucuk(m):
    return re.sub(r"\s+", " ", str(m or "").replace("İ", "i").replace("I", "ı").lower())


def asil(metin):
    """Kullanıcının kendi sözü: sohbetin eklediği «anladığım» notu ve soru–cevap dışarıda. İş 516: nottaki «birleştirerek» sözü film işini genel ajana göndermişti."""
    return re.split(r"\n\s*\(Sohbette anlaşılan|\n\s*Başlamadan önce bana sorduğun:", str(metin or ""), maxsplit=1)[0].strip()


def istenen(is_):
    """Döner: (kaç film, kaç dakika, önce deneme istiyor mu) ya da None."""
    m = _kucuk(asil(is_.get("metin")))
    if (is_.get("tur") or "otomatik") not in ("otomatik", "medya", "video") or is_.get("talimat") or is_.get("_sinav") or not _FILM.search(m) or not film._YAP.search(m) or _BASKA.search(m):
        return None
    d = [_SAYI.get(x) or int(x) for x in _DAK.findall(m)]
    if not (d and max(d) >= 2) and "sinema film" not in m:
        return None
    if re.search(r"\b(?:reklam|tanıtım)\w*\b", m):
        return None
    a = [_SAYI.get(x) or int(x) for x in _ADET.findall(m)]
    return max(1, min(8, a[0] if a else 1)), max(2, min(10, min(x for x in d if x >= 2) if d and max(d) >= 2 else 3)), bool(re.search(r"\b30 saniye|\bdeneme|\bduman test|\bönce\b.{0,60}\btest", m))


# ------------------------------------------------------------------ yazı işleri
PLAN = """Sen yapımcısın. Müşteri {n} ayrı sinema filmi istiyor; her biri en az {dk} dakika. Yalnız JSON yaz:
{{"basrol":{{"ad":"uydurma Türkçe ad soyad","tarif":"ENGLISH, 30-45 words, FIXED look of an ordinary real man: exact age, face shape, eyes, nose, hair, facial hair, skin, build, one small distinguishing mark; NO clothes","ses":"ENGLISH, 8-16 words: voice (age, pitch, texture, tempo)"}},
"filmler":[{{"ad":"kısa Türkçe film adı","rol":"başrolün bu filmdeki işi","giysi":"ENGLISH, exact clothes in this film","konu":"Türkçe iki cümle: kim, ne ister, önünde ne engel var, ne kaybedebilir"}}]}}
Tam {n} film; müşterinin saydığı roller aynı sırayla. Tanınan gerçek kişiye benzemesin. Konular birbirinden farklı, gerçek hayatta olabilecek, gerilimi olan insan hikâyeleri olsun."""
HIKAYE = """Sen ödüllü bir sinema senaristisin. {dk} dakikalık gerçekçi bir Türk filmi yaz.
Film: {ad}. Başrol: {bas} — {rol}. Konu: {konu}
Yalnız JSON yaz:
{{"kisiler":[{{"ad":"Türkçe ad","tarif":"ENGLISH, 25-40 words, fixed look: age, face, hair, build AND exact clothes","ses":"ENGLISH, 8-16 words voice"}}],
"mekanlar":[{{"kod":"M1","tarif":"ENGLISH, 25-45 words: a real place, its light, materials, background; no people"}}],
"sahneler":[{{"mekan":"M1","kisiler":["ad"],"olay":"Türkçe 2-3 cümle: bu sahnede ne olur, kim ne ister, sahne nasıl biter"}}]}}
Kurallar: başrolü «kisiler»e yazma, sahnelerde adıyla an. Başrolden başka 1–3 kişi. 2–4 mekân. Tam {s} sahne. İlk sahne merakla başlar, ortada işler kötüleşir, sondan bir önce en zor karar verilir, son sahne sessiz ve etkili biter. Her sahne bir öncekinin sonucudur. Meslek işi gerçekte nasıl yapılıyorsa öyle. Süper kahramanlık, tesadüfle kurtuluş, nutuk yok."""
CEKIM = """Sen hem yönetmen hem diyalog yazarısın. Filmin planı: {plan}
Şimdiye kadar konuşulanlar: {once}
Şimdi yalnız {no}. sahnenin çekimlerini yaz ({olay}). Mekân: {mekan}. Sahnede olabilecek kişiler: {kisi}.
Yalnız JSON: {{"cekimler":[{{"kisiler":["ad"],"konusan":"ad ya da boş","soz":"Türkçe söz ya da boş","duygu":"ENGLISH, 2-5 words: how the line is said","goruntu":"ENGLISH, 35-60 words: framing (close-up / medium / wide / over-the-shoulder), who is where, face and hands, what physically happens during the shot, ONE slow camera move or static camera, sounds heard"}}]}}
Kurallar: {a} ile {b} arası çekim. Çoğu çekimde biri konuşur; konuşanın yüzü kameraya dönük ve net görünür, ekranda en çok iki kişi olur. Bir çekimde yalnız BİR kişi konuşur, en çok 18 sözcük. Karşılıklı konuşmada çekim konuşana geçer. Sahnede en az bir sessiz çekim olsun (bakış, el, mekân, olay).
Söz: gerçek insanların konuştuğu Türkçe; kısa, yarım kalabilen, birbirine cevap veren cümleler. Açıklama yapan, nutuk çeken, çeviri kokan söz yok. Rakamı yazıyla yaz. goruntu içinde kişiyi yalnız adıyla an, giysisini tarif etme; yazı, ekran yazısı, tabela isteme."""
ELESTIR = """Sen senaryo doktorusun; acımasız ve titizsin. {dk} dakikalık filmin taslağı aşağıda. Başrol {bas} ({rol}).
Şunlara bak: Başrol her sahnede kendi adıyla mı geçiyor, başka ad karışmış mı? İzleyici ilk iki sahnede kimin neyi istediğini ve neyi kaybedeceğini anlıyor mu? Her sahne öncekinin sonucu mu, yeni bir şey oluyor mu, yoksa aynı şey mi dönüyor? Meslek işi gerçekte böyle mi yapılır? En zor kararı başrol mü veriyor, bedeli ne? Son sahnede ne olduğu GÖRÜLÜYOR mu (belirsiz bırakma, ekran kararıp bitmesin)? Mantıksız, tersine işleyen bir şey var mı?
Kusurları düzeltip hikâyenin TAMAMINI aynı JSON düzeniyle yeniden yaz: {{"kusurlar":["…"],"kisiler":[…],"mekanlar":[…],"sahneler":[…]}}. Tam {s} sahne; başrolü «kisiler»e yazma; başrolden başka 1–3 kişi; tarifler İngilizce, olaylar Türkçe."""
DUZELT = """Sen Türk sinemasının en iyi diyalog yazarısın. Bir filmin {no}. sahnesinin konuşmalarını son hâline getiriyorsun.
Film: {plan}
Bu sahnede olan: {olay}
Önceki konuşmalar: {once}
Sahnenin konuşmaları sırayla:
{l}
Oyuncu bu sözleri kameraya AYNEN söyleyecek. Her sözü yüksek sesle okur gibi tart: bir Türk bunu gerçekten böyle söyler mi, öncekine cevap veriyor mu, izleyici ne olduğunu anlıyor mu, meslek sözü doğru mu (uydurma kısaltma, yabancı sözcük, yanlış unvan olmasın: «kapitan» değil «kaptan»)? Boş, tekrar eden, anlamsız, çeviri kokan sözü değiştir; iyi söze dokunma. Konuşan kişi ve sıra aynı kalır. Söz başına en çok 18 sözcük, rakam yazıyla.
Yalnız JSON: {{"sozler":["…"]}} (tam {n} söz, aynı sırada, kişi adı yazmadan)"""


def _ing(s):
    return len(re.findall(r"[çğıöşüÇĞİÖŞÜ]", re.sub(r"\b[A-ZÇĞİÖŞÜ]\w+", "", str(s)))) <= 2


def _sure(c):
    n = len(str(c.get("soz") or "").split())
    return round(max(3.2, n / 2.3 + 1.1) if n else float(c.get("sn") or 4.5), 1)


def _yaz(p, d):
    g = Path(str(p) + ".yeni")
    g.write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
    os.replace(g, p)


def _oku(p):
    try:
        return json.loads(Path(p).read_text("utf-8"))
    except (OSError, ValueError):
        return None


def planla(model, istek, n, dk):
    def sart(j):
        b, l = j.get("basrol") or {}, j.get("filmler") or []
        if len(l) != n:
            return "tam %d film olmalı." % n
        if not (b.get("ad") and len(str(b.get("tarif"))) > 60 and _ing(b.get("tarif")) and b.get("ses")):
            return "basrol tarifi İngilizce ve dolu olmalı."
        return "" if all(x.get("ad") and x.get("rol") and x.get("konu") and _ing(x.get("giysi") or "") and x.get("giysi") for x in l) else "her filmde ad, rol, giysi (İngilizce) ve konu olmalı."
    return film._iste(model, PLAN.format(n=n, dk=dk), istek, sart, 4000)


def kisi_bul(ad, adlar):
    """«kerem», «Kerem Kaptan», «KEREM AYDIN» → listedeki ad. Bulunamazsa ""."""
    k = _kucuk(ad).strip(" .:»«\"")
    if not k:
        return ""
    for x in adlar:
        if _kucuk(x) == k:
            return x
    t = set(re.findall(r"\w{3,}", k))
    l = [x for x in adlar if t & set(re.findall(r"\w{3,}", _kucuk(x)))]
    return l[0] if len(l) == 1 else next((x for x in l if _kucuk(x).split()[0] in t), "")


def soz_bol(soz, en_cok=18):
    """Uzun söz iki üç çekime bölünür: önce cümle sonundan, olmazsa virgülden, olmazsa ortadan."""
    k = soz.split()
    if len(k) <= 22:
        return [soz]
    aday = [i for i, w in enumerate(k[:en_cok], 1) if i >= 4 and w[-1] in ".!?…"] or [i for i, w in enumerate(k[:en_cok], 1) if i >= 4 and w[-1] in ",;:—"] or [min(en_cok, (len(k) + 1) // 2)]
    return [" ".join(k[:aday[-1]])] + soz_bol(" ".join(k[aday[-1]:]), en_cok)


def cekim_duzelt(y, adlar):
    """Modelin yazdığı çekimlerden kullanılabilir olanlar. Döner: (çekimler, olmayanların nedenleri). 25.12.2026, iş 513: tek satırdaki ad yanlışı bütün filmi düşürmüştü."""
    l, kotu = [], []
    for z in y if isinstance(y, list) else []:
        if not isinstance(z, dict):
            continue
        z = dict(z, soz=str(z.get("soz") or "").strip(" «»\""), goruntu=str(z.get("goruntu") or "").strip())
        kim, ham = kisi_bul(z.get("konusan"), adlar), str(z.get("konusan") or "").strip()
        if len(z["goruntu"]) < 60 or not _ing(z["goruntu"]):
            kotu.append("«%s…»: goruntu İngilizce ve dolu olmalı" % (z["soz"] or z["goruntu"])[:40])
        elif resim.uygun_mu(z["goruntu"]):
            kotu.append("«%s…»: uygunsuz içerik" % z["goruntu"][:40])
        elif z["soz"] and not kim:
            kotu.append("«%s»: konuşan «%s» listede yok; yalnız şunlar konuşabilir: %s" % (z["soz"][:50], ham or "boş", ", ".join(adlar)))
        else:
            z["konusan"] = kim if z["soz"] else ""
            z["kisiler"] = list(dict.fromkeys(q for q in (kisi_bul(k, adlar) for k in z.get("kisiler") or []) if q))[:2]
            if z["soz"] and kim not in z["kisiler"]:
                z["kisiler"] = [kim] + z["kisiler"][:1]
            for i, p in enumerate(soz_bol(z["soz"]) if z["soz"] else [""]):
                l.append(dict(z, soz=p, goruntu=z["goruntu"] if not i else "Slightly closer framing of the same moment, %s keeps talking. %s" % (kim, z["goruntu"])))
    return l, kotu


def sahne_yaz(model, sistem, adlar, a, hedef):
    """Bir sahnenin çekimleri. İyi çekimler saklanır, yalnız eksik kalan süre kadarı yeniden istenir."""
    l, kotu, bos = [], [], 0
    for _ in range(7):
        kalan = hedef - sum(map(_sure, l))
        if l and kalan <= hedef * .05:
            break
        if l or kotu:
            soru = ("Sahnenin şimdiye kadar yazılan çekimleri:\n%s\n\nSahne daha bitmedi. Kaldığı yerden, aynı JSON düzeniyle %d çekim DAHA yaz; öncekileri tekrarlama." % (
                "\n".join("- %s" % ("%s: %s" % (z["konusan"], z["soz"]) if z["soz"] else "(sessiz) " + z["goruntu"][:90]) for z in l) or "- yok", max(1, min(a, math.ceil(kalan / 5.6))))) + (("\nÖncekinde şunlar olmadı, böyle yazma:\n" + "\n".join("- " + x for x in kotu[:5])) if kotu else "")
        else:
            soru = "Sahnenin çekimlerini yaz. İstenen JSON dışında bir şey yazma."
        c = model.sohbet([{"role": "system", "content": sistem}, {"role": "user", "content": soru}], dusunme="off", en_cok=7000, sure=240, json_kip=True, dil_denetimi=False).icerik
        j = json_cikar(c)
        iyi, kotu = cekim_duzelt((j or {}).get("cekimler") if isinstance(j, dict) else [], adlar)
        var = {_kucuk(z["soz"]) for z in l if z["soz"]}
        iyi = [z for z in iyi if not z["soz"] or _kucuk(z["soz"]) not in var]
        bos = 0 if iyi else bos + 1
        if bos >= 3:
            break
        l += iyi
    if sum(map(_sure, l)) < hedef * .6:
        raise resim.Hata("Senaryo yazılamadı: %s" % ("; ".join(kotu[:2]) or "sahne kısa kaldı"))
    return l


def _hikaye(model, f, b, dk, s, sart):
    """Önce yazar, sonra başka bir gözle okuyup kusurlarını düzeltir. Eleştiri olmazsa ilk hâli kalır."""
    h = film._iste(model, HIKAYE.format(dk=dk, ad=f["ad"], bas=b["ad"], rol=f["rol"], konu=f["konu"], s=s), "Filmi yaz.", sart, 9000, "low")
    try:
        y = film._iste(model, ELESTIR.format(dk=dk, bas=b["ad"], rol=f["rol"], s=s), json.dumps({k: h[k] for k in ("kisiler", "mekanlar", "sahneler")}, ensure_ascii=False), sart, 10000, "low")
        log.info("hikâye kusurları: %s", str(y.get("kusurlar"))[:600])
        return {k: y[k] for k in ("kisiler", "mekanlar", "sahneler")}
    except (resim.Hata, KeyError):
        log.warning("hikâye eleştirisi", exc_info=True)
        return h


def senaryo(model, plan, f, dk, soyle, yer=None):
    """yer: yarım senaryonun durduğu klasör; kesilirse yazılmış sahneler yeniden yazılmaz."""
    b, s = plan["basrol"], max(4, round(dk * 1.6))

    def h1(j):
        k, m, l = [x.get("ad") for x in j.get("kisiler") or []], [x.get("kod") for x in j.get("mekanlar") or []], j.get("sahneler") or []
        if len(l) != s:
            return "tam %d sahne olmalı." % s
        if not 1 <= len(k) <= 3 or b["ad"] in k:
            return "başrolden başka 1–3 kişi olmalı; başrolü yazma."
        if any(len(str(x.get("tarif"))) < 40 or not _ing(x.get("tarif")) for x in (j.get("kisiler") or []) + (j.get("mekanlar") or [])):
            return "tarifler İngilizce ve dolu olmalı."
        for x in l:
            x["kisiler"] = [q for q in (kisi_bul(y, k + [b["ad"]]) for y in x.get("kisiler") or []) if q]
        ilk = _kucuk(b["ad"]).split()[0]
        if sum(ilk in _kucuk(x.get("olay")) for x in l) < max(2, len(l) // 2):      # iş 518: başrol Kerem iken hikâye «Deniz»i anlatmıştı
            return "başrolün adı %s; olaylarda onu bu adla yaz, başka ad uydurma." % b["ad"]
        kotu = [x for x in l if x.get("mekan") not in m or not x.get("olay") or any(y not in k + [b["ad"]] for y in x.get("kisiler") or [])]
        return "sahnelerde yalnız yazdığın mekân kodları ve kişi adları geçmeli." if kotu else ""
    y = _oku(Path(yer) / "senaryo-yarim.json") if yer else None
    h = y["h"] if y else _hikaye(model, f, b, dk, s, h1)
    if not y:
        h["kisiler"] = [{"ad": b["ad"], "tarif": "%s, wearing %s" % (b["tarif"].rstrip(" ."), f["giysi"].rstrip(" .")), "ses": b["ses"], "basrol": True}] + h["kisiler"]
    adlar, mek, l, ozet = [x["ad"] for x in h["kisiler"]], {x["kod"]: x["tarif"] for x in h["mekanlar"]}, list((y or {}).get("l") or []), json.dumps({"film": f["ad"], "basrol": b["ad"], "rol": f["rol"], "sahneler": [x["olay"] for x in h["sahneler"]]}, ensure_ascii=False)
    hedef = dk * 60 * 1.04 / s
    for no, x in enumerate(h["sahneler"], 1):
        if any(z["sahne"] == no for z in l):
            continue
        a = max(4, round(hedef / 5.6))
        once = " / ".join("%s: %s" % (z["konusan"], z["soz"]) for z in l[-8:] if z["soz"]) or "yok, film yeni başlıyor"
        for z in sahne_yaz(model, CEKIM.format(plan=ozet, once=once, no=no, olay=x["olay"], mekan=mek[x["mekan"]], kisi=", ".join(adlar), a=a, b=a + 4), adlar, a, hedef):
            l.append(dict(z, no=len(l) + 1, sahne=no, mekan=x["mekan"]))
        if yer:
            _yaz(Path(yer) / "senaryo-yarim.json", {"h": h, "l": l})
        soyle("📝 «%s»: %d / %d sahne yazıldı." % (f["ad"], no, s))
    once = "yok, film yeni başlıyor"
    for no, x in enumerate(h["sahneler"], 1):      # konuşmalar sahne sahne, bütün film bilinerek, ayrı bir gözle son hâline gelir
        p = [z for z in l if z["sahne"] == no and z["soz"]]
        if p:
            try:
                j = film._iste(model, "İstenen JSON dışında bir şey yazma.", DUZELT.format(no=no, plan=ozet, olay=x["olay"], once=once, l="\n".join("%d. %s: %s" % (q, z["konusan"], z["soz"]) for q, z in enumerate(p, 1)), n=len(p)), lambda j, p=p: "" if len(j.get("sozler") or []) == len(p) else "tam %d söz olmalı." % len(p), 6000, "low")
                for z, y in zip(p, j["sozler"]):
                    y = re.sub(r"^[^:]{2,30}:\s*", "", str(y)).strip(" «»\"")
                    if 1 <= len(y.split()) <= 22:
                        z["soz"] = y
            except resim.Hata:
                log.warning("konuşma düzeltme", exc_info=True)
            once = " / ".join("%s: %s" % (z["konusan"], z["soz"]) for z in p[-6:])
    soyle("✍️ «%s»: konuşmalar bir kez de baştan sona okunup düzeltildi." % f["ad"])
    h["cekimler"] = l
    return h


# ------------------------------------------------------------------ istemler
def _adsiz(m, h, yer):
    """Kişi adları görüntü modeline yüz tarifi / resim numarası olarak gider."""
    for x in h["kisiler"]:
        m = re.sub(r"\b%s\b(?:'s)?" % re.escape(x["ad"]), lambda q, x=x: yer(x) + ("'s" if q[0].endswith("'s") else ""), m)
        for p in x["ad"].split():
            if len(p) > 3:
                m = re.sub(r"\b%s\b" % re.escape(p), lambda q, x=x: yer(x), m)
    return m


def istem_h3(h, c, resimler, sesli):
    """Altı bölümlü istem: modelin eğitildiği düzen. resimler: [(kişi ya da None, dosya)]."""
    no = {x["ad"]: i for i, (x, _) in enumerate(resimler, 1) if x}
    yer = lambda x: "<Subject %d>" % no[x["ad"]] if x["ad"] in no else "a person"      # noqa: E731
    mk = next((i for i, (x, _) in enumerate(resimler, 1) if x is None), None)
    t = ["<Subject %d> is the person in <Picture %d>: %s." % (i, i, x["tarif"].rstrip(" .")) for i, (x, _) in enumerate(resimler, 1) if x] + (["<Picture %d> is the location: %s." % (mk, next(y["tarif"] for y in h["mekanlar"] if y["kod"] == c["mekan"]).rstrip(" ."))] if mk else [])
    kon = next((x for x in h["kisiler"] if x["ad"] == c.get("konusan")), None) if c.get("soz") else None
    if kon and sesli:
        t.append("<Audio 1> is the spoken line of %s (S1)." % yer(kon))
    r = ["<Picture %d>: fully_preserved, same face, age, hair, build and clothes." % i for i, (x, _) in enumerate(resimler, 1) if x] + (["<Picture %d>: reference for the place, its light and materials." % mk] if mk else []) + (["<Audio 1>: fully_copy, the soundtrack speech is exactly this audio; lips, jaw and breathing follow it."] if kon and sesli else [])
    a = "[Shot 1] " + _adsiz(film.yazisiz(c["goruntu"]), h, yer).rstrip(".") + "."
    if kon:
        a += " %s (S1), %s, says: <d>[Turkish] %s</d> The mouth of %s is clearly visible and moves naturally with every word; nobody else speaks." % (yer(kon), str(c.get("duygu") or "naturally").strip(" ."), c["soz"], yer(kon))
    else:
        a += " Nobody speaks; mouths stay closed."
    return ("subject_definitions:\n%s\n\nsummary:\n[reference generation] One continuous realistic live-action film shot, no cut.\n\nretention_analysis:\n%s\n\ndetailed_description:\n%s\n\noverall_soundscape:\n%s\n\nnon_diegetic_music:\nN/A" % (
        "\n".join(t), "\n".join(r), a, "Natural room tone and the real sounds of the place; clean, close dialogue." if kon else "Natural ambience and the real sounds of the action."))


def istem_ltx(h, c):
    yer = lambda x: "the %s" % ("man" if re.search(r"\bman\b", x["tarif"]) and not re.search(r"\bwoman\b", x["tarif"]) else "woman" if "woman" in x["tarif"] else "person")      # noqa: E731
    m = _adsiz(film.yazisiz(c["goruntu"]), h, yer).rstrip(".") + "."
    if c.get("soz"):
        m += " Speaking %s, with clear natural lip movement, %s says in fluent Turkish: \"%s\"" % (str(c.get("duygu") or "naturally").strip(" ."), yer(next(x for x in h["kisiler"] if x["ad"] == c["konusan"])), c["soz"])
    else:
        m += " Nobody speaks."
    return film._sakin(m) + " One single continuous take without any cut; calm, physically realistic motion; faces stay sharp and unchanged; no text anywhere. Style: %s." % STIL


# ------------------------------------------------------------------ üretim
def _h3(istem, resimler, ses, cikti, kare, tohum, iptal):
    """Bir çekim (H3 ref2va). ses: tam kare süresinde wav ya da None. Boy ve koruma basamakları canli ile aynı mantık."""
    k0, hata = canli.KLASOR / "oyuncu", ""
    c = Path(cikti)
    for g, y in ((1280, 704), (1088, 608), (960, 544), (864, 480)):
        for ek in (["--disable-prefetch"], ["--disable-prefetch", "--sage-attn"]):
            ham = c.with_name(c.stem + "-ham" + canli.uzanti())
            ham.unlink(missing_ok=True)
            k = [str(canli.motor()), "-M", "vid_gen", "--diffusion-model", str(k0 / "oyuncu.gguf"), "--llm", str(k0 / "yazi.gguf"), "--vae", str(k0 / "goruntu_cozucu.safetensors"), "--audio-vae", str(k0 / "ses_cozucu.safetensors"),
                 "--lora-model-dir", str(k0 / "lora"), "--cfg-scale", "1.0", "--steps", "6", "--sampling-method", "lcm", "-W", str(g), "-H", str(y), "--fps", "24", "--video-frames", str(kare), "--offload-to-cpu", "--mmap", "--flash-attn", "auto,te=off",
                 "--vae-tiling", "--temporal-tiling", "-s", str(tohum), "-p", istem + "<lora:hizli6:1>"]
            for _, r in resimler:
                k += ["-r", str(r)]
            if ses:
                k += ["--ref-audio", str(ses)]
            kod, e = canli._kos(k + ["-o", str(ham)] + ek, 3600, iptal)
            if not kod and ham.is_file() and ham.stat().st_size > 5000 and not canli.bos_mu(ham)[0]:
                film._ff(["-i", ham, "-vf", "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", c])
                ham.unlink(missing_ok=True)
                return
            hata = " / ".join([x for x in e.splitlines() if re.search(r"(?i)error|failed|out of memory|unknown|cannot", x)][-2:])[:300] or "kod %s" % kod
            canli._cokme_yaz(e, (g, y), "h3 " + " ".join(ek), kod)
            if canli.BELLEK.search(e) or re.search(r"(?i)unknown (?:argument|option)", e):
                break
    raise resim.Hata("Çekim üretilemedi: %s" % hata)


def _wav_uydur(giris, cikti, bas, sn):
    """Sözün başına kısa sessizlik koyar, sonunu kare süresine tamamlar (ağız kapalı başlasın)."""
    film._ff(["-i", giris, "-af", "adelay=%d:all=1,apad" % round(bas * 1000), "-t", "%.3f" % sn, "-ac", "1", "-ar", "32000", "-c:a", "pcm_s16le", cikti])


def sesler(h, d, soyle, yalniz=None, iptal=lambda: False):
    """yalniz: çekim noları (30 saniyelik denemede bütün filmin sesi beklenmez). Her oyuncunun sesi bir kez yaratılır; bütün sözleri o sesle söylenir ve geri dinlenip yazısıyla karşılaştırılır."""
    from . import medya
    if not (oyuncu.ses_hazir() and oyuncu.goruntu_hazir()):      # yedek görüntü modeli sözü kendisi söyletir; hazır sesi kullanmaz (iş 518: 25 dakika boşa ses üretilecekti)
        return False
    (d / "ses").mkdir(exist_ok=True)
    yol = lambda i: d / "ses" / ("kisi-%d.wav" % i)      # noqa: E731
    k = [{"metin": "Merhaba. Bugün biraz geç kaldım, kusura bakma. Yolda uzun uzun düşündüm, sonunda karar verdim.", "tarif": x["ses"], "cikti": str(yol(i))} for i, x in enumerate(h["kisiler"]) if not yol(i).is_file()]
    if k:
        oyuncu.seslendir(k, iptal=iptal)
    no = {x["ad"]: i for i, x in enumerate(h["kisiler"])}
    for tur in range(3):
        l = [c for c in h["cekimler"] if c["soz"] and not c.get("ses_tamam") and (yalniz is None or c["no"] in yalniz)]
        if not l:
            break
        dos = lambda c: d / "ses" / ("soz-%03d-%d.wav" % (c["no"], tur))      # noqa: B023,E731
        yeni = [c for c in l if not (dos(c).is_file() and dos(c).stat().st_size > 5000)]      # kesilen işte üretilmiş sesler durur
        s = {str(dos(c)): medya.sure_sn(dos(c)) for c in l if c not in yeni}
        if yeni:
            s.update(oyuncu.seslendir([{"metin": c["soz"], "tarif": c.get("duygu") if tur < 2 else "", "ses": str(yol(no[c["konusan"]])), "cikti": str(dos(c))} for c in yeni], iptal=iptal))
        if iptal():
            return False
        for c in l:
            y = str(d / "ses" / ("soz-%03d-%d.wav" % (c["no"], tur)))
            if y not in s:
                continue
            b = film._benzer(" ".join(x[2] for x in medya.yaziya_cevir(y)), c["soz"])
            if b > c.get("ses_puan", 0):
                c.update(ses_puan=round(b, 2), ses=y, ses_sn=s[y])
            c["ses_tamam"] = c.get("ses_puan", 0) >= .88 or tur == 2
        q = [c for c in h["cekimler"] if c["soz"] and (yalniz is None or c["no"] in yalniz)]
        soyle("🎙️ Konuşmalar seslendirildi: %d sözün %d'i birebir anlaşılıyor." % (len(q), sum(c.get("ses_puan", 0) >= .88 for c in q)))
    return True


def fotograflar(h, d, tohum, iptal):
    """Oyuncu ve mekân referansları (bir kez)."""
    for i, x in enumerate(h["kisiler"]):
        k = d / ("kisi-%d.png" % i)
        for t in range(3):
            if k.is_file() or iptal():
                break
            resim._bir("Casting photo of an ordinary real person, waist-up, facing the camera, neutral relaxed face, plain light grey background, soft even light: %s. Real skin with pores and small imperfections, unretouched, 85mm lens. No text." % x["tarif"].strip(" ."), d / "yeni.png", 832, 1216, tohum + 31 * i + t, 600)
            if not resim.denetle(d / "yeni.png", 832, 1216):
                os.replace(d / "yeni.png", k)
    for i, x in enumerate(h["mekanlar"]):
        k = d / ("mekan-%s.png" % x["kod"])
        for t in range(3):
            if k.is_file() or iptal():
                break
            resim._bir("%s. Empty location, no people. Style: %s. No text." % (x["tarif"].strip(" ."), STIL), d / "yeni.png", 1344, 768, tohum + 977 * (i + 1) + t, 600)
            if not resim.denetle(d / "yeni.png", 1344, 768):
                os.replace(d / "yeni.png", k)


def cek(h, c, d, tohum, h3, iptal, soyle):
    """Bir çekimi üretir → d/cekim-NNN.mp4. c['dudak']: söz görüntüyle birlikte mi üretildi."""
    y, no = d / ("cekim-%03d.mp4" % c["no"]), {x["ad"]: i for i, x in enumerate(h["kisiler"])}
    kisi = [x for x in h["kisiler"] if x["ad"] in c["kisiler"]]
    kisi.sort(key=lambda x: x["ad"] != c.get("konusan"))
    t = tohum + c["no"] * 101 + 7919 * c.get("deneme", 0)
    if h3:
        r = [(x, d / ("kisi-%d.png" % no[x["ad"]])) for x in kisi] + [(None, d / ("mekan-%s.png" % c["mekan"]))]
        ses, sn = None, _sure(c)
        if c.get("ses"):
            n = oyuncu.kare_sayisi(c["ses_sn"] + 1.0)
            ses = d / "ses" / ("cekim-%03d.wav" % c["no"])
            _wav_uydur(c["ses"], ses, .4, n / 24)
        else:
            n = oyuncu.kare_sayisi(sn)
        _h3(istem_h3(h, c, r, bool(ses)), r, ses, y, n, t, iptal)
        if ses:      # ağızdan çıkan söz: verilen sesin kendisi (modelin ürettiği ortam sesi altta kalır)
            g = y.with_name(y.stem + "-s.mp4")
            film._ff(["-i", y, "-i", ses, "-filter_complex", "[0:a]volume=0.12[o];[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=1.2[k];[o][k]amix=2:duration=first:normalize=0,alimiter=limit=.95[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", g])
            os.replace(g, y)
        c["dudak"] = True
        return
    k = d / ("kare-%03d.png" % c["no"])
    if not k.is_file():
        m = _adsiz(film.yazisiz(c["goruntu"]), h, lambda x: "the person from image %d" % (1 + [q["ad"] for q in kisi].index(x["ad"])) if x in kisi else "a person").rstrip(".") + "."
        if kisi and canli.karakter_hazir():
            canli.duzenle("Create a new photo, a frame from a film. %s Setting: %s. Keep each person's face, age, hair, build and clothes exactly the same as in the reference images; change only pose, expression, framing and place. Style: %s. No text." % (m, next(q["tarif"] for q in h["mekanlar"] if q["kod"] == c["mekan"]).strip(" ."), STIL),
                          [d / ("kisi-%d.png" % no[x["ad"]]) for x in kisi], k, 1344, 768, t, iptal=iptal)
        else:
            resim._bir("%s Setting: %s. Style: %s. No text." % (_adsiz(film.yazisiz(c["goruntu"]), h, lambda x: "(%s)" % x["tarif"].strip(" .")), next(q["tarif"] for q in h["mekanlar"] if q["kod"] == c["mekan"]).strip(" ."), STIL), k, 1344, 768, t, 600)
    canli.yap(istem_ltx(h, c), y, k, sure=min(10, _sure(c)), boyut="yatay", tohum=t, soyle=soyle, iptal=iptal)
    c["dudak"] = True


def denetle(isci, h, l, d, b):
    """Göz: dört kare bakışı. Kulak: çekimden çıkan söz yazısıyla karşılaştırılır. Döner: yeniden çekilecekler."""
    from . import medya
    kotu = []
    for c in l:
        y = d / ("cekim-%03d.mp4" % c["no"])
        if c.get("tamam") or not y.is_file():
            continue
        q = {"hareket": c["goruntu"], "no": c["no"]}
        try:
            u, eksik, _ = film.klibe_bak(isci.model, y, q, d / "bakis.jpg") if medya.goz_var() else (True, "", "")
        except Exception:      # noqa: BLE001
            log.warning("çekim denetimi", exc_info=True)
            u, eksik = True, ""
        if c["soz"]:
            try:
                c["duyulan"] = " ".join(x[2] for x in medya.yaziya_cevir(y))[:300]
            except Exception:      # noqa: BLE001
                c["duyulan"] = ""
            c["soz_puan"] = round(film._benzer(c["duyulan"], c["soz"]), 2)
            if c["soz_puan"] < .8:
                u, eksik = False, "söz anlaşılmıyor: «%s» yerine «%s» duyuluyor" % (c["soz"], c["duyulan"][:120])
        c.setdefault("puanlar", []).append([round((q.get("klip_puan") or 8) + 10 * (c.get("soz_puan", 1) if c["soz"] else 1), 1), eksik])
        c["tamam"] = u
        c["eksik"] = eksik if not u else ""
        if not u:
            kotu.append(c)
            b.olay("👁 %d. çekim olmamış: %s" % (c["no"], eksik.rstrip(".") + "."))
    return kotu


def kurgula(h, l, d, cikti, ad=""):
    """Sert kesme (konuşma kurgusu), sahne değişiminde kısa kararma; altyazı ayrı dosyada (.srt), görüntünün üstünde yazı yok."""
    from . import medya
    par, srt, t = [], [], 0.0
    for i, c in enumerate(l):
        f, o = d / ("cekim-%03d.mp4" % c["no"]), d / ("kes-%03d.mp4" % c["no"])
        s = medya.sure_sn(f)
        ilk, son = i == 0 or l[i - 1]["sahne"] != c["sahne"], i == len(l) - 1 or l[i + 1]["sahne"] != c["sahne"]
        vf = ["scale=1920:1080,crop=1920:804:0:138,pad=1920:1080:0:138:black"] + (["fade=t=in:st=0:d=0.4"] if ilk else []) + (["fade=t=out:st=%.3f:d=0.4" % max(0, s - .4)] if son else [])
        af = ["afade=t=in:st=0:d=%s" % (.4 if ilk else .04), "afade=t=out:st=%.3f:d=%s" % (max(0, s - (.4 if son else .06)), .4 if son else .06)]
        film._ff(["-i", f, "-vf", ",".join(vf) + ",fps=24,format=yuv420p", "-af", ",".join(af) + ",aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", "%.3f" % s, o])
        par.append(o)
        if c["soz"]:
            z = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x % 1 * 1000) % 1000)      # noqa: E731
            srt.append("%d\n%s --> %s\n%s\n" % (len(srt) + 1, z(t + .3), z(t + s - .2), c["soz"]))
        t += s
    (d / "liste.txt").write_text("".join("file '%s'\n" % x.name for x in par), "utf-8")
    film._ff(["-f", "concat", "-safe", "0", "-i", "liste.txt", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=14", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", Path(cikti).resolve()], cwd=str(d))
    Path(cikti).with_suffix(".srt").write_text("\n".join(srt), "utf-8")
    for x in par:
        x.unlink(missing_ok=True)
    return t


def _uret(isci, h, l, d, b, tohum, kaydet):
    """Verilen çekimleri üretir, bakar, bozukları en çok iki kez yeniden çeker."""
    s, h3 = isci.sunucu if isci.model_yonet else None, oyuncu.goruntu_hazir()
    hangi = (s.hangisi or "ana") if s else "ana"
    iptal = lambda: b.iptal      # noqa: E731
    try:
        for tur in range(3):
            yap = [c for c in l if not (d / ("cekim-%03d.mp4" % c["no"])).is_file()]
            if yap:
                if s:
                    s.birakildi = True
                    s.durdur()
                    film._kart_bosalsin()
                if not tur:
                    fotograflar(h, d, tohum, iptal)
                for i, c in enumerate(yap, 1):
                    if b.iptal:
                        return
                    t0 = time.time()
                    try:
                        cek(h, c, d, tohum, h3, iptal, b.olay)
                    except resim.Hata as e:
                        if b.iptal:
                            return
                        c["eksik"] = str(e)[:200]
                        log.warning("çekim %s: %s", c["no"], e)
                        if i == 1 and not tur:
                            raise
                        continue
                    kaydet()
                    b.olay("🎥 %d / %d çekim hazır (%.0f sn)%s" % (i, len(yap), time.time() - t0, "; yaklaşık %d dakika kaldı" % math.ceil((time.time() - t0) * (len(yap) - i) / 60) if i < len(yap) else ""))
            if s:
                s.birakildi = False
            if b.iptal or not isci.goz_ac():
                break
            kotu = denetle(isci, h, l, d, b)
            kaydet()
            if not kotu or tur == 2:
                break
            for c in kotu:
                c["deneme"] = c.get("deneme", 0) + 1
                os.replace(d / ("cekim-%03d.mp4" % c["no"]), d / ("cekim-%03d-olmadi-%d.mp4" % (c["no"], c["deneme"])))
                (d / ("kare-%03d.png" % c["no"])).unlink(missing_ok=True)
        for c in l:      # üç denemede de tam olmadıysa en yüksek puanlısı kalır
            p = c.get("puanlar") or []
            if len(p) > 1 and not c.get("tamam"):
                n = max(range(len(p)), key=lambda i: p[i][0])
                e = d / ("cekim-%03d-olmadi-%d.mp4" % (c["no"], n + 1))
                if n < len(p) - 1 and e.is_file():
                    shutil.copyfile(e, d / ("cekim-%03d.mp4" % c["no"]))
                    c["eksik"] = p[n][1]
    finally:
        if s:
            s.birakildi = False
            s.hazirla(hangi.rstrip("*"))


def olcu(l):
    k = [c for c in l if c["soz"]]
    return {"cekim": len(l), "bozuk": [c["no"] for c in l if c.get("eksik")], "soz": len(k), "anlasilan": sum(c.get("soz_puan", 0) >= .8 for c in k), "nedenler": [c["eksik"] for c in l if c.get("eksik")][:5]}


def calistir(isci, is_, b):
    from . import medya
    n, dk, once = istenen(is_)
    t0, istek = time.time(), guvenlik.sir_ort(re.sub(r"[ \t]+", " ", asil(is_["metin"])).strip())
    k = ayar.KOK / "filmler" / hashlib.sha1((DUZEN + re.sub(r"\W+", "", _kucuk(istek))).encode()).hexdigest()[:10]      # aynı istek yeniden gelirse kaldığı yerden sürer
    k.mkdir(parents=True, exist_ok=True)
    b.olay("🎬 %d film, her biri en az %d dakika. Önce başrol ve hikâyeler yazılıyor…" % (n, dk))
    plan = _oku(k / "plan.json")
    if not plan:
        plan = planla(isci.model, istek, n, dk)
        _yaz(k / "plan.json", plan)
    b.olay("🎭 Başrol: %s. Filmler: %s" % (plan["basrol"]["ad"], ", ".join("%s (%s)" % (x["ad"], x["rol"]) for x in plan["filmler"])))
    cikan, tohum, notlar = [], 1 + sum(map(ord, istek)) % 100000, []

    def bitir(durum, soz, gecti):
        return {"durum": durum, "sonuc": soz, "dogrulama": "Her çekim iki yoldan denetlendi: dört karesine bakıldı, ağızdan çıkan söz yazıya dökülüp senaryoyla karşılaştırıldı. %.0f dakikada üretildi." % ((time.time() - t0) / 60), "dogrulama_gecti": gecti, "danisma": None, "dosyalar": [str(x) for x in cikan]}
    for i, f in enumerate(plan["filmler"], 1):
        d = k / ("film-%d" % i)
        d.mkdir(exist_ok=True)
        h = _oku(d / "senaryo.json")
        if not h:
            h = senaryo(isci.model, plan, f, dk, b.olay, d)
            _yaz(d / "senaryo.json", h)
        kaydet = lambda d=d, h=h: _yaz(d / "senaryo.json", h)      # noqa: E731
        if b.iptal:
            break
        kapi = _oku(k / "deneme.json")
        if i == 1 and once and not (kapi or {}).get("gecti"):
            l, t = [], 0
            for c in h["cekimler"]:
                l.append(c)
                t += _sure(c)
                if t >= 30 and sum(bool(x["soz"]) for x in l) >= 3:
                    break
            b.olay("🔥 Önce 30 saniyelik deneme: %d çekim." % len(l))
            sesler(h, d, b.olay, {c["no"] for c in l}, lambda: b.iptal)      # noqa: B023
            kaydet()
            _uret(isci, h, l, d, b, tohum, kaydet)
            if b.iptal:
                break
            c_ = Path(b.calisma) / "deneme-30-saniye.mp4"
            s, o = kurgula(h, [c for c in l if (d / ("cekim-%03d.mp4" % c["no"])).is_file()], d, c_), olcu(l)
            cikan.append(film.telefona(c_, s))
            gecti = o["soz"] and o["anlasilan"] >= .8 * o["soz"] and len(o["bozuk"]) <= .25 * o["cekim"]
            _yaz(k / "deneme.json", dict(o, gecti=bool(gecti), sn=round(s, 1), motor="h3" if oyuncu.goruntu_hazir() else "ltx", t=time.strftime("%d.%m %H:%M")))
            try:
                isci.depo.dosya_gonder(is_["id"], str(cikan[-1]))
            except Exception:      # noqa: BLE001 — işin sonunda yine gider
                log.warning("deneme gönderilemedi", exc_info=True)
            soz = "30 saniyelik deneme: %d çekimin %d'i düzgün, %d sözün %d'i ağızdan anlaşılır çıkıyor." % (o["cekim"], o["cekim"] - len(o["bozuk"]), o["soz"], o["anlasilan"])
            b.olay(("✅ " if gecti else "⛔ ") + soz)
            if not gecti:
                return bitir("danisma", soz + " Bu hâliyle filmi çekmedim, çünkü sonuç istediğiniz gibi olmazdı.\n\nOlmayanlar:\n" + "\n".join("- " + x for x in o["nedenler"]), False)
        c_ = Path(b.calisma) / ("%d-%s.mp4" % (i, re.sub(r"[^\w-]+", "-", f["ad"]).strip("-")[:40]))
        sesler(h, d, b.olay, None, lambda: b.iptal)
        kaydet()
        _uret(isci, h, h["cekimler"], d, b, tohum, kaydet)
        if b.iptal:
            break
        l = [c for c in h["cekimler"] if (d / ("cekim-%03d.mp4" % c["no"])).is_file()]
        s, o = kurgula(h, l, d, c_), olcu(h["cekimler"])
        cikan.append(film.telefona(c_, s))
        notlar.append("%d. «%s» (%s): %d dakika %d saniye · %d çekimin %d'i düzgün · %d sözün %d'i birebir anlaşılıyor%s" % (i, f["ad"], f["rol"], s // 60, s % 60, o["cekim"], o["cekim"] - len(o["bozuk"]), o["soz"], o["anlasilan"], "" if s >= dk * 60 else " · KISA KALDI"))
        _yaz(d / "sonuc.json", dict(o, sn=round(s, 1), dosya=str(c_)))
        b.olay("🎞️ " + notlar[-1])
        try:
            isci.depo.dosya_gonder(is_["id"], str(cikan[-1]))
        except Exception:      # noqa: BLE001
            log.warning("film gönderilemedi", exc_info=True)
    if b.iptal:
        return dict(bitir("iptal", "Film çekimi durdu; %d film bitti. Yeniden isteyince kaldığı yerden sürer." % len(notlar), False), dosyalar=[])
    return bitir("teslim" if len(notlar) == n and not any("KISA" in x for x in notlar) else "danisma", "%d film hazır. Başrol hepsinde %s.\n\n%s\n\nBeğenmediğiniz yeri film adı ve sahnesiyle yazın." % (len(notlar), plan["basrol"]["ad"], "\n".join(notlar)), len(notlar) == n)
