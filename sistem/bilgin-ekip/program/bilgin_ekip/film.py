"""2.8 — «Film / reklam / animasyon videosu yap»: sabit düzenek. Senaryoyu, kare ve hareket istemlerini yerel model yazar; PROGRAM sırayla kareleri çizdirir, sahneleri gerçek
hareketle ürettirir (uzman/canli.py), sesi, altyazıyı ve kurguyu yapar, donuk sahneyi yeniden ürettirir. İşletme sahibi 24.12.2026: «Millet kocaman animasyon videosu yapıyor, ben niye aşağı kalayım».

Neden ajan değil: uzun film saatler sürer, tek araç çağrısı 10 dakikayla sınırlı; ayrıca ajan aynı işi (iş 156) donuk resimle bitirip «video» demişti.
Ara ürünler «film» klasöründe kalır: iş yarıda kesilirse kaldığı yerden sürer."""
import json
import logging
import math
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from . import ayar, guvenlik
from .llm import json_cikar
from .uzman import canli, resim

log = logging.getLogger("ekip.film")
EN_UZUN_SN, SAHNE_SN, KUME = 600, 5, 6
_YAP = re.compile(r"\b(yap|üret|çek|hazırla|oluştur|çiz|kur|tasarla|istiyorum|lazım|olsun)\w*\b")
_FILM = re.compile(r"\b(?:reklam|tanıtım|kısa|animasyon|çizgi|sinematik|hareketli|komik|dikey|yatay|instagram|tiktok|reels|\d+\s*(?:saniye|dakika|sn|dk)\w*)\b.{0,40}\b(?:video|film|klip)\w*|\b(?:video|film|klip)\w*.{0,30}\b(?:reklam|tanıtım|animasyon|çizgi)\w*|\banimasyon(?:u|unu|lu)?\b")
_DEGIL = re.compile(r"\b(?:kes|kırp|birleştir|altyazı ekle|özetle|dök|indir|küçült|sıkıştır|dönüştür|izle|bul|araştır|formül|matematik|manim|ders|geogebra|html|sayfa|site|kod|program|excel|sunum|grafik|tablo)\w*\b|https?://|youtube")

SESSIZ = re.compile(r"(?i)\b(sessiz|konuşmasız|konuşma olmasın|anlatım olmasın|yalnız müzik|sadece müzik|ses olmasın|seslendirme olmasın)\w*")

BASLIK = """Sen kısa film yönetmeni ve senaristsin. Müşterinin isteğinden {sn} saniyelik, {n} sahnelik bir film planla. Yalnız JSON yaz:
{{"ad":"kısa Türkçe ad","boyut":"dikey|yatay","stil":"English, one sentence: overall look, lens, light, palette; same for every scene",
"karakterler":[{{"ad":"USTA","tarif":"English, 25-45 words, FIXED look: age, body, face, hair, exact clothes and colours"}}],
"mekan":"English, 20-40 words, the fixed place",
"sahneler":["Türkçe tek cümle: 1. sahnede ne OLUR", "..."]}}
Kurallar: tam {n} sahne; ilk sahne ilk iki saniyede ilgi çeksin, son sahne marka / kapanış. Her sahnede gözle görülür bir HAREKET olsun (biri bir şey yapar, bir şey dökülür, yükselir, kırılır). İstekte bir kişi varsa ilk sahnede ve sahnelerin en az yarısında o kişi işini yaparken görünür; istekte sayılan her olay ayrı sahnedir. En çok 3 karakter; ürün reklamında karakter şart değil, yalnız eller de olur.
Gerçek, tanınan kişi, bilinen çizgi film karakteri ya da başkasının markası kullanma. Telefon, reklam, sosyal medya işi ise boyut dikey."""

SAHNE = """Filmin planı: {plan}

Şimdi yalnız {a}–{b}. sahnelerin çekim ayrıntısını yaz. Yalnız JSON: {{"sahneler":[{{"no":{a},"kare":"...","hareket":"...","sure":5,"anlatici":"","konusan":"","konusma":"","yazi":""}}]}}
- kare: ENGLISH, 30-60 words. The first frame as a still photo: who (karakteri yalnız ADIYLA yaz, tarifini program ekler), pose, framing (close-up / medium / wide), foreground, background. Name the real material of the main object: exact colour, matte / rough / wet surface, small irregularities. Food: never "golden", "glossy" or "shiny"; bread = evenly baked warm-brown matte crust, fine blisters, light flour dust. Describe only what IS seen; never write what must be absent (the painter draws every word it reads). No text in the image.
- hareket: ENGLISH, 30-70 words, present tense, only what CHANGES: the main action step by step, then secondary motion (steam rises, hair moves, dust, light), then ONE camera move and where it ends, then the sounds heard. One continuous take: the main subject and its action stay clearly in frame from start to end; hands and people named in kare keep doing the action. Calm, real-life speed and scale; never violent, burst, explosion, huge flames. Never repeat what is already visible. Never write "static". Never ask for text to appear.
- sure: 3 ile 6 arası saniye (kısa sahne daha net çıkar).
- anlatici: Türkçe dış ses cümlesi; sahnede O ANDA görüneni ya da duygusunu söyler, saniyede en çok 2 sözcük, doğal ve düzgün Türkçe; özneli, yüklemli, ilk duyuşta anlaşılan cümle (devrik, eksik, bilmece gibi söz olmaz). Filmin çoğu sahnesinde bulunur; arka arkaya okununca tek bir anlatı olur. Sessiz istenmişse boş. konusan + konusma: sahnedeki karakter konuşuyorsa adı ve Türkçe sözü (en çok 10 sözcük). İkisi aynı sahnede olmaz.
- yazi: ekranda büyük görünecek kısa Türkçe söz (en çok 5 sözcük; marka, slogan); gerekmiyorsa boş."""


def istenen_sure(m):
    m = m.lower()
    x = re.search(r"(\d+(?:[.,]\d+)?|yarım|bir|iki|üç|dört|beş|on)\s*(dakika|dk|saniye|sn)", m)
    if not x:
        return 20
    s = {"yarım": .5, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "on": 10}.get(x[1]) or float(x[1].replace(",", "."))
    return int(max(5, min(EN_UZUN_SN, s * (60 if x[2] in ("dakika", "dk") else 1))))


def film_mi(is_):
    m = re.sub(r"\s+", " ", str(is_.get("metin") or "").replace("İ", "i").replace("I", "ı").lower())
    return bool((is_.get("tur") or "otomatik") in ("otomatik", "medya", "video") and 10 <= len(m) <= 6000 and not is_.get("talimat") and not is_.get("_sinav")
                and _FILM.search(m) and _YAP.search(m) and not _DEGIL.search(m))


