"""2.1 — Kanıtı çalıştırılabilir OLMAYAN maddeler için denetim (yalnız bunlar; kesin kanıtı olan maddeye model bakmaz).

Yapı (araştırma 21.12.2026):
* Varsayılan hüküm «karşılanmadı». Maddeler olumlu cümleyle sorulur.
* Her «karşılandı» için çıktıdan BİREBİR alıntı zorunlu; alıntı dosyalarda / komut çıktılarında / cevapta programla aranır, yoksa
  madde «karşılanmadı» sayılır (denetçinin sözüne değil kanıta bakılır).
* Oylar: ana modelin TEMİZ bağlamlı iki örneği + (kuruluysa) farklı aileden ek denetçi (Gemma 4, işlemcide; ikisiyle aynı anda).
  Hepsi «karşılandı» → karşılandı; hepsi «karşılanmadı» → karşılanmadı; anlaşmazlık → «belirsiz» (kullanıcıya sorulur).
  Farklı aileden küçük hakemler de hatalı çıktıyı kabul edebiliyor (%57–92); bu yüzden tek başına karar vermez, yalnız oy verir.
* Denetçi ajanın anlatısını görmez: asıl istek, madde listesi, dosya farkları, gerçek komut çıktıları, kapı raporu."""
import json
import logging
import re
import threading

from . import ayar

log = logging.getLogger("ekip.denetci")

ISTEM = """Sen bağımsız ve titiz bir denetçisin. İşi yapanın açıklamalarını görmüyorsun; yalnız İSTEK, KABUL MADDELERİ ve ÜRETİLEN ŞEYLER var.
Her madde için karar ver: madde GERÇEKTEN karşılanmış mı?
Kurallar:
- Varsayılan cevap «karşılanmadı». Ancak çıktının içinde maddeyi karşıladığını gösteren yer varsa «karşılandı» de.
- «karşılandı» dediğin her madde için, aşağıdaki ÇIKTILARDAN ya da PROGRAMIN KESİN KONTROLLERİNDEN birebir kopyalanmış kısa bir alıntı ver (8–200 karakter). Alıntı uydurma;
  programla aranacak. Bir şeyin YAPILMADIĞINI söyleyen maddede (ör. «başka dosyaya dokunulmamış») alıntı boş kalabilir; aykırı bir iz yoksa «karşılandı» de.
- Uzun dosyalar kısaltılmıştır («satır atlandı»). Görmediğin yer için «yok» deme: programın kesin kontrolüne ve komut çıktılarına da bak; «neden»e neyin eksik olduğunu yaz.
- İstek örnek verip beklenen sonucu yazdıysa («X» → Y) üretilen testin ve programın beklediği değer AYNEN Y olmalı; test başka bir değeri doğru sayıyorsa madde karşılanmamıştır. «Şimdi … yapıyor / kalıyor» sözü bugünkü HATAYI anlatır, istenen değildir.
- Maddelerde olmayan ama istekte açıkça istenmiş bir eksik görürsen «listede_olmayan_eksikler»e yaz.
Yalnız JSON ver:
{"maddeler":[{"no":"M1","karsilandi":true|false,"alinti":"…","neden":"kısa"}],"listede_olmayan_eksikler":["…"]}"""


