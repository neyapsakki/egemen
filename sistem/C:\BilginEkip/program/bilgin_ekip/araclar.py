"""Asistanın elleri: dosyalar, komutlar, internet, tarayıcı, Depo notları.

Her araç: ad, açıklama (modelin okuyacağı), parametreler (JSON şeması), işlev. İşlevler her zaman YAZI döndürür (model okur).
Riskli işlemler Baglam.onay(...) ile telefona sorulur; «hayır» ya da süre dolarsa işlem yapılmaz ve model bunu öğrenir."""
import datetime
import fnmatch
import html
import html.parser
import json
import os
import re
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

from . import ayar, guvenlik

METIN_UZANTI = {".txt", ".md", ".py", ".cs", ".cpp", ".c", ".h", ".hpp", ".js", ".ts", ".json", ".csv", ".xml", ".html", ".htm", ".css",
                ".ini", ".cfg", ".toml", ".yaml", ".yml", ".ps1", ".bat", ".cmd", ".sql", ".log", ".csproj", ".sln", ".java", ".go", ".rs",
                ".php", ".rb", ".sh", ".gitignore", ".env.example", ".tsx", ".jsx", ".vue", ".kt", ".swift", ".lua", ".r", ".m"}


def sakla_kisalt(b, m, n):
    """2.3: kısaltırken tamamını işin çıktı klasörüne yazar (cikti_oku ile okunur)."""
    from . import cikti
    return cikti.kisalt(str(m or ""), cikti.klasor(b.calisma), n)


def kisalt(m, n=8000):
    m = str(m or "")
    if len(m) <= n:
        return m
    y = n // 2
    return m[:y] + "\n\n… [%d karakter kısaltıldı] …\n\n" % (len(m) - n) + m[-y:]


class Reddedildi(Exception):
    pass


class Baglam:
    """Bir işin çalışma ortamı. depo=None ise (deneme / sınav) onaylar onay_islevi ile verilir."""

    def __init__(self, is_id, calisma, olay=None, onay_islevi=None, depo=None):
        self.is_id, self.calisma = is_id, Path(calisma)
        self.calisma.mkdir(parents=True, exist_ok=True)
        self._olay = olay or (lambda m, t="adim": False)
        self._onay = onay_islevi
        self.depo = depo
        self.kanitlar = []          # denetçinin baktığı somut çıktılar
        self.degisiklik = []        # yapılan değişiklikler (yazılan / taşınan / silinen dosyalar, çalışan komutlar)
        self.iptal = False
        self.gece_denemesi = os.environ.get("BILGIN_GECE") == "1"      # araç süreci bunu ortamdan öğrenir
        self.onay_kimlikleri = {}
        self.yapilanlar = []        # onaysız çalışmada kendiliğinden yapılan önemli adımlar (sonuçta kullanıcıya listelenir)
        self.model = None           # ekip verir (göz / video özeti aynı yerel modeli kullanır)

    def olay(self, metin, tur="adim"):
        if self.depo is not None:      # 2.9.2: nöbetçi raporu ve yerel adım günlüğü (kilit klasöründe)
            from . import nobet
            nobet.adim(self.is_id, metin)
        if self._olay(metin, tur):
            self.iptal = True
        return self.iptal

    def onay(self, soru, ayrinti=""):
        """Kullanıcıya sorar. Evet → onay kimliği (int ya da True), hayır → None."""
        if self._onay:
            return self._onay(soru, ayrinti)
        if not self.depo:
            return None
        oid = self.depo.onay_iste(self.is_id, soru, guvenlik.gizli_temizle(ayrinti))
        ilk = self.depo.onay_durumu(oid)      # Depo'da «onay sormadan çalışsın» açıksa hemen «evet» gelir (para / satın alma hariç)
        if ilk.get("durum") == "evet":
            self.yapilanlar.append(soru)
            return oid
        if self.gece_denemesi:      # 2.5.5: gece kimse yok; onay isteyen adım yapılmaz, iş beklemez
            self.olay("🔐 Gece denemesi: onay isteyen adım yapılmadı: %s" % soru)
            return None
        self.olay("🔐 Onay bekleniyor: %s" % soru, "onay")
        son = time.time() + 60 * float(ayar.oku().get("onay_bekleme_dk") or 60)
        bekle = 2.0
        while time.time() < son:
            d = self.depo.onay_durumu(oid)
            if d.get("iptal"):
                self.iptal = True
                return None
            if d.get("durum") == "evet":
                return oid
            if d.get("durum") == "hayir":
                return None
            time.sleep(bekle)
            bekle = min(10.0, bekle * 1.3)
        return None

    def yaz_izni(self, yol, ne):
        """Yazma izni: işin kendi klasörü ve izinli klasörler serbest; başka yer telefondan onay ister."""
        if guvenlik.asla_mi(yol):
            raise Reddedildi("Bu konuma (%s) asistan dokunamaz." % yol)
        if guvenlik.izinli_mi(yol, [self.calisma]):
            return True
        if not ust_var_mi(yol):      # uydurma yol (ör. /workdir/...): telefona sorma, modele doğrusunu söyle
            raise Reddedildi("Bu yol bu bilgisayarda yok: %s. Çalışma klasörü: %s — göreli yol kullan (ör. «dosya.py»)." % (yol, self.calisma))
            return True
        if self.onay("%s: %s" % (ne, yol), "Bu konum izinli klasörlerin dışında.") is None:
            raise Reddedildi("Kullanıcı onaylamadı: %s" % yol)
        return True


def ust_var_mi(yol):
    """Yolun sürücüsünün altındaki ilk klasör gerçekten var mı? (C:\\workdir gibi uydurma kökleri yakalar.)"""
    p = Path(yol)
    parcalar = p.parts
    if len(parcalar) < 2:
        return True
    return Path(parcalar[0], parcalar[1]).exists()


def _yol(b, y):
    y = os.path.expandvars(os.path.expanduser(str(y or "").strip().strip('"')))
    if not y:
        return b.calisma
    p = Path(y)
    return p if p.is_absolute() else (b.calisma / p)


def _boyut(n):
    for b in ("B", "KB", "MB", "GB"):
        if n < 1024 or b == "GB":
            return ("%d %s" % (n, b)) if b == "B" else ("%.1f %s" % (n, b))
        n /= 1024.0


# ------------------------------------------------------------------ dosyalar
def klasor_listele(b, yol=".", desen="*", alt_klasorler=False):
    p = _yol(b, yol)
    if not p.is_dir():
        return "Klasör yok: %s" % p
    satir, n = [], 0
    gezgin = os.walk(p) if alt_klasorler else [(str(p), [d.name for d in p.iterdir() if d.is_dir()], [f.name for f in p.iterdir() if f.is_file()])]
    for kok, dirs, files in gezgin:
        dirs[:] = sorted(d for d in dirs if not d.startswith((".git", "node_modules", "__pycache__", ".venv", "bin", "obj")))
        for d in dirs:
            if fnmatch.fnmatch(d.lower(), desen.lower()) or desen == "*":
                satir.append("[klasör] %s" % os.path.relpath(os.path.join(kok, d), p))
                n += 1
        for f in sorted(files):
            if not fnmatch.fnmatch(f.lower(), desen.lower()):
                continue
            t = os.path.join(kok, f)
            try:
                s = os.stat(t)
                satir.append("%s  (%s, %s)" % (os.path.relpath(t, p), _boyut(s.st_size), time.strftime("%Y-%m-%d %H:%M", time.localtime(s.st_mtime))))
            except OSError:
                satir.append(os.path.relpath(t, p))
            n += 1
            if n >= 400:
                break
        if n >= 400:
            satir.append("… (ilk 400 gösterildi)")
            break
    return "%s içinde %d öğe:\n%s" % (p, n, "\n".join(satir) if satir else "(boş)")


