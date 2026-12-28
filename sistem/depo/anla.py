"""2.6.3 — Anladığından emin olmadan «tamam» demez.

İşletme sahibi 25.12.2026: «Saat başı sözünü bilmiyor ama bana tamam diyor. En azından anlamadım demesi lazım. Anlamak problemi çözmenin yarısıdır.»
Sorun: hazır kurallar tanıdığı sözü alıyor, tanımadığını atıyor, sonra «tamam» diyordu. Artık:
* Kuralın açıklayamadığı bir zaman / koşul sözü kaldıysa (SUPHE) ya da cümle karışıksa iş hemen yapılmaz.
* Yapay zekâ cümleyi baştan okur. İkisi aynı şeyi anladıysa yapılır; farklıysa anlaşılan geri söylenip sorulur; eksik varsa tek soru sorulur.
* Yapay zekâya ulaşılamıyorsa kuralın anladığı geri söylenip onay istenir.
* Sorunun cevabı («akşam 6'ya kadar») önceki sözle birleştirilip yeniden anlaşılır."""
import json
import re
import time
from datetime import datetime, timedelta

from . import vt

_GUN2 = r"pazartesi|salı(?!k|n)|çarşamba|perşembe|cuma|cumartesi|pazar(?!ı|a|lık|cı)"
_GUN = r"pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar"
SUPHE = re.compile(r"(?:^|(?<=[\s,.]))(?:her|başla\w*|itibaren|aralık\w*|arayla|aralarla|kadar|boyunca|sürekli|durmadan|sık sık|ara ara|arada|birkaç|defa|kere|kez|tekrar\w*|"
                   r"\d+\s*(?:saat|dakika|dk|gün|hafta|ay|yıl)(?:de|da|te|ta|lik|lık|ler|lar|dir|dır)?|(?:gün|hafta|ay|saat|dakika|yıl)(?:de|da|te|ta) bir|gün aşırı|sonra|önce|evvel|"
                   r"sabah(?:a|ları|tan)?|akşam(?:a|ları|dan)?|öğle(?:n|ne|yin|ye|den)?|gece(?:ye|leri|yarısı)?|yarın\w*|bugün\w*|dün|haftaya|haftalık|günlük|aylık|saatlik|(?:" + _GUN2 + r")\w*|"
                   r"kışın|yazın|(?:ilk|son)?bahar\w*|mevsim\w*|ramazan\w*|bayram\w*|tatil\w*|iftar\w*|sahur\w*|namaz\w*|ezan\w*|bu (?:hafta|ay|yıl)|sonraki|öteki|gün\w*|hafta\w*|ayın|ayda|(?:gelecek|önümüzdeki|geçen) \w+|aras[ıi]\w*|\d{1,2}(?=\s+(?:\d|ile\b|ve\b))|\w{2,}[dt][ıiuü](?:k|kt)[ae]n|hariç|dışında|bitene|olana|gelene|ilk|her\w*|ya da|yahut|veya|belki|galiba|sanırım|mi desem|mı desem|olsun|erken\w*|geç\w*|hatta|yok|değil|hayır|dur|vazgeç\w*|yani|falan|filan|buçu[kğ]\w*|çeyrek|geçe|kala|varken|yokken|\w{2,}(?:ınca|ince|unca|ünce|dığında|diğinde|duğunda|düğünde|tığında|tiğinde|madan|meden|arsa|erse|ırsa|irse|ursa|ürse|mazsa|mezse|madıysa|mediyse)|"
                   r"\d{1,2}[:.]\d{2}|\d{1,2}['’]?(?:de|da|te|ta|e|a|ye|ya|den|dan|ten|tan))(?=$|[\s,.!?])")
_DEGISTI = re.compile(r"\b(?:hatta|yok|dur|daha doğrusu|doğrusu|en iyisi|olmaz|hayır|yanlış|değil)\b")
_HATIRLAT_SAY = re.compile(r"hatırlat|alarm")

