"""2.9.25 — Niyet: kullanıcının sözü, işe başlamadan önce anlaşılır.

İşletme sahibi 25.12.2026: «Ben konuşacağım karşı tarafla. Benim konuştuğum şekilde olacak.» «Egemen model değil, sistem.» İş talimatında «soru sorma» yazıyordu; dağınık söz
olduğu gibi yapmaya gidiyor, eksik kalan yeri model kendi kafasından dolduruyordu.

Sırayı model değil PROGRAM tutar:
  1. Önce kendi arar: benzer eski işler, işlerden kalan notlar, kullanıcının Depo notları.
  2. Model ne anladığını doldurur (istenen, yapılacak, yapılmayacak, bitince ne görülecek, bilinmeyen).
  3. Program sözle karşılaştırır: sözde geçen sayı ya da «yapma / olmasın» anlatımda yoksa bir kez geri çevirir.
  4. Bilinmeyen bir şey varsa «cevap farklı olsa iş baştan mı yapılır?» diye ayrıca bakılır. Değilse kendi seçer ve seçtiğini söyler; öyleyse kullanıcıya sorar: en çok iki soru, teknik söz yok.
Kapatmak için ayar «duzenek.niyet» = false (yararı açık / kapalı karşılaştırılarak ölçülür)."""
import json
import logging
import re

from . import ayar
from .llm import json_cikar

log = logging.getLogger("ekip.niyet")
CEVAP = "Başlamadan önce bana sorduğun:"      # Depo bu sözle geri yollar: ikinci kez soru sorulmaz
EN_COK_SORU = 2
SISTEM = """Karşındaki kişi yazılımcı değil. Telefona konuşarak yazdırıyor: sözü dağınık, yarım, tekrarlı olabilir; kimi kelimeyi telefon yanlış yazmış olabilir. Konuşurken fikrini değiştirirse SON söylediği geçerlidir. «Sonradan söylediğim» satırları varsa hepsini ilk sözle birleştir, tek bir istek olarak anlat; çelişirse sonraki geçerlidir.
İş sen bunu yazdıktan hemen sonra yapılacak. Burada yalnız ne istediğini ve işin nasıl yapılacağını yaz; «henüz yapmadım, not ettim» gibi durum bildirme. Söylemediğini söylemiş gibi yazma. «Anladın mı, tamam mı, doğru mu» gibi sözler istek değildir.
Yalnız şu JSON'u yaz:
{"istenen": "ne istiyor, neden istiyor; bir iki sade cümle",
 "yapacagim": ["işin adımları, sırayla, sade; gelecek zamanla (hazırlayacağım, ekleyeceğim)"],
 "yapmayacagim": ["yalnız onun istemediğini SÖYLEDİĞİ şeyler"],
 "bitti": "o neye bakınca «olmuş» der",
 "yanlis_yazilan": ["telefonun yanlış yazdığını düşündüğün söz → doğrusu"],
 "vazgectigi": ["konuşurken sonradan değiştirdiği eski söz"],
 "sectigim": ["söylemediği için senin seçtiğin, sonradan kolay değişecek şeyler"],
 "bilinmeyen": ["bilmeden doğru yapılamayacak şey; yoksa boş liste"]}"""
SORU = """Bir kişi senden iş istedi. Bilmediğin bir şey var. Ona sormadan önce karar ver:
- Söylediğinde ya da bulduklarında cevabı varsa sorma.
- Yanlış seçsen de sonradan kolayca değişiyorsa sorma, kendin seç.
- Yanlış seçersen iş baştan yapılacaksa ya da geri alınamayacak bir şey olacaksa sor.
Soru kısa olsun; hiç bilgisayar bilmeyen birinin anlayacağı sözle yaz, dosya türü, program adı gibi teknik söz kullanma.
Yalnız şu JSON'u yaz: {"sor": true ya da false, "soru": "sorulacaksa tek kısa soru", "sectigim": "sorulmayacaksa neyi seçtin"}"""
TEKNIK = re.compile(r"(?i)\b(python|html|css|json|csv|xlsx|docx|api|url|format\w*|framework|k[uü]t[uü]phane\w*|veri ?taban\w*|sql\w*|script\w*|betik\w*|sunucu\w*|dizin\w*|uzant[ıi]\w*|mod[uü]l\w*|fonksiyon\w*|i[sş]lev\w*|aray[uü]z\w*|dosya (?:t[uü]r|bi[cç]im)\w*|\.\w{2,4})\b")
OLUMSUZ = re.compile(r"(?i)\b(\w{2,}(?:mas[ıi]n(?:lar)?|mesin(?:ler)?)|iste(?:mi|me)\w*|(?:yap|sil|dokun|elle|de[gğ]i[sş]tir|kapat|g[oö]nder|bo[zs]|ekle|[cç][ıi]kar|a[cç])m[ae](?:y[ıi]n)?)\b")
SAYI = re.compile(r"\d+(?:[.,:]\d+)?")
_DURUM = re.compile(r"(?i)\bhenüz\b|\bşimdi(?:lik)?\b.{0,60}\b\w+m[ıiuü]yorum|\bnot ettim\b|\bbaşka ayrıntı\b.{0,80}\bsöylemedi\b")      # 2.9.29 (iş 251): model plan yerine «henüz yapmadım, işi başlatmıyorum» yazdı
_BOS = ("yok", "bilinmeyen yok", "belirsiz bir şey yok", "hiçbiri", "-", "")


