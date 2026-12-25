"""2.9.45 — Yol arama: işe başlamadan önce «bunu dünyada nasıl yapıyorlar?» diye bakılır.

İşletme sahibi 25.12.2026: «Senin gözün açık, Egemen'in gözü kör. Egemen'in gözünü de aç… resmî kanalları, kaynakları tarasın, internete girme özgürlüğü olsun.»
İş 275 ve 279: Egemen aramadan, elindeki ilk araca sarıldı; iki kez aynı yanlış yola girdi. Arama aracı vardı, kendi isteğine bırakılmıştı, hiç kullanmadı. Artık sırayı program tutar:
  1. İşin en zor yeri ne, yapanlar nasıl yapıyor diye aranacak sözler. 2. Genel arama + konunun RESMÎ kaynakları (KAYNAK). 3. En ilgili sayfalar okunur.
  4. İki üç yol yazılır; her biri kullanıcının görmek istediğiyle (gozcu.beklenti) karşılaştırılır. 5. Program, işin özünü karşılamayan ya da kaynağı okunanlarda olmayan yolu eler.
Gözcü yanlış yolu durdurunca ya da iş takılınca yeniden aranır; olmayan yol bir daha önerilmez. Ne arandığı, ne bulunduğu isler/<no>.kilit/yol.md'de durur."""
import json
import logging
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from . import SURUM, arama, ayar
from .llm import json_cikar

log = logging.getLogger("ekip.yol")
IMKAN = """- Bu bilgisayar güçlüdür (Windows, büyük ekran kartı) ve kullanıcı işini verdiğinde açıktır. Program, sanal makine, sunucu çalıştırabilir.
- Kullanıcının telefonu bu bilgisayara kendi sunucusu (Depo) üzerinden internetten bağlıdır: Egemen uygulamasının içindeki sayfa, bu bilgisayarda çalışan bir şeyi gösterebilir ve ona dokunuş, yazı gönderebilir.
- Telefon orta güçtedir; ağır programı kendi içinde çalıştıramaz. Ücretli hizmet kullanılmaz. Yönetici izni gerekiyorsa kullanıcı bir kez basar."""


def _al(u, sure=20):
    r = urllib.request.Request(u, headers={"User-Agent": arama.KIMLIK, "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=sure) as c:
        return json.loads(c.read(3_000_000).decode("utf-8", "replace"))


def _t(m, n=280):
    import html
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(m or "")))).strip()[:n]


def _github(q):
    return [(x["full_name"], x["html_url"], "★%s · %s" % (x.get("stargazers_count"), _t(x.get("description")))) for x in _al("https://api.github.com/search/repositories?per_page=6&sort=stars&q=" + q).get("items") or []]


def _soru(q):
    return [(_t(x["title"], 150), x["link"], "%s cevap · %s" % (x.get("answer_count"), ", ".join(x.get("tags") or []))) for x in _al("https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&answers=1&pagesize=5&site=stackoverflow&q=" + q).get("items") or []]


def _microsoft(q):
    return [(_t(x.get("title"), 150), x["url"], _t(x.get("description"))) for x in _al("https://learn.microsoft.com/api/search?locale=en-us&%24top=5&search=" + q).get("results") or []]


def _viki(kok, ek):
    def f(q):
        return [(_t(x["title"], 150), kok + ek + urllib.parse.quote(x["title"].replace(" ", "_")), _t(x.get("snippet"))) for x in (_al(kok + "/api.php?action=query&list=search&format=json&srlimit=5&srsearch=" + q).get("query") or {}).get("search") or []]
    return f


def _hf(q):
    return [(x["id"], "https://huggingface.co/" + x["id"], "%s indirme · %s" % (x.get("downloads"), x.get("pipeline_tag") or "")) for x in _al("https://huggingface.co/api/models?limit=6&sort=downloads&search=" + q)]