ISTEM = """Türkçe konuşan bir kişi yardımcısından hatırlatma istiyor. Sözü sesten yazıldı; dağınık olabilir, konuşurken fikrini değiştirebilir (son kararı geçerlidir). Ne istediğini anla.
Şu an: %s, %s.
Yalnız tek bir JSON ver:
{"ne_zaman": "YYYY-AA-GG SS:DD (ilk çalma) ya da boş", "saatler": ["SS:DD", …] (günde birden çok belli saat varsa HEPSİ; tek saatse boş liste), "tekrar": "yok | her_gun | gunler | ayin_gunu | aralik | gun_araligi", "gunler": [0-6, 0 = pazartesi], "ayin_gunu": 1-31, "gun_araligi": sayı (iki günde bir, gün aşırı = 2; iki haftada bir = 14), "aralik_dk": sayı, "kac_kez": sayı ya da boş (yalnız «3 kere», «5 defa» denirse), "bas": "SS:DD", "bit": "SS:DD ya da boş", "son_gun": "YYYY-AA-GG ya da boş (5 gün boyunca, cumaya kadar…)", "her_gun_mu": true/false, "metin": "neyi hatırlatayım (zaman sözleri olmadan, kişinin sözüyle, kısa)", "yapilamaz": "saatle kurulamayan koşulun YALNIZ kişinin söylediği sözü, açıklama ekleme (eve gelince, yağmur yağarsa, namaz vaktinde…); yoksa boş", "soru": "bir şey gerçekten eksik ya da iki anlama geliyorsa kişiye sorulacak TEK kısa soru, yoksa boş"}
Kurallar: söylenmeyeni uydurma. «saat başı», «1 saat aralıklarla» = aralik, 60. «sabah 8 ve akşam 8'de» = saatler ["08:00","20:00"], bunu sorma. Bitiş söylenmediyse bit boş kalsın, bunu sorma. Bugün o saat geçtiyse ve gün söylenmediyse yarını yaz. Neyi hatırlatacağı ya da ne zaman olduğu hiç belli değilse sor."""
GUN_AD = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


# Hemen yapılabilecek sade söz: TEK ve açık bir zaman öbeği («yarın sabah 8'de», «her cuma 17:00'de», «20 dakika sonra») + ne hatırlatılacağı. Bunun dışındaki her şey yapay zekâya da okutulur.
_SAAT_SOZ = r"(?:saat\s+)?\d{1,2}(?:[:.]\d{2}|\s*buçu[kğ])?\s*['’]?(?:de|da|te|ta|a|e|ya|ye)?(?:\s+gibi)?"
_DILIM = r"(?:(?:sabah|öğlen|öğleden sonra|akşam|gece)\s+)?"
_AYLAR = "ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık"
_SADE = re.compile(r"(?<!\w)(?:(?:yarım|\d+|bir|iki|üç|dört|beş|on|yirmi|otuz|kırk)\s+(?:saat|dakika|dk)\s+sonra|(?:(?:bugün|yarın|öbür gün|haftaya (?:%s)|(?:%s)(?: günü)?|\d{1,2} (?:%s)['’]?(?:ta|te|da|de)?|(?:%s)['’]?(?:ın|in|un|ün)? \d{1,2}['’]?\w{0,6}|her ?gün|her(?= (?:sabah|akşam|gece))|her (?:%s)|hafta içi(?: her ?gün)?|hafta sonları|(?:(?:%s)(?:\s*,\s*|\s+ve\s+)?)+ günleri|her ayın \d{1,2}['’]?\w{0,6})\s+)?%s%s|"
                   r"her ayın \d{1,2}['’]?s?[iıuü]nd[ea])(?!\w)" % (_GUN, _GUN, _AYLAR, _AYLAR, _GUN, _GUN, _DILIM, _SAAT_SOZ))


def sade_mi(ham):
    """Cümlede tek açık zaman öbeği var ve gerisinde zaman / koşul sözü yok."""
    from . import jarvis as J
    t = re.sub(r"[.!?]+\s*$", "", J._sayi_degistir(J.saat_sozu(J.kucuk(ham))))
    m = list(_SADE.finditer(t))
    m = [x for x in m if re.search(r"\d.*(?:['’:.]|de|da|te|ta|gibi|buçu)|sonra|\bsaat \d|ayın", x.group(0))]
    if len(m) != 1:
        return False
    k = re.sub(r"\b(?:hatırlat\w*|alarm kur\w*|bana|egemen|lütfen)\b", " ", t[:m[0].start()] + " " + t[m[0].end():])
    return not SUPHE.search(" ".join(k.split())) and len(k.split()) <= 9


