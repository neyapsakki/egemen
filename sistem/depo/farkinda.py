"""2.5.0 — Kendi işlerinin farkında olma: «dün gece neler yaptın», «yaptığın kasa uygulamasını aç», «dur», «devam et», «bitince haber ver»,
«hatırlatmalarım neler». Kayıtlardan, yapay zekâsız, hemen. (24.12.2026 02:24: «ne yaptığını kendisi bilmiyor», «bir an önce tepki versin»)"""
import re
from datetime import datetime, timedelta

from . import ayar, vt

_YAP = r"(?:yaptig|hazirladig|olusturdug|yazdig|cizdig|kodladig|urettig|verdig)in"
_KUR = [      # sıra önemli; hepsi harfsiz (duz) yazıda aranır
    ("linux_haber", re.compile(r"\blin[ui](?:x|ks|s|k)\w*\b.{0,40}\b(?:acil|hazir ol|hazirlan|kurul|bit|gel)\w*(?:inca|ince|unca|dig\w*)\b.{0,30}\b(?:haber|soyle|bildir|uyar|yaz)\w*")),
    ("haber", re.compile(r"\b(?:bit|tamamla|hazir ol)\w*(?:ince|inca|unca|dig\w* (?:zaman|an))\b.{0,40}\b(?:haber|soyle|bildir|yaz|uyar)\w*|^(?:is )?bitince (?:haber|soyle)\w*")),
    ("hatirlatmalar", re.compile(r"\bhatirlatma(?:lar\w*|m|yi|si)?\b.{0,30}\b(?:ne|neler|var mi|goster|soyle|listele|say|oku|hangi|kac)\w*\b|\b(?:hangi|kac|ne) hatirlatma\w*")),
    ("dur", re.compile(r"^(?:tamam |hemen |artik |simdi |sunu |onu |isi |yaptigin isi |su isi |calisan isi )*(?:dur|durdur|durun|birak|vazgec|vazgectim|iptal|iptal et|yeter|yapma|kes)(?: (?:onu|isi|sunu|su isi|yapma|artik|tamam|yeter|hemen|dur|lutfen))*$")),
    ("devam", re.compile(r"^(?:tamam |hadi |isine |ise |sen )*devam(?: et| etsene| edebilirsin)?(?: (?:kaldigin yerden|ise|isine|o ise|lutfen))*$|^kaldigin yerden devam et$")),
    ("dosya", re.compile(r"\b" + _YAP + r"\w*\b.*\b(?:goster|ac|gonder|at|ver|nerede|nerde|goreyim|bakayim|koydun)\w*\b|\b(?:nereye|nerede|nerde)\b.*\b(?:koydun|kaydettin|yaptin|sakladin|duruyor)\b|\b(?:uygulama|program|dosya|sayfa|excel|rapor|sunum|oyun)\w*\s+(?:nereye koydun|nerede|nerde)\b")),
    ("fayda", re.compile(r"\bkac (?:tane |adet )?is\w*\b.{0,25}\b(?:verdim|vermisim|verdik|yaptin|yapmissin|bitirdin|oldu|bitti)\b|\bverdigim isler\w*\b.{0,30}\b(?:kaci|ne oldu|bitti mi|oldu mu)\b|\bbosa (?:mi|mu) (?:kurek|calis\w*|ugras\w*|zaman)\b|\byoksa bosa mi\b|\bkalici\b.{0,20}\b(?:fayda|is|sey|sonuc)\w*\b.{0,30}\b(?:mi|var|kaldi|sagla\w*|birak\w*|ne)\w*|\b(?:ise yarar|elle tutulur|faydali)\b.{0,30}\b(?:ne|mi|bir sey)\b.{0,20}\b(?:yaptin|yapti|cikti|kaldi|var)\w*|\bbosa (?:kurek|calis|ugras|zaman)\w*\b.{0,40}\b(?:mi|mu|misin|musun)\b")),
    ("konustuk", re.compile(r"\b(?:ne|neler|nelerden|neleri)\s+(?:hakkinda\s+|uzerine\s+)?(?:konus(?:tuk|tuyduk|mustuk|uyorduk|muslardik)|sohbet et(?:tik|tiydik|mistik))\b|\bkonustuk?larimiz\w*\b.{0,30}\b(?:ne|neler|anlat|ozet|soyle|goster|hatirlat)\w*|\b(?:dun|gecen|gece|aksam|sabah|bugun)\b.{0,25}\b(?:sana|senden) (?:ne|neler) (?:dedim|demistim|sordum|sormustum|istedim|istemistim|soyledim|soylemistim)\b")),      # 2.6.26 (yeni söz B01)
    ("neler", re.compile(r"\b(?:ne|neler|hangi isleri)\s+(?:yaptin|yapmissin|bitirdin|yaptiniz|basardin)\b|\b(?:dun|gecen|gece|onceki|bugun|sabah)\w*\b.{0,25}\b(?:ne|neler|hangi isleri)\s+(?:yap|bitir|konus|et|hallet)(?:ti|tiy|mis|misti|tiydi|tuy|tu|mus|mustu|tuydu)\w*|\b(?:yaptiklarin|bitirdiklerin|yaptigin (?:isler|seyler))\w*\b.{0,20}(?:goster|listele|soyle|anlat|say|ne|neler)?|\bgece (?:denemeler\w*|sonuc\w*)\b")),
]
_KUR_FAYDA = re.compile(r"\bbosa (?:mi|mu) (?:kurek|calis\w*|ugras\w*|zaman)\b|\byoksa bosa mi\b|\bbosa (?:kurek |calis|ugras|zaman )\w*.{0,30}\b(?:cekiyo\w*|calisiyo\w*|ugrasiyo\w*|harciyo\w*|gidiyo\w*) (?:mu|mi|musun|misin)\b|\bkalici (?:bir )?fayda\b.{0,30}\b(?:mi|var|sagla\w*)\b")
_BOS = set("yaptigin yaptiginiz hazirladigin olusturdugun yazdigin cizdigin kodladigin urettigin verdigin goster ac gonder at ver nerede nerde goreyim bakayim koydun nereye kaydettin yaptin sakladin duruyor "
           "bana bir bu su o sen az once demin son en dun bugun gece aksam sabah benim icin lutfen hani o seyi sey dosya dosyayi dosyasini dosyalari uygulama uygulamayi uygulamasini uygulamasi program programi programini "
           "sayfa sayfayi sayfasini is isi isleri bilgisayarda bilgisayar telefonda telefona ve ile de da hemen simdi".split())