def _npm(q):
    return [(x["package"]["name"], "https://www.npmjs.com/package/" + x["package"]["name"], _t(x["package"].get("description"))) for x in _al("https://registry.npmjs.org/-/v1/search?size=5&text=" + q).get("objects") or []]


def _makale(q):
    return [(_t((x.get("title") or [""])[0], 150), "https://doi.org/" + x["DOI"], "%s · %s" % ((x.get("container-title") or [""])[0], ((x.get("issued") or {}).get("date-parts") or [[""]])[0][0])) for x in (_al("https://api.crossref.org/works?rows=5&select=DOI,title,container-title,issued&query=" + q).get("message") or {}).get("items") or []]


# ad → (ne zaman bakılır, doğrudan arama ya da None, resmî ana sayfalar)
KAYNAK = {
    "acik_kaynak": ("hazır açık kaynak proje, program, kütüphane var mı; başkaları nasıl yapmış", _github, []),
    "yazilim_soru": ("kod hatası, «nasıl yapılır» sorusu", _soru, ["https://developer.mozilla.org/", "https://docs.python.org/3/"]),
    "windows": ("Windows, sanallaştırma, PowerShell, Office, .NET", _microsoft, ["https://learn.microsoft.com/"]),
    "linux": ("Linux, sunucu, masaüstü ortamı, uzak masaüstü, ağ", _viki("https://wiki.archlinux.org", "/title/"), ["https://documentation.ubuntu.com/", "https://wiki.debian.org/"]),
    "android": ("Android uygulaması, izin, klavye, mikrofon, arka plan", None, ["https://developer.android.com/", "https://reactnative.dev/docs/", "https://f-droid.org/"]),
    "yapay_zeka": ("yapay zekâ modeli, ses tanıma, seslendirme, görüntü ve video üretme", _hf, ["https://huggingface.co/", "https://arxiv.org/"]),
    "web": ("internet sayfası, tarayıcı oyunu, JavaScript paketi", _npm, ["https://developer.mozilla.org/", "https://threejs.org/docs/"]),
    "elektronik": ("ESP32, Arduino, devre, sensör", None, ["https://docs.espressif.com/", "https://docs.arduino.cc/", "https://docs.kicad.org/"]),
    "bilim": ("bilimsel dayanak, makale", _makale, ["https://pubmed.ncbi.nlm.nih.gov/", "https://arxiv.org/"]),
    "resmi_tr": ("Türkiye'de kanun, vergi, istatistik, kur, sağlık", None, ["https://www.mevzuat.gov.tr/", "https://www.resmigazete.gov.tr/", "https://www.gib.gov.tr/", "https://www.tuik.gov.tr/", "https://www.tcmb.gov.tr/", "https://www.saglik.gov.tr/"]),
}


def kaynakta_ara(q, alanlar, adet=5):
    """Konunun kendi kaynağında arar. Döner: [(başlık, adres, özet, kaynak)]"""
    isler = [(a, KAYNAK[a][1]) for a in dict.fromkeys(alanlar) if a in KAYNAK and KAYNAK[a][1]]
    if not isler:
        return []

    def bir(x):
        try:
            return [(b, u, o, x[0]) for b, u, o in x[1](urllib.parse.quote(q))[:adet] if str(u).startswith("https://")]
        except Exception as h:      # noqa: BLE001 — biri açılmazsa ötekiler yeter
            log.info("%s: %s", x[0], str(h)[:120])
            return []
    with ThreadPoolExecutor(5) as e:
        return [y for l in e.map(bir, isler) for y in l]