def supheli(n, ham):
    """Kuralın sonucu güvenilir mi? Döner: açıklanamayan söz ya da ''."""
    from . import jarvis as J
    m = J.kucuk(n.get("metin") or "")
    x = SUPHE.search(m)
    if x:
        return x.group(0).strip()
    if not n.get("zaman"):
        return "ne zaman olduğu"
    if str(n.get("tekrar") or "").startswith("ay:") and not re.search(r"\bher ay|\bayın\b|\baylık", J.kucuk(ham)):
        return "bu ay mı, her ay mı olduğu"      # «ay sonunda faturaları kesmeyi»
    if not str(n.get("tekrar") or "").startswith("dk:") and len(J._Saat_R.findall(J._sayi_degistir(J.saat_sozu(J.kucuk(ham))))) > 1 and not _DEGISTI.search(J.kucuk(ham)):
        return "birden çok saat"      # «8'de ve 10'da ve 12'de»
    if str(n.get("tekrar") or "").startswith("dk:"):
        return "" if len(_HATIRLAT_SAY.findall(J.kucuk(ham))) == 1 and len(ham) <= 110 and len(n["metin"].split()) <= 7 else "cümlenin tamamı"
    if not sade_mi(ham) or len(_HATIRLAT_SAY.findall(J.kucuk(ham))) > 1 or len(ham) > 110:
        return "cümlenin tamamı"
    return ""


def tarif(n, simdi=None):
    """«bugün 08:00–22:00 arası saat başı «…»» — anladığını geri söyler."""
    from . import bildirim as BL
    simdi = simdi or datetime.now()
    z = datetime.strptime(n["zaman"], "%Y-%m-%d %H:%M")
    fark = (z.date() - simdi.date()).days
    gun = {0: "bugün", 1: "yarın"}.get(fark) or "%s %s" % (z.strftime("%d.%m.%Y"), GUN_AD[z.weekday()])
    t = str(n.get("tekrar") or "")
    if t.startswith("dk:"):
        a = re.search(r"@(\d\d:\d\d)-(\d\d:\d\d)", t)
        return "%s, %s ile %s arası, %s: «%s»" % (gun if "#" in t else "her gün", a[1], a[2], BL.tekrar_yazi(t, kisa=True), n["metin"])
    if t.startswith("sa:"):
        tek = re.search(r"@(\S{10})>\1$", t)
        return re.sub(" +", " ", "%s, ilki %s saat %s: «%s»" % ((gun + " " if tek else "") + BL.tekrar_yazi(t), "" if tek else gun, z.strftime("%H:%M"), n["metin"]))
    if t:
        return "%s saat %s, ilki %s: «%s»" % (BL.tekrar_yazi(t), z.strftime("%H:%M"), gun, n["metin"])
    return "%s saat %s, bir kez: «%s»" % (gun, z.strftime("%H:%M"), n["metin"])