_AD = {"dogrulandi": "bitti, denendi", "teslim": "bitti", "cevap": "bitti", "kabul": "bitti", "dogrulanamadi": "bitti, bir bakmanız iyi olur", "basarisiz": "olmadı", "danisma": "tam olmadı", "iptal": "durduruldu"}


_KALDIRILAN = re.compile(r"\blinux2\b|tarayıcıda çalışan linux|\begemen[- ]yaz\b", re.I)      # 2.6.26 (yeni söz B10): kaldırılmış iş «elimdeki Linux» diye anlatıldı


def kaldirildi(metin):
    """Yapılıp sonradan kaldırılan iş: kullanıcıya var gibi anlatılmaz."""
    return bool(_KALDIRILAN.search(str(metin or "")))


def ne_soruyor(duz_metin):
    """Harfsiz (duz) cümle → tür ya da None. Uzun cümlede karışmaz: o bir iş ya da sohbettir."""
    t = re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", duz_metin)).strip()
    if t and 14 < len(t.split()) <= 60 and _KUR_FAYDA.search(t) and re.search(r"\b(?:ne yapiyo\w*|bak bakalim|soyle|mi|mu)\b", t):      # uzun ve dağınık sorulur
        return "fayda"
    if not t or len(t.split()) > 14 or re.search(r"\b(?:demis|dedi|diyor|nota|notlara|notlarima|not al)\b", t):
        return None
    for ad, rx in _KUR:
        if rx.search(t):
            if ad == "dosya" and re.search(r"\b(?:bilgisayarda|ekranda) (?:ac|goster)\w*\b", t):
                continue
            return ad
    return None


def _bag(iid=None):
    return "https://%s/#ekip%s" % (ayar.TUNEL_AD, "/%d" % iid if iid else "")


