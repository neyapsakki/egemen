"""Beceriler — açık «Agent Skills» standardı (SKILL.md; agentskills.io). İşletme sahibi 21.12.2026: «senin faydalandığın bütün
skill'lerden ben de faydalanayım, sisteme entegre et.»

Bir beceri = bir klasör:  <ad>/SKILL.md (başta YAML: name, description; altında talimat) + isteğe bağlı scripts/, references/, assets/.
Aynı klasörler Claude Code, OpenCode, Codex, Goose gibi araçlarla da uyumludur («bir kez yaz, her yerde kullan»).

İlerlemeli yükleme (standardın önerdiği): modele başta yalnız ad + açıklama listesi gider (beceri başına ~100 kelime-parçası);
gövde ancak model «beceri_ac» aracıyla açınca okunur; ek dosyalar gerekince dosya_oku ile. Açılan beceri bağlam sıkıştırmasında silinmez.

Nereden okunur (yalnız kullanıcının kendi klasörleri — indirilen bir projenin içindeki beceriler OKUNMAZ):
  program\\bilgin_ekip\\yetenekler\\…  (2.2: programla gelen, elle yazılmış uzmanlıklar: Excel, Linux, sanal bilgisayar, 3 boyut…)
  BilginEkip\\beceriler\\…            (kurulanlar, öğrenilenler; eski tek dosyalık .md beceriler de)
  %USERPROFILE%\\.agents\\skills\\…   (öteki ajanlarla ortak klasör)
Kurulan her becerinin kaynağı, sürümü (commit) ve dosya özetleri beceriler.lock'ta tutulur (bkz. pazar.py)."""
import math
import os
import re
import time
from pathlib import Path

from . import ayar

_DUR = set("ve veya ile bir bu şu o da de için gibi çok daha en ne mi mı mu mü ki ise ama fakat the a an of to in on for and or is".split())
AD_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def kelimeler(m):
    m = (m or "").replace("İ", "i").replace("I", "ı").lower()
    return [w for w in re.findall(r"[a-zçğıöşü0-9_#+.]{2,}", m) if w not in _DUR]


def on_bilgi(metin):
    """SKILL.md başındaki YAML'ın sade okuyucusu (name, description, license, metadata…; çok satırlı > ve | dahil)."""
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---\s*\n?", metin, re.S)
    if not m:
        return {}, metin
    d, anahtar, cok = {}, None, []
    for satir in m.group(1).splitlines():
        a = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", satir)
        if a and not satir.startswith((" ", "\t")):
            if anahtar and cok:
                d[anahtar] = " ".join(x.strip() for x in cok).strip()
            anahtar, deger, cok = a.group(1), a.group(2).strip(), []
            if deger in (">", "|", ">-", "|-"):
                continue
            d[anahtar] = deger.strip("\"'")
            anahtar = None if deger else anahtar
        elif anahtar is not None:
            cok.append(satir)
    if anahtar and cok:
        d[anahtar] = " ".join(x.strip() for x in cok).strip()
    return d, metin[m.end():]


YETENEK = Path(__file__).resolve().parent / "yetenekler"


def koklar():
    return [YETENEK, ayar.BECERILER, Path(os.environ.get("USERPROFILE") or Path.home()) / ".agents" / "skills"]


