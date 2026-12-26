"""2.3 — Anayasal kabiliyet 7: başarılı işten BECERİ çıkarma («bir kez iyi yaptığını sonra hep öyle yapsın»).

Ders defteri (dersler.py) hatadan öğrenir; burası BAŞARIDAN öğrenir. Akış:
1. İş program kontrolünden (test / denetçi programı / doğrulama komutu; modelin kendi sözü yetmez) geçtiyse, açıkta madde kalmadıysa ve sıradan bir soru değilse,
   gerçekten çalışmış adımlarından kısa bir yöntem yazılır → «aday» beceri.
2. Benzer iş gelince yöntem modele hazır verilir. O iş de İLK kontrolde geçerse «yaradı» artar; ikinci başarıda beceri KALICI olur.
3. Yöntem verildiği hâlde iş ilk kontrolde kalırsa «yaramadı» artar; adayda 1, kalıcıda 3 (ve yarayandan çoksa) olunca emekli edilir (çöp klasörüne;
   geri alınabilir). Böylece kötü yöntem yerleşmez — ölçümlerde denetimsiz «kendi yazdığı beceri» zararlı çıkmıştı.
4. Aynı konuda ikinci beceri açılmaz; var olanın sayacı işler.

Beceriye giremeyenler: işte GERÇEKTEN çalıştırılmamış komut, yasak komut, kişisel bilgi, bu işe özel dosya yolu."""
import difflib
import fnmatch
import json
import logging
import re
import shutil
import sqlite3
import threading
import time

from . import ayar, guvenlik
from .beceri import kelimeler

log = logging.getLogger("ekip.basari")
_kilit = threading.Lock()
EN_COK = 200
ON = "basari-"

ISTEM = """Bir iş başarıyla bitti ve kesin kontrolden geçti. Aşağıdaki GERÇEK adımlara bakarak, SONRAKİ benzer işlerde aynen izlenecek kısa bir yöntem yaz.
Kurallar:
- Türkçe, emir kipi, en çok 8 adım. Her adım somut: hangi araç / hangi kitaplık / hangi ayar, neye dikkat edildi, nasıl doğrulandı.
- Yalnız kayıtta GERÇEKTEN yapılmış şeyleri yaz; tahmin ve genel öğüt («dikkatli ol») yazma. İşe yaramayan denemeyi «dikkat»e yaz.
- Bu işe özel dosya adı, kişi adı, tarih, tutar yazma; yerine <girdi dosyası>, <çıktı dosyası> gibi yaz.
- «ne_zaman»: bu yöntemin hangi tür işlerde kullanılacağı, tek cümle, işi anlatan anahtar sözcüklerle.
- Şunları ASLA yazma (programın kendisi yapıyor, işi uzatıyor): ayrı kanıt / doğrulama betiği yazmak, M1-M2 diye madde saydırmak, alfabe denetimi, süreç kapatmak, arka planda sunucu başlatmak,
  her bağlantıyı yeniden sorgulamak, ortamı uzun uzun yoklamak, sonucu ikinci kez denemek. Yöntem işi KISALTMALI: en kısa yoldan bitiren adımlar.
- İş tek adımlık / sıradan ise ve yeniden kullanılacak bir yöntem yoksa {"bos": true} döndür.
Yalnız JSON: {"ad":"en çok 5 sözcük","ne_zaman":"…","adimlar":["…"],"komutlar":["yeniden kullanılacak komut kalıbı"],"dogrulama":"nasıl kanıtlanır","dikkat":["…"]}"""


# 2.5.8 (24.12.2026): öğrenilmiş yöntemler okununca görüldü — «sunucuyu Get-Process python | Stop-Process -Force ile kapat» (bütün python'lar, ekibin kendisi dâhil), «dogrula.py yaz,
# M1…M8», «alfabe kontrolü», «her bağlantıyı yeniden sorgula». Bir kez olmuş her şey yöntem sayılıp «aynen izle» diye veriliyordu; işler bu yüzden uzuyordu.
ISRAF = re.compile(
    r"stop-process|taskkill|get-process|\bkill\b|start-process|http\.server|subprocess\.popen|arka planda (?:başlat|baslat)|start-sleep|"
    r"(?:doğrulama|dogrulama|kanıt|kanit|doğrula|dogrula)[ >]*(?:betiğ|betig|script|\.py|\.sh)|dogrula\.(?:py|sh)|<do[gğ]rul[^>]*>|\bM(?:\d|#|\.\.)|alfabe|allowlist|\\x00-\\x7F|u\+x|"
    r"invoke-webrequest|useragent|user-agent|(?:yeniden|tekrar|ikinci kez) (?:çalıştırıp|koşup|koşturup)|bağımsız ikinci|"
    r"en az (?:iki|üç|dört) farklı|farklı (?:girdi|argüman) (?:setleri|kümeleri)|ortamı (?:yokla|sabitle)|(?:yeniden|tekrar) teyit|"
    r"localhost:\d|http sunucusu kur|doğrulamayı dosya olarak|her madde(?:yi|ye| için| ayrı)|regex ile (?:çıkar|say)|(?:madde|bağlantı|kaynakça) (?:sayısı|adedi)", re.I)