def _kisa(m, n=70):
    from .gizli import sir_ort
    m = sir_ort(re.sub(r"\s+", " ", str(m or "")).strip())
    return m[:n].rstrip() + ("…" if len(m) > n else "")


def _isler(bas, son):
    """Bitmiş işler, yeniden eskiye. Ekranın resmi / ses kısma gibi anlık işler (sohbet) sayılmaz."""
    l = vt.oku("SELECT id, metin, durum, kim, guncelleme FROM ekip_is WHERE tur != 'sohbet' AND durum IN ('dogrulandi', 'teslim', 'cevap', 'kabul', 'dogrulanamadi', 'basarisiz', 'danisma', 'iptal') "
                  "AND guncelleme >= ? AND guncelleme <= ? ORDER BY guncelleme DESC, id DESC LIMIT 200", bas.strftime("%Y-%m-%d %H:%M:%S"), son.strftime("%Y-%m-%d %H:%M:%S"))
    return [x for x in l if not kaldirildi(x["metin"])]


def _aralik(t, simdi):
    bugun = simdi.replace(hour=0, minute=0, second=0, microsecond=0)
    if re.search(r"\bgece\b", t):      # «gece» = son gece: 21:00–09:00
        b = bugun - timedelta(hours=3)
        return "Gece", b, min(simdi, bugun + timedelta(hours=9)) if simdi.hour < 21 else simdi
    if re.search(r"\b(?:dun|gecen|evvelki)\s+aksam", t):
        g = 2 if "evvelki aksam" in t else 1
        return "Dün akşam" if g == 1 else "Önceki akşam", bugun - timedelta(days=g) + timedelta(hours=17), bugun - timedelta(days=g - 1) + timedelta(hours=3)
    if re.search(r"\bdun\b", t):
        return "Dün", bugun - timedelta(days=1), bugun
    if re.search(r"\b(?:bu )?hafta\b", t):
        return "Son yedi günde", simdi - timedelta(days=7), simdi
    if re.search(r"\bbugun\b", t):
        return "Bugün", bugun, simdi
    return "Son bir günde", simdi - timedelta(days=1), simdi


def neler(t, simdi=None):
    from . import ekip as EP
    simdi = simdi or datetime.now()
    ad, b, s = _aralik(t, simdi)
    l = _isler(b, s)
    su = EP.simdi_ne()["is"]
    ek = (" Şu an «%s» üzerindeyim." % _kisa(su["metin"], 60)) if su else ""
    if not l:
        return "%s bitirdiğim bir iş yok.%s" % (ad, ek)
    sizin, deneme = [x for x in l if not str(x["kim"] or "").startswith(EP.DENEME)], [x for x in l if str(x["kim"] or "").startswith(EP.DENEME)]
    y = []
    if sizin:
        y.append("%s sizin için %d iş yaptım:" % (ad, len(sizin)))
        for x in sizin[:6]:
            f = [q["ad"] for q in EP.dosyalar(x["id"])]
            y.append("• %s: %s%s" % (_kisa(x["metin"]), _AD.get(x["durum"], x["durum"]), " (%s)" % ", ".join(f[:3]) if f else ""))
        if len(sizin) > 6:
            y.append("• ve %d iş daha" % (len(sizin) - 6))
    if deneme:
        iyi = sum(x["durum"] in ("dogrulandi", "teslim", "cevap", "kabul") for x in deneme)
        y.append("%s %d deneme yaptım, %d tanesi tam oldu. Örnek: %s." % ("Ayrıca kendimi geliştirmek için" if sizin else ad + " kendimi geliştirmek için", len(deneme), iyi, "; ".join("«%s»" % _kisa(x["metin"], 45) for x in deneme[:3])))
    return "\n".join(y) + ek + "\nHepsini açıp denemek için dokunun:\n" + _bag()