SORGU = """Bir iş yapılacak. Başlamadan önce internette «bunu yapanlar nasıl yapıyor» diye bakılacak.
Önce kullanıcının sonunda ne görmek istediğini düşün; elindeki hazır araçları ya da aklına ilk gelen yolu değil. İşin en zor, en belirsiz yerini bul; sorgular onun için olsun.
Birbirinden FARKLI yaklaşımları getirecek 3-4 İngilizce sorgu yaz (3-7 kelime); en az biri «open source» hazır çözüm arasın.
ALANLAR (en çok 4 seç): %s
Yalnız JSON: {"zor_yer": "tek cümle", "sorgular": ["…"], "alanlar": ["…"]}"""
SAYFA = """Aşağıda arama sonuçları var. İşin nasıl yapılacağını en iyi gösterecek en çok 4 sayfayı seç: resmî belge ve çok kullanılan açık kaynak proje önce gelir; birbirinden farklı yaklaşımlar olsun. Yalnız JSON: {"no": [1, 5, 7]}"""
YOLLAR = """Bir işe hangi yoldan gidileceğine karar vereceksin. Aşağıda kullanıcının sonunda GÖRMEK İSTEDİĞİ, elindeki imkânlar ve internette bulunanlar var.
2-3 GERÇEKTEN FARKLI yol yaz. Her yol için dürüst ol: kullanıcı ekranda tam olarak ne görür, hangi maddeleri karşılar, hangilerini karşılamaz. Benzerini, taklidini, küçüğünü koyan yol o maddeyi karşılamaz.
Seçerken kolaylığa değil, «özü» maddelerin hepsini karşılamasına bak. Bulunanlarda dayanağı olmayan yolu yazma. OLMADIĞI GÖRÜLEN yollar yazılmışsa onları ve benzerlerini yazma.
Yalnız JSON: {"yollar": [{"ad": "kısa ad", "nasil": "iki üç cümle; hangi parçalar, nerede çalışır, telefona nasıl gelir", "gorunen": "kullanıcı ekranda ne görür", "karsilar": [1, 2], "karsilamaz": [3], "gerekli": "ne kurulacak / indirilecek", "kaynak": ["okunan ya da listedeki adres"]}], "secilen": 1, "neden": "tek cümle", "ilk_deneme": "işin özünün gerçekten olduğunu gösterecek en küçük GERÇEK deneme"}"""


def _j(model, s, u, gerek):
    from .gozcu import _j as sor
    return sor(model, s, u, gerek)


def gerekli(is_, maddeler, profil, niyet=None):
    from . import parca
    return bool(ayar.duzenek("yol_arama") and not is_.get("_sinav") and not is_.get("gelisim") and parca.buyuk(is_, maddeler, niyet, profil))