def sadele(govde):
    """Öğrenilmiş yöntemden boşa zaman harcatan ya da zararlı adımları çıkarır. Geriye iki adımdan az kalırsa '' (yöntem kullanılmaz)."""
    m = re.search(r"(?s)^(.*?## Adımlar\n)(.*?)(?=\n## |\Z)", govde)
    if not m:
        return govde
    ad = [re.sub(r"^\d+\.\s*", "", x) for x in m[2].strip().split("\n") if x.strip() and not ISRAF.search(x)][:6]
    if len(ad) < 2:
        return ""
    s = m[1] + "\n".join("%d. %s" % (i, x) for i, x in enumerate(ad, 1)) + "\n"
    for b, g in re.findall(r"(?s)\n## ([^\n]+)\n(.*?)(?=\n## |\Z)", govde[m.end():]):
        l = [x for x in g.strip().split("\n") if x.strip() and not ISRAF.search(x)]
        if [x for x in l if not x.startswith("```")]:
            s += "\n## %s\n%s\n" % (b, "\n".join(l))
    return s


def _vt():
    v = sqlite3.connect(str(ayar.KOK / "basarilar.db"), timeout=10)
    v.execute("CREATE TABLE IF NOT EXISTS beceri (ad TEXT PRIMARY KEY, baslik TEXT, imza TEXT, tur TEXT, durum TEXT, yaradi INTEGER DEFAULT 0, yaramadi INTEGER DEFAULT 0, "
              "olusma REAL, son REAL, is_id TEXT, istek TEXT)")
    return v


def _kok(w):
    return w[:5]


def imza(metin):
    return sorted({_kok(w) for w in kelimeler(re.sub(r"[\w.-]+\.(\w{2,4})\b", r" \1 ", metin or "")) if len(w) > 2 and not w.isdigit()})


def benzerlik(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(1, min(len(a), len(b))) if len(a & b) >= 3 else 0.0


def bul(metin, tur=""):
    """İşe uyan en yakın öğrenilmiş yöntem: (ad, gövde, durum) ya da None. Yanlış yöntem başarıyı düşürdüğü için eşik yüksektir."""
    im = imza(metin)
    with _kilit:
        v = _vt()
        try:
            l = v.execute("SELECT ad, imza, tur, durum, yaradi, yaramadi FROM beceri WHERE durum <> 'emekli'").fetchall()
        finally:
            v.close()
    en = None
    for ad, i, t, d, y, z in l:
        p = benzerlik(im, json.loads(i))
        esik = 0.45 if d == "kalici" else 0.55
        if p < esik or (t and tur and t != tur and "otomatik" not in (t, tur)):
            continue
        p += min(0.2, 0.05 * (y - z))
        if en is None or p > en[0]:
            en = (p, ad, d)
    if not en:
        return None
    f = ayar.BECERILER / en[1] / "SKILL.md"
    if not f.is_file():      # kullanıcı elle silmiş: defterden de düşsün
        _durum(en[1], "emekli")
        return None
    from .beceri import on_bilgi
    g = sadele(on_bilgi(f.read_text(encoding="utf-8", errors="replace"))[1].strip())
    if not g:
        emekli(en[1])
        return None
    return en[1], g.strip(), en[2]


def istem_parcasi(x):
    return ("\n\nDAHA ÖNCE BAŞARILAN YÖNTEM (benzer bir iş %s böyle yapıldı ve kesin kontrolden geçti; uyuyorsa bu yoldan git, uymuyorsa bırak; kısaltabiliyorsan kısalt):\n%s" % (
        "birkaç kez" if x[2] == "kalici" else "bir kez", x[1][:3500]))


def _durum(ad, d):
    with _kilit:
        v = _vt()
        try:
            v.execute("UPDATE beceri SET durum = ?, son = ? WHERE ad = ?", (d, time.time(), ad))
            v.commit()
        finally:
            v.close()


def sonuc(ad, ilk_gecti):
    """Yöntem verilen işin İLK kesin kontrol sonucu. Döner: yeni durum ('kalici' olduysa / 'emekli' olduysa haber verilir) ya da ''."""
    if not ad:
        return ""
    with _kilit:
        v = _vt()
        try:
            v.execute("UPDATE beceri SET %s = %s + 1, son = ? WHERE ad = ?" % (("yaradi",) * 2 if ilk_gecti else ("yaramadi",) * 2), (time.time(), ad))
            r = v.execute("SELECT durum, yaradi, yaramadi FROM beceri WHERE ad = ?", (ad,)).fetchone()
            v.commit()
        finally:
            v.close()
    if not r:
        return ""
    d, y, z = r
    if ilk_gecti and d == "aday" and y > z:
        _durum(ad, "kalici")
        return "kalici"
    if not ilk_gecti and ((d == "aday" and z > y) or (z >= 3 and z > y)):
        emekli(ad)
        return "emekli"
    return ""


def emekli(ad):
    k = ayar.BECERILER / ad
    if k.is_dir() and ad.startswith(ON):
        h = ayar.COP / time.strftime("%Y-%m-%d_%H%M%S") / ad
        h.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(k), str(h))
    _durum(ad, "emekli")


