"""2.6.13 — Yanılgı defteri: sohbet ederken öğrenme.

İşletme sahibi 25.12.2026: «Yaptığı işi düzeltince öğrenmek değil sadece. Sohbet ederken de öğrensin. Hatalarını bilsin.» · «Öğrendiyse silsin, tekrar sohbetten sor, gerçekten öğrenip öğrenmediğini teyit et.» · «Ezbere gitmesin.»
Önceden «yok, öyle demedim» sözü yalnız sınav için saklanıyordu; sonraki sohbette kimse bakmıyordu.
  1. Kullanıcı düzeltince cevap üç şeyi söyler: ne anlamıştım, nerede yanıldım, şimdi ne anladım.
  2. Program bunu deftere yazar. Doğrusu, modelin özeti çıkmazsa kullanıcının KENDİ sözüdür.
  3. Benzer söz gelince (aynı sözler ya da yanlış anlaşılan sözün kendisi) en çok iki kayıt hatırlatılır; seçimi program yapar.
  4. Bilgisayardaki parça aynı sözü temiz sohbette yeniden sorar (yanilgi_teyit.py): öğrendi · ezberledi · öğrenemedi. Teyit edilmeyen «öğrendim» diye gösterilmez.
Şifre gibi uzun sayılar saklanmaz; en çok 120 kayıt; bilgisayardan dışarı çıkmaz; onay ve silme kurallarını değiştiremez."""
import json
import re
import time

from . import soz_havuzu as SH, vt
from .soz_yonu import _DUZELT_BAS, _DUZELT_IC

AD, EN_COK = "egemen_yanilgi", 120
_YINE = re.compile(r"\bdedim\b.{0,60}\byine\b|\byine\b.{0,60}\b(?:yazmissin|yapmissin|soylemissin|vermissin|anlatmissin)\b|\bonu sormuyorum\b|\bben (?:sana )?\w+ (?:\w+ )?sordum\b|\byanlis (?:soyledin|cevap|bilgi)\b")
_HATIRLA = re.compile(r"\b(?:hangi |ne |ne gibi )?(?:hata(?:lar)?(?:in|ini|larin|larini)?|yanlis(?:lar)?(?:in|ini|larin|larini)?)\b.{0,30}\b(?:neler|ne|say|soyle|goster|listele|yaptin|biliyor musun)\b|\b(?:neler(?:i)?|ne) (?:ogrendin|yanlis anladin)\b|\bnerede yaniliyorsun\b")
_KENDINE = re.compile(r"\b(?:sen )?(?:bundan |bu isten |benden |sozumden )?(?:ne anladin|ne anlamistin|ne yaptin|nerede yanildin|nerde yanildin|nerede hata yaptin|nerde hata yaptin|neyi yanlis (?:yaptin|anladin)|hatan(?:i)? (?:ne|soyle|bul))\b")
_DUR = set("bir bana beni ben sen sana bunu sunu onu icin gibi cok daha hem ile ama yani iste falan filan simdi tamam evet hayir yok var olsun lutfen acaba degil kadar sonra once nasil neden niye".split())


def _duz(m):
    from .jarvis import duz
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", duz(str(m or "")))).strip()


def _kok(m):
    return {w[:5] for w in _duz(m).split() if len(w) >= 3 and w not in _DUR}


def duzeltme_mi(t):
    """t: harfsiz söz. Kullanıcı önceki cevabın yanlış anlaşıldığını mı söylüyor?"""
    t = re.sub(r"\s+", " ", t or "").strip()
    return len(t.split()) >= 2 and bool(SH._ANLAMA.search(t) or _YINE.search(t) or (_DUZELT_BAS.search(t) and _DUZELT_IC.search(t)))


def liste():
    with vt.ana():
        l = vt.ayar_oku(AD)
    return [x for x in l if isinstance(x, dict) and x.get("soz") and x.get("dogrusu")] if isinstance(l, list) else []


def _yaz(l):
    with vt.ana():
        with vt.Islem() as i:
            vt.ayar_yaz(i, AD, l[-EN_COK:])


def baglam(metin, gecmis):
    """gecmis: [{role, content}] eskiden yeniye, içinde metin olabilir. Döner: {soz, cevap, duzeltme} ya da None. Üst üste düzeltmede İLK söz bulunur, düzeltmeler birleşir."""
    if not duzeltme_mi(_duz(metin)):
        return None
    g = list(gecmis or [])
    while g and (g[-1]["role"] != "assistant"):
        g.pop()
    if not g:
        return None
    cevap, duz_ = g.pop()["content"], [metin]
    while g:
        x = g.pop()
        if x["role"] != "user":
            continue
        if duzeltme_mi(_duz(x["content"])):
            duz_.insert(0, x["content"])
            continue
        if len(str(x["content"]).split()) < 2:
            return None
        return {"soz": SH._ort(x["content"])[:1500], "cevap": SH._ort(cevap)[:700], "duzeltme": SH._ort(" / ".join(duz_))[:900]}
    return None


