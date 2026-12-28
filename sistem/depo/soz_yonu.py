"""2.6.6 — Sözün yönü: iş sürerken (ya da az önce bittiyse) söylenen söz nereye ait?

İşletme sahibi 25.12.2026: «Ben nasıl seninle konuşarak işlem yapıyorsam onda da konuşarak işlem yapmak istiyorum. Olay bu.»
  durum    «başladın mı», «ne yapıyorsun», «bitti mi»  → kayıttan cevap verilir; süren işe hiçbir şey karışmaz, yapay zekâ uyduramaz.
  duzelt   «yok öyle değil», «ben onu demedim»         → iş durur, ilk söz + sonradan söylenen TEK PARÇA olarak yeniden verilir (parça parça verilen bilgi modeli yoldan çıkarıyor: arXiv 2505.06120).
  ekle     «altında toplamı da olsun»                  → aynı yol.
  sor      «bir de şunu yaz»                           → belli değil: tek kısa soru. Yeni işi düzeltme sanmak süren işi bozar, tersi yalnız geciktirir; o yüzden emin değilse dokunulmaz.
«dur / devam et» farkinda.py'dedir. Model kullanılmaz; kural dardır, tutmayan söz eskisi gibi yoluna gider."""
import re

_DURUM = re.compile(r"\b(?:ne yapiyo(?:r)?sun|ne yapiyo(?:r)?sunuz|nerede kaldin|nerde kaldin|basladin mi|baslamadin mi|bir seyler? yapiyor musun|bi sey yapiyor musun|ne asamada\w*|ne durumda\w*|ne kadar kaldi|ne zaman biter|"
                    r"hala (?:calisiyor|yapiyor|ugrasiyor) musun|calisiyor musun|bos mu duruyorsun|bosa mi (?:ugrasiyorsun|zaman harciyorsun|calisiyorsun)|bitmedi mi|bitirdin mi|bitirmedin mi)\b")
_DURUM_KISA = re.compile(r"^(?:e |ee |peki |ne oldu |hadi |tamam )*(?:bitti mi|hazir mi|oldu mu|ne oldu|bitiyor mu|yaptin mi|ne haber isten|is ne oldu|is bitti mi)(?: (?:is|isim|o is|artik|simdi|kardesim|ya|kanka|hocam))*$")
_DUZELT_BAS = re.compile(r"^(?:ya |e |ee |kardesim |yahu |of |iyi de |tamam da |ama )*(?:yok|hayir|olmadi|olmamis|yanlis|oyle degil|boyle degil|onu demiyorum|onu demedim|ben onu demedim|ben onu mu dedim|ben oyle demedim|begenmedim)\b")
_DUZELT_IC = re.compile(r"\b(?:oyle demedim|onu demedim|onu demiyorum|onu mu dedim|yanlis anla(?:din|mis\w*)|oyle degil|yanlis yap(?:tin|mis\w*)|olmamis bu|bu olmamis|bu olmadi|olmadi bu)\b")
_EKLE = re.compile(r"\b(?:olsun|olmasin|bulunsun|gorunsun|gorunmesin|yazsin|yazmasin)\b|\b(?:ona|buna|icine|altina|ustune|yanina|sonuna|basina|ayni ise|su anki ise|o ise)\b.{0,60}\b(?:ekle|koy|yaz|ilave)\w*")
_BASKA = re.compile(r"^(?:ya |tamam |ha |bak )*(?:bir de|bi de|bide|ayrica|sunu da|bunu da|aklima geldi|hem de)\b")
_EMIR = re.compile(r"\b(?:yap|yaz|hazirla|olustur|ciz|bul|arastir|ekle|koy|gonder|cikar|hesapla|ac|kapat|indir)(?:ar misin|iver|sana|sene|in)?\b")


def yon(t, surer, biten):
    """t: harfsiz (duz) söz. surer / biten: bu konuşmada süren ya da az önce bitmiş bir iş var mı. Döner: durum | duzelt | ekle | sor | None"""
    t = re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t or "")).strip()
    n = len(t.split())
    if not n:
        return None
    if _DUZELT_BAS.search(t) or (_DUZELT_IC.search(t) and n <= 60):
        # yalnız «yok» / «hayır teşekkürler»: düzeltme değil
        return "duzelt" if (surer or biten) and n >= 2 and not re.search(r"^(?:yok|hayir)(?: (?:sag ?ol\w*|tesekkur\w*|gerek yok|istemiyorum|tamam|canim|bir sey))+$", t) else None
    if n <= 45 and (_DURUM.search(t) or _DURUM_KISA.search(t)):
        return "durum"
    if not surer:
        return "ekle" if biten and _BASKA.search(t) and _EKLE.search(t) else None
    if _EKLE.search(t) and n <= 40 and not re.search(r"\b(?:hatirlat|not al|nota)\w*\b", t):
        return "ekle" if _BASKA.search(t) or not _EMIR.search(re.sub(r"\b(?:ekle|koy|yaz)\w*", "", t)) else "sor"
    if _BASKA.search(t) and _EMIR.search(t):
        return "sor"
    return None


def cevap_yonu(t):
    """«Aynı işe mi ekleyeyim, ayrı iş mi?» sorusunun cevabı. Döner: ekle | yeni | None"""
    t = re.sub(r"[^\w\s]", " ", t or "")
    if re.search(r"\b(?:ayri|yeni|baska|sonra|hayir|ayrica)\b", t):
        return "yeni"
    if re.search(r"\b(?:ekle\w*|ayni\w*|ona|buna|su anki\w*|evet|icine|birlikte|onunla)\b", t):
        return "ekle"
    return None


def birlestir(eski, soz, iid, bitti):
    """İlk söz + sonradan söylenenler, tek parça. Yarım ya da bitmiş dosyalar elden geçirilsin diye yeri de yazılır."""
    eski = re.sub(r"\n\n\((?:Yaptıkların|Yarım kalanlar) [^\n]*\)$", "", str(eski or "").rstrip())
    return "%s\n\nSonradan söylediğim: %s\n\n(%s isler\\%d klasöründe; varsa oradan al, baştan yapma.)" % (eski, soz, "Yaptıkların" if bitti else "Yarım kalanlar", iid)