def katalog():
    """Bütün beceriler: {ad: {ad, aciklama, yol (SKILL.md ya da .md), klasor, tur}}. Sonraki kök öncekini ezer."""
    k = {}
    for kok in koklar():
        if not kok.is_dir():
            continue
        for p in sorted(kok.glob("*.md")):      # eski biçim: tek dosya (öğrenilmiş talimatlar)
            try:
                d, govde = on_bilgi(p.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
            ad = (d.get("name") or d.get("ad") or p.stem)[:64]
            k[ad] = {"ad": ad, "aciklama": (d.get("description") or govde.strip().split("\n\n")[0])[:500], "yol": p, "klasor": None, "tur": "tek"}
        for p in sorted(kok.glob("**/SKILL.md")):
            if len(p.relative_to(kok).parts) > 5 or any(x.startswith(".") or x in ("node_modules", "_karantina") for x in p.relative_to(kok).parts[:-1]):
                continue
            try:
                d, _ = on_bilgi(p.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
            ad = (d.get("name") or p.parent.name).strip()[:64]
            if not d.get("description"):
                continue      # standart: açıklamasız beceri yüklenmez (model ne zaman kullanacağını bilemez)
            k[ad] = {"ad": ad, "aciklama": d["description"][:1024], "yol": p, "klasor": p.parent, "tur": "klasor",
                     "lisans": d.get("license", ""), "tetik": d.get("tetik", ""), "ek": str(d.get("ek") or "").lower() in ("evet", "true", "1"), "oncelik": int(d.get("oncelik") or 0) if str(d.get("oncelik") or "0").isdigit() else 0,
                     "yerine": [x.strip() for x in (d.get("yerine") or "").split(",") if x.strip()]}
    return k


def _bm25(sorgu, belgeler):
    N = len(belgeler)
    if not N:
        return []
    df = {}
    for d in belgeler:
        for w in set(d):
            df[w] = df.get(w, 0) + 1
    ort = sum(len(d) for d in belgeler) / max(1, N)
    puan = []
    for i, d in enumerate(belgeler):
        tf, s = {}, 0.0
        for w in d:
            tf[w] = tf.get(w, 0) + 1
        for w in set(sorgu):
            if w in tf:
                idf = math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5))
                s += idf * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * len(d) / max(1, ort)))
        puan.append((s, i))
    return sorted(puan, reverse=True)


def katalog_istemi(metin, en_cok=30):
    """Sistem istemine eklenecek <available_skills> bloğu (çoksa işe en yakın 30'u)."""
    k = list(katalog().values())
    if not k:
        return "", []
    if len(k) > en_cok:
        p = _bm25(kelimeler(metin), [kelimeler(x["ad"] + " " + x["aciklama"]) for x in k])
        k = [k[i] for _, i in p[:en_cok]]
    satir = ["<available_skills>"]
    for x in k:
        satir.append("<skill><name>%s</name><description>%s</description></skill>" % (x["ad"], x["aciklama"].replace("<", "‹")))
    satir.append("</available_skills>")
    yazi = ("\n\nBECERİLER: Aşağıdakiler kullanıcının kurduğu becerilerdir (uzman talimatları). İş bunlardan birine uyuyorsa ÖNCE "
            "«beceri_ac» aracıyla aç ve talimatına uy; beceri bir betik (scripts/…) söylüyorsa onu komut aracıyla çalıştır.\n" + "\n".join(satir))
    return yazi, [x["ad"] for x in k]


def sec(metin, n=2, k=None):
    """2.2 — İşe uyan beceriler, KESİN kuralla (model tahmini yok): önce «/beceri-adı», sonra becerinin kendi «tetik» kalıbı.
    En çok 2 (ölçüm: işe 2–3 odaklı beceri en iyisi; dörtten sonrası ve yanlış beceri başarıyı düşürüyor). Tetiklenen yoksa boş döner."""
    k = katalog() if k is None else k
    metin = metin or ""
    m = re.match(r"^\s*/([a-z0-9][a-z0-9-]*)\b", metin)
    secili = [m.group(1)] if m and m.group(1) in k else []
    kucuk = metin.replace("İ", "i").replace("I", "ı").lower()
    adaylar = []
    for ad, x in k.items():
        if not x.get("tetik") or ad in secili:
            continue
        try:
            b = {y.group(0) for y in re.finditer(x["tetik"], kucuk)}
        except re.error:
            continue
        if b:
            adaylar.append((x["oncelik"], len(b), ad))
    # 2.5.7: «ek» beceri kısa bir bilgi kartıdır (işletme kuralları); işi yaptıran beceriyi dışarıda bırakmaz, sona eklenir
    for ek, _, _, ad in sorted(((bool(k[a[2]].get("ek")),) + a for a in adaylar), key=lambda a: (a[0], -a[1], -a[2], a[3])):
        if len(secili) >= n + ek:
            break
        if any(ad in k[s].get("yerine", []) for s in secili):
            continue
        secili.append(ad)
    return secili


_ORNEK = re.compile(r"«[^«»]{1,400}»")


def ornek_disi(metin):
    """2.9.24: «kasada 1200 eksik var» gibi tırnak içindeki ÖRNEK söz işin konusu değildir (iş 244: not işine «işletme hesabı» uzmanlığı ve dersleri geliyordu).
    Tırnak dışında işi anlatacak kadar yazı kalıyorsa örnekler konu seçiminde sayılmaz."""
    k = _ORNEK.sub(" ", metin or "")
    return k if len(k.split()) >= 40 else metin


