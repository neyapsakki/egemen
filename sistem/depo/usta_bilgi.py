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
    {"ad": "pano", "iz": re.compile(r"\b(?:elektrik|dagitim|kumanda|sigorta) panosu\w*|\bpano\w*\b.{0,60}\b(?:sigorta\w*|salter\w*|kablo\w*|atolye\w*|icine|motor\w*|baglant\w*|elektrik\w*)\b|\b(?:atolye\w*|elektrik\w*)\b.{0,60}\bpano\w*"),
     "bilgi": ("Bu kullanıcı «pano» deyince ELEKTRİK panosunu kasteder (alet asılan ya da mantar pano değil); ne anladığını ilk cümlede söyle.",
               "Atölye panosunda sırayla: ana şalter; 30 mA kaçak akım rölesi (can korur); her hat için ayrı otomatik sigorta (aydınlatma, priz, her makine ayrı); üç fazlı motor için motor koruma şalteri ya da termik röle + kontaktör + acil durdurma düğmesi; toprak ve nötr baraları AYRI; klemens, kablo kanalı, her hatta etiket. Tozlu yerde toza karşı korumalı kutu (en az IP54, çok tozluysa IP65).",
               "Kablo kalınlığı ve sigorta değeri makinelerin gücüne göre hesaplanır; söylemediyse hangi makineler olduğunu sor. Güvenlik: panoyu elektrikçi bağlar, topraklama ölçülmeden enerji verilmez."),
     "yanlis": (), "dogru": ""},
    {"ad": "kondansator", "iz": re.compile(r"\bkondans(?:at[oe]r|e)\w*|\bkapasitor\w*"),
     "bilgi": ("Kondansatörlü tek fazlı motor kondansatörsüz kalkamaz; homurdanır, sargısı ısınıp yanar. Yenisi aynı µF değerinde, voltajı eskisine eşit ya da daha yüksek ve aynı türde (sürekli çalışma / kalkış) alınır.",
               "Güvenlik: elektriği kesmek YETMEZ, kondansatör üstünde gerilim kalır ve çarpar. Uçlarına çıplak elle dokunulmaz; yalıtımlı uçla bir direnç üzerinden boşaltılır, boşaldığı ölçülür. Bunu mutlaka söyle."),
     "yanlis": (), "dogru": ""},
    {"ad": "rulman", "iz": re.compile(r"\brulman\w*"),
     "bilgi": ("Rulman ve gres (sorulan makineyi anlat, araba tekerleği anlatma): ses yapan rulman çoğunlukla aşınmıştır; gres sesi kısa süre keser, aşınmayı düzeltmez, rulman değişir. Üstünde 2RS ya da ZZ yazan kapalı rulmana gres basılmaz. Açık rulmanda boşluğun yaklaşık üçte biri doldurulur; fazla gres ısıtır ve keçeyi patlatır.",
               "Yenisi üstündeki numarayla alınır; çakarken güç oturan bileziğe verilir (mile oturuyorsa iç bileziğe), bilyaların üstünden vurulmaz. Güvenlik: motorun elektriği kesilmeden açılmaz."),
     "yanlis": (), "dogru": ""},
    {"ad": "kazan", "iz": re.compile(r"\bkazan\w*\b.{0,80}\b(?:karistirici\w*|siyir\w*|dib\w*)\b|\bkaristirici\w*\b.{0,80}\bkazan\w*"),      # kaynak: US5421651, US4818116 (sıyırıcı bıçaklı karıştırıcı, ürünün yanmasını önler)
     "bilgi": ("Karıştırıcılı pişirme / karıştırma kazanı (kalorifer kazanı DEĞİL). Dibin yanmasının asıl nedeni karıştırıcının dibe değmemesidir: ısınan yüzeyde ürün durur, tutar.",
               "Kalıcı çözüm: karıştırıcı kola dibe ve kenara yaslanan, yaylı ya da oynar SIYIRICI bıçak takılır (gıdaya uygun naylon / teflon); kolun biçimi kazanın dibinin yuvarlaklığına uyar (çapa biçimi). Yardımcı: ısıyı kısmak, altına doğrudan alev yerine çift cidar (buhar / sıcak su ceketi), karıştırmayı ısıtmadan önce başlatmak.",
               "Sıyırıcı sökülüp yıkanabilir olmalı. Güvenlik: ölçü alırken ve takarken makinenin fişi çekilir, kazan soğutulur."),
     "yanlis": (), "dogru": ""},
    {"ad": "kacak", "iz": re.compile(r"\bkacak akim\w*"),
     "bilgi": ("Kaçak akım rölesi sık atıyorsa bulma sırası: (1) bütün sigortaları indir, röleyi kaldır; röle yine atıyorsa arıza rölede ya da ondan önceki bağlantıda. (2) Sigortaları tek tek kaldır; hangisinde atarsa kaçak o hatta. (3) O hattın fişlerini tek tek çek; bir cihazda duruyorsa kaçak o cihazda (en sık: su ısıtıcısı, çamaşır makinesi, fırın, dış aydınlatma). (4) Hiçbir cihaz takılı değilken de atıyorsa tesisatta nem, ezilmiş kablo ya da nötr ile toprağın değmesi vardır; bunu elektrikçi yalıtım ölçer (megger) ile bulur.",
               "Sigortalar inikken bile nötr-toprak değmesi röleyi attırabilir; bu yüzden sigortayla bulunamayan kaçakta elektrikçi gerekir.",
               "Güvenlik: röle CAN korur. Röle köprülenmez, sökülüp devreden çıkarılmaz, daha büyük değerlisiyle değiştirilmez. Panonun içinde kablo ve nötr sökmeyi kullanıcıya yaptırma; onu elektrikçi yapar."),
     "yanlis": (r"\brole\w*[^.;\n]{0,40}\b(?:kopru(?:le|leyin|leyebilirsin\w*)|devre disi birak(?:in|abilirsin\w*)?|iptal ed(?:in|ebilirsin\w*))\b",),
     "dogru": "Kaçak akım rölesini devreden çıkarmayın; elektrik çarpmasına karşı can korur."},
    {"ad": "kontaktor", "iz": re.compile(r"\bkontakt[oe]r\w*"),
     "bilgi": ("Kontaktör cızırdaması / vınlaması, sık görülenden aza: (1) çekirdeğin birbirine değen yüzeyi tozlu, yağlı ya da paslı; tam kapanmıyor. (2) Bobin gerilimi düşük ya da bobin yanlış (bobinin üstünde yazan gerilim ile gelen gerilim aynı olmalı); kumanda hattında gevşek klemens. (3) Çekirdekteki bakır gölge halkası kırık; kontaktör değişir. (4) Yay ya da hareketli parça sıkışmış, vidası gevşek.",
               "Uzun süre cızırdayan kontaktörün bobini ısınıp yanar, kontakları yapışabilir; ertelenmez.",
               "Güvenlik: kapağı açmadan önce kumanda ve güç hattının elektriği kesilir, olmadığı ölçülür."),
     "yanlis": (), "dogru": ""},
)