def konustuk(t, simdi=None):
    """«Geçen akşam neler konuştuk»: kullanıcının kendi sözleri ve verilen cevabın başı. Yaptığı işler değil. Denemeler sayılmaz."""
    if (vt.tek("SELECT COUNT(*) AS s FROM kullanici WHERE COALESCE(rol, 'yonetici') != 'uye'") or {"s": 1})["s"] > 1:      # başkasının sohbeti gösterilmesin
        return None
    simdi = simdi or datetime.now()
    ad, b, s = _aralik(t, simdi)
    if not re.search(r"\b(?:dun|gecen|gece|evvelki|onceki|bugun|hafta|aksam|sabah)\b", t):
        ad, b = "Son konuşmamızda", simdi - timedelta(days=3)
    l = vt.oku("SELECT id, oturum, zaman, rol, metin, beyin FROM jarvis_mesaj WHERE oturum NOT LIKE ? AND zaman >= ? AND zaman <= ? ORDER BY id LIMIT 600", "deneme-%", b.strftime("%Y-%m-%d %H:%M:%S"), s.strftime("%Y-%m-%d %H:%M:%S"))
    y, bekle = [], {}
    for x in l:
        if x["rol"] == "kullanici":
            y.append([x["zaman"], x["metin"], ""]); bekle[x["oturum"]] = y[-1]
        elif x["oturum"] in bekle and x["beyin"] not in ("bekliyor", "onay", "yok"):
            bekle.pop(x["oturum"])[2] = x["metin"]
    try:      # telefondaki Egemen'e söylenenler ayrı defterde durur (2.6.28: «kaydı yok» diyordu, oysa telefondan konuşulmuştu)
        y += [[str(x["zaman"])[:19], x["ozet"], ""] for x in vt.oku("SELECT zaman, ozet FROM olay_defteri WHERE kaynak IN ('telefon', 'ekran') AND tur IN ('sohbet', 'soru', 'komut') AND zaman >= ? AND zaman <= ? ORDER BY id LIMIT 400", b.strftime("%Y-%m-%d %H:%M:%S"), s.strftime("%Y-%m-%d %H:%M:%S")) if str(x["ozet"] or "").strip()]
        y.sort(key=lambda x: x[0])
    except Exception:      # noqa: BLE001 — defter okunamazsa sohbet yine anlatılır
        pass
    y = [x for x in y if ne_soruyor(_sade(x[1])) != "konustuk"]      # sorunun kendisi sayılmaz
    if not y:
        return "%s bana bir şey söylememişsiniz; kaydı yok." % ("Son günlerde" if ad == "Son konuşmamızda" else ad)
    g = [x for x in y if len(str(x[1]).split()) > 2] or y
    c = ["%s bana %d şey söylediniz%s:" % (ad, len(y), "; öne çıkanlar" if len(g) > 8 else "")]
    for z, m, v in g[-8:]:
        v = re.split(r"(?<=[.!?])\s", re.sub(r"\s+", " ", v or "").strip())[0]
        c.append("• %s «%s»%s" % (z[11:16] if ad != "Son konuşmamızda" and ad != "Son yedi günde" else z[8:10] + "." + z[5:7] + " " + z[11:16], _kisa(m, 80), " → " + _kisa(v, 90) if v else ""))
    return "\n".join(c)


def _sade(m):
    from .jarvis import duz
    return duz(str(m or ""))