def is_istemi(metin, sinir=9000):
    """Seçilen becerilerin gövdesi + geri kalanların kısa listesi. Döner: (yazı, seçilen adlar)."""
    k = katalog()
    metin = ornek_disi(metin)
    secili = sec(metin, k=k)
    parca = []
    for ad in secili:
        g = ac(ad)
        if g:
            parca.append(g if len(g) <= sinir else g[:sinir] + "\n… (devamı için bilgin_beceri_ac)\n</skill_content>")
    gizli = {y for s in secili for y in k[s].get("yerine", [])}
    kalan = [x for a, x in k.items() if a not in secili and a not in gizli]
    if len(kalan) > 12:
        p = _bm25(kelimeler(metin), [kelimeler(x["ad"] + " " + x["aciklama"]) for x in kalan])
        kalan = [kalan[i] for s_, i in p[:12]]
    yazi = ""
    if parca:
        yazi += "\n\nUZMANLIK TALİMATI (bu iş için seçildi; adımlarına uy):\n" + "\n".join(parca)
    if kalan:
        yazi += "\n\nÖteki beceriler (gerekirse bilgin_beceri_ac ile aç): " + "; ".join(
            "%s — %s" % (x["ad"], re.sub(r"\s+", " ", x["aciklama"])[:90]) for x in kalan)
    return yazi, secili


def ac(ad):
    """Becerinin gövdesi + klasöründeki dosyaların listesi (model gerekirse dosya_oku ile okur)."""
    x = katalog().get(ad)
    if not x:
        return None
    t = x["yol"].read_text(encoding="utf-8", errors="replace")
    _, govde = on_bilgi(t)
    dosyalar = ""
    if x["klasor"]:
        l = [str(p.relative_to(x["klasor"])).replace("\\", "/") for p in sorted(x["klasor"].rglob("*")) if p.is_file() and p.name != "SKILL.md"][:80]
        dosyalar = "\nBecerinin klasörü: %s\nDosyaları (göreli yollar bu klasöre göre): %s" % (x["klasor"], ", ".join(l) or "-")
    return '<skill_content name="%s">\n%s%s\n</skill_content>' % (ad, govde.strip(), dosyalar)


# ------------------------------------------------------------------ öğrenilen beceriler (talimatla başarılan işler)
def bul(metin, n=3):
    """Öğrenilmiş (tek dosya) becerilerden işe en yakın n tanesi — kendiliğinden istemde verilir."""
    l = [x for x in katalog().values() if x["tur"] == "tek" or (x["klasor"] and x["klasor"].name.startswith("ogrenilen-"))]
    if not l:
        return []
    metinler = [x["yol"].read_text(encoding="utf-8", errors="replace") for x in l]
    p = _bm25(kelimeler(metin), [kelimeler(t) for t in metinler])
    return [(l[i]["ad"], on_bilgi(metinler[i])[1]) for s, i in p[:n] if s > 1.0]


def hepsi():
    return [(x["yol"], x["ad"], x["yol"].read_text(encoding="utf-8", errors="replace")) for x in katalog().values()]


def kaydet(ad, govde, kaynak=""):
    """Talimatla başarılan işi standart biçimde (klasör + SKILL.md) saklar."""
    ayar.BECERILER.mkdir(parents=True, exist_ok=True)
    kisa = re.sub(r"[^a-z0-9]+", "-", ad.lower().replace("ı", "i").replace("ş", "s").replace("ğ", "g").replace("ü", "u")
                  .replace("ö", "o").replace("ç", "c")).strip("-")[:40] or "beceri"
    adi = "ogrenilen-%s-%s" % (time.strftime("%Y%m%d%H%M"), kisa)
    k = ayar.BECERILER / adi
    k.mkdir(parents=True, exist_ok=True)
    aciklama = ("Kullanıcının onayladığı yöntem: %s. Benzer bir iş gelince bu talimatı kullan." % ad.replace("\n", " "))[:1000]
    p = k / "SKILL.md"
    p.write_text("---\nname: %s\ndescription: %s\nmetadata:\n  kaynak: %s\n  tarih: %s\n---\n\n%s\n" % (
        adi, aciklama.replace(":", " -"), kaynak, time.strftime("%Y-%m-%d %H:%M"), govde.strip()), encoding="utf-8")
    return p