ISTEM = """
KULLANICI ÖNCEKİ CEVABININ YANLIŞ OLDUĞUNU SÖYLÜYOR.
Söylediği: «%s»
Senin cevabın: «%s»
Düzeltmesi: «%s»
Şimdi sırayla, kısa ve sade yaz: 1) Ne anlamıştın ve nerede yanıldın (tek cümle, savunma yok). 2) Şimdi ne anladığın (tek cümle). 3) Doğru cevap.
Düzeltmesinden ne istediği hâlâ belli değilse uydurma: ne anladığını söyle ve tek kısa soru sor.
En sona, ayrı satıra yalnız program için şunu yaz: DERS: {"anladigim": "yanlış anladığın", "dogrusu": "bu sözle aslında istenen; başka günde de işe yarayacak biçimde", "neden": "hangi sözü neden yanlış anladın", "iz": "ilk sözünde yanlış anladığın yer, AYNEN; yoksa boş"}
Ne istediği belli değilse DERS satırını yazma."""


def istem_duzelt(b):
    return ISTEM % (b["soz"][:800], b["cevap"][:500], b["duzeltme"][:700])


def ayikla(c):
    """Cevaptaki program satırı kullanıcıya gösterilmez. Döner: (cevap, ders ya da None)"""
    c = str(c or "")
    m = re.search(r"(?:^|\n)[\s*`>-]*DERS\s*[:：]", c)
    if not m:
        return c, None
    k, d = c[m.end():], None
    a, z = k.find("{"), k.rfind("}")
    if 0 <= a < z:
        try:
            d = json.loads(k[a:z + 1])
        except ValueError:
            d = None
    return c[:m.start()].rstrip(" \n`*-"), d if isinstance(d, dict) else None


def kaydet(b, d=None, tur="sohbet", anladigim=""):
    """b: baglam(). d: modelin yazdığı ders. Döner: kayıt ya da None (ne istendiği belli değilse yazılmaz)."""
    d = d or {}
    t = lambda a, n: SH._ort(d.get(a) if isinstance(d.get(a), str) else "")[:n]      # noqa: E731
    dogrusu = t("dogrusu", 400)
    if len(dogrusu.split()) < 3:      # özet yoksa kendi sözü; yalnız «yanlış anladın» dediyse doğrusu daha bilinmiyor
        kalan = [w for w in _duz(b["duzeltme"]).split() if w not in _DUR and not re.match(r"(?:yanlis|anla|oyle|demedim|demiyorum|onu|kardes|ya$)", w)]
        if len(kalan) < 3:
            return None
        dogrusu = b["duzeltme"][:400]
    iz = t("iz", 80).strip(" «»\"'.")
    if not iz or _duz(iz) not in _duz(b["soz"]) or len(_duz(iz)) < 6 or (len(iz.split()) == 1 and _duz(iz) in _DUR) or len(iz.split()) > 8:
        iz = ""
    l = liste()
    e = next((x for x in l if _duz(x["soz"]) == _duz(b["soz"])), None)
    k = {"no": e["no"] if e else max([x.get("no", 0) for x in l] or [0]) + 1, "soz": b["soz"], "anladigim": t("anladigim", 300) or SH._ort(anladigim)[:300] or b["cevap"][:200], "dogrusu": dogrusu, "neden": t("neden", 200),
         "iz": iz, "duzeltme": b["duzeltme"], "tur": tur, "kez": (e.get("kez", 1) + 1) if e else 1, "durum": "yeni", "teyit": [], "t": time.strftime("%d.%m.%Y %H:%M"), "ts": round(time.time())}
    _yaz([x for x in l if x is not e] + [k])
    return k


def uyan(metin, n=2, l=None):
    """Bu söze benzeyen kayıtlar. Benzerlik: ortak kelime kökleri ya da yanlış anlaşılan sözün AYNEN geçmesi. Benzemeyen işe hiçbir şey eklenmez."""
    m, a, p = " %s " % _duz(metin), _kok(metin), []
    for x in liste() if l is None else l:
        b = _kok(x["soz"])
        o = len(a & b)
        s = 0
        if a and b and o >= 2 and o / min(len(a), len(b)) >= .6 and o / max(len(a), len(b)) >= .34:
            s = 1 + o / max(len(a), len(b))
        elif x.get("iz") and " %s " % _duz(x["iz"]) in m:
            s = .8
        if s:
            p.append((s, x.get("ts", 0), x))
    p.sort(key=lambda y: (-y[0], -y[1]))
    return [x for _, _, x in p[:n]]