def _iste(model, sistem, soru, sart, en_cok=6000, dusunme="off"):
    """JSON ister; şart sağlanmazsa neyin eksik olduğunu söyleyip iki kez daha sorar."""
    msj, neden = [{"role": "system", "content": sistem}, {"role": "user", "content": soru}], ""
    for _ in range(3):
        c = model.sohbet(msj, dusunme=dusunme, en_cok=en_cok, sure=240 if dusunme == "off" else 480, json_kip=True, dil_denetimi=False).icerik
        j = json_cikar(c)
        neden = sart(j) if isinstance(j, dict) else "Geçerli JSON değil."
        if not neden:
            return j
        msj = msj[:2] + [{"role": "assistant", "content": (c or "")[:6000]}, {"role": "user", "content": "Olmadı: %s Bütün JSON'u baştan, doğru yaz." % neden}]
    raise resim.Hata("Senaryo yazılamadı: %s" % neden)


def _ing(s):
    return len(re.findall(r"[çğıöşüÇĞİÖŞÜ]", s)) <= 2


def senaryo(model, istek, sn):
    n = max(1, round(sn / SAHNE_SN))

    def s1(j):
        if len(j.get("sahneler") or []) != n:
            return "%d sahne olmalı, %d yazmışsın." % (n, len(j.get("sahneler") or []))
        return "" if _ing(str(j.get("stil"))) and len(str(j.get("stil"))) > 15 else "stil İngilizce ve dolu olmalı."
    p = _iste(model, BASLIK.format(sn=sn, n=n), istek, s1)
    p["karakterler"] = [x for x in p.get("karakterler") or [] if isinstance(x, dict) and x.get("ad") and x.get("tarif")][:3]
    p["boyut"] = p.get("boyut") if p.get("boyut") in canli.TABAN else "dikey"
    plan = json.dumps(p, ensure_ascii=False)
    l = []
    for a in range(1, n + 1, KUME):
        b = min(n, a + KUME - 1)

        def s2(j, a=a, b=b):
            x = j.get("sahneler") or []
            if len(x) != b - a + 1:
                return "%d–%d arası %d sahne olmalı." % (a, b, b - a + 1)
            for y in x:
                if len(str(y.get("kare"))) < 40 or len(str(y.get("hareket"))) < 40:
                    return "Her sahnede kare ve hareket dolu olmalı."
                if not _ing(str(y.get("kare"))) or not _ing(re.sub(r"[\"'«“].*?[\"'»”]", "", str(y.get("hareket")))):
                    return "kare ve hareket İngilizce olmalı."
                if resim.uygun_mu(str(y.get("kare")) + " " + str(y.get("hareket"))):
                    return "Uygunsuz içerik var; çıkar."
            if not SESSIZ.search(istek) and sum(bool(str(y.get("anlatici") or y.get("konusma") or "").strip()) for y in x) < math.ceil(len(x) / 2):      # iş 203: 20 saniyelik reklamda tek Türkçe söz yoktu
                return "Film sessiz kalmış: en az %d sahnede Türkçe anlatici (ya da konusma) olsun, o sahnede görüneni anlatsın." % math.ceil(len(x) / 2)
            return ""
        l += _iste(model, "Sen görüntü yönetmenisin. İstenen JSON dışında bir şey yazma.", SAHNE.format(plan=plan, a=a, b=b), s2)["sahneler"]
    for i, y in enumerate(l, 1):
        y["no"] = i
        soz = " ".join(str(y.get(k) or "") for k in ("anlatici", "konusma"))
        try:
            s = float(y.get("sure") or 5)
        except (TypeError, ValueError):
            s = 5
        y["sure"] = round(max(3, min(7 if len(soz.split()) < 13 else 10, max(s, len(soz.split()) / 2.1 + .6))), 1)
    # toplam süre istenene yaklaşsın (konuşması olan sahne kısalmaz)
    top = sum(y["sure"] for y in l)
    if top > sn * 1.1:
        for y in l:
            soz = " ".join(str(y.get(k) or "") for k in ("anlatici", "konusma"))
            y["sure"] = round(max(3, len(soz.split()) / 2.1 + .6 if soz.strip() else 0, y["sure"] * sn / top), 1)
    p["sahneler"] = l
    return p


def _karakterli(metin, p):
    """Karakter adını sabit tarifiyle değiştirir: her karede aynı kişi çizilsin."""
    for x in p["karakterler"]:
        r = re.compile(r"\b%s\b" % re.escape(x["ad"]), re.I)
        if r.search(metin):
            metin = r.sub(lambda m: "(%s)" % x["tarif"].strip(" ."), metin, count=1)
            metin = r.sub("the same person", metin)
    return metin


_YIYECEK = r"(?:loaf|loaves|bread|breads|crust|baguette|bun|buns|simit|pide|pastry|dough|bagel|roll|rolls)"
_ALTIN = re.compile(r"(?i)\b(?:glossy|shiny|gleaming|glistening|golden|golden-brown|gold)(?:[ ,-]+(?:brown|crusty|hot|warm|round|fresh|freshly|baked|rustic|glossy|shiny|golden|large|big|small|long))*(?=[ ,]+%s\b)" % _YIYECEK)


def dogal(metin):
    """Resim modeli «golden loaf» deyince cilalı sarı plastik çiziyor (iş 212; işletme sahibi: «ekmeğe benzemiyor»). Yiyecek gerçek dokusuyla anlatılır."""
    if not re.search(r"(?i)\b%s\b" % _YIYECEK, metin):
        return metin
    ek = " The bread looks real, like documentary food photography: an evenly baked, warm-brown, matte and slightly rough crust with fine blisters and a light dusting of flour, natural colours."
    m = _ALTIN.sub("rustic brown", metin)
    m = re.sub(r"(?i)\bgolden (?=(?:brown |crispy |baked )*(?:surface|halves|exterior|top)\b)", "matte brown ", m)
    return m if ek.strip() in m else m.rstrip() + ek


def kare_istemi(p, y):
    if y.get("duzelt"):
        return "%s IMPORTANT, must be clearly visible: %s. Setting: %s. Style: %s. No text, no watermark." % (_karakterli(dogal(yazisiz(y["kare"])), p).rstrip(".") + ".", str(y["duzelt"]).strip(" ."), str(p.get("mekan") or "").strip(" ."), str(p["stil"]).strip(" ."))
    return "%s Setting: %s. Style: %s. No text, no watermark." % (_karakterli(dogal(yazisiz(y["kare"])), p).rstrip(".") + ".", str(p.get("mekan") or "").strip(" ."), str(p["stil"]).strip(" ."))