def fayda(t, simdi=None):
    """«Kalıcı bir fayda sağladın mı», «boşa kürek mi çekiyorsun»: övünmeden, kayıttan. Elde kalan, olmayan, boşa giden dakika, şu an ne yapıyor."""
    from . import ekip as EP
    simdi = simdi or datetime.now()
    ad, b, s = _aralik(t, simdi)
    if ad == "Son bir günde" and not re.search(r"\bdun\b", t):
        ad, b = "Bugün", simdi.replace(hour=0, minute=0, second=0, microsecond=0)
    l = [x for x in _isler(b, s) if not str(x["kim"] or "").startswith(EP.DENEME)]
    def dk(x):
        try:
            z = vt.tek("SELECT MIN(zaman) AS a, MAX(zaman) AS b FROM ekip_olay WHERE is_id = ?", x["id"])
            f = "%Y-%m-%d %H:%M:%S"
            return max(0, round((datetime.strptime(str(z["b"])[:19], f) - datetime.strptime(str(z["a"])[:19], f)).total_seconds() / 60)) if z and z["a"] else 0
        except Exception:      # noqa: BLE001 — süre okunamazsa yazılmaz
            return 0
    oldu = [x for x in l if x["durum"] in ("dogrulandi", "teslim", "cevap", "kabul")]
    yarim, yok = [x for x in l if x["durum"] == "dogrulanamadi"], [x for x in l if x["durum"] in ("basarisiz", "danisma", "iptal")]
    y = []
    if not l:
        y.append("%s sizin için bitirdiğim bir iş yok; elinizde kalan yeni bir şey de yok." % ad)
    else:
        if len(l) == 1:
            y.append("%s sizin için tek iş yaptım, o da %s." % (ad, "oldu" if oldu else "olmadı" if yok else "bitti ama doğru olduğundan emin değilim"))
        else:
            y.append("%s sizin için %d işle uğraştım: %s." % (ad, len(l), ", ".join(x for x in ("%d tanesi oldu" % len(oldu) if oldu else "hiçbiri tam olmadı", "%d tanesi olmadı" % len(yok) if yok and oldu else "", "%d tanesinden emin değilim" % len(yarim) if yarim else "") if x)))
        d = [(x, [q["ad"] for q in EP.dosyalar(x["id"])]) for x in oldu]
        d = [(x, f) for x, f in d if f]
        y.append("Elinizde kalan: " + ("; ".join("%s (%s)" % (_kisa(x["metin"], 45), ", ".join(f[:2])) for x, f in d[:4]) if d else "açıp kullanacağınız yeni bir dosya yok") + ".")
        bos = sum(dk(x) for x in yok)
        if yok:
            y.append("Olmayan: " + "; ".join("«%s»" % _kisa(x["metin"], 45) for x in yok[:3]) + (". Bunlara giden %d dakika boşa gitti." % bos if bos else "."))
    su = EP.simdi_ne()["is"]
    y.append(("Şu an «%s» üzerindeyim, %d dakikadır." % (_kisa(su["metin"], 60), su["dk"])) if su and not su["deneme"] else "Şu an kendimi deniyorum, sizin işiniz sırada değil." if su else "Şu an iş yapmıyorum, boşum.")
    return "\n".join(y)