def istem(metin):
    u = uyan(metin)
    if not u:
        return ""
    return "\nDAHA ÖNCE BUNA BENZER SÖZÜ YANLIŞ ANLADIN (aynı yanlışı yapma; ezberden cevap verme, şimdiki söze gerçekten uyuyorsa mantığını kullan, uymuyorsa yok say; bundan söz etme):\n" + \
        "\n".join("- Söz: «%s» · Yanlış anladığın: %s · Doğrusu: %s" % (x["soz"][:300], x["anladigim"][:200], x["dogrusu"][:300]) for x in u)


_DE = {"yeni": "daha teyit edilmedi", "ogrendi": "öğrendim, teyit edildi", "ezberledi": "yalnız aynı sözde doğru, başka sözle olmadı", "ogrenemedi": "hâlâ yanlış anlıyorum"}


def cevapla(t):
    """«Hataların neler, ne öğrendin?» — defterden, olduğu gibi. t: harfsiz söz."""
    t = re.sub(r"[^\w\s]", " ", t or "").strip()
    if not _HATIRLA.search(t) or len(t.split()) > 12 or re.search(r"\b(?:dosya\w*|kod\w*|sayfa\w*|notlar\w*|tablo\w*)\b", t):
        return None
    l = liste()
    if not l:
        return "Defterimde kayıtlı bir yanlış anlamam yok. Yanlış anladığımda «yok, öyle demedim» deyin; yazarım ve sonra kendimi yeniden denerim."
    say = {d: sum(x["durum"] == d for x in l) for d in _DE}
    return "%d sözünüzü yanlış anlamıştım. Teyit edilen: %d, daha teyit edilmeyen: %d, hâlâ yanlış: %d.\n\nSon olanlar:\n%s" % (
        len(l), say["ogrendi"], say["yeni"], say["ezberledi"] + say["ogrenemedi"],
        "\n".join("%d. «%s»\n   Ne anlamıştım: %s\n   Doğrusu: %s\n   Durum: %s" % (i, x["soz"][:140], x["anladigim"][:140], x["dogrusu"][:200], _DE[x["durum"]]) for i, x in enumerate(reversed(l[-5:]), 1)))


def kendine_mi(t):
    """«Sen bundan ne anladın, ne yaptın, nerede yanıldın?» — bu konuşmadaki son işin kaydına bakılarak cevaplanır."""
    t = re.sub(r"[^\w\s]", " ", t or "")
    return len(t.split()) <= 30 and bool(_KENDINE.search(t))


def is_kaydi(l):
    """Konuşmadaki son iki işin gerçek kaydı: söz, ne anladığı, ne yaptığı, kontrolde ne kaldığı. Yapay zekâ yaptığını uyduramasın."""
    k = []
    for x in reversed(l):
        try:
            m = x.get("motor") or "{}"
            n = ((json.loads(m) if isinstance(m, str) else m) or {}).get("niyet") or {}
        except ValueError:
            n = {}
        s = str(x.get("sonuc") or "").split("⚠", 1)
        k.append("- Söylediği: «%s»\n- O zaman anladığın: %s\n- Verdiğin sonuç: «%s»\n- Kontrolde kalanlar: %s" % (str(x.get("metin") or "")[:1200], str(n.get("istenen") or "kayıt yok")[:600], s[0].strip()[:900], (s[1] if len(s) > 1 else "yok")[:1800]))
    return ("\nBU KONUŞMADAKİ SON İŞİNİN KAYDI (kesin bilgi; ne anladığını, ne yaptığını, nerede yanıldığını YALNIZ buradan söyle. Savunma yapma, «sorunsuz» deme; denemediğini «denemedim» diye söyle. Hatanın nedenini bilmiyorsan «bilmiyorum» de):\n"
            "%s\nSırayla kısa yaz: ne anlamıştım · ne yaptım · nerede yanıldım ya da eksik bıraktım · baştan yapsam neyi farklı yaparım.") % "\n\n".join(k)


def teyit_yaz(no, sonuc, cevap=""):
    """Bilgisayardaki parça yazar. sonuc: ogrendi | ezberledi | ogrenemedi"""
    if sonuc not in ("ogrendi", "ezberledi", "ogrenemedi"):
        return False
    l = liste()
    for x in l:
        if x["no"] == int(no):
            x["durum"] = sonuc
            x["teyit"] = (x.get("teyit") or [])[-4:] + [{"sonuc": sonuc, "cevap": str(cevap or "")[:500], "t": time.strftime("%d.%m.%Y %H:%M")}]
            _yaz(l)
            return True
    return False


def unut(no):
    l = liste()
    _yaz([x for x in l if x["no"] != int(no)])
    return len(l) - len(liste())
