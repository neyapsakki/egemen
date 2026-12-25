"""2.9.43 — «Sil, baştan yap»: bir denemenin bütün izi Egemen'in bakmadığı yere alınır; öğretilen yöntem ve kullanıcının dosyaları kalır.

İşletme sahibi 25.12.2026: «Öğrendiyse silsin. Tekrar sohbetten sor. Gerçekten öğrenip öğrenmediğini teyit et.» Eski dosya, eski not ya da o denemeden çıkan beceri dururken yapılan iş öğrenme sayılmaz: kopyadır.
Hiçbir şey yok edilmez: cop\\kenar-<ad>\\ altına taşınır, hafıza satırları orada .json durur. İstek dosyası: <EgemenAI-kaynak>/ham-soz/kenara.json [{"ad": "linux-1", "isler": [275, 276], "beceriler": ["basari-…"]}]; her ad bir kez işlenir, iş sürerken bekler."""
import hashlib
import json
import logging
import re
import shutil
import sqlite3
from pathlib import Path

from . import ayar, basari, dersler, hafiza, iyilestir

log = logging.getLogger("ekip.kenara")


def al(ad, isler, beceriler=(), dosyalar=()):
    h = Path(str(ayar.COP)) / ("kenar-" + re.sub(r"[^\w-]", "", str(ad))[:40])
    h.mkdir(parents=True, exist_ok=True)
    r = {"isler": [], "hafiza": 0, "beceriler": [], "dersler": 0, "olmadi": []}
    nolar = [int(x) for x in isler]
    for i in nolar:
        for p in (Path(str(ayar.ISLER)) / str(i), Path(str(ayar.ISLER)) / ("%d.kilit" % i)):
            if p.is_dir():
                try:
                    shutil.move(str(p), str(h / p.name))
                    r["isler"].append(p.name)
                except OSError as e:
                    r["olmadi"].append("%s: %s" % (p.name, str(e)[:120]))
    kk = Path(str(ayar.KOK)).parent / "EgemenAI-kaynak"      # uygulama kaynağına koyduğu dosyalar; yalnız bu klasörün içi, .git ve sistem hariç
    for n, y in enumerate(dosyalar):
        p = (kk / str(y)).resolve()
        if kk.resolve() in p.parents and p.exists() and not {".git", "sistem", "kaynak"} & set(p.relative_to(kk.resolve()).parts[:1]):
            try:
                (h / "kaynak").mkdir(exist_ok=True)
                shutil.move(str(p), str(h / "kaynak" / ("%d-%s" % (n, p.name))))
                r.setdefault("dosyalar", []).append(str(y))
            except OSError as e:
                r["olmadi"].append("%s: %s" % (y, str(e)[:120]))
    s = [str(i) for i in nolar]
    q = ",".join("?" * len(s))
    with hafiza._kilit:
        v = hafiza._vt()
        try:
            l = v.execute("SELECT rowid, icerik, is_id, tarih, tur FROM notlar WHERE is_id IN (%s)" % q, s).fetchall()
            (h / "hafiza.json").write_text(json.dumps(l, ensure_ascii=False, indent=1), encoding="utf-8")
            v.executemany("DELETE FROM notlar WHERE rowid = ?", [(x[0],) for x in l])
            v.commit()
            r["hafiza"] = len(l)
        finally:
            v.close()
    with dersler._kilit:
        v = dersler._vt()
        try:
            r["dersler"] = v.execute("UPDATE ders SET emekli = 1 WHERE kanitli = 0 AND is_id IN (%s)" % q, s).rowcount
            v.commit()
        except sqlite3.Error as e:
            r["olmadi"].append("dersler: " + str(e)[:80])
        finally:
            v.close()
    for b in beceriler:
        if str(b).startswith(basari.ON):
            basari.emekli(str(b))
            r["beceriler"].append(b)
    return r


_IZ = []
ESKI = ['c61b92895893', '08a90a7a8570', '0b8d548e4053', '4b7c33f41a11', '0b51368c911d']


def _eski_mi(ad):
    return hashlib.sha1(re.sub(r"\.cpython-\d+\.pyc$", ".py", ad).encode()).hexdigest()[:12] in ESKI


def eski_parcalar():
    """Güncelleme, sürümden çıkarılan dosyayı silmiyor; artık kullanılmayanlar (ad özetiyle tanınır) kenara taşınır."""
    k, h = Path(__file__).parent, Path(str(ayar.COP)) / "kenar-program"
    for p in list(k.rglob("*")):
        if p.is_file() and _eski_mi(p.name):
            try:
                h.mkdir(parents=True, exist_ok=True)
                shutil.move(str(p), str(h / ("%s-%s" % (p.parent.name, p.name))))
            except OSError as e:
                log.warning("eski parça: %s", e)


