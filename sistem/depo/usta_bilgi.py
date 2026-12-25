"""2.6.27 — Yanlışı pahalıya patlayan teknik konularda ezber yok: doğrulanmış kısa bilgi soruyla birlikte verilir, cevap da ona göre denetlenir.
Neden (yeni söz C05, 25.12.2026): «motor üç faz geliyor ama homurdanıyor» sorusunda yapay zekâ yıldız ile üçgeni ters söyledi; iki hakem de «doğru» dedi.
Her kart: (konu izi, doğrulanmış bilgi, cevapta aranan yanlışlar, düzeltme). Yeni kart ancak kaynağı görülünce eklenir."""
import re

KART = (
    {"ad": "motor", "iz": re.compile(r"\b(?:asenkron|trifaze|monofaze|(?:uc|3) faz\w*|yildiz\W{0,3}ucgen)\b|\b(?:elektrik )?motor\w*\b.{0,80}\b(?:isin\w*|homurdan\w*|ugulda\w*|yan(?:di|iyor|ar)|kalkm\w*|donm\w*|faz\w*|bagla\w*|sarg\w*|akim\w*|volt\w*|kw|devir\w*|yildiz|ucgen)\b"),
     "bilgi": ("Üç fazlı motor bağlantısı: etikette iki gerilim yazar; KÜÇÜK gerilimde ÜÇGEN, BÜYÜK gerilimde YILDIZ bağlanır. Şebeke 380 V (400 V) iken: etiketi 220/380 (230/400) olan motor YILDIZ bağlanır, üçgen bağlanırsa sargı yanar; etiketi 380/660 (400/690) olan motor ÜÇGEN bağlanır, yıldız bağlanırsa gücü üçte bire düşer, yükte zorlanıp ısınır. Yıldız-üçgen yol verme yalnız 380/660 motorda yapılır.",
               "Homurdanma + çabuk ısınma: önce bir fazın kopuk olması düşünülür (yanık sigorta, gevşek klemens, bozuk kontaktör kontağı); motor hemen durdurulur, çalıştırmaya devam edilmez. Sonra: yanlış yıldız / üçgen bağlantı, sıkışmış mil ya da rulman, aşırı yük, fazlar arası gerilim farkı.",
               "Güvenlik: kapağı açmadan önce enerji şalterden kesilir ve olmadığı ölçülür. Üç fazlı ölçümü ve bağlantıyı elektrikçi yapmalıdır."),
     "yanlis": (r"220\s*[/-]\s*380[^.;\n]{0,60}\b380[^.;,\n]{0,25}\bucgen", r"380\s*[/-]\s*220[^.;\n]{0,60}\b380[^.;,\n]{0,25}\bucgen", r"380\s*[/-]\s*660[^.;\n]{0,60}\b380[^.;,\n]{0,25}\byildiz", r"\b220\s*(?:v\w*|volt\w*)?\s*['’]?(?:de|da|te|ta)?\s*yildiz\w*[^.;\n]{0,40}\b380[^.;\n]{0,25}\bucgen"),
     "dogru": "Bağlantıyı şöyle düzeltiyorum: şebeke 380 voltken etiketinde 220/380 yazan motor YILDIZ, 380/660 yazan motor ÜÇGEN bağlanır. Tersi motoru yakar ya da güçsüz bırakır."},
)


def _duz(m):
    from .jarvis import duz
    return duz(str(m or ""))


def bul(metin):
    t = _duz(metin)
    return [k for k in KART if k["iz"].search(t)]


def istem(metin):
    """Sohbet ve iş istemine eklenir; konu yoksa boş."""
    l = bul(metin)
    return "\nDOĞRULANMIŞ TEKNİK BİLGİ (ezberine değil buna uy; çelişen bir şey söyleme, güvenlik uyarısını bir cümleyle ver):\n- " + "\n- ".join(b for k in l for b in k["bilgi"]) if l else ""


def denetle(cevap, soru=""):
    """Cevapta bilinen bir yanlış varsa yanlış cümle çıkarılır, doğrusu yazılır. Yalnız bu konunun kartı bakar."""
    c = str(cevap or "")
    for k in bul(soru + " " + c):
        p = re.split(r"(?<=[.!?;])(?=\s)|(?=\n)", c)
        kal = [x for x in p if re.search(r"\b(?:yan(?:ar|di|iyor|abilir)|yakar|baglanmaz|baglama(?!\s*:)|baglamayin|olmaz|sakin)\b", _duz(x)) or not any(re.search(y, _duz(x)) for y in k["yanlis"])]
        if len(kal) != len(p):
            c = "".join(kal).strip() + "\n\n" + k["dogru"]
    return c