def _l(v):
    v = v if isinstance(v, list) else [v] if v else []
    return [re.sub(r"\s+", " ", str(x)).strip()[:300] for x in v if str(x or "").strip().lower().rstrip(".") not in _BOS][:8]


def gerekli(is_):
    """Hazır görevler (bülten), ek talimatlı işler ve sınav düzeni dışında her iş."""
    m = str(is_.get("metin") or "")
    return bool(ayar.duzenek("niyet") and not is_.get("_sinav") and not is_.get("talimat") and len(m.split()) >= 3 and len(m) < 6000 and
                not m.startswith("SABAH BÜLTENİ") and is_.get("tur") not in ("sohbet", "not"))


_ARACSIZ = re.compile(r"(?i)\b(?:araç|program|sistem|yer)\w*\b.{0,40}\b(?:bağlı değil|yok|bulunmuyor|değil)\b|başka (?:bir )?(?:yer|araç|program)\w*|yalnız yazı|sadece yazı|yazı olarak mı")
_KENDI = re.compile(r"(?i)egemen\W*(?:uygulama\w*\W*)?(?:nedir|ne demek|nerede|hangi)|(?:nereye|hangi (?:klasör|yer)\w*|nasıl)\s+(?:\w+\s+){0,2}(?:koy|yükle|kaydet|gönder|aktar|sun)\w*")


def elimdekiler():
    """2.9.70 (iş 508): film motoru kuruluyken «burada video üretecek araç yok» deyip sormuştu. Hazır olan yetenekler anlama adımına kısa kısa yazılır."""
    try:
        from .isci import ozellikler
        o = ozellikler()
    except Exception:      # noqa: BLE001
        return ""
    l = [a for a, v in ((
        "oyuncuların Türkçe konuştuğu, gerçek hareketli film ve video (her uzunlukta, sahne sahne)", o.get("film")), ("gerçekçi resim ve çizim", o.get("resim")), ("Türkçe seslendirme", o.get("seslendirme")), ("resme ve videoya bakıp anlama", o.get("goz")),
        ("ses ve videoyu yazıya dökme", o.get("ses")), ("program, sayfa, telefon uygulaması ve oyun yazıp çalıştırma", o.get("kod_ajani")), ("internette arama ve sayfa okuma", True), ("Excel, Word, PDF, sunum", True)) if v]
    return "BU BİLGİSAYARDA SENDE HAZIR OLANLAR (bunları kendin yaparsın; «araç yok», «başka yerde mi yapılacak», «yalnız yazı mı hazırlayayım» deme): " + "; ".join(l) + ".\nSEN KİMSİN: Kullanıcının «Egemen» dediği sensin; bu sözü sana telefonundaki Egemen uygulamasından söylüyor. Bitirdiğin dosya, film, uygulama o uygulamada kendiliğinden görünür; «Egemen nedir», «nereye koyayım», «nasıl göndereyim» diye sorma."