def liste():
    with _kilit:
        v = _vt()
        try:
            l = v.execute("SELECT ad, baslik, durum, yaradi, yaramadi, olusma FROM beceri ORDER BY olusma DESC").fetchall()
        finally:
            v.close()
    return [dict(zip(("ad", "baslik", "durum", "yaradi", "yaramadi", "olusma"), x)) for x in l]


# ------------------------------------------------------------------ çıkarma
def _yasak(k):
    from .kodcu import YASAK_KOMUT
    return any(fnmatch.fnmatch(k.strip().lower(), y.lower()) for y in YASAK_KOMUT)


def komut_gercek(k, calisan):
    """Yöntemdeki komut işte gerçekten başarıyla çalışmış bir komuta benziyor mu? (<girdi> gibi yer tutucular serbest)"""
    s = lambda x: re.sub(r"\s+", " ", re.sub(r"<[^>]*>|\"[^\"]*\"|'[^']*'|\S*[\\/]\S*|\S+\.\w{2,4}\b", "§", x)).strip()      # noqa: E731
    a = s(k)
    ozel = set(re.findall(r"(?<!\S)--?[A-Za-z][\w-]*", k)) | {x.lower() for x in re.findall(r"[\w-]+\.(?:py|js|ps1|sh|cmd|bat|exe)\b", k)}      # seçenek ve betik adı uydurulamaz
    calisan = [c for c in calisan if all(o in c or o in c.lower() for o in ozel)]
    return any(s(c).split(" ")[:1] == a.split(" ")[:1] and difflib.SequenceMatcher(None, a, s(c)).ratio() >= 0.55 for c in calisan)


def _temiz(m, calisma=""):
    m = str(m or "")
    for y in (str(calisma), str(calisma).replace("\\", "/")):
        if len(y) > 3:
            m = m.replace(y, "<iş klasörü>")
    m = re.sub(r"[A-Za-z]:\\Users\\[^\\\s\"']+", "<kullanıcı klasörü>", m)
    m = re.sub(r"/(?:home|Users)/[^/\s\"']+", "<kullanıcı klasörü>", m)
    return re.sub(r"[ \t]+", " ", guvenlik.gizli_temizle(m)).strip()