def bul(metin, model, bek=None, olmadi=(), soyle=lambda m: None, oku=None, dosya=None):
    """Döner: {"yollar", "secilen", "neden", "ilk_deneme", "aranan", "kaynaklar"} ya da None (bulunamadı → iş eskisi gibi sürer)."""
    from . import gozcu
    from .arastir import ilgili
    from .araclar import sayfa_metni
    bek = gozcu.beklenti(model, metin) if bek is None else bek
    s = _j(model, SORGU % "; ".join("%s = %s" % (a, k[0]) for a, k in KAYNAK.items()), "İŞ:\n%s%s" % (metin[:3500], ("\n\nDENENDİ, OLMADI:\n" + "\n".join("- " + x[:300] for x in olmadi)) if olmadi else ""), ("sorgular",))
    sorgular = [re.sub(r"\s+", " ", str(x)).strip()[:90] for x in s.get("sorgular") or [] if str(x).strip()][:4]
    if not sorgular:
        return None
    alanlar = [a for a in s.get("alanlar") or [] if a in KAYNAK][:4] or ["acik_kaynak"]
    if "acik_kaynak" not in alanlar:
        alanlar = ["acik_kaynak"] + alanlar[:3]
    soyle("🔭 Başlamadan bakıyorum, bunu nasıl yapıyorlar: " + " · ".join(sorgular))
    l, gor = [], set()
    for q in sorgular:
        try:
            g = arama.ara(q, 6)[0]
        except Exception:      # noqa: BLE001
            g = []
        for x in list(g) + kaynakta_ara(q, alanlar, 4):
            if x[1] not in gor:
                gor.add(x[1])
                l.append(x)
    if not l:
        return None
    l = l[:44]
    liste = "\n".join("%d. %s — %s [%s] %s" % (i, x[0], x[2][:200], x[3], x[1]) for i, x in enumerate(l, 1))
    no = []
    for n in _j(model, SAYFA, "İŞ:\n%s\n\nSONUÇLAR:\n%s" % (metin[:1500], liste), ("no",)).get("no") or []:
        if str(n).isdigit() and 1 <= int(n) <= len(l) and int(n) not in no:
            no.append(int(n))
    okunan = []

    def bir(n):
        try:
            return n, ilgili((oku or sayfa_metni)(l[n - 1][1]), " ".join(sorgular), 2600)
        except Exception:      # noqa: BLE001
            return n, ""
    with ThreadPoolExecutor(4) as e:
        okunan = [(n, y) for n, y in e.map(bir, no[:4]) if y]
    be = "\n".join("%d. %s%s (yerine geçmez: %s)" % (i, "[ÖZ] " if x["oz"] else "", x["gorecek"], x["sayilmaz"] or "—") for i, x in enumerate(bek, 1))
    u = "İŞ:\n%s\n\nKULLANICININ GÖRMEK İSTEDİĞİ:\n%s\n\nELİNDEKİ İMKÂNLAR:\n%s%s\n\nBULUNANLAR:\n%s\n\nOKUNAN SAYFALAR:\n%s" % (
        metin[:3000], be or "(çıkarılamadı)", IMKAN, ("\n\nOLMADIĞI GÖRÜLEN:\n" + "\n".join("- " + x[:300] for x in olmadi)) if olmadi else "", liste[:7000], "\n\n".join("[%s]\n%s" % (l[n - 1][1], y) for n, y in okunan) or "(açılamadı)")
    d = duzenle(_j(model, YOLLAR, u, ("yollar", "secilen")), bek, gor)
    if d:
        d.update(aranan=sorgular, kaynaklar=[l[n - 1][1] for n, _ in okunan], zor_yer=str(s.get("zor_yer") or "")[:300])
        y = d["yollar"][d["secilen"]]
        soyle("🧭 %d yol buldum, seçtiğim: %s. %s" % (len(d["yollar"]), y["ad"], d["neden"]))
        if dosya:
            try:
                dosya.write_text(yazi(d), encoding="utf-8")
            except OSError:
                pass
    return d


def duzenle(d, bek, gor):
    """Program denetimi: kaynağı görülenlerde olmayan yol elenir; seçilen yol özün hepsini karşılamıyorsa karşılayan bir yola geçilir; hiçbiri karşılamıyorsa None."""
    oz = {i for i, x in enumerate(bek or [], 1) if x["oz"]}
    y, esle = [], {}
    for i, x in enumerate((d or {}).get("yollar") or [], 1):
        if not isinstance(x, dict) or len(str(x.get("nasil") or "").split()) < 5:
            continue
        ka = [str(k) for k in x.get("kaynak") or [] if str(k).rstrip("/") in {g.rstrip("/") for g in gor}][:4]
        if not ka:
            continue
        sayi = lambda a: {int(k) for k in x.get(a) or [] if str(k).isdigit()}      # noqa: E731
        esle[i] = len(y)
        y.append({"ad": str(x.get("ad") or "")[:100], "nasil": str(x["nasil"])[:700], "gorunen": str(x.get("gorunen") or "")[:300], "tam": oz <= sayi("karsilar") - sayi("karsilamaz"), "eksik": sorted(oz - (sayi("karsilar") - sayi("karsilamaz"))), "gerekli": str(x.get("gerekli") or "")[:300], "kaynak": ka})
    if not y:
        return None
    s = esle.get(int(d["secilen"])) if str(d.get("secilen")).isdigit() else None
    if s is None or not y[s]["tam"]:
        s = next((i for i, x in enumerate(y) if x["tam"]), None)
    if s is None:      # 2.9.46 (iş 286): özün hepsini veren yol yoksa hiç yol verilmiyordu; artık en çok karşılayan, eksiği açıkça yazılarak verilir. Özün hiçbirini karşılamayan yol verilmez.
        i = min(range(len(y)), key=lambda k: len(y[k]["eksik"]))
        if oz and len(y[i]["eksik"]) >= len(oz):
            return None
        s = i
    return {"yollar": y, "secilen": s, "neden": str(d.get("neden") or "")[:300], "ilk_deneme": str(d.get("ilk_deneme") or "")[:400], "eksik": [bek[k - 1]["gorecek"] for k in y[s]["eksik"]]}