def dosya(t, duz):
    """«Yaptığın kasa uygulamasını aç» → sözcükleri en çok tutan, dosyası olan iş."""
    from . import ekip as EP
    s = [w for w in re.sub(r"[^\w\s]", " ", t).split() if w not in _BOS and len(w) > 2]
    l = vt.oku("SELECT id, metin, durum, guncelleme FROM ekip_is WHERE tur != 'sohbet' AND durum IN ('dogrulandi', 'teslim', 'cevap', 'kabul', 'dogrulanamadi', 'danisma') ORDER BY guncelleme DESC, id DESC LIMIT 200")
    en, puan, fl = None, 0, []
    for x in l:
        f = [q["ad"] for q in EP.dosyalar(x["id"])]
        if not f:
            continue
        if not s:
            en, fl, puan = x, f, 1
            break
        m = duz(x["metin"] + " " + " ".join(f)).replace("_", " ")
        p = sum(bool(re.search(r"\b" + re.escape(w[:max(4, len(w) - 3)]), m)) for w in s)
        if p > puan:
            en, fl, puan = x, f, p
    if not en or puan < max(1, (len(s) + 1) // 2):
        return "Buna uyan, dosyası olan bir iş bulamadım. Bütün yaptıklarım burada:\n" + _bag()
    return "%s (%s, %s). Dosyalar: %s%s.\nAçmak için dokunun:\n%s" % (_kisa(en["metin"], 90), str(en["guncelleme"])[8:10] + "." + str(en["guncelleme"])[5:7] + " " + str(en["guncelleme"])[11:16], _AD.get(en["durum"], "bitti"),
                                                                    ", ".join(fl[:5]), " ve %d dosya daha" % (len(fl) - 5) if len(fl) > 5 else "", _bag(en["id"]))


def dur(kim):
    from . import ekip as EP
    x = vt.tek("SELECT id, metin FROM ekip_is WHERE durum IN ('calisiyor', 'onay') AND tur != 'sohbet' ORDER BY id DESC LIMIT 1") or \
        vt.tek("SELECT id, metin FROM ekip_is WHERE durum IN ('bekliyor', 'ek_bekliyor') AND tur != 'sohbet' AND kim NOT LIKE ? ORDER BY id DESC LIMIT 1", EP.DENEME + "%")
    if not x:
        return "Şu an süren bir iş yok."
    EP.iptal(x["id"], kim)
    with vt.Islem() as c:
        vt.ayar_yaz(c, "ekip_son_durdurulan", x["id"])
    return "Durdurdum: «%s». Sürdürmemi isterseniz «devam et» deyin." % _kisa(x["metin"], 90)


def devam(kim):
    """Son durdurulan işi yeniden başlatır. Durdurulan iş yoksa None (sıradan sohbet cevabı verilir)."""
    from . import ekip as EP
    i = vt.ayar_oku("ekip_son_durdurulan")
    x = vt.tek("SELECT id, metin, durum, iptal, guncelleme FROM ekip_is WHERE id = ?", int(i)) if i else None
    if x and EP._dk(x["guncelleme"]) < 12 * 60:
        if x["durum"] not in EP.BITMIS and x["iptal"]:
            return "Önceki iş daha duruyor; birkaç saniye sonra yeniden «devam et» deyin."
        if x["durum"] == "iptal":
            EP.yeniden(x["id"], kim)
            with vt.Islem() as c:
                vt.ayar_yaz(c, "ekip_son_durdurulan", None)
            return "Sürdürüyorum: «%s». Bitince haber vereceğim." % _kisa(x["metin"], 90)
    d = EP.simdi_ne()["is"]
    return "Zaten sürüyor: «%s», %d dakikadır." % (_kisa(d["metin"], 80), d["dk"]) if d and not d["deneme"] else None


def _lx():
    from . import linux_masa
    return linux_masa


def haber():
    from . import ekip as EP
    d = EP.simdi_ne()
    if d["is"] and not d["is"]["deneme"]:
        return "Tamam. «%s» bitince bildirim gönderirim." % _kisa(d["is"]["metin"], 80)
    if d["sira"]:
        return "Tamam. Sıradaki «%s» bitince bildirim gönderirim." % _kisa(d["sira"][0], 80)
    return "Şu an sizin verdiğiniz bir iş yok. Bir iş verirseniz bitince kendiliğimden haber veririm."


def hatirlatmalar(t, simdi=None):
    from . import bildirim as BL
    simdi = simdi or datetime.now()
    l, ad = [x for x in BL.liste() if x["durum"] == "bekliyor"], "Kurulu hatırlatmalarınız"
    for soz, g in (("yarin", 1), ("bugun", 0)):
        if re.search(r"\b" + soz, t):
            z = (simdi + timedelta(days=g)).strftime("%Y-%m-%d")
            l, ad = [x for x in l if x["zaman"][:10] == z], ("Yarınki" if g else "Bugünkü") + " hatırlatmalarınız"
    if not l:
        return {"Yarınki hatırlatmalarınız": "Yarın için hatırlatma yok.", "Bugünkü hatırlatmalarınız": "Bugün için bekleyen hatırlatma yok."}.get(ad, "Kurulu hatırlatma yok. «Yarın 7'de su faturasını hatırlat» gibi söyleyebilirsiniz.")
    b, y = simdi.strftime("%Y-%m-%d"), (simdi + timedelta(days=1)).strftime("%Y-%m-%d")
    s = ["• %s: %s" % (x["tekrar_yazi"] + " " + x["zaman"][11:] if x.get("tekrar_yazi") else ("bugün" if x["zaman"][:10] == b else "yarın" if x["zaman"][:10] == y else x["zaman"][8:10] + "." + x["zaman"][5:7]) + " " + x["zaman"][11:], x["metin"]) for x in l[:10]]
    return ad + ":\n" + "\n".join(s) + ("\n• ve %d tane daha" % (len(l) - 10) if len(l) > 10 else "")


def cevapla(ne, metin, kim, duz):
    t = duz(metin)
    return {"linux_haber": lambda: _lx().haber_iste(), "konustuk": lambda: konustuk(t), "neler": lambda: neler(t), "fayda": lambda: fayda(t), "dosya": lambda: dosya(t, duz), "dur": lambda: dur(kim), "devam": lambda: devam(kim), "haber": haber, "hatirlatmalar": lambda: hatirlatmalar(t)}[ne]()