def yaz(j, is_, calisan, calisma=""):
    """Modelin verdiği JSON'dan denetimden geçmiş SKILL.md üretir. Döner: (ad, başlık) ya da None."""
    if not isinstance(j, dict) or j.get("bos"):
        return None
    bas = _temiz(j.get("ad"))[:60].strip(" .\"'")
    nez = _temiz(j.get("ne_zaman")).replace("\n", " ")[:400]
    adim = [_temiz(x, calisma)[:500] for x in (j.get("adimlar") or []) if isinstance(x, str) and len(x.strip()) >= 12][:8]
    if len(bas) < 4 or len(nez) < 15 or len(adim) < 2:
        return None
    kom = [_temiz(x, calisma)[:400] for x in (j.get("komutlar") or []) if isinstance(x, str) and x.strip()]
    kom = [x for x in kom if not _yasak(x) and not guvenlik.komut_riski(x) and komut_gercek(x, calisan)][:5]
    adim = [x for x in adim if not any(_yasak(y) for y in re.findall(r"`([^`]+)`", x))]
    dik = [_temiz(x, calisma)[:300] for x in (j.get("dikkat") or []) if isinstance(x, str) and len(x.strip()) > 8][:4]
    dog = _temiz(j.get("dogrulama"), calisma)[:400]
    s = bas.lower().translate(str.maketrans("ışğüöç", "isguoc"))
    ad = ON + (re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "yontem")
    k, i = ayar.BECERILER / ad, 2
    while k.exists():
        k, i = ayar.BECERILER / ("%s-%d" % (ad, i)), i + 1
    govde = "# %s\n\n**Ne zaman:** %s\n\n## Adımlar\n%s\n" % (bas, nez, "\n".join("%d. %s" % (n + 1, x) for n, x in enumerate(adim)))
    if kom:
        govde += "\n## Bu işte çalışmış komutlar\n```\n%s\n```\n" % "\n".join(kom)
    if dog:
        govde += "\n## Doğrulama\n%s\n" % dog
    if dik:
        govde += "\n## Dikkat\n%s\n" % "\n".join("- " + x for x in dik)
    govde = sadele(govde)
    if not govde:
        return None
    g = ayar.BECERILER / (".yeni-" + k.name)
    shutil.rmtree(g, ignore_errors=True)
    g.mkdir(parents=True)
    (g / "SKILL.md").write_text("---\nname: %s\ndescription: %s\nmetadata:\n  kaynak: basarili is %s\n  tarih: %s\n---\n\n%s" % (
        k.name, (bas + " — " + nez).replace(":", " -").replace("\n", " ")[:900], is_.get("id"), time.strftime("%Y-%m-%d %H:%M"), govde), encoding="utf-8")
    g.replace(k)
    with _kilit:
        v = _vt()
        try:
            im = imza((is_.get("metin") or "")[:1500] + " " + bas + " " + nez)
            v.execute("INSERT OR REPLACE INTO beceri (ad, baslik, imza, tur, durum, olusma, son, is_id, istek) VALUES (?, ?, ?, ?, 'aday', ?, ?, ?, ?)",
                      (k.name, bas, json.dumps(im, ensure_ascii=False), is_.get("tur") or "", time.time(), time.time(), str(is_.get("id") or ""), guvenlik.gizli_temizle((is_.get("metin") or "")[:300])))
            v.commit()
            fazla = [r[0] for r in v.execute("SELECT ad FROM beceri WHERE durum <> 'emekli' ORDER BY CASE durum WHEN 'kalici' THEN 1 ELSE 0 END DESC, (yaradi - yaramadi) DESC, son DESC LIMIT -1 OFFSET ?", (EN_COK,))]
        finally:
            v.close()
    for a in fazla:
        emekli(a)
    return k.name, bas


def deger_mi(kayit, k_):
    """Yöntem çıkarmaya değer mi: program kontrolü geçti, açıkta madde yok, gerçek emek (en az 3 başarılı araç adımı) var. 2.5.8: dolambaçlı iş (3'ten çok tur) örnek alınmaz."""
    if len(kayit.get("denemeler") or []) > 3:
        return False
    return bool(k_.get("gecti") and k_.get("test_var") and k_.get("gecen") and not k_.get("belirsiz") and not k_.get("kanitsiz")) and sum(1 for a in kayit.get("adimlar") or [] if not a.get("hata")) >= 3


def cikar(is_, model, kayit, k_, calisma=""):
    """Başarılı işten yöntem. Döner: (ad, başlık) ya da None. Benzeri varsa yenisi açılmaz."""
    if model is None or not deger_mi(kayit, k_):
        return None
    x = bul(is_.get("metin") or "", is_.get("tur") or "")
    if x:
        return None
    ad = kayit.get("adimlar") or []
    calisan = [a["hedef"] for a in ad if a["arac"] in ("bash", "shell") and not a.get("hata") and a.get("hedef")]
    satir = []
    for a in ad[-45:]:
        satir.append("%s %s %s%s" % ("✘" if a.get("hata") else "✔", a["arac"], a["hedef"][:260], (" → " + a["cikti"][:160].replace("\n", " ")) if a.get("cikti") and (a.get("hata") or a["arac"] in ("bash", "shell")) else ""))
    ist = "İŞ: %s\n\nGERÇEK ADIMLAR (✔ oldu, ✘ olmadı):\n%s\n\nKESİN KONTROL:\n%s\n\nSON CEVAP:\n%s" % (
        (is_.get("metin") or "")[:900], "\n".join(satir)[:9000], "\n".join(k_.get("kanit") or [])[:1500], (kayit.get("_cevap") or "")[:1200])
    from .llm import json_cikar
    try:
        c = model.sohbet([{"role": "system", "content": ISTEM}, {"role": "user", "content": _temiz(ist, calisma)}], dusunme="low", butce=768, en_cok=2048, sure=150, json_kip=True)
        return yaz(json_cikar(c.icerik), is_, calisan, calisma)
    except Exception as e:      # noqa: BLE001 — beceri çıkmazsa iş etkilenmez
        log.info("beceri çıkarılamadı: %s", e)
        return None