def istem(d):
    if not d:
        return ""
    y = d["yollar"][d["secilen"]]
    return ("\n\nBAŞLAMADAN ARAŞTIRDIN, ŞU YOLU SEÇTİN: %s\nNasıl: %s\nKullanıcı ekranda ne görecek: %s\nGerekli: %s\nKaynaklar (takılınca bilgin_web_oku ile aç): %s\nÖNCE ŞUNU GERÇEKTEN ÇALIŞTIR (olmadan görünüme, menüye geçme): %s\n"
            "%sSeçmediklerin: %s\nBu yol gerçekten tıkanırsa taklidine kayma; yeniden ara, olmuyorsa neyin eksik olduğunu yaz.") % (
        y["ad"], y["nasil"], y["gorunen"], y["gerekli"] or "—", " · ".join(y["kaynak"]), d["ilk_deneme"] or "işin özünü gösteren en küçük deneme", ("BU YOLUN DAHA VERMEDİĞİ, senin çözmen gereken: %s\n" % " · ".join(d["eksik"])) if d.get("eksik") else "", "; ".join(x["ad"] for i, x in enumerate(d["yollar"]) if i != d["secilen"]) or "—")


def yazi(d):
    s = ["# Başlamadan araştırdım", "", "En zor yer: " + (d.get("zor_yer") or "—"), "", "Aradıklarım: " + " · ".join(d.get("aranan") or []), "", "Okuduklarım:"] + ["- " + x for x in d.get("kaynaklar") or []]
    for i, y in enumerate(d["yollar"]):
        s += ["", "## %s%s" % (y["ad"], " (SEÇTİM)" if i == d["secilen"] else ""), "", y["nasil"], "", "- Ekranda: " + y["gorunen"], "- Gerekli: " + (y["gerekli"] or "—"), "- İstediğinizin özünü karşılar mı: " + ("evet" if y["tam"] else "hayır"), "- Kaynak: " + " · ".join(y["kaynak"])]
    return "\n".join(s + ["", "Neden seçtim: " + d["neden"], "", "Önce deneyeceğim: " + d["ilk_deneme"], ""])


def hata_ara(hatalar, model=None):
    """Takılınca: hata yazısı temizlenip aranır. Döner: ajanın okuyacağı kısa liste ya da ""."""
    h = max((re.sub(r"[A-Za-z]:\\[^\s'\"]+|https?://\S+|\b[0-9a-f]{8,}\b|«[^»]*»", " ", str(x)) for x in hatalar or [""]), key=len)
    q = " ".join(re.findall(r"[A-Za-z_][\w.:-]{2,}", h)[:12])[:120]
    if len(q.split()) < 2:
        return ""
    try:
        l = list(arama.ara(q, 4)[0])
    except Exception:      # noqa: BLE001
        l = []
    l = (kaynakta_ara(q, ["yazilim_soru"], 3) + l)[:6]
    return "\n\nBU HATAYI İNTERNETTE ARADIM, başkaları da yaşamış (açmak için bilgin_web_oku):\n" + "\n".join("- %s — %s %s" % (x[0], x[2][:160], x[1]) for x in l) if l else ""