def _normal(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def alinti_var_mi(alinti, derlem):
    a = _normal(alinti).strip("«»\"'“”`. ")
    if len(a) < 8:
        return False
    if a in derlem:
        return True
    # uzun alıntıda küçük farklar (… ile kısaltma): baştaki ve sondaki 40 karakter ayrı ayrı geçiyorsa kabul
    if "…" in a or "..." in a:
        parca = [x.strip() for x in re.split(r"…|\.\.\.", a) if len(x.strip()) >= 8]
        return bool(parca) and all(p in derlem for p in parca)
    # 2.5.9 (iş 103, 114): «ders.mp4: süre 30 sn» yerine «ders.mp4 süre 30 saniye» diye aktarınca olumlu karar «hayır» sayılıyordu; sözcüklerin hemen hepsi aynı yerde yan yana geçiyorsa alıntı doğrudur
    k = [w for w in re.findall(r"\w{3,}", a) if w not in _BOS]
    if 4 <= len(set(k)) and len(a) <= 260:
        for m in list(re.finditer(re.escape(max(k, key=len)), derlem))[:40]:
            y = derlem[max(0, m.start() - 200):m.end() + 200]
            if sum(w in y for w in set(k)) >= .85 * len(set(k)):
                return True
    return False


# «başka pencereye dokunulmamış», «uydurma bilgi yok»: olmayan bir şeyin alıntısı olmaz
_YOKLUK = re.compile(r"(?i)(?:ma|me)mış|(?:ma|me)miş|(?:ılma|ilme|ulma|ülme|ma|me)(?:dı|di)\b|\byok(?:tur)?\b|\bdeğil(?:dir)?\b|(?:mıyor|miyor|muyor|müyor)\b|\bhiçbir\b")


_BOS = set("için olan olarak ve ile bir bu gibi daha kadar sonra önce veya her tüm bütün şekilde dosya dosyası dosyasında sayfa sayfada sayfadaki bulunur bulunmaktadır edilir gösterilir oluşturulmuş".split())


def kesit(metin, sinir, soz=""):
    """2.5.8 (iş 95-96): denetçi dosyanın yalnız İLK 6000 harfini görüyordu; sayfada bu yalnız biçim (CSS), şemada yalnız parça kitaplığıydı. Var olan şeye «yok» deniyor,
    düzeltme turları boşa dönüyordu. Sığıyorsa hepsi; sığmıyorsa biçim bölümü atlanır, baş taraf + maddelerin sözlerinin geçtiği yerler gösterilir."""
    if len(metin) <= sinir:
        return metin
    m = re.sub(r"(?is)(<style[^>]*>).*?(</style>)", lambda x: "%s/* biçim: %d harf, atlandı */%s" % (x[1], len(x[0]), x[2]), metin)
    m = re.sub(r"[A-Za-z0-9+/=]{400,}", "(uzun veri)", m)
    if len(m) <= sinir:
        return m
    l = m.splitlines() if m.count("\n") > 20 else re.findall(r"(?s).{1,160}", m)
    ko = {w[:5] for w in re.findall(r"[a-zçğıöşü0-9]{3,}", (soz or "").replace("I", "ı").replace("İ", "i").lower()) if w not in _BOS}
    sade = str.maketrans("çğıöşü", "cgiosu")
    ko |= {w.translate(sade) for w in ko}
    puan = []
    for i, x in enumerate(l):
        y = x.replace("I", "ı").replace("İ", "i").lower()
        puan.append((sum(w in y for w in ko), -i))
    al, boy = set(), 0
    for i, x in enumerate(l):      # baş taraf: bütçenin dörtte biri
        if boy + len(x) > sinir // 4:
            break
        al.add(i)
        boy += len(x) + 1
    for p, i in sorted(puan, reverse=True):
        if not p or boy >= sinir * .93:
            break
        for j in range(max(0, -i - 2), min(len(l), -i + 4)):
            if j not in al and boy + len(l[j]) < sinir * .95:
                al.add(j)
                boy += len(l[j]) + 1
    s, son = [], -1
    for i in sorted(al):
        if i != son + 1:
            s.append("… (%d satır atlandı) …" % (i - son - 1))
        s.append(l[i])
        son = i
    if son < len(l) - 1:
        s.append("… (%d satır atlandı) …" % (len(l) - 1 - son))
    return "\n".join(s)


GRUP = 4      # 2.9.3 (iş 201): 12 madde tek cevapta istenince cevap 6.144 sözcük-parçasında kesiliyor (dört kez üst üste, 4,5 dakika), okunamayan cevap «12 eksik» sayılıyordu


def _parcali(model, bas, maddeler, aile, tohum, sure, butce):
    """Maddeler dörder dörder sorulur (ortak kısım başta durur, istem önbelleği işler); cevapta olmayan madde bir kez daha, düşünmeden ve kesin biçimle sorulur. Yine yoksa karar verilmemiştir."""
    l, ek, hata = [], [], None
    sira = [(maddeler[i:i + GRUP], False) for i in range(0, len(maddeler), GRUP)]
    while sira:
        g, son = sira.pop(0)
        soru = bas[1] + "\n\nKABUL MADDELERİ (yalnız bunlar için karar ver; neden en çok 20 sözcük):\n" + "\n".join("%s. %s" % (x["no"], x["metin"]) for x in g)
        try:
            j = _cagir(model, [bas[0], {"role": "user", "content": soru}], aile, tohum, sure, 0 if son else butce)
        except Exception as e:      # noqa: BLE001 — bir parça olmazsa ötekiler sayılır
            hata, j = e, {}
        var = {str(y.get("no", "")).upper(): y for y in (j.get("maddeler") or []) if isinstance(y, dict)}
        l += [var[x["no"]] for x in g if x["no"] in var]
        ek += [e for e in j.get("listede_olmayan_eksikler") or [] if isinstance(e, str)]
        yok = [x for x in g if x["no"] not in var]
        if yok and not son:
            sira.append((yok, True))
    if hata and not l:
        raise hata
    return {"maddeler": l, "listede_olmayan_eksikler": ek}


def _cagir(model, mesajlar, aile, tohum, sure=900, butce=4096):
    from .llm import json_cikar
    if aile is None and not butce:
        kw = dict(dusunme="off", en_cok=2500)
    else:
        kw = dict(dusunme="high" if butce > 2048 else "low", butce=butce, en_cok=butce + 2560) if aile is None else dict(dusunme="off", en_cok=3000 if sure > 200 else 700)
    c = model.sohbet(mesajlar, sure=sure, json_kip=True, aile=aile, tohum=tohum, dil_denetimi=False, **kw)
    return json_cikar(c.icerik) or {}


def incele(istek, maddeler, ciktilar, derlem, ana_model, kapi_raporu="", tam=False, ornek=0):
    """maddeler: [{"no","metin"}] (yalnız kanıtsız olanlar). ciktilar: denetçiye gösterilecek metin. derlem: alıntı aranacak tüm metin.
    Döner: {"maddeler": {no: {"karar": karsilandi|karsilanmadi|belirsiz, "alinti", "oylar": [...]}}, "ek_eksikler": [...], "oy_veren": n}"""
    if not maddeler:
        return {"maddeler": {}, "ek_eksikler": [], "oy_veren": 0}
    derlem_n = _normal(derlem) + "\n" + _normal(kapi_raporu) + "\n" + _normal(ciktilar)      # 2.5.9: programın kendi ölçümünden yapılan alıntı «uydurma» sayılıyordu
    kullanici = ("İSTEK:\n%s\n\nPROGRAMIN YAPTIĞI KESİN KONTROLLER:\n%s\n\nÇIKTILAR:\n%s" %
                 (istek[:8000], kapi_raporu[:3000] or "(yok)", ciktilar[:30000]))
    mesaj = [{"role": "system", "content": ISTEM}, {"role": "user", "content": kullanici}]

    def karsilar(j, no):
        m = next((y for y in (j.get("maddeler") or []) if isinstance(y, dict) and str(y.get("no", "")).upper() == no), None)
        return bool(m and m.get("karsilandi"))
    oylar, hatalar = [], []
    kilit = threading.Lock()

    def oy(ad, model, aile, tohum, mesaj=mesaj, sure=900):
        try:
            j = _parcali(model, (mesaj[0], mesaj[1]["content"]), maddeler, aile, tohum, sure, 4096 if tam else 2048) if aile is None else _cagir(model, mesaj, aile, tohum, sure)      # 2.5.7: sıradan işte her oy 40 sn düşünüyordu
            with kilit:
                oylar.append((ad, j))
        except Exception as e:      # noqa: BLE001
            with kilit:
                hatalar.append("%s: %s" % (ad, str(e)[:200]))

    is_parcaciklari = []
    ek_durum = {"var": False}

    def ek_oy(mesaj=mesaj, sure=900):      # işlemcide; «tam» denetimde ana modelin iki örneğiyle AYNI ANDA
        ek = _ek_denetci()
        if ek is not None:
            ek_durum["var"] = True
            oy("ek_denetci", ek, "gemma", 11, mesaj, sure)
    ek_mesaj = [mesaj[0], {"role": "user", "content": kullanici + "\n\nKABUL MADDELERİ (her biri için karar ver):\n" + "\n".join("%s. %s" % (x["no"], x["metin"]) for x in maddeler)}]
    if tam and _ek_kurulu():
        t = threading.Thread(target=ek_oy, args=(ek_mesaj,), daemon=True)
        t.start()
        is_parcaciklari.append(t)
    n_ornek = ornek or (2 if ayar.duzenek("denetci_cift") else 1)
    for i in range(n_ornek):      # ekran kartında tek yuva: sırayla
        oy("ana_%d" % (i + 1), ana_model, None, 101 + i)
    for t in is_parcaciklari:
        t.join(900)
    hakem = set()
    if not tam and len(oylar) == 2:
        # 2.5.7: ek denetçi işlemcide 76 token/sn okuyor; her işte 2-3 dakika bekletiyordu (iş 54: 119 sn, iş 58: 179 sn). Artık yalnız iki örnek
        # ANLAŞAMADIĞINDA, yalnız o maddeler için, kısa metinle HAKEM olur.
        hakem = {x["no"] for x in maddeler if karsilar(oylar[0][1], x["no"]) != karsilar(oylar[1][1], x["no"])}
        if hakem and _ek_kurulu():
            kisa = "İSTEK:\n%s\n\nKABUL MADDELERİ (her biri için karar ver):\n%s\n\nPROGRAMIN YAPTIĞI KESİN KONTROLLER:\n%s\n\nÇIKTILAR:\n%s" % (
                istek[:1500], "\n".join("%s. %s" % (x["no"], x["metin"]) for x in maddeler if x["no"] in hakem), kapi_raporu[:1200] or "(yok)",
                kesit(ciktilar, 6000, " ".join(x["metin"] for x in maddeler if x["no"] in hakem)))
            ek_oy([mesaj[0], {"role": "user", "content": kisa}], 100)
        elif not hakem and _ek_kurulu():
            ek_durum["var"] = None      # gerek kalmadı
    elif ornek == 1 and not tam:
        ek_durum["var"] = None
    sonuc, ek_eksik = {}, []
    for x in maddeler:
        kararlar, alinti = [], ""
        for ad, j in oylar:
            if ad == "ek_denetci" and not tam and x["no"] not in hakem:
                continue
            m = next((y for y in (j.get("maddeler") or []) if isinstance(y, dict) and str(y.get("no", "")).upper() == x["no"]), None)
            evet = bool(m and m.get("karsilandi")) and (len(_normal(m.get("alinti"))) >= 8 or bool(_YOKLUK.search(x["metin"])))      # hiç yer göstermeyen «evet» yine «hayır»dır
            ok = evet and (alinti_var_mi(m.get("alinti"), derlem_n) or bool(_YOKLUK.search(x["metin"])))
            if ok and not alinti:
                alinti = str(m.get("alinti"))[:200]
            kararlar.append({"oy": ad, "karsilandi": ok, "evet": evet, "neden": (m or {}).get("neden", "") if m else "cevapta yok", "yok": m is None,
                             "alinti_bulundu": bool(m and m.get("karsilandi")) and ok})
        kararlar = [k for k in kararlar if not k.pop("yok")] or []      # 2.9.3: cevap vermeyen denetçi «hayır» demiş olmaz
        if not kararlar:
            karar = "belirsiz"
        elif all(k["evet"] for k in kararlar):      # hepsi «karşılandı» dedi: birinin gösterdiği yer bulunduysa tamam, hiçbiri bulunamadıysa «belirsiz» (eksik var denmez, düzeltme turu açılmaz)
            karar = "karsilandi" if any(k["karsilandi"] for k in kararlar) else "belirsiz"
        elif not any(k["karsilandi"] for k in kararlar):
            karar = "karsilanmadi"
        elif x["no"] in hakem and len(kararlar) == 3:
            karar = "karsilandi" if sum(k["karsilandi"] for k in kararlar) == 2 else "karsilanmadi"
        else:
            karar = "belirsiz"
        sonuc[x["no"]] = {"karar": karar, "alinti": alinti, "oylar": kararlar}
    for ad, j in oylar:
        for e in j.get("listede_olmayan_eksikler") or []:
            if isinstance(e, str) and e.strip() and e.strip() not in ek_eksik:
                ek_eksik.append(e.strip()[:300])
    return {"maddeler": sonuc, "ek_eksikler": ek_eksik[:6], "oy_veren": len(oylar), "hatalar": hatalar,
            "ek_denetci": "var" if ek_durum["var"] else "gerekmedi" if ek_durum["var"] is None else "yok"}


def _ek_kurulu():
    try:
        from .model import DENETCI
        return DENETCI.var_mi()
    except Exception:      # noqa: BLE001
        return False


def _ek_denetci():
    """Kuruluysa ve açılabiliyorsa Gemma modeli (işlemcide). Yoksa None (denetim ana modelin iki örneğiyle sürer)."""
    try:
        from .llm import Model
        from .model import DENETCI
        if not DENETCI.var_mi():
            return None
        if not DENETCI.hazirla():
            log.warning("ek denetçi açılamadı: %s", DENETCI.son_hata)
            return None
        a = ayar.oku().get("denetci") or {}
        return Model(adres=DENETCI.adres(), ad=a.get("ad") or "denetci")
    except Exception:      # noqa: BLE001
        log.warning("ek denetçi kullanılamadı", exc_info=True)
        return None


def ozet_json(s):
    return json.dumps(s, ensure_ascii=False)[:4000]