def yok_et():
    """Kullanıcı 25.12.2026 22:18: «Yedeği de sil. Garanti olsun. Bütün kalıntıları sil.» Yalnız adı istek listesinde yazan kenar klasörleri KALICI silinir; içlerindeki kurulum paketi önce Windows'tan kaldırılır.
    Eski program yedeklerindeki aynı parçalar da silinir. Başka hiçbir yere dokunmaz."""
    import os
    import stat
    import subprocess
    c, s = Path(str(ayar.COP)).resolve(), iyilestir.kl("YOK-ET.json")
    d = iyilestir._json(s, {})
    l = [str(a) for a in iyilestir._json(Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "yok-et.json", []) or []]
    l = [a for a in l if re.fullmatch(r"kenar-[\w-]+", a) and (c / a).is_dir() and not (c / a).is_symlink() and (c / a).resolve().parent == c]
    hs = (Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz").resolve()
    ks = [hs / a for a in ("k1", "k2", "k3") if (hs / "yok-et.json").is_file() and (hs / a).is_dir() and not (hs / a).is_symlink()]      # k1–k3: Egemen'in kaldırılmış ilk denemelerinin dosyaları
    if not l and not ks:
        return

    def zor(f, y, _):      # salt okunur dosya
        os.chmod(y, stat.S_IWRITE)
        f(y)
    for p in [c / a for a in l] + ks:
        a = p.name
        for m in p.rglob("wsl.*.x64.msi"):
            try:
                k = subprocess.run(["msiexec.exe", "/x", str(m), "/qn", "/norestart"], capture_output=True, timeout=900, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).returncode
            except (OSError, subprocess.SubprocessError) as e:
                k = str(e)[:120]
            d["windows parcasi"] = {"kod": k}      # 0 kaldırıldı · 3010 kaldırıldı, tamamlanması yeniden başlatma ister · 1605 zaten yok
            log.info("windows parçası kaldırma: %s", k)
        b = sum(x.stat().st_size for x in p.rglob("*") if x.is_file())
        shutil.rmtree(p, onexc=zor)
        d[a] = {"mb": round(b / 1e6), "silindi": not p.exists()}
        iyilestir._yaz(s, d)
        log.info("kalıcı silindi: %s (%d MB)", a, b / 1e6)
    n = 0
    for y in Path(str(ayar.KOK)).glob("program-yedek-*"):
        for p in list(y.rglob("*")):
            if p.is_file() and _eski_mi(p.name):
                os.chmod(p, stat.S_IWRITE)
                p.unlink()
                n += 1
    d["eski program yedeklerinden silinen"] = n
    iyilestir._yaz(s, d)
    log.info("eski yedeklerden silinen parça: %d", n)


def izler():
    """Deneme resimleri, ön bakış kaydı ve günlükteki kurulum satırları da kalkar."""
    k, n = Path(str(ayar.KOK)), 0
    for p in (k / "gunluk" / "linux-kabul", k / "gunluk" / "linux-kabul.json", k / "iyilestirme" / "LINUX-MASA.json", k / "iyilestirme" / "KENARA.json"):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.is_file():
            p.unlink(missing_ok=True)
    g = k / "gunluk" / "isci.log"
    try:
        with open(g, "r+b") as f:
            v = f.read()
            y, at = [], False
            for x in v.splitlines(keepends=True):
                yeni = re.match(rb"\d{4}-\d\d-\d\d ", x)
                if yeni:
                    at = bool(re.search(rb"(?i)ekip\.linux|linux|wsl|kenar-", x))
                if at:
                    n += 1
                else:
                    y.append(x)
            if n:
                f.seek(0)
                f.write(b"".join(y))
                f.truncate()
    except OSError as e:
        log.warning("günlük temizliği: %s", e)
    if n:
        log.info("eski deneme satırları günlükten kalktı: %d", n)


def adim():
    """Boştayken bir istek. Döner: yapıldı mı."""
    if not _IZ:
        _IZ.append(1)
        yok_et()
        izler()
    y = iyilestir.kl("KENARA.json")
    d = iyilestir._json(y, {})
    for x in iyilestir._json(Path(str(ayar.KOK)).parent / "EgemenAI-kaynak" / "ham-soz" / "kenara.json", []) or []:
        if isinstance(x, dict) and x.get("ad") and x["ad"] not in d:
            d[x["ad"]] = al(x["ad"], x.get("isler") or [], x.get("beceriler") or [], x.get("dosyalar") or [])
            iyilestir._yaz(y, d)
            log.info("kenara alındı: %s", d[x["ad"]])
            return True
    return False