def _pdf_ocr(p, sayfalar, sira):
    try:
        import tempfile

        import pypdfium2 as pdfium

        from . import medya
    except ImportError:
        return sayfalar
    d = pdfium.PdfDocument(str(p))
    with tempfile.TemporaryDirectory() as g:
        for i in sira:
            f = os.path.join(g, "s%d.png" % i)
            d[i].render(scale=2.0).to_pil().save(f)
            y = medya.ocr(f)
            if y:
                sayfalar[i] = "(taranmış sayfa, OCR ile okundu)\n" + "\n".join(y)
    d.close()
    return sayfalar


def belge_metni(p):
    u = p.suffix.lower()
    if u == ".pdf":
        from pypdf import PdfReader
        r = PdfReader(str(p))
        sayfalar = [(s.extract_text() or "").strip() for s in r.pages[:200]]
        bos = [i for i, t in enumerate(sayfalar) if len(t) < 20]
        if bos:      # taranmış (resim) sayfalar: yazıları OCR ile oku (en çok 30 sayfa)
            sayfalar = _pdf_ocr(p, sayfalar, bos[:30])
        return "\n\n".join("[Sayfa %d]\n%s" % (i + 1, t) for i, t in enumerate(sayfalar))
    if u in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"):
        from . import medya
        y = medya.ocr(p)
        if y is None:
            return None
        return "Resimdeki yazılar (OCR, harfi harfine; resmin ne gösterdiği için resme_bak):\n" + ("\n".join(y) or "(yazı bulunamadı)")
    if u == ".docx":
        import docx
        d = docx.Document(str(p))
        parca = [x.text for x in d.paragraphs]
        for t in d.tables:
            for r in t.rows:
                parca.append(" | ".join(c.text.strip() for c in r.cells))
        return "\n".join(parca)
    if u in (".xlsx", ".xlsm"):
        import openpyxl
        wb = openpyxl.load_workbook(str(p), read_only=True, data_only=True)
        out = []
        for ws in wb.worksheets[:10]:
            out.append("[Sayfa: %s]" % ws.title)
            for i, r in enumerate(ws.iter_rows(values_only=True)):
                if i >= 2000:
                    out.append("…")
                    break
                if any(v is not None for v in r):
                    out.append(" | ".join("" if v is None else str(v) for v in r))
        return "\n".join(out)
    return None


def dosya_oku(b, yol, bas=1, adet=400):
    p = _yol(b, yol)
    if not p.is_file():
        return "Dosya yok: %s" % p
    try:
        m = belge_metni(p)
    except Exception as e:      # noqa: BLE001
        return "Belge okunamadı (%s): %s" % (p.name, e)
    if m is not None:
        return sakla_kisalt(b, "%s (%s):\n%s" % (p, _boyut(p.stat().st_size), m), 30000)
    ham = p.read_bytes()[:4_000_000]
    if b"\x00" in ham[:8000] and p.suffix.lower() not in METIN_UZANTI:
        return "%s ikili (metin olmayan) bir dosya, %s." % (p, _boyut(p.stat().st_size))
    for kod in ("utf-8-sig", "utf-8", "cp1254", "latin-1"):
        try:
            t = ham.decode(kod)
            break
        except UnicodeDecodeError:
            continue
    satirlar = t.splitlines()
    bas = max(1, int(bas or 1))
    adet = max(1, min(2000, int(adet or 400)))
    sec = satirlar[bas - 1: bas - 1 + adet]
    ust = "%s — %d satır; %d–%d gösteriliyor:\n" % (p, len(satirlar), bas, bas - 1 + len(sec))
    return kisalt(ust + "\n".join("%5d│ %s" % (bas + i, s) for i, s in enumerate(sec)), 40000)


def _yedekle(b, p):
    if p.exists() and not guvenlik.izinli_mi(p, [b.calisma / "yedek"]):
        pass
    if p.exists() and p.is_file():
        y = b.calisma / "yedek" / time.strftime("%H%M%S") / p.name
        y.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, y)
        return y
    return None


IKILI_UZANTI = {".docx": "python-docx (ya da «docx» becerisi)", ".xlsx": "openpyxl (ya da «xlsx» becerisi)",
                ".pptx": "python-pptx (ya da «pptx» becerisi)", ".pdf": "reportlab / pypdf (ya da «pdf» becerisi)", ".zip": "zipfile",
                ".png": "Pillow", ".jpg": "Pillow", ".jpeg": "Pillow", ".mp3": "seslendir aracı", ".mp4": "ffmpeg", ".xls": "openpyxl", ".doc": "python-docx"}


def dosya_yaz(b, yol, icerik):
    p = _yol(b, yol)
    if p.suffix.lower() in IKILI_UZANTI:      # 21.12 sınavı: model .pptx dosyasına düz yazı yazdı → bozuk dosya
        return ("YAPILMADI: %s düz yazı dosyası değil; böyle yazılırsa açılmaz. Bir Python programı yazıp (dosya_yaz ile .py) komut aracıyla "
                "çalıştır ve dosyayı %s ile oluştur; sonra dosya_oku ile kontrol et." % (p.name, IKILI_UZANTI[p.suffix.lower()]))
    b.yaz_izni(p, "Dosya yazılacak")
    p.parent.mkdir(parents=True, exist_ok=True)
    y = _yedekle(b, p)
    p.write_text(icerik if icerik.endswith("\n") or not icerik else icerik + "\n", encoding="utf-8", newline="")
    b.degisiklik.append("yazıldı: %s" % p)
    return "Yazıldı: %s (%d satır).%s" % (p, icerik.count("\n") + 1, (" Eski hâli yedeklendi: %s" % y) if y else "")


def dosya_duzenle(b, yol, eski, yeni):
    p = _yol(b, yol)
    if not p.is_file():
        return "Dosya yok: %s" % p
    t = p.read_text(encoding="utf-8", errors="replace")
    n = t.count(eski)
    if n == 0:
        return "Değiştirilecek metin dosyada bulunamadı (boşluklar dahil birebir olmalı). Önce dosya_oku ile bakın."
    if n > 1:
        return "Değiştirilecek metin dosyada %d kez geçiyor; daha uzun (tek geçen) bir parça verin." % n
    b.yaz_izni(p, "Dosya değiştirilecek")
    _yedekle(b, p)
    p.write_text(t.replace(eski, yeni), encoding="utf-8", newline="")
    b.degisiklik.append("değiştirildi: %s" % p)
    return "Değiştirildi: %s" % p