def karakterli_istem(p, y, sira):
    """Referanslı çizim: kişiler «image 1», «image 2» diye anılır."""
    m = dogal(yazisiz(y["kare"])).rstrip(".") + "." + (" IMPORTANT, must be clearly visible: %s." % str(y["duzelt"]).strip(" .") if y.get("duzelt") else "")
    for i, x in enumerate(sira, 1):
        m = re.sub(r"\b%s\b" % re.escape(x["ad"]), "the person from image %d" % i, m, flags=re.I)
    return "Create a new photo. %s Setting: %s. Keep each person's face, age, body, hair, moustache and clothes exactly the same as in the reference images; change only the pose, expression, framing and place. Style: %s. No text, no watermark." % (
        m, str(p.get("mekan") or "").strip(" ."), str(p["stil"]).strip(" ."))


def hareket_istemi(p, y):
    h = _karakterli(_ALTIN.sub("rustic brown", yazisiz(y["hareket"])), p).rstrip(".") + "."
    if y.get("konusma"):
        h += " Looking natural, the person speaks in Turkish with clear lip movement, saying: \"%s\"" % str(y["konusma"]).strip()
    if y.get("hareket_duzelt"):
        h += " IMPORTANT: %s." % str(y["hareket_duzelt"]).strip(" .")
    return _sakin(h) + " One single continuous take without any cut; natural, calm, physically realistic motion; the main subject stays sharp and fully visible; natural exposure; no text or letters anywhere. Style: %s." % str(p["stil"]).strip(" .")


_YAZI = re.compile(r"(?i)\b(?:text|letters?|lettering|letterpress|typography|captions?|subtitles?|logo|title|words?|slogan|spell(?:s|ing|ed)?|reads?|written|inscription)\b")


def yazisiz(m):
    """Video modeli yazıyı bozuyor (iş 213: «Korgun Ekmek» yerine «Eknkek»). Yazıyı kurgu koyar; görüntü tarifindeki yazılı cümleler çıkarılır."""
    l = re.split(r"(?<=[.!?])\s+", str(m or "").strip())
    k = [x for x in l if not (_YAZI.search(x) and (re.search(r"['\"«“‘]", x) or re.search(r"(?i)\b(?:text|letters?|lettering|letterpress|typography|captions?|logo|slogan|spell\w*|inscription)\b", x)))]
    return " ".join(k) if len(" ".join(k)) >= 30 else str(m or "").strip()


def _sakin(h):
    """İş 213: «violent burst of orange flame» → fırın patladı, kare bembeyaz oldu, kamera başka yere atladı."""
    h = re.sub(r"(?i)\b(?:a |an )?(?:violent|explosive|massive|huge|sudden|powerful) (burst|rush|blast|surge|wave)s? of\b", r"a soft drift of", h)
    h = re.sub(r"(?i)\b(?:a )?(?:burst|blast|explosion|eruption)s? of\b", "a soft drift of", h)
    h = re.sub(r"(?i)\b(?:violently|explosively|suddenly)\b", "gently", h)
    return re.sub(r"(?i)\b(?:bursts?|explodes?|erupts?|bursting|exploding|erupting)\b", lambda m: "drifting" if m[0].lower().endswith("ing") else "drifts", h)


# ------------------------------------------------------------------ ses, altyazı, kurgu
def _ff(k, sure=1800, cwd=None):
    from . import medya
    r = subprocess.run([medya.ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *map(str, k)], capture_output=True, timeout=sure, creationflags=resim.PENCERESIZ, cwd=cwd)
    if r.returncode:
        raise resim.Hata("Kurgu yapılamadı: %s" % r.stderr.decode("utf-8", "replace")[-300:])


