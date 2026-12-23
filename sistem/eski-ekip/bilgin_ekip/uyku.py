"""2.4 — Boşta uyku: bilgisayar N dakika (30) boş kalınca Windows'un KENDİ uykusuyla uyur; meşgulken asla.

* Kurnazlık yok: Windows'un «prizdeyken uyku» süresi N dakikaya ayarlanır. Fare / klavye, oynayan video, açık uzak masaüstü gibi şeyleri Windows zaten sayar.
* Telefonla uyandırılan bilgisayar Windows'ta 2 dakika sonra geri uyur («gözetimsiz uyku» süresi); o da N dakika yapılır.
* Windows'un bilmediği işler sırasında (Asistan işi, Moonlight oturumu, süren indirme / kurulum) program uykuyu tutar.
* Ayar telefondan gelir (Ayarlar → Egemen özellikleri). Kapatılınca kullanıcının eski süreleri geri konur."""
import logging
import re
import subprocess
import time

from . import ayar

log = logging.getLogger("ekip.uyku")
BAYRAK = 0x08000000 if ayar.WINDOWS else 0
GOZETIMSIZ = "7bc4a2f9-d8fc-4469-b07b-33eb785aaca0"      # UNATTENDSLEEP
APOLLO = [r"C:\Program Files\Apollo\config\sunshine.log", r"C:\Program Files\Sunshine\config\sunshine.log"]
_D = {"son_bak": 0.0, "neden": "", "tutuyor": False, "hata": ""}


def _pw(*a):
    r = subprocess.run(["powercfg", *a], capture_output=True, timeout=30, creationflags=BAYRAK)
    return r.returncode, (r.stdout + r.stderr).decode("oem" if ayar.WINDOWS else "utf-8", "replace")


def _oku(ad):
    """Prizdeki süre (saniye). Çıktının dili ne olursa olsun: son iki onaltılık sayıdan ilki prizdeki değerdir."""
    k, c = _pw("/qh", "SCHEME_CURRENT", "SUB_SLEEP", ad)      # «gözetimsiz uyku» gizli ayardır; /query göstermez
    h = re.findall(r"0x([0-9a-fA-F]{8})", c)
    return int(h[-2], 16) if k == 0 and len(h) >= 2 else None


def kur(dk):
    """dk > 0: uyku süresini ayarlar; 0: ilk günkü değerlere döner. Döner: '' ya da hata yazısı."""
    dk = max(0, min(600, int(dk or 0)))
    a = ayar.oku().get("uyku") or {}
    try:
        if dk:
            if "onceki" not in a:
                o = [_oku("STANDBYIDLE"), _oku(GOZETIMSIZ)]
                ayar.yaz({"uyku": {"onceki": o}})
            hedef = [dk * 60, dk * 60]
        else:
            if "onceki" not in a:
                return ""
            hedef = [x if isinstance(x, int) else y for x, y in zip(a["onceki"], (0, 120))]
        for ad, s in zip(("STANDBYIDLE", GOZETIMSIZ), hedef):
            k, c = _pw("/setacvalueindex", "SCHEME_CURRENT", "SUB_SLEEP", ad, str(s))
            if k:
                return "Uyku süresi ayarlanamadı: %s" % " ".join(c.split())[:200]
        _pw("/setactive", "SCHEME_CURRENT")
        g = _oku("STANDBYIDLE")
        if g is not None and g != hedef[0]:
            return "Windows uyku süresini kabul etmedi (%s sn görünüyor)." % g
        ayar.yaz({"uyku": {"dk": dk}})
        log.info("uyku süresi: %s", "%d dakika" % dk if dk else "eski hâli")
        return ""
    except (OSError, subprocess.TimeoutExpired) as h:
        return "Uyku süresi ayarlanamadı: %s" % h


def moonlight():
    """Apollo günlüğünde son olay «bağlandı» ise oturum açıktır."""
    for p in APOLLO:
        try:
            with open(p, "rb") as f:
                f.seek(0, 2)
                n = f.tell()
                f.seek(max(0, n - 262144))
                s = f.read().decode("utf-8", "replace")
            import os
            if time.time() - os.path.getmtime(p) > 12 * 3600:      # yarım kalmış günlük uykuyu sonsuza kadar tutmasın
                continue
            return s.rfind("CLIENT CONNECTED") > s.rfind("CLIENT DISCONNECTED")
        except OSError:
            continue
    return False


def indirme(sn=180):
    """Son sn saniyede büyüyen / değişen model, kurulum ya da resim dosyası var mı?"""
    s = time.time()
    for k in ("modeller", "resim", "foto3b", "llama", "node", "opencode"):
        kl = ayar.KOK / k
        try:
            for p in list(kl.glob("*"))[:300] + list(kl.glob("*/*"))[:600]:
                st = p.stat()
                if p.is_file() and 0 <= s - st.st_mtime < sn and (st.st_size > 20_000_000 or p.suffix in (".yarim", ".part", ".incomplete", ".tmp")):      # küçük kayıt dosyaları indirme değildir
                    return p.name
        except OSError:
            continue
    return ""


def neden(calisan):
    if calisan:
        return "iş sürüyor"
    if moonlight():
        return "Moonlight bağlı"
    i = indirme()
    return "indirme sürüyor (%s)" % i if i else ""


def bak(calisan, tut, simdi=None):
    """Nabız döngüsünden 20 sn'de bir çağrılır (hep AYNI iş parçacığından: Windows isteği parçacığa bağlıdır). tut(True/False) uykuyu tutar / bırakır."""
    simdi = simdi or time.time()
    if simdi - _D["son_bak"] < 55 and not calisan:
        return _D["neden"]
    _D["son_bak"] = simdi
    n = neden(calisan) if (ayar.oku().get("uyku") or {}).get("dk") else ""
    if bool(n) != _D["tutuyor"]:
        tut(bool(n))
        _D["tutuyor"] = bool(n)
        log.info("uyku %s", "tutuluyor: " + n if n else "serbest")
    _D["neden"] = n
    return n


def durum():
    return {"dk": (ayar.oku().get("uyku") or {}).get("dk") or 0, "neden": _D["neden"], "hata": _D["hata"]}


def uygula(dk):
    """Telefondan gelen süre değiştiyse uygular."""
    if not ayar.WINDOWS or (dk or 0) == ((ayar.oku().get("uyku") or {}).get("dk") or 0):
        return
    _D["hata"] = kur(dk)
    if _D["hata"]:
        log.warning("%s", _D["hata"])
