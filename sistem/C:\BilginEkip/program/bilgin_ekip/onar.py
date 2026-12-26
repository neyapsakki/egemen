"""2.7.7 — Hızlı onarım: yanlışını görünce HEMEN kendi kodunda düzeltir (işletme sahibi 24.12.2026 15.24: «Hatayı görünce düzeltmeye hemen geçsin… ilk adım bu olsun»).

Serbest ajan aynı işi 12+ dakika kaynak okuyarak yapıyordu (iş 157). Burada yol sabittir, model yalnız iki soruya cevap verir:
  1. YER   → olay + araçların dizini verilir; model nedeni, dosyayı ve «doğrusu ne» kontrolünü yazar.
  2. YAMA  → o dosyanın tamamı verilir; model BUL / KOY parçalarını ve küçük denemeyi yazar. Program kopyada uygular, iyilestir.sinama ile dener;
             hata çıkarsa hatayı geri verir (en çok TUR kez, en çok SURE_SN).
Sonra gelisim.duzelt yerine koyar, AYNI İŞİ yeniden yapar; işe yaramadıysa geri alır. Denetleyen çekirdek (motor, kabul, güvenlik…) buradan değişmez: öneri yazılır."""
import ast
import fnmatch
import json
import logging
import re
import shutil
import time
from pathlib import Path

from . import iyilestir

log = logging.getLogger("ekip.onar")
TUR, SURE_SN = 8, 300
PROG = iyilestir.PROG

YER = """Sen Bilgin Ekip adlı programsın; kendi kaynak kodunu onaracaksın. Aşağıda yanlış ya da çok yavaş yaptığın bir iş var. İşi yeniden yapma. Yalnız şunu bul: aynı yanlış bir daha OLAMASIN diye hangi TEK dosyada ne değişmeli?

İŞ: {metin}

NE YANLIŞ OLDU: {sikayet}

ORTAYA ÇIKAN DOSYALAR: {dosyalar}

TESLİMDE KOŞAN DENETİMLER NE DEDİ (denetle işlevlerinin sonucu): {kapi}

BU BİLGİSAYARDA KURULU STÜDYO PAKETLERİ: {paket}

YAPTIĞIN ADIMLAR (özet):
{adim}

O SIRADA AÇIK OLAN BECERİ YAZILARI:
{beceri}

DEĞİŞTİREBİLECEĞİN ARAÇLAR (dosya: işlevleri). Beceri yazıları: yetenekler/<ad>/SKILL.md ({adlar})
{dizin}
{once}
Kurallar:
- Bilgi beceri yazısında ZATEN VARDIYSA ve uyulmadıysa, yazıyı değiştirmek işe yaramaz: aracın kendisi yanlış sonucu geri çevirmeli ve doğrusunu söylemeli (çoğunlukla «denetle» işlevi; teslim ettiğin her dosya ondan geçer).
- «denetle» işlevlerinin cevabı: (True, yazı) geçti · (False, yazı) teslim geri çevrilir ve yazı ajana gösterilir · (None, yazı) «denenemedi»: teslimi ENGELLEMEZ. Yanlış teslimi durdurmak için False gerekir.
- Bilgi hiç yoksa beceri yazısına kısa ve kesin bir kural ekle.
- Yanlış, listede olmayan bir dosyadaysa (motor.py, kabul.py gibi) o dosyanın adını yaz; o zaman öneri olarak iletilir.
- Yanlış senin kodundan değilse (eksik bilgi, imkânsız istek) DOSYA satırına YOK yaz.

Tam bu biçimde cevap ver, başka bir şey yazma:
NEDEN: <en çok 20 sözcük, yazılımdan anlamayan birine söyler gibi: neden oldu>
DOSYA: <tek dosya, ör. uzman/studyo.py>
DEĞİŞİKLİK: <en çok 40 sözcük: hangi işlev ne yapmalı>
KONTROL: <iş yeniden yapılınca klasöre bakıp doğruluğu anlayacak dosya kuralları, yalnız virgülle ayrılmış, açıklamasız: +*.ino, -platformio.ini (artı olmalı, eksi olmamalı demek; dosya adı her seferinde değişebilir, uzantıyla yaz); dosya kuralıyla anlaşılmıyorsa YOK>"""