def _json(s):
    m = re.search(r"\{.*\}", re.sub(r"(?s)<think>.*?</think>", "", str(s or "")), re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except ValueError:
        return None


def coz(j, simdi):
    """Modelin JSON'u → (niyet | None, soru)."""
    from . import bildirim as BL
    if not isinstance(j, dict):
        return None, ""
    if str(j.get("yapilamaz") or "").strip():
        return None, "«%s» sözünü saate çeviremiyorum, öyle hatırlatma kuramam. Saat kaçta hatırlatayım?" % re.split(r"\s+[—–-]\s+", str(j["yapilamaz"]).strip())[0].strip(' "«»')[:80]
    if str(j.get("soru") or "").strip():
        return None, str(j["soru"]).strip()[:200]
    metin = re.sub(r"(?i)\s+(?:diye\s+)?hatırlat(?:mak|mayı|ma)?\s*[.!]?$", "", str(j.get("metin") or "").strip())[:300]
    if not metin:
        return None, "Neyi hatırlatayım?"
    try:
        tk, tur = None, str(j.get("tekrar") or "yok")
        z = datetime.strptime(str(j["ne_zaman"])[:16], "%Y-%m-%d %H:%M") if j.get("ne_zaman") else None
        if tur == "aralik":
            bas = str(j.get("bas") or (z and z.strftime("%H:%M")) or "")[:5]
            bit = str(j.get("bit") or "")[:5] or ("22:00" if bas < "21:00" else "23:59")
            if not re.fullmatch(r"[0-2]\d:[0-5]\d", bas):
                return None, "Saat kaçta başlayayım?"
            if int(j.get("kac_kez") or 0) > 0:      # «10 dakika arayla 3 kere»
                k = datetime.strptime(bas, "%H:%M") + timedelta(minutes=int(j.get("aralik_dk") or 60) * (int(j["kac_kez"]) - 1))
                bit = k.strftime("%H:%M") if k.day == 1 else "23:59"
            g = "" if j.get("her_gun_mu") else "#" + (z or simdi).strftime("%Y-%m-%d")
            tk = BL.tekrar_duzelt("dk:%d@%s-%s%s" % (int(j.get("aralik_dk") or 60), bas, bit, g))
            s = BL.sonraki((datetime.strptime((z or simdi).strftime("%Y-%m-%d ") + bas, "%Y-%m-%d %H:%M") - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M"), tk, simdi)
            if not s:
                return None, "O saatler bugün geçti. Yarın mı başlayayım?"
            z = datetime.strptime(s, "%Y-%m-%d %H:%M")
        elif tur != "ayin_gunu" and (len(j.get("saatler") or []) > 1 or tur == "gun_araligi" or (j.get("son_gun") and tur != "yok")):
            sa = sorted({str(x)[:5] for x in j.get("saatler") or []} or {z.strftime("%H:%M")} if z or j.get("saatler") else set())
            if not sa or not all(re.fullmatch(r"[0-2]\d:[0-5]\d", x) for x in sa):
                return None, "Saat kaçta hatırlatayım?"
            ilk = (z or simdi).strftime("%Y-%m-%d")
            if tur == "gunler" and not j.get("gunler"):
                return None, "Hangi günler hatırlatayım?"
            tk = "sa:" + ",".join(sa) + ("*%d" % int(j.get("gun_araligi") or 2) if tur == "gun_araligi" else "") + ("!" + ",".join(str(int(x)) for x in j["gunler"]) if tur == "gunler" else "") + "@" + ilk
            tk = BL.tekrar_duzelt(tk + (">" + ilk if tur == "yok" else ">" + str(j["son_gun"])[:10] if j.get("son_gun") else ""))
            s = BL.sonraki((datetime.strptime(ilk, "%Y-%m-%d") - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M"), tk, simdi)
            if not s:
                return None, "O saatler geçti. Yarın mı hatırlatayım?"
            z = datetime.strptime(s, "%Y-%m-%d %H:%M")
        elif tur in ("her_gun", "gunler", "ayin_gunu"):
            if z is None:
                return None, "Saat kaçta hatırlatayım?"
            tk = "0,1,2,3,4,5,6" if tur == "her_gun" else BL.tekrar_duzelt(",".join(map(str, j.get("gunler") or []))) if tur == "gunler" else BL.tekrar_duzelt("ay:%d" % int(j.get("ayin_gunu")))
            if not tk:
                return None, "Hangi günler hatırlatayım?"
            z = datetime.strptime(BL.sonraki((simdi - timedelta(days=1 if not tk.startswith("ay:") else 40)).replace(hour=z.hour, minute=z.minute).strftime("%Y-%m-%d %H:%M"), tk, simdi), "%Y-%m-%d %H:%M")
        if z is None:
            return None, "Ne zaman hatırlatayım?"
        if z <= simdi:
            return None, "Saat %s geçti. Yarın mı hatırlatayım?" % z.strftime("%H:%M")
        return {"tur": "hatirlat", "zaman": z.strftime("%Y-%m-%d %H:%M"), "tekrar": tk, "metin": metin[:1].replace("i", "İ").upper() + metin[1:], "bitis_soylendi": bool(j.get("bit")), "degistirir": False}, ""
    except (KeyError, TypeError, ValueError, BL.Hata):
        return None, ""


_HARIC = re.compile(r"((?:(?:%s)(?:\s*(?:,|ve|ile)\s*)?)+)\s*(?:günleri|günü)?\s*(?:hariç|dışında)" % _GUN)


def haric_duzelt(j, metin):
    """«cumartesi hariç her gün»: günleri program hesaplar (yapay zekâ bunu «hafta içi» sanmıştı)."""
    from . import jarvis as J
    m = _HARIC.search(J.kucuk(metin))
    if isinstance(j, dict) and m and j.get("tekrar") in ("her_gun", "gunler", "yok"):
        cik = {i for i, g in enumerate(GUN_AD) if re.search(r"(?<!\w)%s(?!\w)" % J.kucuk(g), m.group(1))}
        if cik and len(cik) < 7:
            return dict(j, tekrar="gunler", gunler=[i for i in range(7) if i not in cik])
    return j


def modele_sor(metin, kim, simdi):
    from . import ekip as EP
    from . import jarvis as J
    if not J._pc_durum().get("cevrimici"):
        return None
    x = EP.hizli({"soru": metin, "gecmis": [], "sistem": ISTEM % (simdi.strftime("%Y-%m-%d %H:%M"), GUN_AD[simdi.weekday()])}, kim, 25)
    return _json(x.get("sonuc")) if x else None


def _ayni(a, b):
    from . import jarvis as J
    k = lambda s: {w[:5] for w in re.findall(r"\w+", J.kucuk(s)) if len(w) > 2}      # noqa: E731
    return a["zaman"] == b["zaman"] and (a.get("tekrar") or "") == (b.get("tekrar") or "") and (k(a["metin"]) == k(b["metin"]) or len(k(a["metin"]) & k(b["metin"])) >= .6 * max(1, len(k(a["metin"]) | k(b["metin"]))))


YARIM_SN = 240


def yarim_yaz(oturum, metin):
    with vt.Islem() as c:
        vt.ayar_yaz(c, "jarvis_yarim", {"oturum": oturum, "metin": metin[:900], "t": time.time()} if metin else None)


def yarim_al(oturum, metin):
    """Az önce sorduğumuz sorunun cevabıysa önceki sözle birleştirir; değilse None. Yeni bir istek (ya da «vazgeç») eskisini kapatır."""
    from . import jarvis as J
    y = vt.ayar_oku("jarvis_yarim")
    if not isinstance(y, dict) or y.get("oturum") != oturum:
        return None
    yarim_yaz(oturum, None)
    k = J.kucuk(metin)
    if time.time() - float(y.get("t") or 0) > YARIM_SN or re.search(r"\b(?:vazgeç\w*|boş ver|boşver|iptal|gerek yok|istemiyorum)\b", k) or len(metin) > 160:
        return None
    if _HATIRLAT_SAY.search(k) and J.niyet(metin).get("zaman"):
        return None      # kendi başına tam bir istek
    return "%s\n(Soruma cevabı: %s)" % (y["metin"], metin)


def J_kucuk(x):
    from . import jarvis as J
    return J.kucuk(x)


def hatirlat(n, metin, kim, simdi=None, sor=None):
    """Döner: ("yap", niyet) | ("onay", niyet, söz) | ("sor", soru)."""
    simdi = simdi or datetime.now()
    birlesik = "(Soruma cevabı:" in metin
    if not birlesik and n and n.get("zaman") and n["zaman"] > simdi.strftime("%Y-%m-%d %H:%M") and not supheli(n, metin):      # geçmişe kurulan hatırlatma hiç çalmaz
        return ("yap", n)
    try:
        j = (sor or modele_sor)(metin, kim, simdi)
    except Exception:      # noqa: BLE001 — yapay zekâya ulaşılamadı: kuralın anladığı onaya sunulur
        j = None
    m, soru = coz(haric_duzelt(j, metin), simdi)
    if m:
        if n and n.get("zaman") and not birlesik and _ayni(n, m):
            return ("yap", m)
        return ("onay", m, "Şöyle anladım: %s. Doğru mu?" % tarif(m, simdi))
    if soru:
        k = str((n or {}).get("metin") or "")      # 2.6.40 (söz A21): «kitabı almayı, bir de Mehmet'i aramayı» → ikisini de aldığını göstersin
        if k and k != "Hatırlatma" and not SUPHE.search(J_kucuk(k)) and J_kucuk(k)[:12] not in J_kucuk(soru):
            soru = "«%s» için: %s" % (k[:90], soru)
        return ("sor", soru)
    if n and n.get("zaman") and n["zaman"] <= simdi.strftime("%Y-%m-%d %H:%M"):
        return ("sor", "Saat %s geçti. Yarın mı hatırlatayım, yoksa başka bir saatte mi?" % n["zaman"][11:])
    if n and n.get("zaman") and not birlesik:
        s = supheli(n, metin)
        return ("onay", n, "Emin olamadım%s. Şöyle anladım: %s. Doğru mu?" % ("" if s in ("cümlenin tamamı", "ne zaman olduğu", "birden çok saat", "bu ay mı, her ay mı olduğu") else " («%s» sözünü çözemedim)" % s, tarif(n, simdi)))
    return ("sor", "Bunu tam anlayamadım. Neyi, ne zaman hatırlatayım? Örnek: «yarın 8'den 18'e kadar saat başı su içmeyi hatırlat».")
