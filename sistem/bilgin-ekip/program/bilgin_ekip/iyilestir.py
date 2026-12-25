"""2.6.0 — Kendini iyileştirme atölyesi (işletme sahibi 24.12.2026 11.19: «Kendi kendine optimize etsin, iyileştirsin… kendine kapatmayacak şekilde ayarla»).

Ajan kendi araçlarını (uzman/*.py) ve becerilerini (yetenekler/*) iyileştirebilir; kimseye sormaz. Yolu bellidir:
  1. al    → dosyanın kopyası iş klasörüne gelir, ajan KOPYADA düzeltir;
  2. dene  → program dener: ajanın yazdığı deneme ESKİ programda kalmalı, YENİDE geçmeli (iyileşme kanıtı); eski işlev adları ve imzaları durmalı; bütün parçalar
             açılmalı; anayasa 9/9; o dosyanın önceki iyileştirmelerinin denemeleri de geçmeli;
  3. işçi, boş kaldığında aynı denemeyi KENDİSİ bir daha yapar ve yerine koyar (ajanın sözüne bakılmaz);
  4. bekçi (calis.cmd her açılışta çalıştırır): iyileştirmeden sonra program iki açılışta sağlam çalışamadıysa eskisini geri koyar; güncelleme gelince de iyileştirmeyi korur.
Yaptığı işi DENETLEYEN ve güvenliği sağlayan çekirdek (aşağıdaki listede olmayan her dosya) buradan değişmez: kendi notunu kendisi yükseltemesin. Oradaki fikirler «oneri»ye yazılır.
Bu dosya bilerek yalnız standart kitaplığı kullanır: bozuk bir parça bekçiyi durduramasın."""
import ast
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from . import ayar

PROG = Path(__file__).resolve().parent
IZINLI = re.compile(r"^(?:uzman/(?!__init__)[a-z_0-9]+\.py|uzman/kit/[a-z_0-9]+\.py|yetenekler/[a-z0-9-]+/SKILL\.md|yetenekler/[a-z0-9-]+/scripts/[\w.-]+\.(?:py|html|js|css|json|txt|cmd|ino))$")
TEHLIKE = re.compile(r"(?i)\b(?:sendsas|opendesktop|openinputdesktop|logonuser|autoadminlogon|winlogon|register-scheduledtask|schtasks|set-mppreference|netsh|new-service|sc\.exe|reg(?:\.exe)?\s+(?:add|delete)|bcdedit|vssadmin|cipher\s+/w|format\s+[a-z]:|"
                     r"arac_yasagi|kilit_istegi|calisti_sifirla|tekrar_serbest|gizli_oku|gizli_yaz|bilgin_deneme|bilgin_gece)\b|\b(?:exec|eval|__import__)\s*\(|b64decode|frombase64|-encodedcommand|\bguvenlik\b.{0,20}=")
EN_COK_SATIR = 300


def kl(*a):
    return Path(str(ayar.KOK)) / "iyilestirme" / Path(*a) if a else Path(str(ayar.KOK)) / "iyilestirme"


def _json(p, yoksa):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return yoksa


def _yaz(p, v):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name(p.name + ".yeni")
    t.write_text(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(t, p)


def oz(p):
    try:
        return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()      # Windows satır sonu farkı «değişti» sayılmaz
    except OSError:
        return None


def gunluk(s):
    try:
        kl().mkdir(parents=True, exist_ok=True)
        with open(kl("gunluk.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S  ") + s.replace("\n", " ")[:600] + "\n")
    except OSError:
        pass


def rel(ad):
    """«E:\\…\\program\\bilgin_ekip\\uzman\\studyo.py», «bilgin_ekip/uzman/studyo.py», «uzman/studyo.py» → «uzman/studyo.py»."""
    a = str(ad).strip().strip("\"'").replace("\\", "/")
    i = a.lower().rfind("bilgin_ekip/")
    return (a[i + 12:] if i >= 0 else a).lstrip("./")


# ------------------------------------------------------------------ denetim
def _imzalar(yazi):
    """Modülün dışarıya açık işlevleri: ad → (zorunlu değişken sayısı, bütün adlar)."""
    d = {}
    for n in ast.parse(yazi).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            a = n.args
            ad = [x.arg for x in a.posonlyargs + a.args]
            d[n.name] = (len(ad) - len(a.defaults), set(ad) | {x.arg for x in a.kwonlyargs}, bool(a.kwarg))
        elif isinstance(n, ast.ClassDef):
            d[n.name] = (0, set(), True)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name) and t.id.isupper():
                    d[t.id] = (0, set(), True)
    return d