YAMA = """Şimdi düzeltmeyi yaz. Dosya: {dosya}
NEDEN: {neden}
İSTENEN: {degisiklik}

DOSYANIN ŞU ANKİ TAMAMI:
<<<DOSYA
{kaynak}
DOSYA>>>

Biçim (aynen; açıklama, ``` yok). Birden çok yer değişecekse BUL/KOY çifti yinelenir:
=== BUL
<dosyadan harfi harfine kopyalanmış, dosyada yalnız BİR kez geçen birkaç satır, girintisiyle>
=== KOY
<onun yerine gelecek satırlar; eklemede eski satırları da yaz>
{deneme}=== SON

Kurallar: denetle işlevlerinde False = geri çevir, None = denenemedi (engellemez). En küçük değişiklik; yeni işlev yazarsan işte kullanılan işlevden GERÇEKTEN çağrılsın; işlev adlarını ve değişkenlerini koru; yalnız standart kitaplık ve dosyada zaten içe alınanlar; mevcut doğru kullanımı bozma (hangi durumda uygulanacağını dar tut)."""

DENEME = """=== DENEME
<5-25 satırlık Python. Kendi başına çalışır, ESKİ kodda assert ile KALIR, yenisinde GEÇER. Örnek başlangıç:
import json, tempfile
from pathlib import Path
from {modul} import {ad}
k = Path(tempfile.mkdtemp())
Dosyaları k içinde kendin kur (iş klasöründe her zaman kayit.json bulunur: {{"metin": "<iş metni>"}}). İnternete çıkma. Bu denemede stüdyonun dış programları (derleyici, benzetim) çalıştırılmaz, «sorunsuz bitti» sayılır; denemen onların çıktısına dayanmasın. Yazının tamı tamına aynı olduğunu değil, içinde geçmesi gereken bir iki sözü ara. Yalnız dosyada ZATEN VAR olan işlevi (işte kullanılanı, ör. studyo.denetle) çağır; yeni eklediğin işlevi doğrudan çağırma. Bozulmaması gereken bir durumu da bir assert ile dene.>
"""