def dosya_ara(b, kok=".", ad_deseni="*", icerik="", en_cok=100):
    p = _yol(b, kok)
    if not p.is_dir():
        return "Klasör yok: %s" % p
    bulunan, taranan = [], 0
    rx = re.compile(re.escape(icerik), re.I) if icerik else None
    for k, dirs, files in os.walk(p):
        dirs[:] = [d for d in dirs if not d.startswith((".git", "node_modules", "__pycache__", ".venv", "$Recycle"))]
        for f in files:
            if not fnmatch.fnmatch(f.lower(), (ad_deseni or "*").lower()):
                continue
            t = os.path.join(k, f)
            taranan += 1
            if rx:
                try:
                    if os.path.getsize(t) > 3_000_000:
                        continue
                    with open(t, "rb") as h:
                        v = h.read().decode("utf-8", "ignore")
                except OSError:
                    continue
                m = rx.search(v)
                if not m:
                    continue
                satir_no = v.count("\n", 0, m.start()) + 1
                bulunan.append("%s:%d: %s" % (t, satir_no, v[v.rfind("\n", 0, m.start()) + 1: v.find("\n", m.end())][:200].strip()))
            else:
                bulunan.append(t)
            if len(bulunan) >= int(en_cok or 100):
                return "İlk %d sonuç:\n%s" % (len(bulunan), "\n".join(bulunan))
        if taranan > 200000:
            break
    return ("%d sonuç:\n%s" % (len(bulunan), "\n".join(bulunan))) if bulunan else "Bulunamadı (%d dosyaya bakıldı)." % taranan


def dosya_tasi(b, kaynak, hedef):
    k, h = _yol(b, kaynak), _yol(b, hedef)
    if not k.exists():
        return "Kaynak yok: %s" % k
    if h.exists() and h.is_dir():
        h = h / k.name
    if h.exists():
        return "Hedefte aynı adlı dosya var: %s (üzerine yazılmadı)." % h
    for y in (k, h):
        if guvenlik.asla_mi(y):
            raise Reddedildi("Bu konuma asistan dokunamaz: %s" % y)
    if not (guvenlik.izinli_mi(k, [b.calisma]) and guvenlik.izinli_mi(h, [b.calisma])):
        if b.onay("Taşınacak: %s → %s" % (k, h), "İzinli klasörlerin dışında.") is None:
            raise Reddedildi("Kullanıcı onaylamadı.")
    h.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(k), str(h))
    b.degisiklik.append("taşındı: %s → %s" % (k, h))
    return "Taşındı: %s → %s" % (k, h)


def dosya_sil(b, yol):
    """Gerçek silme yok: «cop» klasörüne taşır (geri alınabilir)."""
    p = _yol(b, yol)
    if not p.exists():
        return "Zaten yok: %s" % p
    if guvenlik.asla_mi(p):
        raise Reddedildi("Bu konuma asistan dokunamaz: %s" % p)
    if not guvenlik.izinli_mi(p, [b.calisma]) or not str(p).startswith(str(b.calisma)):
        if b.onay("Silinecek (çöpe taşınacak): %s" % p, "Geri almak için: %s" % ayar.COP) is None:
            raise Reddedildi("Kullanıcı silmeyi onaylamadı.")
    h = ayar.COP / time.strftime("%Y-%m-%d_%H%M%S") / p.name
    h.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(p), str(h))
    b.degisiklik.append("çöpe taşındı: %s → %s" % (p, h))
    return "Çöpe taşındı: %s (geri almak için: %s)" % (p, h)


# ------------------------------------------------------------------ komut
def komut_ortami():
    """Komutlar asistanın kendi Python'unu (beceri betikleri için gereken paketler orada), belge araçlarını (LibreOffice, Node
    paketleri) bulsun."""
    import sys
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    ek = [os.path.dirname(sys.executable)]
    kod = str(Path(__file__).resolve().parent.parent)      # 2.2: «python -m bilgin_ekip.uzman…» her klasörden çalışsın
    if kod not in (env.get("PYTHONPATH") or "").split(os.pathsep):
        env["PYTHONPATH"] = os.pathsep.join(x for x in (env.get("PYTHONPATH"), kod) if x)
    if ayar.WINDOWS:
        ek += [p for p in (r"C:\Program Files\LibreOffice\program", r"C:\Program Files\nodejs", str(ayar.KOK / "node" / "node_modules" / ".bin"))
               if os.path.isdir(p)]
    env["PATH"] = os.pathsep.join(ek + [env.get("PATH", "")])
    nm = ayar.KOK / "node" / "node_modules"
    if nm.is_dir():
        env["NODE_PATH"] = str(nm) + (os.pathsep + env["NODE_PATH"] if env.get("NODE_PATH") else "")
    _derleme_ortami(env)
    return env


def _derleme_ortami(env):
    """2.9.2 (iş 199): ajan kurulu JDK'yı bulamayıp yenisini indirdi; Gradle arkada açık kalan hizmetiyle 6 saniyelik derlemeyi 10 dakika bekletti. Kurulu araçlar ortamdan bulunur, arka plan hizmetleri kapalıdır."""
    env.update(MSBUILDDISABLENODEREUSE="1", UseSharedCompilation="false", DOTNET_CLI_USE_MSBUILD_SERVER="0", GIT_TERMINAL_PROMPT="0", npm_config_yes="true", PIP_NO_INPUT="1")
    try:
        from .uzman import studyo
        a = studyo.android_ortam()
        if a.get("JAVA_HOME") and os.path.isdir(a["ANDROID_HOME"]):
            env.update(a)
            env["GRADLE_OPTS"] = "-Dorg.gradle.daemon=false -Dkotlin.compiler.execution.strategy=in-process"
            g = studyo.gradle()
            env["PATH"] = os.pathsep.join([os.path.join(a["JAVA_HOME"], "bin")] + ([str(g.parent)] if g else []) + [os.path.join(a["ANDROID_HOME"], "platform-tools"), env["PATH"]])
            p = Path(a["GRADLE_USER_HOME"]) / "gradle.properties"
            if p.parent.is_dir() and not p.exists():
                p.write_text("org.gradle.daemon=false\nkotlin.compiler.execution.strategy=in-process\nandroid.overridePathCheck=true\n", encoding="utf-8")
        d = studyo.dotnet()
        if d:
            env.update(studyo.dotnet_ortam())
            env["PATH"] = os.pathsep.join([str(d.parent), env["PATH"]])
        w = studyo.klasor("masaustu") / "w64devkit" / "bin"      # 2.9.18 (iş 228): ajan kurulu C/C++ derleyicisini göremeyip internetten yenisini kurdu. En SONA eklenir: Windows'un kendi komutlarını gölgelemesin
        if (w / "g++.exe").is_file():
            env["PATH"] = env["PATH"] + os.pathsep + str(w)
    except Exception:      # noqa: BLE001 — paket kurulu değilse eskisi gibi
        pass