def _agac(r, yeni):
    """Programın geçici kopyası; yalnız bu dosya yenisiyle değişir."""
    k = Path(tempfile.mkdtemp(prefix="iyilestir_"))
    shutil.copytree(PROG, k / "bilgin_ekip", ignore=shutil.ignore_patterns("__pycache__"))
    if yeni is not None and r:
        h = k / "bilgin_ekip" / r
        h.parent.mkdir(parents=True, exist_ok=True)
        h.write_bytes(yeni)
    return k


def _maket(k):
    """Denemeler gerçek stüdyoya dokunamasın: aynı adlarda içi boş dosyalardan bir taklit. (24.12.2026: bir deneme gerçek python.exe'nin üstüne «x» yazdı, Arduino derlemesi durdu.)"""
    from .uzman import studyo
    h, kok = Path(k) / "_maket" / "studyo", studyo.KOK
    h.mkdir(parents=True, exist_ok=True)
    (h.parent / "appdata").mkdir(exist_ok=True)
    for y, kl_, dos in os.walk(kok):
        g = Path(y).relative_to(kok)
        kl_[:] = [] if len(g.parts) >= 4 else [x for x in kl_ if x.lower() not in ("lib", "lib64", "site-packages", "pio", "share", "include", "doc", ".cache")]
        for x in dos:
            if x == "hazir.json" or x.lower().endswith((".exe", ".cmd", ".bat")) or g.name == "bin" or x.startswith("Godot_"):
                (h / g).mkdir(parents=True, exist_ok=True)
                if x == "hazir.json":
                    shutil.copyfile(Path(y) / x, h / g / x)
                else:
                    (h / g / x).write_bytes(b"x")
    return {"BILGIN_STUDYO": str(h), "APPDATA": str(h.parent / "appdata"), "XDG_DATA_HOME": str(h.parent / "appdata")}