def _dizin(once_gelen=()):
    """Araç dosyaları ve işlevleri: «ad(değişkenler) — ilk açıklama». İşte kullanılan araçlar ayrıntılı, ötekiler kısa."""
    l = []
    for p in sorted((PROG / "uzman").glob("*.py")):
        if p.name == "__init__.py":
            continue
        try:
            a = ast.parse(p.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            continue
        tam = p.stem in once_gelen
        bas = (ast.get_docstring(a) or "").split("\n")[0][:150]
        f = []
        for n in a.body:
            if isinstance(n, ast.FunctionDef) and (tam or not n.name.startswith("_")):
                d = (ast.get_docstring(n) or "").split("\n")[0][:130 if tam else 0]
                f.append(n.name + "(" + ", ".join(x.arg for x in n.args.args) + ")" + (" — " + d if d else "")) if tam else f.append(n.name)
        l.append("uzman/%s — %s%s" % (p.name, bas, ("\n    " + "\n    ".join(f)) if tam else (" · " + ", ".join(f[:14]))))
    return "\n".join(l)


def _icerik(klasor):
    """Yanlış teslim edilen kısa kaynak dosyaları: yama onların gerçek yazımını (ad verilmiş uçlar gibi) yakalasın."""
    l = []
    for p in sorted(Path(klasor).rglob("*")):
        if p.is_file() and p.suffix.lower() in (".ino", ".cpp", ".ini", ".py", ".html", ".md") and ".pio" not in p.parts and p.stat().st_size < 12000 and len(l) < 2:
            l.append("\n--- %s\n%s" % (p.name, p.read_text(encoding="utf-8", errors="replace")[:3500]))
    return "\nYanlış teslimin içi:" + "".join(l) + "\n" if l else ""


def _paketler():
    try:
        from .uzman import studyo
        return ", ".join(x["paket"] for x in studyo.liste() if x["hazir"]) or "yok"
    except Exception:      # noqa: BLE001
        return "bilinmiyor"


def adim_ozeti(k, en_cok=16):
    """Yinelenen ve hata veren adımlar."""
    l = []
    for x in (k.get("motor") or {}).get("adimlar") or []:
        s = "%s %s%s" % (x.get("arac"), re.sub(r"\s+", " ", str(x.get("hedef") or ""))[:120], " → HATA: " + re.sub(r"\s+", " ", str(x.get("cikti") or ""))[:140] if x.get("hata") else "")
        if s not in l:
            l.append(s)
    return "\n".join("- " + x for x in (l if len(l) <= en_cok else l[:en_cok // 2] + ["…"] + l[-en_cok // 2:])) or "- yok"


def metin_al(k):
    i = k.get("is")
    return str(i.get("metin") if isinstance(i, dict) else i or k.get("metin") or "")


def alan(c, ad):
    m = re.search(r"(?ms)^\W*%s\W*:\s*(.*?)(?=^\W*(?:NEDEN|DOSYA|DEĞİŞİKLİK|KONTROL)\W*:|\Z)" % ad, c)
    return re.sub(r"\s+", " ", m[1]).strip(" *`\n") if m else ""


def parcala(c):
    """Modelin yaması → ([(bul, koy)], deneme)."""
    c = re.sub(r"(?m)^```\w*\s*$", "", c.replace("\r\n", "\n"))
    p = re.split(r"(?m)^\s*===\s*(BUL|KOY|DENEME|SON)\s*(?:===)?\s*$", c)
    l, bul, deneme = [], None, None
    for ad, g in zip(p[1::2], p[2::2]):
        g = g.strip("\n")
        if ad == "BUL":
            bul = g
        elif ad == "KOY" and bul is not None:
            l.append((bul, g))
            bul = None
        elif ad == "DENEME":
            deneme = g.strip() + "\n"
    return l, deneme


def uygula(y, l):
    """Döner: (yeni yazı, sorun). Girinti / satır sonu boşluğu farkı bağışlanır, belirsizlik bağışlanmaz."""
    for n, (bul, koy) in enumerate(l, 1):
        if not bul.strip():
            return None, "%d. BUL boş." % n
        a = y.count(bul)
        if a == 0:
            sat, ara = y.split("\n"), [x.rstrip() for x in bul.split("\n")]
            yer = [i for i in range(len(sat) - len(ara) + 1) if all(sat[i + j].rstrip() == ara[j] for j in range(len(ara)))]
            if len(yer) == 1:
                y = "\n".join(sat[:yer[0]] + koy.split("\n") + sat[yer[0] + len(ara):])
                continue
            return None, "%d. BUL parçası dosyada yok. Harfi harfine kopyala (girinti dahil): %s" % (n, bul[:120])
        if a > 1:
            return None, "%d. BUL parçası dosyada %d kez geçiyor; çevresinden bir iki satır daha ekle." % (n, a)
        y = y.replace(bul, koy)
    return y, ""


def kontrol_et(kural, klasor):
    """«+*.ino, -platformio.ini» klasörde doğru mu? Döner: [yanlış olanlar]"""
    ad = [str(p.relative_to(klasor)).replace("\\", "/") for p in Path(klasor).rglob("*") if p.is_file() and p.name != "kayit.json" and "iyilestirme" not in p.parts]
    kotu = []
    for x in re.split(r"[,;\s]+", kural or ""):
        m = re.fullmatch(r"([+-])([\w.*?/-]{3,60})", x)
        if m:
            var = any(fnmatch.fnmatch(a, m[2]) or fnmatch.fnmatch(a.rsplit("/", 1)[-1], m[2]) for a in ad)
            if var != (m[1] == "+"):
                kotu.append("%s %s" % (m[2], "yok" if m[1] == "+" else "hâlâ var"))
    return kotu


def giderildi_mi(model, sikayet, klasor, cevap):
    """Aynı iş yeniden yapıldı: şikâyet edilen yanlış ortada mı? Dosyalara ve cevaba bakar. Döner: (True | False | None, alıntı)"""
    y, top = [], 0
    for p in sorted(Path(klasor).rglob("*")):
        if p.is_file() and p.name != "kayit.json" and p.stat().st_size < 200000 and top < 40000:
            try:
                v = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                v = "(düz yazı değil, %d bayt)" % p.stat().st_size
            y.append("--- %s\n%s" % (p.relative_to(klasor), v[:14000]))
            top += len(y[-1])
        elif p.is_file() and p.name != "kayit.json":
            y.append("--- %s (%d bayt)" % (p.relative_to(klasor), p.stat().st_size))
    c = _sor(model, [{"role": "user", "content": "Bir işte şu yanlış yapılmıştı:\n«%s»\n\nİş yeniden yapıldı. Çıkan dosyalar:\n%s\n\nVerilen cevap:\n%s\n\nAYNI YANLIŞ hâlâ var mı? Yalnız buna bak. İlk satıra VAR ya da YOK yaz, ikinci satıra bunu gösteren yeri dosyadan harfi harfine kopyala." % (sikayet[:1500], "\n".join(y) or "(dosya yok)", str(cevap)[:4000])}], 1024, 1800, 90)
    m = re.search(r"(?m)^\W*(VAR|YOK)\b", c)
    return (None if not m else m[1] == "YOK"), " ".join(c.splitlines()[1:])[:200].strip()


TUR_DOSYA = ("settings.gradle", "platformio.ini", "*.ino", "*.csproj", "*.kicad_sch", "project.godot", "*.step", "*.xlsx", "*.html", "*.mp4", "*.pdf")


def iyi_teslimler(klasor, en_cok=2, eskiler=True):
    """2.9.8 (iş 207): Egemen kendi denetimine «iş metnindeki her «tırnaklı» söz denemelerde geçmeli» diye bir kural ekledi; bütün doğru Android işlerini geri çevirecekti.
    Aynı türden, daha önce KABUL edilmiş işlerin klasörleri: yeni kural bunları geçirmeye devam etmeli. Android'de hiç yoksa boş iskelet kullanılır. eskiler=False: kullanıcı şikâyet ettiyse eski teslimler de aynı yanlışı taşıyor olabilir, onlara bakılmaz. Döner: [(ad, klasör, geçici mi)]"""
    klasor = Path(klasor)
    tur = [t for t in TUR_DOSYA if next(iter(klasor.rglob(t)), None)] if klasor.is_dir() else []
    l = []
    for p in sorted((x for x in klasor.parent.iterdir() if x.is_dir() and x.name.isdigit() and x != klasor), key=lambda x: -int(x.name))[:60] if tur and eskiler else ():
        if len(l) >= en_cok:
            break
        try:
            k = json.loads((p / "kayit.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if k.get("durum") in ("teslim", "dogrulandi", "kabul") and (k.get("kapi") or {}).get("gecti") and any(next(iter(p.rglob(t)), None) for t in tur):
            l.append(("iş %s" % p.name, p, False))
    if not l and "settings.gradle" in tur:
        import tempfile
        from .uzman import studyo
        t = Path(tempfile.mkdtemp(prefix="iyi_"))
        studyo.android_iskelet(t / "uygulama", "Ekmek Sayacı", "com.bilgin.ekmek")
        (t / "kayit.json").write_text(json.dumps({"metin": "Telefonuma «Ekmek Sayacı» adlı bir Android uygulaması yap: MainActivity'de toplam görünsün, «Ekle» düğmesi olsun."}, ensure_ascii=False), encoding="utf-8")
        l.append(("örnek Android uygulaması", t, True))
    return l


def bozulan_teslim(r, yeni, klasor, eskiler=True, sure=420):
    """Yeni kod, eskiden geçen doğru işleri geri çeviriyor mu? Döner: söz ya da ''."""
    t0, soz = time.time(), ""
    for ad, p, gecici in iyi_teslimler(klasor, eskiler=eskiler):
        if not soz and time.time() - t0 < sure:
            eski = iyilestir.teslim_dene(None, None, p)
            if eski and all(x[1] for x in eski):
                kal = [x for x in iyilestir.teslim_dene(r, yeni, p) or [] if not x[1]]
                if kal:
                    soz = "%s (doğru teslim) yeni kuralınla geri çevriliyor: %s" % (ad, "; ".join("%s: %s" % (x[0], x[2][:200]) for x in kal[:2]))
        if gecici:
            shutil.rmtree(p, ignore_errors=True)
    return soz


def _sor(model, mesajlar, butce, en_cok=6000, sure=150):
    c = model.sohbet(mesajlar, dusunme="low", butce=butce, en_cok=en_cok, sure=sure, dil_denetimi=False)
    return re.sub(r"(?s)<think>.*?</think>", "", c.icerik or "").strip()


def onar(model, no, klasor, k, sikayet="", onceki="", iptal=lambda: False, soyle=lambda m: None):
    """Döner: {"ok", "soz", "rel", "neden", "kontrol", "sure"}; ok ise düzeltme «bekleyen»e konmuştur."""
    t0 = time.time()
    son = lambda ok, soz, **e: dict({"ok": ok, "soz": soz, "rel": "", "neden": "", "kontrol": "", "sure": time.time() - t0}, **e)      # noqa: E731
    klasor = Path(klasor)
    from .guvenlik import gizli_temizle
    mo = k.get("motor") or {}
    b = []
    for a in (mo.get("beceriler") or [])[:2]:
        p = PROG / "yetenekler" / str(a) / "SKILL.md"
        if p.is_file():
            b.append("--- yetenekler/%s/SKILL.md\n%s" % (a, p.read_text(encoding="utf-8")[:7000]))
    adimlar = json.dumps(mo.get("adimlar") or [], ensure_ascii=False) + " ".join(b)
    kul = {p.stem for p in (PROG / "uzman").glob("*.py") if re.search(r"\bbilgin_%s\b|uzman[./\\]+%s\b" % (p.stem, p.stem), adimlar)} | {"studyo"}
    dosyalar = [str(p.relative_to(klasor)).replace("\\", "/") for p in klasor.rglob("*") if p.is_file()][:40] if klasor.is_dir() else []
    eksik = "; ".join(str(x)[:300] for x in (k.get("kapi") or {}).get("eksikler") or [])
    m1 = YER.format(metin=metin_al(k)[:1800], sikayet=sikayet or eksik or "Sonuç geçti ama %.0f dakika sürdü; neyin peşinde boşa uğraştığını bul." % (float(k.get("sure_sn") or 0) / 60), dosyalar=", ".join(dosyalar) or "yok", kapi="; ".join(str(x)[:160] for x in (k.get("kapi") or {}).get("kanit") or []) or "denetim koşmadı", paket=_paketler(),
                    adim=adim_ozeti(k), beceri="\n".join(b) or "yok", adlar=", ".join(sorted(p.name for p in (PROG / "yetenekler").iterdir() if p.is_dir())), dizin=_dizin(kul),
                    once="\nDAHA ÖNCE DENEDİĞİN VE İŞE YARAMAYAN DÜZELTME: %s\nBu kez başka bir yol seç.\n" % onceki if onceki else "")
    # teslim kendi denetimimden geri dönmüşse: şu anki kodum ne diyor? (eski kayıtta yazı eksik olabilir)
    ret = [x for x in (iyilestir.teslim_dene(None, None, klasor) or [] if any(str(x).startswith("✘") for x in (k.get("kapi") or {}).get("kanit") or []) else []) if not x[1]]
    if ret:
        m1 += "\n\nEK BİLGİ: bu teslimi KENDİ denetimin geri çevirdi: %s. Teslim aslında doğruysa yanlış olan o denetimdir (yazıyı uzman/ klasöründeki koddan bul); beceri yazısını değiştirmek onu düzeltmez." % "; ".join("%s: %s" % (x[0], x[2][:200]) for x in ret[:3])
    soyle("🔎 Yanlışımın nedenini kendi kodumda arıyorum…")
    msj = [{"role": "user", "content": gizli_temizle(m1)}]
    for kez in (1, 2):
        c = _sor(model, msj, 1536, 2600)
        neden, dosya, deg, kural = (alan(c, a) for a in ("NEDEN", "DOSYA", "DEĞİŞİKLİK", "KONTROL"))
        r = iyilestir.rel(dosya.split(" ")[0].strip("`,;")) if dosya else ""
        yanlis_ret = bool(ret and re.search(r"[+-]\S{3}", kural) and not kontrol_et(kural, klasor))      # eldeki teslim kurala uyuyor ama denetimim geri çeviriyor
        if kez == 1 and yanlis_ret and r.endswith(".md"):
            msj += [{"role": "assistant", "content": c}, {"role": "user", "content": "Bu dosya sorunu gidermez: eldeki teslim senin KONTROL kuralına zaten uyuyor, onu geri çeviren beceri yazısı değil şu denetim: %s. O yazıyı üreten uzman/ dosyasını seç ve aynı biçimde yeniden cevap ver." % "; ".join("%s: %s" % (x[0], x[2][:200]) for x in ret[:3])}]
            continue
        break
    log.info("onarım %s: %s · %s · %s", no, r, neden, kural)
    if not neden or not r or r.upper().startswith("YOK"):
        return son(False, "Kodumda düzeltilecek bir yer bulmadım. %s" % neden, neden=neden)
    if not iyilestir.IZINLI.match(r):
        iyilestir.oneri("iş %s · %s: %s Olması gereken: %s" % (no, r, neden, deg))
        return son(False, "Nedeni buldum: %s Yeri «%s»; bu dosya kendi işime not veren çekirdek olduğu için oradan değiştirmiyorum, düzeltmeyi öneri olarak yazdım: %s" % (neden, r, deg), rel=r, neden=neden)
    py = r.endswith(".py")
    if py and not (PROG / r).is_file():
        return son(False, "«%s» diye bir dosyam yok." % r, neden=neden)
    eski = (PROG / r).read_text(encoding="utf-8") if (PROG / r).is_file() else ""
    if len(eski) > 90000:
        return son(False, "«%s» tek seferde okunamayacak kadar büyük." % r, neden=neden)
    ad = Path(r).stem
    soyle("🛠 %s üzerinde düzeltmeyi yazıp kopyada deniyorum…" % r)
    msj = [{"role": "user", "content": YAMA.format(dosya=r, neden=neden, degisiklik=deg, kaynak=eski, deneme=DENEME.format(modul="bilgin_ekip.uzman" + (".kit" if "/kit/" in r else ""), ad=ad) if py else "")
            + "\n\nİŞ METNİ (denemede kullanabilirsin): %s\nİŞTE ORTAYA ÇIKAN DOSYALAR: %s" % (metin_al(k)[:600], ", ".join(dosyalar))}]
    soz, uyarildi = "", False
    for tur in range(1, TUR + 1):
        if iptal():
            return son(False, "Yarıda bırakıldı.", rel=r, neden=neden)
        if time.time() - t0 > SURE_SN:
            break
        c = _sor(model, msj, 2048, 7000)
        l, deneme = parcala(c)
        if not l:
            ok, soz = False, "Cevapta === BUL / === KOY bölümleri yok."
        elif py and not deneme:
            ok, soz = False, "=== DENEME bölümü yok."
        else:
            yeni, soz = uygula(eski, l)
            ok = yeni is not None
            if ok:
                ok, soz = iyilestir.sinama(r, yeni.encode("utf-8"), deneme.encode("utf-8") if deneme else None, kati=True)
                kesin = bool(kontrol_et(kural, klasor))
                if ok and r.startswith("uzman/") and not yanlis_ret and (kesin or sikayet and not uyarildi):      # yanlış teslim elimizde: yeni kod onu gerçekten geri çeviriyor mu?
                    g = iyilestir.eski_teslim(r, yeni.encode("utf-8"), klasor)
                    if g:
                        uyarildi = True
                        ok, soz = False, "Denemen geçti ama ASIL yanlış teslimin (dosyalar: %s) yeni kodunla da denetimden geçiyor: %s. Yani aynı yanlış yine teslim edilir. Teslimde bu dosyalar için çağrılan denetle işlevi bunu görüp (False, doğrusunu söyleyen yazı) döndürmeli; None döndürmek teslimi engellemez.%s%s" % (
                            ", ".join(dosyalar[:12]), "; ".join(g)[:300], _icerik(klasor), "" if kesin else " (Düzeltmen denetim değil de aracın ürettiği şeyi değiştiriyorsa aynı yamayı olduğu gibi yeniden ver.)")
        if ok and yanlis_ret and r.startswith("uzman/"):      # doğru teslim elimizde: yeni kod onu geçirmeli
            kal = [x for x in iyilestir.teslim_dene(r, yeni.encode("utf-8"), klasor) or [] if not x[1]]
            if kal:
                ok, soz = False, "Denemen geçti ama eldeki DOĞRU teslim (dosyalar: %s) yeni kodunla da geri çevriliyor: %s. İş metni kayit.json içindeki «metin» (ya da «is»→«metin») alanında; bu kayıt klasörde. Kuralı ona göre daralt." % (", ".join(dosyalar[:12]), "; ".join("%s: %s" % (x[0], x[2][:200]) for x in kal[:3]))
        if ok and r.startswith("uzman/"):
            bz = bozulan_teslim(r, yeni.encode("utf-8"), klasor, not sikayet)
            if bz:
                ok, soz = False, "Kuralın çok geniş: %s. Yalnız bu işteki yanlışa bak; iş metnindeki sözcükleri aramak gibi genel bir kural koyma. Yanlış yalnız bu müşterinin isteğine özgüyse denetime değil beceriye bir satır yaz." % bz
        log.info("onarım %s, %d. tur (%.0f sn): %s %s", no, tur, time.time() - t0, "✔" if ok else "✘", soz[:120] + " … " + soz[-180:] if len(soz) > 300 else soz)
        if ok:
            iyilestir.birak(r, yeni.encode("utf-8"), deneme.encode("utf-8") if deneme else None, neden, str(no), kati=True)
            return son(True, soz, rel=r, neden=neden, kontrol=kural, degisiklik=deg)
        msj = msj[:1] + [{"role": "assistant", "content": c[:12000]}, {"role": "user", "content": "OLMADI: %s\nYalnız bunu düzelt ve bütün cevabı aynı biçimde baştan ver (BUL parçaları yine dosyanın ilk hâlinden)." % soz[:1500]}]
    iyilestir.oneri("iş %s · %s: %s Olması gereken: %s (kendim %d denemede oturtamadım: %s)" % (no, r, neden, deg, tur, soz[:200]))
    return son(False, "Nedeni buldum (%s) ama düzeltmem denemeden geçmedi: %s" % (neden, soz[:300]), rel=r, neden=neden)