def _ass(p, w, h, l):
    """Altyazı: üç dört sözcüklük parçalar, kalın beyaz, siyah kenarlı; ekran yazısı ortada büyük."""
    b = round(min(w, h) * .062)
    s = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % w, "PlayResY: %d" % h, "WrapStyle: 0", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         "Style: Alt,Poppins SemiBold,%d,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,%d,1,2,%d,%d,%d,162" % (round(b * 1.4), max(2, b // 18), w // 12, w // 12, round(h * .17)),
         "Style: Buyuk,DM Serif Display,%d,&H00B4E6FF,&H00FFFFFF,&H00141E28,&H80000000,0,0,0,0,100,100,0,0,1,%d,2,8,%d,%d,%d,162" % (round(b * 2.7), max(2, b // 18), w // 14, w // 14, round(h * .14)),
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    z = lambda t: "%d:%02d:%05.2f" % (t // 3600, t % 3600 // 60, t % 60)      # noqa: E731
    for bas, son, st, y in l:
        s.append("Dialogue: 0,%s,%s,%s,,0,0,0,,{%s}%s" % (z(bas), z(son), st, r"\fad(80,80)" if st == "Alt" else r"\fad(500,250)\blur1.2\fscx94\fscy94\t(0,%d,\fscx100\fscy100)" % round((son - bas) * 1000), re.sub(r"[{}\\\n]", " ", y)))
    Path(p).write_text("\n".join(s) + "\n", encoding="utf-8-sig")


def _parcala(soz, bas, sure):
    k = soz.split()
    g = [" ".join(k[i:i + 4]) for i in range(0, len(k), 4)]
    if len(g) > 1 and len(g[-1].split()) == 1:
        g[-2:] = [g[-2] + " " + g[-1]]
    top, t, l = sum(len(x) for x in g) or 1, bas, []
    for x in g:
        s = sure * len(x) / top
        l.append((t, t + s, "Alt", x))
        t += s
    return l


def _benzer(a, b):
    import difflib
    n = lambda s: re.sub(r"[^a-zçğıöşü ]", "", s.replace("İ", "i").replace("I", "ı").lower()).strip()      # noqa: E731
    return difflib.SequenceMatcher(None, n(a), n(b)).ratio()


GECIS = .35      # sahneler birbirine yumuşak geçer (saniye)


def kurgu(p, d, b, cikti):
    """Sahneleri yumuşak geçişle, dış sesi ve altyazıyı tam yerinde birleştirir; açılış aydınlanır, kapanış kararır."""
    from . import medya
    w, h = canli.SON[p["boyut"]]
    alt, par, t, n = [], [], 0.0, len(p["sahneler"])
    gec = GECIS if 1 < n <= 24 and all(medya.sure_sn(d / ("sahne-%02d.mp4" % y["no"])) > 2 for y in p["sahneler"]) else 0
    for i, y in enumerate(p["sahneler"]):
        f = d / ("sahne-%02d.mp4" % y["no"])
        s = medya.sure_sn(f)
        o = d / ("kurgu-%02d.mp4" % y["no"])
        ses = d / ("ses-%02d.mp3" % y["no"])
        soz = str(y.get("anlatici") or y.get("konusma") or "").strip()
        bas = .25 if not i or not gec else gec + .1      # söz, önceki sahne görüntüden çıkınca başlar
        if ses.is_file():
            ks = min(medya.sure_sn(ses), s)
            bas = max(.1, min(bas, s - ks - gec))
            # dış ses varken ortam sesi kısılır; karakterin kendi sesi anlaşılmadıysa tamamen susturulup seslendirme konur
            _ff(["-i", f, "-i", ses, "-filter_complex", "[0:a]volume=%s[o];[1:a]adelay=%d|%d,volume=1.4[k];[o][k]amix=2:duration=first:normalize=0,alimiter=limit=.95[a]" % ("0.25" if y.get("anlatici") else "0.05", bas * 1000, bas * 1000),
                 "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "%.3f" % s, o])
            alt += _parcala(soz, t + bas, ks)
        else:
            _ff(["-i", f, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "%.3f" % s, o])
            alt += _parcala(soz, t + bas, max(1, s - .8)) if soz else []
        son_mu = i == n - 1
        if y.get("yazi"):
            alt.append((t + (.3 if not gec else gec), t + s - (.1 if son_mu or not gec else gec), "Buyuk", str(y["yazi"]).strip()[:60]))
        par.append((o, s))
        t += s - (0 if son_mu else gec)
    _ass(d / "alt.ass", w, h, alt)
    for x in (Path(__file__).parent / "uzman" / "kit" / "yazi").glob("*.ttf"):      # yazı tipleri (SIL OFL) işin yanında durur: her bilgisayarda aynı görünür
        shutil.copyfile(x, d / x.name)
    cik = ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", Path(cikti).resolve()]
    son = "ass=alt.ass:fontsdir=.,fade=t=in:st=0:d=0.35,fade=t=out:st=%.3f:d=0.5" % max(0, t - .5), "loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=out:st=%.3f:d=0.5" % max(0, t - .5)
    if not gec:
        (d / "liste.txt").write_text("".join("file '%s'\n" % x.name for x, _ in par), encoding="utf-8")
        _ff(["-f", "concat", "-safe", "0", "-i", "liste.txt", "-vf", son[0], "-af", son[1], *cik], cwd=str(d))
        return t
    g, z = [], par[0][1]
    for i, _ in enumerate(par):
        g.append("[%d:v]fps=%d,settb=AVTB,setsar=1,format=yuv420p[v%d];[%d:a]aresample=48000,aformat=channel_layouts=stereo[a%d]" % (i, canli.KARE_SN, i, i, i))
    vo, ao = "v0", "a0"
    for i in range(1, n):
        g.append("[%s][v%d]xfade=transition=fade:duration=%.3f:offset=%.3f[x%d];[%s][a%d]acrossfade=d=%.3f:c1=tri:c2=tri[y%d]" % (vo, i, gec, z - gec, i, ao, i, gec, i))
        vo, ao, z = "x%d" % i, "y%d" % i, z + par[i][1] - gec
    g.append("[%s]%s[vs];[%s]%s[as]" % (vo, son[0], ao, son[1]))
    _ff([a for x, _ in par for a in ("-i", x.name)] + ["-filter_complex", ";".join(g), "-map", "[vs]", "-map", "[as]", *cik], cwd=str(d))
    return t


def _kart_bosalsin(sinir=30):
    """Dil modeli kapandıktan sonra ekran kartının belleği gerçekten boşalana dek beklenir; birkaç yüz MB taşma bile üretimi 10 kat yavaşlatır."""
    from .model import nvidia
    t, n = time.time(), None
    while time.time() - t < sinir:
        n = nvidia()
        if not n or not n.get("bos_mb") or not n.get("toplam_mb") or n["toplam_mb"] - n["bos_mb"] < 2600:
            break
        time.sleep(1.5)
    log.info("film: ekran kartı boş %s / %s MB (%.0f sn beklendi)", (n or {}).get("bos_mb"), (n or {}).get("toplam_mb"), time.time() - t)


def telefona(c, sure):
    """Telefona gidecek kopya (dosya sınırı 15 MB): sığıyorsa kendisi."""
    if c.stat().st_size < 14.5e6:
        return c
    hiz = int(14e6 * 8 / sure) - 100000
    g, o = (720 if hiz > 1200000 else 540), c.with_name(c.stem + "-telefon.mp4")
    _ff(["-i", c, "-vf", "scale='if(gt(iw,ih),-2,%d)':'if(gt(iw,ih),%d,-2)'" % (g, g), "-c:v", "libx264", "-b:v", hiz, "-maxrate", hiz, "-bufsize", hiz * 2, "-preset", "slow", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", o])
    return o


# ------------------------------------------------------------------ çizilen şey tarif edilene benziyor mu
_NE = 'Bu resme ilk kez bakıyorsun. İlk bakışta ne görüyorsun? Yalnız JSON: {"ana":"en belirgin nesne ya da kişi, Türkçe","olan":"ne oluyor, tek cümle","bozuk":"parmak, yüz, nesne biçimi bozuksa neresi; yoksa boş","sahte":"ana nesne gerçek fotoğraf gibi mi, yoksa plastik / cilalı / oyuncak gibi mi duruyor? gerçekse boş"}'
_UYAR = """Çizilmesi istenen kare: {kare}
Resmi hiç bilgisi olmayan biri şöyle gördü: {gorulen}
Bu resim istenen kare olarak bir filmde kullanılabilir mi? Ana nesneler ilk bakışta DOĞRU tanınmalı (ekmek ekmeğe, fırın fırına benzemeli), anlatılan iş görülmeli, belirgin bozukluk olmamalı, yiyecek ya da ürün plastik, cilalı, oyuncak gibi durmamalı. Çekim açısı, yakınlık, renk tonu, arka planda fazladan eşya, kişinin tam pozu SORUN DEĞİLDİR; yalnız ana nesne tanınmıyorsa, anlatılan iş hiç görünmüyorsa el, yüz, nesne belirgin bozuksa ya da ana ürün belirgin biçimde sahte / plastik görünüyorsa «uygun» false olur.
Yalnız JSON: {{"uygun":true/false,"eksik":"Türkçe, tek kısa cümle; uygunsa boş","duzelt":"ENGLISH, 10-25 words: concrete visual description of what must be drawn differently (shape, texture, colour, size, position); uygunsa boş. Write only what must be SEEN, never what must be absent (no 'without', 'no', 'not')"}}"""


def bak(model, resim_yolu, kare):
    """Gören model önce ne istendiğini BİLMEDEN resme bakar, sonra istenenle karşılaştırılır (işletme sahibi 24.12: «ekmek koymuşsun, ekmeğe benzemiyor»). Döner: (uygun, eksik, düzeltme)."""
    from . import medya
    g = model.sohbet([{"role": "user", "content": [{"type": "text", "text": _NE}, medya.resim_parcasi(resim_yolu, 1024)]}], dusunme="off", en_cok=400, sure=90, json_kip=True, dil_denetimi=False).icerik
    g = json_cikar(g) or {}
    j = json_cikar(model.sohbet([{"role": "user", "content": [{"type": "text", "text": _UYAR.format(kare=kare[:900], gorulen=json.dumps(g, ensure_ascii=False)[:700])}, medya.resim_parcasi(resim_yolu, 1024)]}],
                                dusunme="off", en_cok=400, sure=90, json_kip=True, dil_denetimi=False).icerik)
    if not isinstance(j, dict) or not isinstance(j.get("uygun"), bool):
        return True, "", ""      # cevap okunamadı: kare atılmaz
    return j["uygun"], str(j.get("eksik") or "")[:200], str(j.get("duzelt") or "")[:300]


def kareleri_denetle(isci, p, d, b):
    """Döner: yeniden çizilecek sahne numaraları (tarifine düzeltme eklenir, kötü kare kenara alınır)."""
    from . import medya
    if not medya.goz_var() or b.iptal or not isci.goz_ac():
        return []
    kotu = []
    for y in p["sahneler"]:
        k = d / ("kare-%02d.png" % y["no"])
        if y.get("bakildi") or not k.is_file() or b.iptal:
            continue
        try:
            u, eksik, duz = bak(isci.model, k, str(y["kare"]))
        except Exception:      # noqa: BLE001 — bakılamadıysa film durmaz
            log.warning("kare denetimi", exc_info=True)
            continue
        if u:
            y["bakildi"] = True
            y.pop("eksik", None)
            continue
        kotu.append(y["no"])
        y["eksik"], y["duzelt"] = eksik, duz
        b.olay("👁 %d. kare olmamış: %s" % (y["no"], eksik.rstrip(".") + "."))
    return kotu


_KLIP = """Bunlar tek bir kısa videonun sırayla dört karesi (soldan sağa: baş → son). Videoda olması istenen: {hareket}
İyi bir reklam filmi sahnesi mi? Şunlardan biri varsa «uygun» false: görüntü bir anda bambaşka yere atlıyor; ana kişi ya da nesne kayboluyor; görüntünün içinde bozuk, anlamsız yazı beliriyor; patlama, bembeyaz parlama; el, yüz, nesne eriyor ya da biçimi bozuluyor; istenen ana hareket hiç yok. Tarifteki kamera yolu, hareketin yönü ve ayrıntıları birebir tutmayabilir; seyirci tarifi bilmez, doğal ve inandırıcı görünüyorsa yeter. Küçük farklar, kamera yaklaşması, buhar ve ışık oynaması SORUN DEĞİLDİR.
"puan": seyirci gözüyle 1-10 (10 kusursuz, 7 reklamda rahat kullanılır, 4 rahatsız eder, 1 bozuk).
Yalnız JSON: {{"uygun":true/false,"puan":1-10,"eksik":"Türkçe, tek kısa cümle; uygunsa boş","duzelt":"ENGLISH, 10-25 words: what must happen / stay visible in the motion instead; uygunsa boş"}}"""


def klibe_bak(model, video, y, ara):
    """Üretilen sahnenin dört karesi yan yana konup gören modele sorulur. Döner: (uygun, eksik, düzeltme)."""
    from . import medya
    s = medya.sure_sn(video)
    _ff(["-i", video, "-vf", "fps=%.4f,scale=384:-2,tile=4x1" % (4 / max(1, s)), "-frames:v", "1", "-q:v", "3", ara], 120)
    j = json_cikar(model.sohbet([{"role": "user", "content": [{"type": "text", "text": _KLIP.format(hareket=str(y["hareket"])[:900])}, medya.resim_parcasi(ara, 1536)]}],
                                dusunme="off", en_cok=400, sure=90, json_kip=True, dil_denetimi=False).icerik)
    if not isinstance(j, dict) or not isinstance(j.get("uygun"), bool):
        return True, "", ""
    try:
        y["klip_puan"] = max(1, min(10, float(j.get("puan"))))
    except (TypeError, ValueError):
        y["klip_puan"] = 8 if j["uygun"] else 4
    return j["uygun"] or y["klip_puan"] >= 7, str(j.get("eksik") or "")[:200], str(j.get("duzelt") or "")[:300]


def _en_iyi(d, y):
    """Üç deneme de tam olmadıysa sonuncusu değil, en yüksek puanlısı kalır."""
    c, l = d / ("sahne-%02d.mp4" % y["no"]), y.get("klip_puanlar") or []
    if len(l) < 2 or l[-1][0] >= max(x[0] for x in l):
        return
    p, eksik, n = max((x[0], x[1], i + 1) for i, x in enumerate(l[:-1]))
    e = d / ("sahne-%02d-olmadi-%d.mp4" % (y["no"], n))
    if e.is_file():
        os.replace(c, d / ("sahne-%02d-olmadi-%d.mp4" % (y["no"], len(l))))
        shutil.copyfile(e, c)
        y["klip_eksik"], y["klip_puan"] = eksik, p


def klipleri_denetle(isci, p, d, b):
    """Döner: yeniden üretilecek sahne numaraları."""
    from . import medya
    bak_ = [y for y in p["sahneler"] if not y.get("klip_bakildi") and (d / ("sahne-%02d.mp4" % y["no"])).is_file()]
    if not bak_ or not medya.goz_var() or b.iptal or not isci.goz_ac():
        return []
    kotu = []
    for y in bak_:
        if b.iptal:
            break
        try:
            u, eksik, duz = klibe_bak(isci.model, d / ("sahne-%02d.mp4" % y["no"]), y, d / "bakis.jpg")
        except Exception:      # noqa: BLE001 — bakılamadıysa film durmaz
            log.warning("sahne denetimi", exc_info=True)
            continue
        y["klip_puanlar"] = (y.get("klip_puanlar") or []) + [[y.get("klip_puan") or 0, eksik]]
        if u:
            y["klip_bakildi"] = True
            y.pop("klip_eksik", None)
            continue
        kotu.append(y["no"])
        y["klip_eksik"], y["hareket_duzelt"] = eksik, duz
        b.olay("👁 %d. sahne olmamış: %s" % (y["no"], eksik.rstrip(".") + "."))
    return kotu


_METIN = """Sen Türkçe reklam metni editörüsün. İşletme sahibinin isteği: {istek}
Filmin dış ses cümleleri sırayla (her biri kendi sahnesinde okunur):
{l}
Kulağa doğal gelen, ilk duyuşta anlaşılan, birbirini izleyen düzgün Türkçe cümleler olsun. Anlamsız, devrik, eksik, bilmece gibi ya da çeviri kokan cümleyi yeniden yaz; iyi olana dokunma. Her cümle o sahnede görüneni anlatsın, en çok parantezdeki kadar sözcük olsun; uydurma bilgi (fiyat, yıl, ödül) ekleme. Son cümle işletmenin adını söylesin.
Yalnız JSON: {{"cumleler":["…"]}} (tam {n} cümle, aynı sırada)"""


def metni_duzelt(model, istek, p):
    """Dış ses ayrı bir gözle okunur (iş 213: «Eller bilir, göz izlemez.»). Olmazsa eskisi kalır."""
    l = [y for y in p["sahneler"] if str(y.get("anlatici") or "").strip()]
    if not l:
        return False
    try:
        j = json_cikar(model.sohbet([{"role": "user", "content": _METIN.format(istek=istek[:500], n=len(l), l="\n".join("%d. (en çok %d sözcük) %s — görüntü: %s" % (i, max(4, int(y["sure"] * 2)), y["anlatici"], str(y["kare"])[:220]) for i, y in enumerate(l, 1)))}],
                                    dusunme="low", en_cok=2500, sure=120, json_kip=True).icerik)
        c = [str(x).strip() for x in (j or {}).get("cumleler") or []]
    except Exception:      # noqa: BLE001
        log.warning("dış ses düzeltme", exc_info=True)
        return False
    if len(c) != len(l) or any(not 2 <= len(x.split()) <= max(4, int(y["sure"] * 2)) + 3 for x, y in zip(c, l)):
        return False
    for x, y in zip(c, l):
        y["anlatici"] = x
        y["sure"] = round(max(y["sure"], len(x.split()) / 2.1 + .6), 1)
    return True


# ------------------------------------------------------------------ «2. sahnede ekmek daha çok tütsün»: yalnız o sahne yeniden yapılır
_SAHNE_NO = re.compile(r"(?i)\b(\d{1,3}|ilk|birinci|ikinci|üçüncü|dördüncü|beşinci|altıncı|son)\s*(?:\.|'?(?:inci|ıncı|uncu|üncü|nci|ncı))?\s*sahne")
_SAYI = {"ilk": 1, "birinci": 1, "ikinci": 2, "üçüncü": 3, "dördüncü": 4, "beşinci": 5, "altıncı": 6, "son": -1}
_DUZEN = """Sen film yönetmenisin. Bitmiş filmin planı: {plan}
Şu an {no}. sahne: {sahne}
İşletme sahibi bu film için şunu istiyor: {istek}
Yalnız {no}. sahneyle ilgili isteği uygula; istemediği hiçbir şeyi değiştirme. Kurallar: kare ve hareket ENGLISH (karakter yalnız adıyla), kare 30-60 words, hareket 30-70 words, tek kesintisiz çekim, sakin ve gerçekçi; anlatici ve yazi Türkçe, anlatici saniyede en çok 2 sözcük. Çizen program okuduğu her sözü çizer: istenmeyen şeyi hiç anma, yerine olması gerekeni yaz («siyah yanık olmasın» → evenly baked warm-brown crust).
Yalnız JSON: sahnenin TAMAMI, aynı alanlarla: {{"no":{no},"kare":"...","hareket":"...","sure":{sure},"anlatici":"...","konusan":"...","konusma":"...","yazi":"..."}}"""


def son_film(gun=14):
    """Bitmiş son filmin iş klasörü ya da None."""
    l = []
    for p in ayar.ISLER.glob("*/film/senaryo.json"):
        k = p.parent
        if p.parent.parent.name.isdigit() and time.time() - p.stat().st_mtime < gun * 86400 and any(k.glob("sahne-??.mp4")):
            l.append((int(k.parent.name), k.parent))
    return max(l)[1] if l else None


def duzeltme_mi(is_):
    """Döner: (filmin klasörü, [sahne numaraları]) ya da None."""
    m = str(is_.get("metin") or "")
    if is_.get("ekler") or not 8 <= len(m) <= 1200 or not _SAHNE_NO.search(m) or _DEGIL.search(m.lower()) or re.search(r"(?i)\b(?:tiyatro|piyes|oyunun|roman|kitap|öykü|hikâye|hikaye|skeç)\w*", m):
        return None
    x = re.search(r"(?i)\b(\d+)\s*(?:numaralı|nolu|no'?lu)\s*(?:iş|film|video)", m)
    k = ayar.ISLER / x[1] if x else son_film(14 if re.search(r"(?i)\b(?:film|video|reklam)", m) else 2)
    if not k or not (k / "film" / "senaryo.json").is_file() or str(k.name) == str(is_.get("id")):
        return None
    try:
        n = len(json.loads((k / "film" / "senaryo.json").read_text(encoding="utf-8"))["sahneler"])
    except (OSError, ValueError, KeyError):
        return None
    l = []
    for y in _SAHNE_NO.findall(m):
        v = _SAYI.get(y.lower()) or int(y)
        v = n if v == -1 else v
        if 1 <= v <= n and v not in l:
            l.append(v)
    return (k, l) if l else None


def duzelt(isci, is_, b, kaynak, nolar):
    """Eski filmin sahnelerini bu işe alır; yalnız istenen sahnenin değişen parçasını yeniden yaptırır. Asıl film yerinde durur."""
    d, e = Path(b.calisma) / "film", kaynak / "film"
    istek = guvenlik.sir_ort(str(is_["metin"]).strip())
    if not (d / "senaryo.json").is_file():
        d.mkdir(parents=True, exist_ok=True)
        p = json.loads((e / "senaryo.json").read_text(encoding="utf-8"))
        for x in e.iterdir():
            if re.fullmatch(r"(?:kare-\d+\.png|sahne-\d+\.mp4|ses-\d+\.mp3|karakter-\d+\.png)", x.name):
                shutil.copyfile(x, d / x.name)
        plan = json.dumps({k: p.get(k) for k in ("ad", "stil", "karakterler", "mekan")}, ensure_ascii=False)
        for i, y in enumerate(p["sahneler"]):
            if y["no"] not in nolar:
                y["klip_bakildi"] = True      # istenmeyen sahne ne yeniden denetlenir ne yeniden üretilir
                y.pop("klip_eksik", None)
                y.pop("eksik", None)
                y["bakildi"] = True
                continue
            alan = ("no", "kare", "hareket", "sure", "anlatici", "konusan", "konusma", "yazi")

            def sart(j, y=y):
                if len(str(j.get("kare"))) < 40 or len(str(j.get("hareket"))) < 40:
                    return "kare ve hareket dolu olmalı."
                if not _ing(str(j["kare"])) or not _ing(re.sub(r"[\"'«“].*?[\"'»”]", "", str(j["hareket"]))):
                    return "kare ve hareket İngilizce olmalı."
                if all(str(j.get(k) or "").strip() == str(y.get(k) or "").strip() for k in ("kare", "hareket", "anlatici", "konusma", "yazi")):
                    return "Hiçbir şey değişmemiş; isteği uygula."
                return "Uygunsuz içerik var; çıkar." if resim.uygun_mu(str(j["kare"]) + " " + str(j["hareket"])) else ""
            j = _iste(isci.model, "İstenen JSON dışında bir şey yazma.", _DUZEN.format(plan=plan, no=y["no"], sahne=json.dumps({k: y.get(k) for k in alan}, ensure_ascii=False), istek=istek, sure=y["sure"]), sart, 2500)
            ay = lambda k: str(j.get(k) or "").strip() == str(y.get(k) or "").strip()      # noqa: E731
            yeni = {k: j.get(k) if k in j else y.get(k) for k in alan}
            yeni.update(no=y["no"], sure=y["sure"])
            sil = []
            if not ay("anlatici") or not ay("konusma"):
                sil.append("ses-%02d.mp3")
            if not ay("kare"):
                sil += ["kare-%02d.png", "sahne-%02d.mp4"]
            elif not ay("hareket") or not ay("konusma"):
                sil.append("sahne-%02d.mp4")
            for x in ("bakildi",) if "kare-%02d.png" not in sil else ():
                if x in y:
                    yeni[x] = y[x]
            if "sahne-%02d.mp4" not in sil and y.get("klip_bakildi"):
                yeni["klip_bakildi"] = True
            for x in sil:
                (d / (x % y["no"])).unlink(missing_ok=True)
            p["sahneler"][i] = yeni
            b.olay("✏️ %d. sahne değişiyor (%s); öteki sahneler olduğu gibi kalıyor." % (y["no"], ", ".join(a for a, v in (("görüntü", "kare-%02d.png" in sil), ("hareket", "sahne-%02d.mp4" in sil), ("dış ses", "ses-%02d.mp3" in sil), ("yazı", not ay("yazi"))) if v)))
        p.pop("ozet", None)
        (d / "senaryo.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    return calistir(isci, is_, b)


# ------------------------------------------------------------------ iş
def calistir(isci, is_, b):
    """Döner: sonuç sözlüğü ya da None (ajan yapsın)."""
    from . import medya
    t0, istek = time.time(), guvenlik.sir_ort(re.sub(r"[ \t]+", " ", is_["metin"]).strip())
    sn = istenen_sure(istek)
    d = Path(b.calisma) / "film"
    d.mkdir(parents=True, exist_ok=True)
    sp = d / "senaryo.json"
    b.olay("🎬 Senaryo yazılıyor (%d saniyelik film)…" % sn)
    try:
        p = json.loads(sp.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        p = senaryo(isci.model, istek, sn)
        metni_duzelt(isci.model, istek, p)
        sp.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    n = len(p["sahneler"])
    b.olay("📝 «%s»: %d sahne. Kareler çiziliyor…" % (p.get("ad"), n))
    durgun, donmus, benzemeyen, sesli, tohum = [], [], [], 0, 1 + sum(map(ord, istek)) % 100000
    # dış ses (işlemcide)
    for y in p["sahneler"]:
        if y.get("anlatici") and not (d / ("ses-%02d.mp3" % y["no"])).is_file():
            _seslendir(b, d, y["no"], y["anlatici"])
            y["sure"] = round(min(10, max(y["sure"], medya.sure_sn(d / ("ses-%02d.mp3" % y["no"])) + 1.0)), 1)
    s = isci.sunucu if isci.model_yonet else None
    hangi = (s.hangisi or "ana") if s else "ana"
    if s:
        s.birakildi = True
        s.durdur()
        _kart_bosalsin()
    try:
        g, h = [2 * x for x in canli.TABAN[p["boyut"]]]
        kg, kh = [round(x * min(1, 1344 / max(g, h)) / 16) * 16 for x in (g, h)]
        ref = {}
        if canli.karakter_hazir():      # her karakterin bir kez portresi çizilir; sahneler ona bakılarak çizilir (aynı yüz, aynı giysi)
            for i, x in enumerate(p["karakterler"]):
                k = d / ("karakter-%d.png" % (i + 1))
                for t in range(3):
                    if k.is_file() or b.iptal:
                        break
                    resim._bir("Character reference photo, waist-up, facing the camera, neutral expression, plain light grey background, even light: %s. Style: %s. No text." % (x["tarif"].strip(" ."), str(p["stil"]).strip(" .")), d / "yeni.png", 832, 1216, tohum + 31 * i + t, 600)
                    if not resim.denetle(d / "yeni.png", 832, 1216):
                        os.replace(d / "yeni.png", k)
                if k.is_file():
                    ref[x["ad"]] = k
        for tur in range(3):      # çiz → gören model baksın → benzemeyeni tarifini düzelterek yeniden çiz
            for y in p["sahneler"]:
                k = d / ("kare-%02d.png" % y["no"])
                for i in range(3):
                    if k.is_file() or b.iptal:
                        break
                    sira = [x for x in p["karakterler"] if x["ad"] in ref and re.search(r"\b%s\b" % re.escape(x["ad"]), str(y["kare"]), re.I)]
                    try:
                        if not sira or i == 2 or tur == 2 or (re.search(r"(?i)close-?up|\bhands?\b", str(y["kare"])) and (tur or re.search(r"(?i)'s hands|\btwo hands|\bhis hands|\bher hands", str(y["kare"])))):      # iş 217: yakın plan elde nesneyi (ekmeği) kişi modeli bozuk çiziyor; yazıdan çizen model iyi
                            raise LookupError
                        canli.duzenle(karakterli_istem(p, y, sira), [ref[x["ad"]] for x in sira], d / "yeni.png", kg, kh, tohum + y["no"] + i * 7919 + tur * 104729, iptal=lambda: b.iptal)
                    except (LookupError, resim.Hata) as h_:
                        if b.iptal:
                            break
                        if not isinstance(h_, LookupError):
                            log.warning("karakterli kare: %s", h_)
                            continue
                        resim._bir(kare_istemi(p, y), d / "yeni.png", kg, kh, tohum + i * 7919 + tur * 104729, 600)
                    if not resim.denetle(d / "yeni.png", kg, kh):
                        os.replace(d / "yeni.png", k)
                if not k.is_file() and not b.iptal:
                    raise resim.Hata("%d. sahnenin karesi çizilemedi." % y["no"])
            if b.iptal or not medya.goz_var() or all(y.get("bakildi") for y in p["sahneler"]):
                break
            if s:
                s.birakildi = False
            kotu = kareleri_denetle(isci, p, d, b)
            sp.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
            if s:
                s.birakildi = True
                s.durdur()
                _kart_bosalsin()
            if not kotu or tur == 2:
                break
            for no in kotu:
                os.replace(d / ("kare-%02d.png" % no), d / ("kare-%02d-olmadi-%d.png" % (no, tur + 1)))
        benzemeyen = [y["no"] for y in p["sahneler"] if y.get("eksik")]
        for klip_tur in range(3):      # üret → dört karesine bak → atlayan, patlayan, bozulan sahneyi düzelterek yeniden üret
            for y in p["sahneler"]:
                if b.iptal:
                    break
                c = d / ("sahne-%02d.mp4" % y["no"])
                if c.is_file() and not canli.bos_mu(c)[0]:
                    continue
                t1 = time.time()
                try:
                    v = canli.yap(hareket_istemi(p, y), c, d / ("kare-%02d.png" % y["no"]), sure=y["sure"], boyut=p["boyut"], tohum=tohum + y["no"] + klip_tur * 15485863, soyle=b.olay, iptal=lambda: b.iptal)
                except resim.Hata:
                    if b.iptal:
                        break
                    raise
                if v["hareket"] and v["hareket"]["donuk"]:
                    durgun.append(y["no"])
                kalan = (time.time() - t1) * (n - y["no"])
                b.olay("🎥 %d / %d sahne hazır (%.0f sn)%s" % (y["no"], n, time.time() - t1, "; yaklaşık %d dakika kaldı" % math.ceil(kalan / 60) if y["no"] < n else ""))
            if b.iptal or not medya.goz_var():
                break
            if s:
                s.birakildi = False
            kotu = klipleri_denetle(isci, p, d, b)
            sp.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
            if s:
                s.birakildi = True
                s.durdur()
                _kart_bosalsin()
            if not kotu or klip_tur == 2:
                for y in p["sahneler"]:
                    if y["no"] in kotu:
                        _en_iyi(d, y)
                break
            for no in kotu:
                os.replace(d / ("sahne-%02d.mp4" % no), d / ("sahne-%02d-olmadi-%d.mp4" % (no, klip_tur + 1)))
            durgun = [x for x in durgun if x not in kotu]
    finally:
        if s:
            s.birakildi = False
            s.hazirla(hangi.rstrip("*"))
    if b.iptal:
        return {"durum": "iptal", "sonuc": "Film yarıda bırakıldı; %d sahne hazır, yeniden istenirse kaldığı yerden sürer." % len(list(d.glob("sahne-??.mp4"))), "dogrulama": "", "dogrulama_gecti": False, "danisma": None, "dosyalar": []}
    for y in p["sahneler"]:      # karakterin Türkçesi anlaşılıyor mu? Anlaşılmıyorsa kendi sesimizle
        if y.get("konusma") and not (d / ("ses-%02d.mp3" % y["no"])).is_file():
            sesli += 1
            try:
                duy = " ".join(x[2] for x in medya.yaziya_cevir(d / ("sahne-%02d.mp4" % y["no"])))
            except Exception:      # noqa: BLE001
                log.warning("konuşma denetimi", exc_info=True)
                duy = ""
            if _benzer(duy, y["konusma"]) < .6:
                donmus.append(y["no"])
                _seslendir(b, d, y["no"], y["konusma"])
    b.olay("✂️ Kurgu, ses ve altyazı yapılıyor…")
    ad = re.sub(r"[^\w-]+", "-", str(p.get("ad") or "film")).strip("-")[:40] or "film"
    c = Path(b.calisma) / (ad + ".mp4")
    sure = kurgu(p, d, b, c)
    o = canli.hareket(c)
    tel = telefona(c, sure)
    gecti = bool(o and not o["donuk"] and abs(medya.sure_sn(c) - sure) < 1.5 and not durgun and not benzemeyen and not any(y.get("klip_eksik") for y in p["sahneler"]))
    son = "«%s» hazır: %.0f saniye, %d sahne, gerçek hareketli görüntü. Dosya: %s%s" % (p.get("ad"), sure, n, c.name, "" if tel == c else " (telefona sığması için küçültülmüş kopyası: %s)" % tel.name)
    son += "\n\n" + "\n".join("%d. %s" % (i, x if isinstance(x, str) else x.get("anlatici") or "") for i, x in enumerate(json.loads(sp.read_text(encoding="utf-8")).get("ozet") or [str(y.get("anlatici") or y.get("konusma") or y.get("yazi") or "").strip() or "(sessiz sahne)" for y in p["sahneler"]], 1))
    if durgun:
        son += "\n\nDikkat: %s. sahne iki denemede de durgun kaldı." % ", ".join(map(str, durgun))
    if benzemeyen:
        son += "\n\nDikkat: %s. sahnenin resmi üç denemede de istenene tam benzemedi: %s" % (", ".join(map(str, benzemeyen)), " ".join(str(y["eksik"]).rstrip(".") + "." for y in p["sahneler"] if y.get("eksik")))
    ks = [y for y in p["sahneler"] if y.get("klip_eksik")]
    if ks:
        son += "\n\nDikkat: %s. sahne üç denemede de tam istediğim gibi olmadı: %s" % (", ".join(str(y["no"]) for y in ks), " ".join(str(y["klip_eksik"]).rstrip(".") + "." for y in ks))
    if donmus:
        son += "\n\n%s. sahnede karakterin kendi sesi anlaşılır Türkçe çıkmadı; üstüne seslendirme koydum, dudak hareketi tam tutmayabilir." % ", ".join(map(str, donmus))
    son += "\n\nBeğenmediğin sahnenin numarasını ve nasıl olmasını istediğini yaz."
    kan = "Sahneler tek tek ölçüldü: kamera hareketi çıkarılınca karenin ortanca %%%.1f'i değişiyor (donuk resimde %%1'in altında) · %.0f dakikada üretildi" % ((o or {}).get("alan") or 0, (time.time() - t0) / 60)
    (Path(b.calisma) / "kayit.json").write_text(json.dumps({"id": is_.get("id"), "is": {"metin": istek, "tur": is_.get("tur")}, "metin": istek, "durum": "teslim" if gecti else "danisma", "cevap": son, "sure_sn": round(time.time() - t0, 1),
                                                              "motor": {"profil": "film", "denemeler": [], "adimlar": []}, "hareket": o, "kapi": {"gecti": gecti, "eksikler": [] if gecti else ["durgun sahne: %s, benzemeyen kare: %s" % (durgun, benzemeyen)]}}, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"durum": "teslim" if gecti else "danisma", "sonuc": son, "dogrulama": kan, "dogrulama_gecti": gecti, "danisma": None, "dosyalar": [str(tel)]}


def _seslendir(b, d, no, soz):
    from types import SimpleNamespace

    from . import medya
    r = medya.seslendir(SimpleNamespace(calisma=d, degisiklik=[], kanitlar=[]), str(soz), "ses-%02d" % no)
    if not (d / ("ses-%02d.mp3" % no)).is_file():
        raise resim.Hata("Seslendirme olmadı: %s" % r[:200])