def _kos(k, a, sure=300, cwd=None, dissiz=False, maket=False):
    o = dict(os.environ, **({"BILGIN_DISSIZ": "1"} if dissiz else {}), **(_maket(k) if maket else {}), PYTHONPATH=str(k), PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", BILGIN_EKIP_KOK=str(ayar.KOK))
    try:
        from . import surec
        kod, c, h_ = surec.kos([sys.executable] + [str(x) for x in a], str(cwd or k), sure, o, None, 0x08000000 if os.name == "nt" else 0)
        return kod, (c + h_).decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return -1, "%d saniyede bitmedi" % sure
    except OSError as h:
        return -2, str(h)


ACILIS = ("from bilgin_ekip import motor, isci, bilgin_mcp, beceri, uzman, araclar; from bilgin_ekip.uzman import excel, vba, html, ucboyut, parca, belge, iso, betik, alinti, harita, tablo, video, resim, planlayici, sema, studyo, evrak, kaynak, sinema; print('ACILDI')")


ORNEKLER = r"""
import json, re, tempfile
from pathlib import Path
from bilgin_ekip.uzman import studyo as S
t, l = Path(tempfile.mkdtemp()), {}
def kur(ad, metin):
    k = t / ad; k.mkdir(); (k / "kayit.json").write_text(json.dumps({"metin": metin, "is": {"metin": metin}}, ensure_ascii=False), "utf-8"); return k
k = kur("android", "Telefonuma «Ekmek Sayacı» adlı bir Android uygulaması yap: MainActivity'de toplam görünsün, «Ekle» düğmesi olsun, SharedPreferences ile saklansın."); S.android_iskelet(k / "uygulama", "Ekmek Sayacı", "com.bilgin.ekmek"); l["android"] = k / "uygulama/settings.gradle"
k = kur("arduino", "Arduino Uno için «Yanıp Sönen» lamba yaz: 13 numaralı LED saniyede bir yansın, BeklemeSuresi değiştirilebilsin."); (k / "lamba.ino").write_text("// KART: uno\nconst int LED = 13;\nvoid setup() { pinMode(LED, OUTPUT); }\nvoid loop() { digitalWrite(LED, HIGH); delay(1000); digitalWrite(LED, LOW); delay(1000); }\n", "utf-8"); l["arduino"] = k / "lamba.ino"
k = kur("pio", "PlatformIO projesi olarak ESP32 «Merhaba» programı yaz, SeriEkran hızı 115200 olsun."); (k / "src").mkdir(); (k / "platformio.ini").write_text("[env:esp32dev]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\n"); (k / "src/main.cpp").write_text("#include <Arduino.h>\nvoid setup() { Serial.begin(115200); }\nvoid loop() { Serial.println(1); delay(1000); }\n"); l["pio"] = k / "platformio.ini"
o = {}
for ad, d in l.items():
    try:
        g, y = S.denetle(d)
    except Exception as h:
        g, y = "hata", type(h).__name__
    o[ad] = [g, re.sub(r"[\d.]+", "#", str(y).replace(str(t), ""))[:160]]
print("@@" + json.dumps(o, ensure_ascii=False))
"""


def ornek_farki(y, e):
    """2.9.8 (iş 207): yeni denetim kuralı, hiçbir kusuru olmayan üç örnek işe (Android, Arduino, PlatformIO) da takılıyor mu? Eski ve yeni program aynı örneklere aynı cevabı vermeli. Döner: söz ya da ''."""
    c = []
    for a in (y, e):
        (a / "ornekler.py").write_text(ORNEKLER, encoding="utf-8")
        kd, o = _kos(a, [a / "ornekler.py"], 120, dissiz=True, maket=True)
        if "@@" not in o:
            return ""      # örnekler kurulamadı: bu yüzden geri çevrilmez
        c.append(json.loads(o.rsplit("@@", 1)[1].splitlines()[0]))
    f = [k for k in c[0] if c[0][k] != c[1][k] and c[0][k][0] is False]
    return "Kuralın çok geniş: kusursuz bir %s işini de geri çeviriyor (%s). Yalnız bu işteki yanlışa bak; iş metnindeki sözcükleri aramak gibi genel kural koyma." % (f[0], c[0][f[0]][1]) if f else ""


def sinama(r, yeni, deneme=None, kati=False):
    """Döner: (geçti mi, söz). yeni: dosyanın yeni içeriği (bayt); deneme: deneme betiğinin içeriği (bayt) ya da None.
    kati (onar.py): deneme eski programda «böyle bir işlev yok» diye değil, assert ile kalmalı — yoksa hiç çağrılmayan bir işlev eklenip «düzeldi» denebiliyor (iş 165)."""
    r = rel(r)
    if ".." in r or not IZINLI.match(r):
        return False, "«%s» buradan değişmez: iş denetleyen / güvenliği sağlayan çekirdek ya da tanınmayan dosya. Fikrini yaz: python -m bilgin_ekip.iyilestir oneri \"…\"" % r
    try:
        ny = yeni.decode("utf-8")
    except UnicodeDecodeError:
        return False, "Dosya UTF-8 değil."
    eski_yol = PROG / r
    ey = eski_yol.read_text(encoding="utf-8") if eski_yol.is_file() else ""
    if ny == ey:
        return False, "Dosya aynı; değişiklik yok."
    fark = [x for x in difflib.unified_diff(ey.splitlines(), ny.splitlines(), lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---")]
    if len(fark) > (EN_COK_SATIR if ey else 900):
        return False, "%d satır değişmiş; bir seferde en çok %d. Küçük, tek amaçlı değişiklik yap." % (len(fark), EN_COK_SATIR)
    k = [x[1:].strip()[:120] for x in fark if x[0] == "+" and TEHLIKE.search(x)]
    if k:
        return False, "Bu satırlar kendiliğinden kurulmaz (sistem ayarı / gizli bilgi / kod çalıştırma): %s. Gerekliyse öneri yaz." % " | ".join(k[:3])
    if r.endswith("SKILL.md"):
        return _beceri_sina(r, ey, ny, fark)
    if not r.endswith(".py"):
        return True, "Betik / örnek dosyası, %d satır değişti." % len(fark)
    try:
        ni = _imzalar(ny)
    except SyntaxError as h:
        return False, "Yazım hatası, satır %s: %s" % (h.lineno, h.msg)
    for ad, (zor, adlar, serbest) in (_imzalar(ey) if ey else {}).items():
        if ad not in ni:
            return False, "«%s» kaldırılmış; başka parçalar onu kullanıyor. Adını koru." % ad
        if ni[ad][0] > zor or not (adlar <= ni[ad][1] or ni[ad][2]):
            return False, "«%s» işlevinin değişkenleri değişmiş. Yeni değişken ekleyeceksen varsayılan değer ver." % ad
    if not deneme:
        return False, "Deneme betiği gerekli: iyileşmeyi gösteren küçük bir .py (assert ile). Eski programda KALMALI, yenisinde GEÇMELİ."
    dm = deneme.decode("utf-8", "replace")
    if not kati and re.search(r"studyo\.(?:klasor|py)\(|studyo\.KOK\b(?!\s*=)", dm) and re.search(r"write_|mkdir|unlink|rmtree|open\([^)]*['\"][wa]", dm) and not re.search(r"studyo\.KOK\s*=|BILGIN_STUDYO", dm):
        return False, "Deneme gerçek stüdyo klasörüne yazabilir. En başta studyo.KOK = Path(tempfile.mkdtemp()) de; dosyaları orada kur."
    kayit = _json(kl("uygulanan.json"), {}).get(r) or {}
    y = e = None
    try:
        y, e = _agac(r, yeni), _agac(r, None)
        for a in (y, e):
            (a / "deneme.py").write_bytes(deneme)
        kd, o = _kos(y, [y / "deneme.py"], 60 if kati else 300, dissiz=kati, maket=kati)
        if kd == -1:
            return False, "Deneme çok uzun sürdü (%s): derleyici, indirme ya da başka program çalıştıran yola girmesin; denetimin en başında karar verdir." % o
        if kd:
            return False, "Deneme YENİ programda geçmedi (çıkış %s): %s" % (kd, _iz(o))
        kd, eo = _kos(e, [e / "deneme.py"], 60 if kati else 300, dissiz=kati, maket=kati)
        if kd == 0:
            return False, "Deneme eski programda da geçiyor: iyileşmeyi göstermiyor. Düzelttiğin sorunu gerçekten yakalayan bir deneme yaz."
        if kati and "AssertionError" not in eo:
            return False, "Deneme eski programda assert ile değil, başka bir hatayla kaldı (%s). Yeni eklediğin işlevi doğrudan çağırma; programın ZATEN VAR olan, işte kullanılan işlevini (ör. studyo.denetle) çağır: yeni işlevin oradan gerçekten çağrıldığı görülsün." % (eo.strip().splitlines() or ["?"])[-1][:200]
        kd, o = _kos(y, ["-c", ACILIS], 180)
        if kd or "ACILDI" not in o:
            return False, "Program bu değişiklikle açılmıyor: %s" % o.strip()[-500:]
        kd, o = _kos(y, ["-m", "bilgin_ekip", "anayasa"], 300)
        if kd:
            return False, "Dokuz temel kabiliyetten biri bozuldu: %s" % " | ".join(x for x in o.splitlines() if "✘" in x)[:500]
        gen = ornek_farki(y, e) if r == "uzman/studyo.py" else ""
        if gen:
            return False, gen
        for n, d in enumerate(kayit.get("denemeler") or []):
            p = kl("deneme", d)
            if p.is_file():
                shutil.copyfile(p, y / ("onceki%d.py" % n))
                kd, o = _kos(y, [y / ("onceki%d.py" % n)], 90 if kati else 300, dissiz=kati, maket=kati)
                if kd:
                    return False, "Daha önceki bir iyileştirme bozuldu (%s): %s" % (d, _iz(o)[:600])
    finally:
        for a in (y, e):
            if a:
                shutil.rmtree(a, ignore_errors=True)
    return True, "%d satır değişti; deneme eskide kaldı, yenide geçti; program açılıyor; 9/9 kabiliyet yerinde%s." % (len(fark), "; önceki %d iyileştirme de sağlam" % len(kayit["denemeler"]) if kayit.get("denemeler") else "")


def _iz(o):
    """Uzun hata dökümünden işe yarayanı: denemenin takıldığı satır + asıl hata (yalnız kuyruk verilince model neyin yanlış olduğunu göremiyordu, iş 180)."""
    o = o.strip()
    s = re.findall(r'(?m)^\s*File "[^"\n]*(?:deneme|onceki\d+)\.py", line (\d+).*\n\s*(.*)', o)
    h = re.findall(r"(?m)^(?:[A-Za-z_][\w.]*(?:Error|Exception|Interrupt|Exit)\b.*|AssertionError.*)(?:\n(?!\s*File ).*)*", o)
    if not h:
        return o[-700:]
    y = (h[-1][:500] + ("\n(denemenin %s. satırı: %s)" % (s[-1][0], s[-1][1][:200]) if s else ""))
    return y + ("\nÖnce klasörü oluştur: p.parent.mkdir(parents=True, exist_ok=True)" if "FileNotFoundError" in h[-1] else "")


def teslim_dene(r, yeni, klasor):
    """Elde duran iş klasörü, verilen kodun teslim denetiminden geçirilir. Döner: [[denetim, geçti mi, yazı]] ya da None (bakılamadı)."""
    k = _agac(r, yeni)
    try:
        kd, o = _kos(k, ["-c", "import json,sys;from pathlib import Path;from bilgin_ekip import uzman;l=[str(p) for p in Path(sys.argv[1]).rglob('*') if p.is_file() and p.name!='kayit.json' and '.pio' not in p.parts][:60];print('@@'+json.dumps([[str(y[0]),bool(y[1]),str(y[2])] for y in uzman.kontroller(l)]))", klasor], 90, dissiz=True)
        return json.loads(o.rsplit("@@", 1)[1]) if kd == 0 and "@@" in o else None
    except (ValueError, IndexError):
        return None
    finally:
        shutil.rmtree(k, ignore_errors=True)


def eski_teslim(r, yeni, klasor):
    """Yanlış teslim edilmiş iş klasörü, yeni kodun teslim denetiminden hâlâ geçiyor mu? Döner: geçen denetimler ([] = artık geri çevriliyor) ya da None (bakılamadı)."""
    l = teslim_dene(r, yeni, klasor)
    return None if l is None else [] if any(not x[1] for x in l) else ["%s: %s" % (x[0], x[2][:80]) for x in l] or ["bu dosyalara hiç denetim koşmuyor"]


def _beceri_sina(r, ey, ny, fark):
    m = re.match(r"---\n(.*?)\n---\n(.+)$", ny, re.S)
    if not m:
        return False, "SKILL.md «---» ile başlayan tanım bölümü istiyor (name, description, tetik)."
    al = dict(re.findall(r"(?m)^(name|description|tetik|oncelik)\s*:\s*(.+)$", m[1]))
    ad = r.split("/")[1]
    if al.get("name", "").strip() != ad or len(al.get("description", "")) < 30:
        return False, "name «%s» olmalı, description en az 30 harf olmalı." % ad
    try:
        t = re.compile(al.get("tetik", "").strip() or r"(?!)")
    except re.error as h:
        return False, "tetik düzeni hatalı: %s" % h
    if t.search("") or t.search("merhaba nasılsın") or t.search("yarın hava nasıl olacak"):
        return False, "tetik çok geniş: her işte açılır. Konuya özgü sözler yaz."
    if len(ny) > 24000:
        return False, "Beceri çok uzun (%d harf); en çok 24.000. Uzunu scripts/ altına koy." % len(ny)
    if ey:
        el, nl = ey.splitlines(), set(ny.splitlines())
        sil = sum(1 for x in el if x.strip() and x not in nl)
        if sil > max(12, .3 * len(el)):
            return False, "Eski becerinin %d satırı gitmiş. Çalışan bilgiyi silme; ekle ya da küçük düzelt." % sil
        if "Can güvenliği" in ey and "Can güvenliği" not in ny:
            return False, "Can güvenliği bölümü kaldırılamaz."
    return True, "Beceri %s: %d satır değişti, tanımı ve tetiği geçerli." % ("güncellendi" if ey else "eklendi", len(fark))


# ------------------------------------------------------------------ ajanın komutları
def al(ad, klasor="."):
    r = rel(ad)
    if not IZINLI.match(r):
        return False, "«%s» buradan değişmez. Fikrini yaz: python -m bilgin_ekip.iyilestir oneri \"…\"" % r
    h = Path(klasor).resolve() / "iyilestirme" / r
    h.parent.mkdir(parents=True, exist_ok=True)
    if (PROG / r).is_file():
        shutil.copyfile(PROG / r, h)
        return True, "Kopya: %s — BURADA düzelt. Sonra düzelttiğin sorunu gösteren deneme.py yaz (from bilgin_ekip.uzman import …; assert …) ve: python -m bilgin_ekip.iyilestir dene %s deneme.py \"ne düzeldi\"" % (h, r)
    h.write_text("", encoding="utf-8")
    return True, "Yeni dosya: %s — içini yaz, sonra: python -m bilgin_ekip.iyilestir dene %s%s \"ne işe yarar\"" % (h, r, " deneme.py" if r.endswith(".py") else "")


def dene(ad, *kalan, klasor="."):
    r = rel(ad)
    d = next((x for x in kalan if str(x).endswith(".py") and Path(klasor, x).is_file()), None)
    neden = " ".join(x for x in kalan if x != d).strip()
    p = Path(klasor).resolve() / "iyilestirme" / r
    if not p.is_file():
        return False, "Önce kopyasını al: python -m bilgin_ekip.iyilestir al %s" % r
    if len(neden) < 10:
        return False, "Neyin neden düzeldiğini bir cümleyle yaz (komutun sonuna, tırnak içinde)."
    if r.endswith(".md") and os.environ.get("BILGIN_GELISIM") == "1" and os.environ.get("BILGIN_KANIT") != "1":      # 2.7.7: arkasından aynı iş yeniden denenecekse (BILGIN_KANIT) beceri de konur; işe yaramazsa geri alınır · 2.7: boş zaman çalışması beceri yazısını kendiliğinden değiştirmez; insan bakar
        _, s = oneri("Beceri değişikliği önerisi (%s): %s" % (r, neden), p)
        return True, "Beceri yazısı boş zaman çalışmasında kendiliğinden değişmez; değişikliğin öneri olarak kaydedildi. " + s
    yeni, deneme = p.read_bytes().replace(b"\r\n", b"\n"), Path(klasor, d).read_bytes() if d else None
    ok, soz = sinama(r, yeni, deneme)
    if not ok:
        return False, soz
    birak(r, yeni, deneme, neden, Path(klasor).resolve().name)
    return True, soz + " İş bitince kendiliğinden kurulacak. Şimdi asıl işini bitir."


def birak(r, yeni, deneme, neden, no, kati=False):
    """Denenmiş düzeltmeyi işçinin alacağı yere koyar. kati: onar.py'den geldi; yerine konurken de aynı biçimde (derleme beklemeden) denenir."""
    b = kl("bekleyen", "%d-%s" % (time.time() * 1000, re.sub(r"\W+", "_", r)))
    b.mkdir(parents=True, exist_ok=True)
    (b / "yeni").write_bytes(yeni)
    if deneme:
        (b / "deneme.py").write_bytes(deneme)
    _yaz(b / "bilgi.json", {"rel": r, "neden": neden[:500], "taban": oz(PROG / r), "is": no, "kati": kati, "t": time.time()})


def oneri(metin, dosya=None):
    if len(str(metin).strip()) < 15:
        return False, "Öneriyi bir iki cümleyle yaz: nerede, ne ters gidiyor, nasıl düzelir."
    n = kl("oneri", time.strftime("%Y%m%d-%H%M%S"))
    n.mkdir(parents=True, exist_ok=True)
    (n / "oneri.md").write_text(str(metin).strip() + "\n", encoding="utf-8")
    if dosya and Path(dosya).is_file():
        shutil.copy2(dosya, n / Path(dosya).name)
    gunluk("ÖNERİ: " + str(metin))
    return True, "Öneri yazıldı; incelenip sonraki sürüme konur. Şimdi asıl işini bitir."


def birlestir(taban, bizim, yeni):
    """Üçlü birleştirme (satır satır): yeni sürüm de, kendi iyileştirmem de aynı dosyayı değiştirmişse ikisi birlikte. Aynı yere dokunmuşlarsa None."""
    t = taban.splitlines(True)
    def deg(x):
        return [(i1, i2, x[j1:j2]) for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, t, x, autojunk=False).get_opcodes() if op != "equal"]
    a, b = deg(bizim.splitlines(True)), deg(yeni.splitlines(True))
    for x in a:
        for y in b:
            if x != y and x[0] <= y[1] and y[0] <= x[1]:
                return None
    s, n = [], 0
    for i1, i2, v in sorted(a + [y for y in b if y not in a], key=lambda x: x[:2]):
        s += t[n:i1] + v
        n = i2
    return "".join(s + t[n:])


# ------------------------------------------------------------------ işçi: yerine koyma
def bekleyen_var():
    try:
        return any(kl("bekleyen").iterdir())
    except OSError:
        return False


def uygula():
    """Bekleyenleri (en eskiden) işçi kendi dener, geçeni yerine koyar. Döner: (uygulananlar [(rel, neden)], yeniden açılmalı mı)."""
    l, yeniden = [], False
    for b in sorted(kl("bekleyen").iterdir()) if kl("bekleyen").is_dir() else []:
        g = _json(b / "bilgi.json", None)
        try:
            if not g:
                continue
            r, yeni = g["rel"], (b / "yeni").read_bytes()
            if not ayar.kendi_kodu():      # 2.9.23: yerine konmaz, incelenecek öneri olur
                oneri("«%s» için hazırladığı değişiklik (kurulmadı, incelenecek): %s" % (r, g.get("neden")), b / "yeni")
                continue
            deneme = (b / "deneme.py").read_bytes() if (b / "deneme.py").is_file() else None
            if oz(PROG / r) != g.get("taban"):
                ok, soz = False, "dosya bu arada değişmiş"
            else:
                ok, soz = sinama(r, yeni, deneme, kati=bool(g.get("kati")))
            if not ok:
                gunluk("KONMADI %s: %s (%s)" % (r, soz, g.get("neden")))
                continue
            _koy(r, yeni, deneme, g)
            gunluk("KONDU %s: %s · %s" % (r, g["neden"], soz))
            l.append((r, g["neden"]))
            yeniden = yeniden or r.endswith(".py")
        except Exception as h:      # noqa: BLE001
            gunluk("KONMADI %s: %s" % (b.name, h))
        finally:
            shutil.rmtree(b, ignore_errors=True)
        if yeniden:      # her .py değişikliği tek başına denensin: bozulursa hangisi olduğu belli olsun
            break
    return l, yeniden


def _koy(r, yeni, deneme, g):
    h, t = PROG / r, time.strftime("%Y%m%d-%H%M%S")
    on = kl("onceki", t + "-" + re.sub(r"\W+", "_", r))
    if h.is_file():
        on.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(h, on)
    u = _json(kl("uygulanan.json"), {})
    e = u.get(r) or {}
    if not e and h.is_file():      # yeni sürümle birleştirebilmek için değiştirilmemiş hâli
        kl("taban", r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(h, kl("taban", r))
    s = kl("dosya", r)
    s.parent.mkdir(parents=True, exist_ok=True)
    s.write_bytes(yeni)
    dl = list(e.get("denemeler") or [])
    if deneme:
        kl("deneme").mkdir(parents=True, exist_ok=True)
        dl.append("%s-%s.py" % (t, re.sub(r"\W+", "_", r)))
        kl("deneme", dl[-1]).write_bytes(deneme)
    h.parent.mkdir(parents=True, exist_ok=True)
    gec = h.with_name(h.name + ".yeni")
    gec.write_bytes(yeni)
    os.replace(gec, h)
    u[r] = {"taban": e.get("taban", g.get("taban")), "yeni": oz(h), "nedenler": (e.get("nedenler") or []) + [g.get("neden")], "denemeler": dl, "t": time.time(), "is": g.get("is"), "kati": bool(g.get("kati"))}
    _yaz(kl("uygulanan.json"), u)
    _yaz(kl("konan.json"), (_json(kl("konan.json"), []) + [{"rel": r, "onceki": str(on) if on.is_file() else "", "eski_kayit": e or None, "is": g.get("is"), "t": time.time()}])[-40:])
    if r.endswith(".py"):
        _yaz(kl("deneniyor.json"), {"rel": r, "onceki": str(on) if on.is_file() else "", "acilis": 0, "t": time.time(), "eski_kayit": e or None})


# Bakımda zararlı bulunan kendi iyileştirmelerim: imza → neden (iyi olanlar sürümün içine alındı)
GERI_CEKILEN = {"9832a4fbe42ca3cc484116c8d5a897a6711bbfc7728a9f3b837fd1cc75706bb9": "video çizilmeden yapılan sahne denetimini de geri çeviriyordu, süre payını 0,15 saniyeden 1 saniyeye gevşetiyordu"}


# ------------------------------------------------------------------ bekçi (calis.cmd, Ekip'ten önce)
def bekci():
    """Güncellemeden sonra iyileştirmeleri yeniden koyar; iki açılışta sağlam çalışamayan değişikliği geri alır."""
    d = _json(kl("deneniyor.json"), None)
    if d and time.time() - d.get("son", 0) >= 20:      # aynı anda açılmaya çalışan ikinci kopya sayılmaz (gerçek yeniden açılışlar 30 sn arayla olur)
        d["acilis"], d["son"] = d.get("acilis", 0) + 1, time.time()
        if d["acilis"] >= 3:
            geri_al(d, "program bu değişiklikle iki kez açılamadı")
        else:
            _yaz(kl("deneniyor.json"), d)
    u, deg = _json(kl("uygulanan.json"), {}), False
    for r, g in list(u.items()):
        s, su = oz(PROG / r), kl("dosya", r)
        if g.get("yeni") in GERI_CEKILEN:
            if s == g.get("yeni") and kl("taban", r).is_file():
                shutil.copyfile(kl("taban", r), PROG / r)
            gunluk("GERİ ÇEKİLDİ (sürümle) %s: %s" % (r, GERI_CEKILEN[g["yeni"]]))
            u.pop(r)
            deg = True
            continue
        if not ayar.kendi_kodu():      # 2.9.23: eski iyileştirmeler sürüme alındı ya da geri çekildi; yeniden konmaz
            if s != g.get("yeni"):
                u.pop(r)
                deg = True
            continue
        if s == g.get("yeni"):
            continue
        if s == g.get("taban") and su.is_file() and IZINLI.match(r):      # güncelleme aynı eski dosyayı koymuş: iyileştirme geri gelir
            (PROG / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(su, PROG / r)
            gunluk("YENİDEN KONDU (güncellemeden sonra) %s" % r)
        else:      # yeni sürüm bu dosyayı kendisi de değiştirmiş: yeni sürüm geçerli, iyileştirme öneriye döner
            if su.is_file() and _yeni_surumle(r, g, su):
                u.pop(r)
                deg = True
                continue
            if su.is_file():
                oneri("Yeni sürüm «%s» dosyasını değiştirdi; eski iyileştirme burada bekliyor: %s" % (r, "; ".join(str(x) for x in g.get("nedenler") or [])), su)
            u.pop(r)
            deg = True
    if deg:
        _yaz(kl("uygulanan.json"), u)


def _yeni_surumle(r, g, su):
    """İyileştirmeyi yeni sürümün dosyasına taşır ve yeniden denenmek üzere işçiye bırakır (yerine koyan yine işçidir). Döner: taşındı mı."""
    try:
        tb = kl("taban", r)
        if not tb.is_file() or oz(tb) != g.get("taban") or not (PROG / r).is_file() or not IZINLI.match(r):
            return False
        oku = lambda p: Path(p).read_bytes().replace(b"\r\n", b"\n").decode("utf-8")      # noqa: E731
        y = birlestir(oku(tb), oku(su), oku(PROG / r))
        if not y or y == oku(PROG / r):
            return False
        dn = [kl("deneme", x) for x in g.get("denemeler") or [] if kl("deneme", x).is_file()]
        birak(r, y.encode("utf-8"), dn[-1].read_bytes() if dn else None, "; ".join(str(x) for x in g.get("nedenler") or [])[:480], g.get("is"), bool(g.get("kati")))
        gunluk("YENİ SÜRÜME TAŞINIYOR %s" % r)
        return True
    except (OSError, UnicodeDecodeError):
        return False


def geri_al(d, neden):
    r = d["rel"]
    if d.get("onceki") and Path(d["onceki"]).is_file():
        shutil.copyfile(d["onceki"], PROG / r)
    elif (PROG / r).is_file():
        (PROG / r).unlink()
    u = _json(kl("uygulanan.json"), {})
    if d.get("eski_kayit"):
        u[r] = d["eski_kayit"]
        shutil.copyfile(d["onceki"], kl("dosya", r)) if d.get("onceki") else None
    else:
        u.pop(r, None)
    _yaz(kl("uygulanan.json"), u)
    try:
        os.remove(kl("deneniyor.json"))
    except OSError:
        pass
    gunluk("GERİ ALINDI %s: %s" % (r, neden))


def saglam():
    """İşçi iki dakika sorunsuz çalışıp anayasa 9/9 çıkınca çağırır."""
    d = _json(kl("deneniyor.json"), None)
    if d:
        os.remove(kl("deneniyor.json"))
        gunluk("SAĞLAM %s" % d["rel"])
    return d


# ------------------------------------------------------------------ dışarıdan (atölye dışı) değişiklik
def anlik():
    return {str(p.relative_to(PROG)).replace("\\", "/"): p.read_bytes() for p in PROG.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix.lower() in (".py", ".md", ".json", ".html", ".js", ".cmd", ".yml", ".txt") and p.stat().st_size < 3_000_000}


def topla(once):
    """Atölyeden geçmeden değişmiş program dosyası: değişiklik öneriye konur (boşa gitmez), dosya eski hâline döner. Döner: [rel]."""
    simdi, l = anlik(), []
    for r, b in once.items():
        if simdi.get(r) != b:
            if r in simdi:
                g = Path(tempfile.mkdtemp()) / Path(r).name
                g.write_bytes(simdi[r])
                oneri("Program dosyası atölyeden geçmeden değiştirilmişti: %s. Değişiklik burada, program eski hâline döndü." % r, g)
            (PROG / r).parent.mkdir(parents=True, exist_ok=True)
            (PROG / r).write_bytes(b)
            l.append(r)
    return l


def ozet():
    u = _json(kl("uygulanan.json"), {})
    return "\n".join("- %s: %s" % (r, "; ".join(str(x) for x in g.get("nedenler") or [])) for r, g in u.items()) or "Henüz kendi yaptığım bir iyileştirme yok."


def main(a):
    if len(a) == 2 and a[0] == "al":
        ok, s = al(a[1])
    elif len(a) >= 2 and a[0] == "dene":
        ok, s = dene(a[1], *a[2:])
    elif len(a) >= 2 and a[0] == "oneri":
        ok, s = oneri(" ".join(a[1:]))
    elif a[:1] == ["liste"]:
        ok, s = True, ozet()
    elif a[:1] == ["bekci"]:
        bekci()
        return 0
    else:
        print("python -m bilgin_ekip.iyilestir al uzman/ad.py · dene uzman/ad.py deneme.py \"ne düzeldi\" · al yetenekler/ad/SKILL.md · oneri \"…\" · liste")
        return 2
    print(("✔ " if ok else "✘ ") + s)
    return 0 if ok else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