def ara(metin, depo=None):
    """Kullanıcıya sormadan önce kendi baktıkları."""
    from . import hafiza
    l = [x for x in (elimdekiler(),) if x]
    try:
        l += ["eski iş (%s): %s" % (t, m.replace("\n", " ")[:260]) for t, m in hafiza.bul(metin, n=3)]
    except Exception:      # noqa: BLE001
        pass
    if depo is not None:
        try:      # 2.9.35: bu söze benzer sözü daha önce yanlış anladıysa
            l = ["BUNA BENZER SÖZÜ DAHA ÖNCE YANLIŞ ANLAMIŞTIN: «%s» → sanmıştın: %s · doğrusu: %s" % (x["soz"][:240], x["anladigim"][:160], x["dogrusu"][:280]) for x in depo.istek("POST", "/api/ekip/isci/yanilgi", {"ara": metin}).get("l") or []] + l
        except Exception:      # noqa: BLE001
            pass
        try:
            s = sorted({w for w in re.findall(r"\w{5,}", metin.lower())}, key=len, reverse=True)[:3]
            for w in s:
                for n in depo.notlarda_ara(w)[:2]:
                    y = "kullanıcının notu «%s»: %s" % (n.get("baslik"), str(n.get("son_metin") or "")[:160])
                    if y not in l:
                        l.append(y)
        except Exception:      # noqa: BLE001 — Depo'ya ulaşılamazsa iş yine sürer
            pass
    return l[:8]


def atlanan(d, metin):
    """Sözde geçip anlatımda hiç geçmeyenler (model atlamış olabilir)."""
    y = json.dumps(d, ensure_ascii=False).lower()
    sayilar = {x.replace(",", ".") for x in SAYI.findall(y)}
    duz = {re.sub(r"[.:]?0+$", "", x) or x for x in sayilar} | {re.sub(r"\D", "", x) for x in sayilar}
    l = []
    for x in dict.fromkeys(SAYI.findall(metin)):
        z = x.replace(",", ".")
        if not ({z, re.sub(r"[.:]?0+$", "", z) or z, re.sub(r"\D", "", z)} & (sayilar | duz)):
            l.append("«%s» sayısı" % x)
    o = OLUMSUZ.search(metin)
    if o and not _l(d.get("yapmayacagim")):
        l.append("istemediği şey: «…%s»" % metin[max(0, o.start() - 50):o.end()].strip())
    return l[:5]


def _sor(model, sistem, soru, butce=768):
    """2.9.44 (iş 279): cevap boş gelince «sözü anlatıma çeviremedim» deyip anlamadan işe girişiyordu. Boşsa yeniden sorulur; son denemede düşünmeden, doğrudan yazdırılır."""
    d = {}
    for i in range(3):
        d = json_cikar(model.sohbet([{"role": "system", "content": sistem}, {"role": "user", "content": soru}], dusunme="off" if i == 2 else "low", butce=butce + 600 * i, en_cok=butce + 1400 + 1000 * i,
                                    sure=150, json_kip=True, dil_denetimi=False).icerik) or {}
        if isinstance(d, dict) and any(v not in (None, "", []) for v in d.values()):
            return d
    return d