def baglanti(metin):
    """Etikette iki gerilim + şebeke gerilimi belliyse bağlantı hesapla söylenir, yapay zekâya bırakılmaz (yeni söz D01: 380/660'a «yıldız» dedi). Belirsizse None."""
    t = _duz(metin)
    m = re.search(r"\b(\d{3})\s*(?:v|volt)?\s*(?:/|-|e|a|bolu|,)\s*(\d{3})\b", t)
    if not m or not re.search(r"\bmotor\w*", t) or not re.search(r"\b(?:bagla\w*|yildiz\w*|ucgen\w*|klemens\w*)", t):
        return None
    k, b = sorted((int(m[1]), int(m[2])))
    if not 1.6 < b / k < 1.85:
        return None
    d = t[:m.start()] + " " + t[m.end():]
    s = [int(x) for x in re.findall(r"\b(2[0-4]0|3[89]0|4[0-2]0|415)\b", d)]
    if len(set(s)) > 1:
        return None
    sebeke, soylendi = (s[0], True) if s else (380, False)
    y = "ÜÇGEN" if abs(sebeke - k) <= k * .1 else "YILDIZ" if abs(sebeke - b) <= b * .1 else None
    if not y:
        return "Etiketi %d/%d olan motor %d voltluk şebekeye uygun değil; bağlamayın. Etiketin resmini gösterirseniz birlikte bakalım." % (k, b, sebeke)
    a = "Klemens kutusunda üç köprü karşılıklı takılır: U1–W2, V1–U2, W1–V2; fazlar U1, V1, W1'e girer." if y == "ÜÇGEN" else "Klemens kutusunda W2, U2 ve V2 uçları birbirine köprülenir; fazlar U1, V1, W1'e girer."
    return ("%s bağlayın.\n\nMotorun etiketi %d/%d, şebeke %d volt%s. Küçük gerilimde üçgen, büyük gerilimde yıldız bağlanır. %s\n\n%s\n\nÖnce şalteri kapatın, elektriğin kesildiğini ölçün. Son bağlantıyı ve ilk çalıştırmayı elektrikçiye yaptırın; motor ters dönerse iki fazın yeri değiştirilir." %
            ({"ÜÇGEN": "Üçgen", "YILDIZ": "Yıldız"}[y], k, b, sebeke, "" if soylendi else " diye aldım (söylemediniz)", "Yıldız bağlarsanız gücü üçte bire düşer, yükte zorlanır." if y == "ÜÇGEN" else "Üçgen bağlarsanız sargısı yanar.", a))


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
