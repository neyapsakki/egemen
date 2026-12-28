"""2.5 — Görünmez yazı temizliği. Bir sayfaya, belgeye ya da e-postaya gözle görülmeyen harflerle komut saklanabiliyor («ASCII smuggling»); insan görmez, model okur.
Modele giden her yazıdan silinir: Unicode «Tag» harfleri (U+E0000–E007F), yön değiştirenler, sıfır genişlikliler, ek değişken seçiciler.
Emoji birleştiricisi (U+200D) ve emoji biçimi (U+FE0F) yalnız emojinin yanında kalır; bayrak emojileri bozulmaz. Aynı dosya Depo'da da vardır (sistem/depo/gizli.py)."""
import re

BAYRAK = re.compile("\U0001F3F4[\U000E0061-\U000E007A\U000E0030-\U000E0039]{2,6}\U000E007F")      # İngiltere, İskoçya… bayrakları
ETIKET = re.compile("[\U000E0000-\U000E007F]+")
SECICI = re.compile("[\U000E0100-\U000E01EF]+|[\uFE00-\uFE0D]+")
GORUNMEZ = re.compile("[\u200b\u2060-\u2064\u206a-\u206f\ufeff\u202a-\u202e\u2066-\u2069\u200e\u200f\u061c\u00ad\u180e]+")
BIRLESTIR = re.compile("(?<![\u00a9-\u3299\U0001F000-\U0001FAFF\ufe0f])[\u200c\u200d\ufe0e\ufe0f]+|[\u200c\u200d]+(?![\u2190-\u2bff\U0001F000-\U0001FAFF])")
HEPSI = re.compile("[\u00ad\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff\U000E0000-\U000E01EF]")


def temizle(s):
    """(temiz yazı, bulunan gizli yazı). Gizli yazı: «Tag» harfleriyle saklanmış metin (3 harf ve üstü) — yoksa ''."""
    if not isinstance(s, str) or not HEPSI.search(s):
        return s, ""
    kor = []

    def sakla(m):
        kor.append(m[0])
        return "\ue000%d\ue001" % (len(kor) - 1)
    s = BAYRAK.sub(sakla, s)
    g = "".join("".join(chr(ord(c) - 0xE0000) for c in m if 0xE0020 <= ord(c) <= 0xE007E) for m in ETIKET.findall(s))
    for r in (ETIKET, SECICI, GORUNMEZ, BIRLESTIR):
        s = r.sub("", s)
    return re.sub("\ue000(\\d+)\ue001", lambda m: kor[int(m[1])] if int(m[1]) < len(kor) else m[0], s), g if len(g) >= 3 else ""


_SIR = (re.compile(r"(?i)((?:\b|_)(?:pin|şifre|sifre|parola|onay kodu|doğrulama kodu|dogrulama kodu)\w*(?:\W+\w{1,12}){0,2}?\W{0,4})(\d{3,12})\b"), re.compile(r"(?i)\b(\d{3,12})(?=\W{0,3}(?:pin|şifre|sifre|parola)\w*)"))


def sir_ort(m):
    """25.12.2026: «dün ne yaptık» cevabında, eski bir sözün içindeki PIN ekrana yazıldı. İş adı listelenirken şifre / PIN rakamları örtülür."""
    m = str(m or "")
    return _SIR[1].sub("••••", _SIR[0].sub(lambda x: x[1] + "••••", m))


def govde(j):
    """OpenAI gövdesindeki bütün mesajları (araç çıktıları dâhil) yerinde temizler. Döner: bulunan gizli yazılar."""
    l = []

    def t(v):
        y, g = temizle(v)
        if g:
            l.append(g)
        return y
    for m in (j.get("messages") or []) if isinstance(j, dict) else []:
        if not isinstance(m, dict):
            continue
        c = m.get("content")
        if isinstance(c, str):
            m["content"] = t(c)
        elif isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and isinstance(x.get("text"), str):
                    x["text"] = t(x["text"])
    return l