def anla(metin, model, bulunan=(), sorabilir=True):
    """Döner: sözlük (istenen, …, sorular) ya da None (anlaşılamadı → iş eskisi gibi sürer)."""
    ek = ("\n\nBAKTIM, ŞUNLARI BULDUM (yalnız işine yarıyorsa kullan):\n" + "\n".join("- " + x for x in bulunan)) if bulunan else ""
    d = _sor(model, SISTEM, "SÖYLEDİĞİ:\n" + metin + ek)
    if not isinstance(d, dict) or not str(d.get("istenen") or "").strip():
        return None
    eksik = atlanan(d, metin)
    if eksik:
        d2 = _sor(model, SISTEM, "SÖYLEDİĞİ:\n%s%s\n\nBÖYLE ANLADIN:\n%s\n\nŞunlar sözünde geçiyor ama anlattığında yok: %s. Yeniden dinle; gerçekten vazgeçtiyse «vazgectigi»ne yaz. JSON'un tamamını yeniden yaz." % (
            metin, ek, json.dumps(d, ensure_ascii=False), "; ".join(eksik)))
        if isinstance(d2, dict) and str(d2.get("istenen") or "").strip():
            d = d2
    r = {"istenen": str(d["istenen"]).strip()[:600], "bitti": str(d.get("bitti") or "").strip()[:300], "sorular": [], "atlanan": atlanan(d, metin)}
    for a in ("yapacagim", "yapmayacagim", "yanlis_yazilan", "vazgectigi", "sectigim"):
        r[a] = [x for x in _l(d.get(a)) if not _DURUM.search(x)]
    if not OLUMSUZ.search(metin) and not re.search(r"(?i)\b(?:değil|hariç|dışında|yalnız\w*|sadece|olmaz)\b", metin):
        r["yapmayacagim"] = []      # istemediğini söylemediyse uydurulmaz
    if re.search(r"(?i)belirsiz|söylemedi", r["bitti"]):
        r["bitti"] = ""
    r["istenen"] = re.sub(r"\s*(?:Başka|Ayrıntı)[^.]*söylemedi\.?$", "", r["istenen"]).strip() or r["istenen"]
    for x in _l(d.get("bilinmeyen"))[:4]:
        if CEVAP in metin or len(r["sorular"]) >= EN_COK_SORU:
            r["sectigim"].append("bilmiyorum, en yaygın olanı seçeceğim: " + x)
            continue
        k = _sor(model, SORU, "SÖYLEDİĞİ:\n%s%s\n\nANLADIĞIN: %s\n\nBİLMEDİĞİN: %s" % (metin, ek, r["istenen"], x), 512)
        soru = re.sub(r"\s+", " ", str(k.get("soru") or "")).strip()
        if k.get("sor") is True and _ARACSIZ.search(soru) and elimdekiler():
            continue      # elinde olan işi «başka yerde mi» diye sormaz
        if k.get("sor") is True and _KENDI.search(soru):
            continue      # iş 515: «Egemen uygulaması nedir, videoları nereye koyayım» diye sormuştu
        if k.get("sor") is True and soru and not TEKNIK.search(soru) and len(soru) < 220:
            (r["sorular"] if sorabilir else r["sectigim"]).append(soru if sorabilir else "sorulacaktı: " + soru)
        elif k.get("sectigim"):
            r["sectigim"].append(str(k["sectigim"]).strip()[:200])
    return r


def yazi(r):
    """Kullanıcının okuyacağı sade anlatım."""
    s = [r["istenen"]]
    for a, b in (("yapacagim", "Yapacağım"), ("yapmayacagim", "Yapmayacağım"), ("vazgectigi", "Vazgeçtiğini düşündüğüm"), ("yanlis_yazilan", "Yanlış yazıldığını düşündüğüm"), ("sectigim", "Söylemediğin için benim seçtiğim")):
        if r.get(a):
            s.append("%s:\n%s" % (b, "\n".join("- " + x for x in r[a])))
    if r.get("bitti"):
        s.append("Bitince göreceğin: " + r["bitti"])
    return "\n".join(s)


def soru_yazisi(r):
    """Telefonda görülecek kısa söz: ne anladığı + soru."""
    return "Şunu anladım: %s\n\nBaşlamadan %s soracağım:\n%s" % (r["istenen"], "bir şey" if len(r["sorular"]) == 1 else "iki şey", "\n".join("%d. %s" % (i, x) for i, x in enumerate(r["sorular"], 1)))


def sorulur_mu(is_):
    """Yalnız telefondaki sohbetten gelen iş soru sorabilir: cevabı aynı sohbetten işe bağlanır."""
    return "Egemen" in str(is_.get("kim") or "")


def is_icin(is_, b, model):
    """Motor çağırır. Döner: sözlük ya da None. Anlatılan hem telefona adım olarak gider hem işin kaydında durur (anladim.md)."""
    if not gerekli(is_):
        return None
    try:
        metin = str(is_["metin"])
        r = anla(metin, model, ara(metin, getattr(b, "depo", None)), sorulur_mu(is_))
        if not r:
            b.olay("🧭 Sözü anlatıma çeviremedim; olduğu gibi yapıyorum.")
            return None
        from . import kabul
        k = kabul.kilit_klasoru(b)
        k.mkdir(parents=True, exist_ok=True)
        (k / "anladim.md").write_text("Söylediğin:\n%s\n\nAnladığım:\n%s\n%s" % (metin, yazi(r), ("\nSoracağım:\n" + "\n".join("- " + x for x in r["sorular"])) if r["sorular"] else ""), encoding="utf-8")
        b.olay("🧭 Anladığım: " + r["istenen"][:400])
        return r
    except Exception:      # noqa: BLE001 — anlama adımı bozulursa iş yine yapılır
        log.warning("niyet", exc_info=True)
        return None