def komut(b, komut, klasor="", sure=180):
    kl = _yol(b, klasor) if klasor else b.calisma
    if not kl.is_dir():
        return "Klasör yok: %s" % kl
    r = guvenlik.komut_riski(komut)
    if r:
        if b.onay("Komut çalıştırılacak (%s)" % r, "Klasör: %s\n\n%s" % (kl, komut)) is None:
            raise Reddedildi("Kullanıcı komutu onaylamadı.")
    sure = max(5, min(3600, int(sure or 180)))
    if ayar.WINDOWS:
        k = ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command",
             "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $OutputEncoding=[Text.Encoding]::UTF8; $ProgressPreference='SilentlyContinue'; " + komut]
        bayrak = 0x08000000
    else:
        k, bayrak = ["bash", "-lc", komut], 0
    t0 = time.time()
    env = komut_ortami()
    try:
        c = subprocess.run(k, cwd=str(kl), capture_output=True, timeout=sure, creationflags=bayrak, env=env, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as e:
        cikti = ((e.stdout or b"") + (e.stderr or b"")).decode("utf-8", "replace")
        b.kanitlar.append({"komut": komut, "kod": None, "cikti": kisalt(cikti, 3000)})
        return "ZAMAN AŞIMI (%d sn). Son çıktı:\n%s" % (sure, kisalt(cikti, 6000))
    out = c.stdout.decode("utf-8", "replace")
    err = c.stderr.decode("utf-8", "replace")
    cikti = out + (("\n[hata çıktısı]\n" + err) if err.strip() else "")
    b.kanitlar.append({"komut": komut, "kod": c.returncode, "cikti": kisalt(cikti, 3000)})
    b.degisiklik.append("komut: %s" % komut[:200])
    return "Çıkış kodu %d (%.1f sn)\n%s" % (c.returncode, time.time() - t0, kisalt(cikti, 9000) or "(çıktı yok)")


# ------------------------------------------------------------------ internet
TARAYICI_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def _getir(adres, veri=None, sure=25, en_cok=6_000_000):
    from . import arama
    adres = arama.duz_adres(adres)
    viki = re.search(r"(?i)^https?://[^/]*\b(wikipedia|wikimedia|wiktionary)\.org/", adres)      # Vikipedi, kimliğini söylemeyen programı geri çeviriyor
    r = urllib.request.Request(adres, data=veri, headers={"User-Agent": arama.KIMLIK if viki else TARAYICI_UA, "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8"})
    with urllib.request.urlopen(r, timeout=sure) as c:
        ham = c.read(en_cok)
        tur = c.headers.get("Content-Type", "")
        m = re.search(r"charset=([\w-]+)", tur)
        return ham, tur, (m.group(1) if m else None), c.geturl()


class _Metin(html.parser.HTMLParser):
    ATLA = {"script", "style", "noscript", "svg", "template", "iframe", "nav", "footer", "form"}
    BLOK = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section", "article", "pre", "blockquote", "table", "ul", "ol"}

    def __init__(self, taban):
        super().__init__(convert_charrefs=True)
        self.taban, self.p, self.atla, self.baslik, self.bas, self.linkler, self._a = taban, [], 0, "", False, [], None

    def handle_starttag(self, t, a):
        if t in self.ATLA:
            self.atla += 1
        if t == "title":
            self.bas = True
        if t in self.BLOK:
            self.p.append("\n")
        if t in ("h1", "h2", "h3"):
            self.p.append("## ")
        if t == "li":
            self.p.append("- ")
        if t == "a":
            h = dict(a).get("href")
            if h and not h.startswith(("javascript:", "#", "mailto:")):
                self._a = [urllib.parse.urljoin(self.taban, h), ""]

    def handle_endtag(self, t):
        if t in self.ATLA and self.atla:
            self.atla -= 1
        if t == "title":
            self.bas = False
        if t in self.BLOK:
            self.p.append("\n")
        if t == "a" and self._a:
            if self._a[1].strip() and len(self.linkler) < 60:
                self.linkler.append((self._a[1].strip()[:80], self._a[0]))
            self._a = None

    def handle_data(self, d):
        if self.bas:
            self.baslik += d
        elif not self.atla:
            self.p.append(d)
            if self._a:
                self._a[1] += d

    def metin(self):
        t = re.sub(r"[ \t\r\f\v]+", " ", "".join(self.p))
        t = re.sub(r"(?m)^[ \-#·•|]+$", "", t)      # 2.5.8: boş liste ve başlık satırları (Vikipedi sayfasının başında yüzlerce) bağlamı dolduruyordu
        return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def _sayfa_ac(adres):
    """(başlık, metin, bağlantılar, son adres)"""
    ham, tur, cs, son = _getir(adres)
    if "pdf" in tur or adres.lower().endswith(".pdf"):
        import io
        from pypdf import PdfReader
        r = PdfReader(io.BytesIO(ham))
        return "", "PDF %s:\n%s" % (son, "\n\n".join((s.extract_text() or "") for s in r.pages[:60])), None, son
    for kod in filter(None, [cs, "utf-8", "cp1254", "latin-1"]):
        try:
            t = ham.decode(kod)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    if "html" not in tur and "<html" not in t[:2000].lower():
        return "", "%s:\n%s" % (son, t), None, son
    p = _Metin(son)
    p.feed(t)
    return p.baslik.strip(), p.metin(), p.linkler, son


def sayfa_metni(adres):
    """Sayfanın KESİLMEMİŞ yazısı (alıntı denetimi için)."""
    b, m, _, _ = _sayfa_ac(adres)
    return b + "\n" + m


def web_oku(b, adres):
    if not re.match(r"^https?://", adres or "", re.I):
        return "Adres http:// ya da https:// ile başlamalı."
    try:
        baslik, m, linkler, son = _sayfa_ac(adres)
    except Exception as e:      # noqa: BLE001
        return "Sayfa açılamadı: %s (JavaScript isteyen sayfalar için «tarayici» aracını kullanın)" % e
    if linkler is None:
        return kisalt(m, 30000)
    b.kanitlar.append({"web": son, "baslik": baslik[:200]})
    return sakla_kisalt(b, "Başlık: %s\nAdres: %s\n\n%s\n\nBağlantılar:\n%s" % (baslik, son, m, "\n".join("- %s → %s" % l for l in linkler[:30])), 24000)


def web_ara(b, sorgu, adet=8, alan=""):
    """Birkaç arama kaynağı sırayla denenir (arama.py)."""
    from . import arama
    l, hata = arama.ara(str(sorgu or "").strip(), max(1, min(20, int(adet or 8))))
    from . import yol
    al = [a for a in re.split(r"[\s,;]+", str(alan or "").lower()) if a in yol.KAYNAK]
    if al or len(l) < 3:      # 2.9.45: konunun kendi resmî kaynağında da aranır
        l = yol.kaynakta_ara(str(sorgu or "").strip(), al or ["acik_kaynak", "yazilim_soru"], 5) + l
        l += [("resmî site", u, yol.KAYNAK[a][0], a) for a in al for u in yol.KAYNAK[a][2]]
    if not l:
        return ("Sonuç bulunamadı (%s). Aynı aramayı yineleme, arama sitelerini kendin açmaya çalışma. Konuyu bildiğin güvenilir bir sitenin sayfasını web_oku ile aç ya da "
                "belge_ara ile bilgisayardaki Vikipedi'ye bak; olmuyorsa «şu an internette arayamıyorum» de, kaynak uydurma." % "; ".join(hata)[:400])
    b.kanitlar.append({"arama": sorgu, "sonuc": len(l)})
    return "«%s» için sonuçlar (sayfayı okumak için web_oku):\n\n%s" % (sorgu, "\n".join("%d. %s\n   %s\n   %s  [%s]" % (i, x[0], x[1], x[2], x[3]) for i, x in enumerate(l, 1)))


# ------------------------------------------------------------------ Depo notları
def notlarda_ara(b, sorgu):
    if not b.depo:
        return "Depo bağlantısı yok (deneme kipi)."
    l = b.depo.notlarda_ara(sorgu)
    if not l:
        return "«%s» notlarda bulunamadı." % sorgu
    return "\n".join("- [not %d] %s (son: %s) — %s" % (n["id"], n["baslik"], (n.get("guncelleme") or "")[:16], (n.get("son_metin") or "")[:120]) for n in l)


def not_oku(b, not_id):
    if not b.depo:
        return "Depo bağlantısı yok (deneme kipi)."
    n = b.depo.not_oku(int(not_id))
    return sakla_kisalt(b, "Not %d: %s\n\n%s" % (n["id"], n["baslik"], n["metin"]), 30000)


def nota_ekle(b, baslik, metin, not_id=None):
    if not b.depo:
        p = b.calisma / ("NOT-%s.md" % re.sub(r"[^\w-]+", "-", baslik)[:60])
        p.write_text("# %s\n\n%s\n" % (baslik, metin), encoding="utf-8")
        return "(Deneme kipi) not dosyaya yazıldı: %s" % p
    oid = b.onay("«%s» notuna yazılsın mı?" % baslik, metin[:1500])
    if oid is None:
        raise Reddedildi("Kullanıcı nota yazmayı onaylamadı.")
    j = b.depo.nota_ekle(oid, baslik, metin, not_id)
    b.degisiklik.append("nota yazıldı: %s" % baslik)
    return "Nota yazıldı (not %s)." % j.get("not_id")


def _resme_bak(b, yol, soru=""):
    from . import medya
    return medya.resme_bak(b, b.model, yol, soru)


def _video_ozetle(b, yol, soru=""):
    from . import medya
    return medya.video_ozetle(b, b.model, yol, soru)


def _seslendir(b, metin, dosya_adi="", hiz=1.0):
    from . import medya
    return medya.seslendir(b, metin, dosya_adi, hiz)


def _youtube_ozetle(b, adres, soru=""):
    from . import medya
    return medya.youtube_ozetle(b, adres, soru)


def onay_iste(b, soru, ayrinti=""):
    return "Kullanıcı ONAYLADI." if b.onay(soru, ayrinti) is not None else "Kullanıcı REDDETTİ ya da cevap vermedi. Bu adımı yapma."


# ------------------------------------------------------------------ araç tanımları (modelin gördüğü)
def _s(ozellik, zorunlu):
    return {"type": "object", "properties": ozellik, "required": zorunlu}


S, I, B_ = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
def _claude_sor(b, soru, dosyalar=None, kip="oku"):
    from . import dis_akil
    return dis_akil.sor(b, "claude", soru, dosyalar or [], "yaz" if kip == "yaz" else "oku")


def _gemini_sor(b, soru, dosyalar=None, kip="oku"):
    from . import dis_akil
    return dis_akil.sor(b, "gemini", soru, dosyalar or [], "yaz" if kip == "yaz" else "oku")


def _hafizada_ara(b, ne):
    from . import hafiza
    l = hafiza.bul(ne, 8)
    return "\n\n".join("[%s] %s" % (t, m) for t, m in l) or "Hafızada ilgili not yok."


def _hafizadan_sil(b, ne):
    from . import hafiza
    if b.onay("Hafızadan silinecek: «%s» ile ilgili notlar" % ne[:100], "Geri alınamaz.") is None:
        raise Reddedildi("Kullanıcı onaylamadı.")
    return "%d not silindi." % hafiza.unut(ne)


def _metin_isle(b, talimat, metin="", dosya=""):
    from . import bulut
    if dosya and not metin:
        p = _yol(b, dosya)
        if not p.is_file():
            return "Dosya yok: %s" % p
        metin = belge_metni(p) or p.read_text(encoding="utf-8", errors="replace")
    if not (metin or "").strip():
        return "İşlenecek metin yok."
    sonuc, yer = bulut.isle(b, talimat, metin, getattr(b, "model", None))
    return "(%s)\n%s" % (yer, sonuc)


def _belge_ara(b, sorgu, adet=5):
    from .uzman import belge, vikipedi
    y = belge.ara_yazi(sorgu, max(1, min(int(adet or 5), 10)))
    if vikipedi.var():
        try:
            v = vikipedi.ara(sorgu, 4)
        except RuntimeError:
            v = []
        if v:
            y = "Türkçe Vikipedi (tamamı: belge_oku no=\"v:başlık\"):\n\n" + "\n\n".join("[v:%s] %s" % (a, m) for a, m in v) + "\n\n———\n\nLinux belgeleri:\n\n" + y
    return y


def _belge_oku(b, no):
    from .uzman import belge, vikipedi
    if str(no).startswith("v:"):
        x = vikipedi.oku(str(no)[2:]) if vikipedi.var() else {"metin": ""}
        return "[Türkçe Vikipedi, Eylül 2026] %s\n\n%s" % (x["baslik"], x["metin"]) if x["metin"] else "Bu başlıkta madde bulunamadı."
    return belge.oku(re.sub(r"\D", "", str(no)) or 0)


def _beceri_ac(b, ad, dosya=""):
    from . import beceri
    if not dosya:
        return beceri.ac(ad) or "Böyle beceri yok. Olanlar: %s" % ", ".join(sorted(beceri.katalog()))
    x = beceri.katalog().get(ad)
    if not x or not x["klasor"]:
        return "Bu becerinin ek dosyası yok."
    p = (x["klasor"] / dosya).resolve()
    if not p.is_relative_to(x["klasor"].resolve()) or not p.is_file():
        return "Becerinin klasöründe böyle dosya yok: %s" % dosya
    return kisalt(p.read_text(encoding="utf-8", errors="replace"), 30000)


def _denetle(b, yol):
    from . import uzman
    p = _yol(b, yol)
    if not p.is_file():
        return "Dosya yok: %s" % p
    ok, m, y = uzman.denetle(p)
    if not m:
        return "Bu tür için denetçi yok (olanlar: %s)." % ", ".join(sorted(uzman.MODUL))
    return y if ok is not None else "Denenemedi: %s" % y


# ------------------------------------------------------------------ 2.3 anayasal kabiliyetler (gövdeleri ayrı dosyalarda; burada yalnız kapı)
def _satir_oku(b, yol, bas=1, adet=300):
    from . import satir
    return satir.satir_oku(b, yol, bas, adet)


def _satir_duzenle(b, yol, islemler, yine_de=False):
    from . import satir
    return satir.satir_duzenle(b, yol, islemler, yine_de)


def _cikti_oku(b, no, bas=0, adet=120, ara=""):
    from . import cikti
    return cikti.cikti_oku(b, no, bas, adet, ara)


def _kod_haritasi(b, klasor=".", ad="", derinlik=3):
    from .uzman import harita
    return harita.arac(b, klasor, ad, derinlik)


def _tablo_hesapla(b, dosyalar, sorgu="", kaydet=""):
    from .uzman import tablo
    return tablo.arac(b, dosyalar, sorgu, kaydet)


def _video_isle(b, yol="", islem="bilgi", cikti="", bas=None, son=None, araliklar=None, dosyalar=None, deger=None):
    from .uzman import video
    return video.arac(b, yol, islem, cikti, bas, son, araliklar, dosyalar, deger)


def _resim_uret(b, istem, dosya_adi="", boyut="kare", adet=1, tohum=None):
    from .uzman import resim
    return resim.arac(b, istem, dosya_adi, boyut, adet, tohum)


def _plan_yap(b, tur, veri, kaydet=""):
    from .uzman import planlayici
    return planlayici.arac(b, tur, veri, kaydet)


def _sema_ciz(b, kutular, oklar, baslik="", yon="asagi", dosya_adi="sema"):
    from .uzman import sema
    return sema.arac(b, kutular, oklar, baslik, yon, dosya_adi)


def _studyo(b, islem, paket="", dosya="", ek=None):
    from .uzman import studyo
    return studyo.arac(b, islem, paket, dosya, ek)


def _celiski_bul(b, konu="", metin=""):
    """Notlarda (Depo) ve geçmiş iş hafızasında çelişen bilgi. metin verilirse o da karşılaştırılır (yeni yazılacak not gibi)."""
    from . import celiski, hafiza
    k, hata = [], ""
    if b.depo:
        try:
            if not konu and not metin:
                l = b.depo.celiskiler()
                return "Notlarda çelişki bulunmadı." if not l else "Notlarda çelişen %d yer:\n%s" % (len(l), celiski.yazi(l))
            gor = set()
            for q in ([konu] if konu else []) + [w for w in sorted(set(re.findall(r"[a-zçğıöşüA-ZÇĞİÖŞÜ]{4,}", metin or "")), key=len, reverse=True)[:5]]:
                for n in b.depo.notlarda_ara(q)[:10]:
                    if n["id"] not in gor and len(gor) < 25:
                        gor.add(n["id"])
                        t = b.depo.not_oku(n["id"])
                        k.append({"id": "not %s" % n["id"], "baslik": "%s [not %s]" % (t["baslik"], n["id"]), "tarih": n.get("guncelleme") or "", "metin": t["metin"]})
        except Exception as e:      # noqa: BLE001
            hata = " (Depo'ya ulaşılamadı: %s)" % str(e)[:120]
    for i, (t, m) in enumerate(hafiza.bul(konu or metin, 8)):
        k.append({"id": "iş %d" % i, "baslik": "geçmiş iş %s" % t, "tarih": "-".join(reversed(t.split("."))), "metin": hafiza.sade(m)})
    if metin:
        k.append({"id": "yeni", "baslik": "yeni yazılan", "tarih": "9999", "metin": metin})
    l = celiski.bul(k)
    return ("Çelişen %d yer (hangisinin doğru olduğuna sen karar verme; kullanıcıya iki kaynağı da göster):\n%s" % (len(l), celiski.yazi(l)) if l else
            "Bakılan %d kayıtta çelişki bulunmadı." % len(k)) + hata


def _kod_ajani(b, gorev, klasor="", sure_sn=1800):
    from . import kodcu
    return kodcu.calistir(b, gorev, klasor, sure_sn)


ARACLAR = {
    "klasor_listele": ("Bir klasördeki dosya ve klasörleri boyut ve tarihleriyle listeler. Göreli yol işin çalışma klasörüne göredir.",
                       _s({"yol": S, "desen": dict(S, description="ör. *.pdf"), "alt_klasorler": B_}, ["yol"]), klasor_listele),
    "dosya_oku": ("Dosyayı satır numaralarıyla okur. PDF, Word (.docx) ve Excel (.xlsx) dosyalarının yazısını da çıkarır.",
                  _s({"yol": S, "bas": dict(I, description="başlangıç satırı"), "adet": dict(I, description="satır sayısı")}, ["yol"]), dosya_oku),
    "dosya_yaz": ("Dosyayı baştan yazar (yoksa oluşturur; varsa eski hâli yedeklenir). Kod ve metin dosyaları için.",
                  _s({"yol": S, "icerik": S}, ["yol", "icerik"]), dosya_yaz),
    "dosya_duzenle": ("Dosyada birebir geçen bir parçayı yenisiyle değiştirir (küçük düzeltmeler için; parça dosyada tek kez geçmeli).",
                      _s({"yol": S, "eski": S, "yeni": S}, ["yol", "eski", "yeni"]), dosya_duzenle),
    "dosya_ara": ("Klasörde (alt klasörler dahil) adına ya da içindeki yazıya göre dosya arar.",
                  _s({"kok": S, "ad_deseni": dict(S, description="ör. *.cs"), "icerik": dict(S, description="aranacak yazı (isteğe bağlı)")}, ["kok"]), dosya_ara),
    "dosya_tasi": ("Dosya ya da klasörü taşır / adını değiştirir. Hedef klasörse içine taşır. Üzerine yazmaz.",
                   _s({"kaynak": S, "hedef": S}, ["kaynak", "hedef"]), dosya_tasi),
    "dosya_sil": ("Dosya ya da klasörü siler (aslında geri alınabilir çöp klasörüne taşır).", _s({"yol": S}, ["yol"]), dosya_sil),
    "komut": ("Windows PowerShell komutu çalıştırır ve çıktısını verir (derleme, test, program çalıştırma, sistem bilgisi). "
              "Dosya silme / taşıma için komut değil dosya araçlarını kullan.",
              _s({"komut": S, "klasor": dict(S, description="çalışılacak klasör (boşsa işin klasörü)"), "sure": dict(I, description="en çok saniye")}, ["komut"]), komut),
    "web_ara": ("İnternette arar (birden çok kaynak). Güncel bilgi gereken her soruda ve nasıl yapılacağını bilmediğin her işte önce bunu kullan. alan (isteğe bağlı) konunun resmî kaynağında da arar: acik_kaynak, yazilim_soru, windows, linux, android, yapay_zeka, web, elektronik, bilim, resmi_tr.", _s({"sorgu": S, "adet": I, "alan": S}, ["sorgu"]), web_ara),
    "web_oku": ("Bir internet sayfasının (ya da PDF'in) yazısını okur.", _s({"adres": S}, ["adres"]), web_oku),
    "belge_ara": ("İnternetsiz arar: Türkçe Vikipedi (kuruluysa; genel bilgi) ve Linux / sanal bilgisayar belgeleri (Arch Wiki, tldr, VirtualBox). Linux komutu, "
                  "ayar dosyası, çekirdek, disk, ağ, servis, kurulum sorularında ezberden yazma: önce bunu İngilizce anahtar sözcükle kullan.",
                  _s({"sorgu": dict(S, description="ör. systemd timer OnCalendar"), "adet": I}, ["sorgu"]), _belge_ara),
    "belge_oku": ("belge_ara sonucunda çıkan #numaralı parçanın tamamını okur.", _s({"no": dict(S, description="ör. 123 ya da v:Ekmek")}, ["no"]), _belge_oku),
    "beceri_ac": ("Bir uzmanlık talimatını (beceri) açar; «dosya» verilirse becerinin ek dosyasını okur (ör. references/ag.md).",
                  _s({"ad": S, "dosya": S}, ["ad"]), _beceri_ac),
    "denetle": ("Ürettiğin dosyayı KESİN denetler; iş bittiğinde de AYNI denetim yapılır, o yüzden bitirmeden önce çağır ve çıkan her sorunu düzelt. "
                "Excel: yeniden hesaplar, hata hücresi ve makro denemesi. HTML: tarayıcıda açar, düğmelere basar, BILGIN_TEST'i çalıştırır. "
                "STL / 3MF / GLB: su geçirmezlik, ölçü. .sh / .ps1 / .cmd / .json / .service: sözdizimi.", _s({"yol": S}, ["yol"]), _denetle),
    "satir_oku": ("Metin / kod dosyasını SATIR İŞARETLERİYLE okur (her satırın başında SAYI:HARFLER│ durur). Var olan bir dosyayı düzeltmeden önce bununla oku; işaretler satir_duzenle'de kullanılır.",
                  _s({"yol": S, "bas": dict(I, description="başlangıç satırı"), "adet": dict(I, description="satır sayısı (en çok 1500)")}, ["yol"]), _satir_oku),
    "satir_duzenle": ("Var olan dosyayı ŞAŞIRMADAN düzeltir. ÖNCE satir_oku çağır; satırı satir_oku'daki işaretle gösterirsin. İşaret tutmuyorsa hiçbir şey yazılmaz ve güncel satırlar döner. "
                      "Bir çağrıda birden çok işlem verilebilir (hepsi birlikte uygulanır). islem: degistir (bas–son arası, son isteğe bağlı) · sil · ekle (bas'tan sonra) · once (bas'tan önce) · basa · sona. "
                      "yeni: yalnız yeni satırlar, işaretsiz, girintisiyle.",
                      _s({"yol": S, "islemler": {"type": "array", "items": _s({"islem": {"type": "string", "enum": ["degistir", "sil", "ekle", "once", "basa", "sona"]},
                                                                                "bas": dict(S, description="satırın işareti: satir_oku çıktısında o satırın başında yazan SAYI:HARFLER; tahmin etme, önce oku"), "son": dict(S, description="son satırın işareti"), "yeni": S}, ["islem"])},
                          "yine_de": dict(B_, description="dosyanın sözdizimi geçici bozulacaksa true")}, ["yol", "islemler"]), _satir_duzenle),
    "cikti_oku": ("«ÇIKTI UZUN … no: …» diye kaydedilmiş uzun çıktının tamamında arar ya da istenen satırlarını okur (bas eksi ise sondan).",
                  _s({"no": S, "ara": dict(S, description="aranacak söz ya da düzenli ifade"), "bas": I, "adet": I}, ["no"]), _cikti_oku),
    "kod_haritasi": ("Projenin haritası. ad boşsa: dosyalar ve tanımları. ad verilirse (işlev, sınıf ya da dosya): onu KİM KULLANIYOR, değişirse zincirleme nereler etkilenir, "
                     "hangi testler koşulmalı. Var olan bir işlevi / dosyayı değiştirmeden ÖNCE çağır; dosyaları tek tek okumaktan ucuzdur.",
                     _s({"klasor": S, "ad": dict(S, description="ör. fiyat_hesapla, Sepet.toplam, kasa.py"), "derinlik": I}, []), _kod_haritasi),
    "tablo_hesapla": ("CSV / Excel / JSON tablolarında KESİN hesap: toplam, ortalama, gruplama, eşleştirme, eksik / yinelenen bulma. Toplamı kendin yapma, tahmin etme. "
                      "Önce sorgu vermeden çağır (tablo ve sütun adları, uyarılar gelir), sonra DuckDB SQL ile sor. kaydet: sonuc.xlsx / sonuc.csv.",
                      _s({"dosyalar": {"type": "array", "items": S}, "sorgu": dict(S, description="tek bir SELECT"), "kaydet": S}, ["dosyalar"]), _tablo_hesapla),
    "celiski_bul": ("Kullanıcının notlarında birbirini tutmayan bilgi arar (bir notta 12, ötekinde 14). konu: hangi konuda; metin: notlarla karşılaştırılacak yeni yazı; ikisi de boşsa bütün notlar.",
                    _s({"konu": S, "metin": S}, []), _celiski_bul),
    "video_isle": ("Video / ses keser ve düzenler, sonucu doğrular. islem: bilgi · kes (bas, son) · parcalar (araliklar: sırayla birleştirir) · sil (araliklar çıkar) · birlestir (dosyalar) · "
                   "sessiz_at · ses_cikar · sustur · ses_duzelt · dikey (deger=kirp isteğe bağlı) · boyut (deger=yükseklik) · kucult (deger=MB) · hiz (deger=kat) · altyazi (deger=dosya.srt) · kare (bas=an).",
                   _s({"yol": S, "islem": S, "cikti": S, "bas": dict(S, description="ör. 1:20"), "son": S, "araliklar": {"type": "array", "items": dict(S, description="ör. 0:10-0:25")},
                       "dosyalar": {"type": "array", "items": S}, "deger": S}, ["islem"]), _video_isle),
    "plan_yap": ("KESİN en iyi plan (hesap çözücü; tahmin değil), sonucu kural kural sınar. tur: vardiya · dagitim (duraklara en kısa sıra, araçlara bölme) · uretim (eldeki malzemeyle en kazançlı miktar) · siparis (gün gün stok / sipariş). "
                 "veri kalıbı için önce «planlama» becerisini aç. Elle plan yapma, sonucu değiştirme. kaydet: plan.xlsx",
                 _s({"tur": {"type": "string", "enum": ["vardiya", "dagitim", "uretim", "siparis"]}, "veri": {"type": "object"}, "kaydet": S}, ["tur", "veri"]), _plan_yap),
    "sema_ciz": ("Akış / örgüt / bağlantı şeması çizer (SVG + PNG); yazı taşmaz, oklar kutudan geçmez, kendisi denetler. Yerleşimi sen yapma.",
                 _s({"baslik": S, "yon": {"type": "string", "enum": ["asagi", "saga"]}, "dosya_adi": S,
                     "kutular": {"type": "array", "items": _s({"id": S, "ad": S, "not": S, "tur": {"type": "string", "enum": ["basla", "is", "karar", "bitir", "uyari", "depo"]}}, ["id", "ad"])},
                     "oklar": {"type": "array", "description": "[[\"a\",\"b\",\"evet\"]]: başlangıç id, bitiş id, isteğe bağlı yazı", "items": {"type": "array", "items": S}}}, ["kutular", "oklar"]), _sema_ciz),
    "studyo": ("Üretim ve bilim stüdyosu: her alanın gerçek aracı ve KESİN denetimi. islem: liste (hangi paketler kurulu) · calistir (paket=bilim|mekanik|elektronik|robotik|animasyon, dosya=.py: o paketin ortamında koşar) · "
               "denetle (dosya: .cir .kicad_sch .kicad_pcb .step project.godot platformio.ini settings.gradle .sln .csproj .c .cpp) · android_iskelet / csharp_iskelet (dosya=klasör, ek=[uygulama adı]) · csharp_yayinla (dosya=.csproj → tek .exe) · guvenlik (dosya ya da klasör). Önce ilgili beceriyi aç.",
               _s({"islem": {"type": "string", "enum": ["liste", "calistir", "denetle", "android_iskelet", "csharp_iskelet", "csharp_yayinla", "guvenlik"]}, "paket": S, "dosya": S, "ek": {"type": "array", "items": S}}, ["islem"]), _studyo),
    "resim_uret": ("Yazıdan resim üretir (bu bilgisayarda, ücretsiz). istem'i AYRINTILI ve İNGİLİZCE yaz: konu, ortam, ışık, bakış açısı, tarz. Resimde yazı isteniyorsa harfi harfine tek tırnakta ver "
                   "('SICAK EKMEK'). boyut: kare, yatay, dikey, genis, hikaye, a4 ya da 1024x768.",
                   _s({"istem": S, "dosya_adi": S, "boyut": S, "adet": I, "tohum": I}, ["istem"]), _resim_uret),
    "notlarda_ara": ("Kullanıcının Bilgin Depo notlarında arar.", _s({"sorgu": S}, ["sorgu"]), notlarda_ara),
    "not_oku": ("Bilgin Depo'daki bir notun tamamını okur.", _s({"not_id": I}, ["not_id"]), not_oku),
    "nota_ekle": ("Kullanıcının Bilgin Depo notuna yazı ekler (telefondan onay ister). not_id yoksa yeni not açılır.",
                  _s({"baslik": S, "metin": S, "not_id": I}, ["baslik", "metin"]), nota_ekle),
    "resme_bak": ("Bir resme (fotoğraf, ekran görüntüsü, taranmış belge) bakar; içindeki yazıları ve ne olduğunu anlatır. soru ile ne aradığını söyle.",
                  _s({"yol": S, "soru": S}, ["yol"]), _resme_bak),
    "video_ozetle": ("Bilgisayardaki bir video ya da ses dosyasını izler / dinler: konuşmayı yazıya çevirir, görüntülere bakar, "
                     "zaman damgalı özet çıkarır (özet ve döküm dosyaya da yazılır).", _s({"yol": S, "soru": S}, ["yol"]), _video_ozetle),
    "seslendir": ("Yazıyı Türkçe sese çevirir (.mp3, telefondan indirilir).", _s({"metin": S, "dosya_adi": S, "hiz": {"type": "number"}}, ["metin"]), _seslendir),
    "youtube_ozetle": ("YouTube bağlantısındaki videoyu özetler (Google Gemini izler; indirme yok). Kapalıysa nasıl açılacağını söyler.",
                       _s({"adres": S, "soru": S}, ["adres"]), _youtube_ozetle),
    "onay_iste": ("Emin olmadığın ya da geri dönüşü olmayan bir adımdan önce kullanıcıya telefondan sor.", _s({"soru": S, "ayrinti": S}, ["soru"]), onay_iste),
    "hafizada_ara": ("Geçmiş işlerin notlarında arar («geçen hafta ne yapmıştık?», «o raporda ne demiştik?»).", _s({"ne": S}, ["ne"]), _hafizada_ara),
    "hafizadan_sil": ("Kullanıcı «… unut» derse ilgili hafıza notlarını siler (onay ister).", _s({"ne": S}, ["ne"]), _hafizadan_sil),
    "metin_isle": ("Uzun bir metni (web sayfası, haber, dosya) TEK ADIMDA işler: özetle, çevir, madde madde çıkar, taslak yaz. Gizli olmayan "
                   "metinler ücretsiz bulut havuzuna gider (hızlı, uzun metin); kişisel bilgi varsa kendiliğinden yerel modelde kalır.",
                   _s({"talimat": S, "metin": S, "dosya": S}, ["talimat"]), _metin_isle),
    "claude_sor": ("Kullanıcının Claude aboneliğiyle Claude'a soru sorar (API yok, günlük sınırlı). Soruyu tam ve açık yaz; gerekli dosyaları "
                   "«dosyalar»la ver (kopyası gider). kip=yaz ise Claude dosya da üretebilir; üretilenler işin klasörüne gelir.",
                   _s({"soru": S, "dosyalar": {"type": "array", "items": S}, "kip": {"type": "string", "enum": ["oku", "yaz"]}}, ["soru"]), _claude_sor),
    "gemini_sor": ("Kullanıcının Google hesabıyla Gemini'ye soru sorar (API yok, ücretsiz kota). Soruyu tam yaz; dosyaları «dosyalar»la ver. "
                   "kip=yaz ise dosya da üretebilir.",
                   _s({"soru": S, "dosyalar": {"type": "array", "items": S}, "kip": {"type": "string", "enum": ["oku", "yaz"]}}, ["soru"]), _gemini_sor),
    "kod_ajani": ("Büyük bir kodlama işini (çok dosyalı yazma, hata ayıklama, yeniden düzenleme) kod ajanına (OpenCode) verir; o dosyaları "
                  "okur, yazar, komut çalıştırır. «gorev»e işi ve başarı ölçütlerini AÇIKÇA yaz. Bitince sonucu kendin test et.",
                  _s({"gorev": S, "klasor": S, "sure_sn": {"type": "integer"}}, ["gorev"]),
                  _kod_ajani),
}


def tarayici_araci():
    from . import tarayici
    return ("tarayici", (tarayici.ACIKLAMA, tarayici.PARAMETRELER, tarayici.calistir))


def tanimlar(adlar):
    l = []
    for ad in adlar:
        if ad == "tarayici":
            _, (a, p, f) = tarayici_araci()
        else:
            a, p, f = ARACLAR[ad]
        l.append({"ad": ad, "aciklama": a, "parametreler": p, "islev": f})
    return l


def cagir(b, tanim, arg):
    f = tanim["islev"]
    if not isinstance(arg, dict):
        return "Parametreler okunamadı; JSON nesnesi olarak ver."
    if "_bozuk" in arg:
        return "Parametreler bozuk JSON: %s" % str(arg["_bozuk"])[:300]
    izinli = set(tanim["parametreler"]["properties"])
    eksik = [z for z in tanim["parametreler"].get("required", []) if z not in arg]
    if eksik:
        return "Eksik parametre: %s" % ", ".join(eksik)
    try:
        return str(f(b, **{k: v for k, v in arg.items() if k in izinli}))
    except Reddedildi as r:
        return "YAPILMADI: %s" % r
    except Exception as e:      # noqa: BLE001
        return "HATA (%s): %s" % (type(e).__name__, str(e)[:800])


def simdi():
    return datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
